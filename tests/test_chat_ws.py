"""Интеграционные тесты WebSocket-чата /ws/chat (TestClient.websocket_connect + SQLite)."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from starlette.websockets import WebSocketDisconnect

from database import Base, get_db
from dependencies import get_chat_manager, get_session_factory
from main import app
from models.chat_message import ChatMessage
from services.connection_manager import ConnectionManager

engine = create_engine("sqlite:///./test_chat_ws.db", connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True)
def setup_chat():
    """Чистая БД и новый ConnectionManager для каждого теста, чтобы online-список не протекал между тестами."""
    previous = dict(app.dependency_overrides)
    manager = ConnectionManager()
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_session_factory] = lambda: TestingSessionLocal
    app.dependency_overrides[get_chat_manager] = lambda: manager
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield manager
    app.dependency_overrides.clear()
    app.dependency_overrides.update(previous)


client = TestClient(app)


def register_and_login(username):
    data = {"username": username, "email": f"{username}@example.com", "password": "secret123"}
    client.post("/auth/register", json=data)
    response = client.post("/auth/login", json={"email": data["email"], "password": data["password"]})
    return response.json()["access_token"]


def ws_url(token):
    return f"/ws/chat?token={token}"


# --- подключение и JWT ---

def test_connection_without_token_is_closed_with_4401():
    with pytest.raises(WebSocketDisconnect) as exc:
        with client.websocket_connect("/ws/chat") as ws:
            ws.receive_json()
    assert exc.value.code == 4401


def test_connection_with_invalid_token_is_closed_with_4401():
    with pytest.raises(WebSocketDisconnect) as exc:
        with client.websocket_connect(ws_url("not-a-jwt")) as ws:
            ws.receive_json()
    assert exc.value.code == 4401


def test_connected_user_gets_presence_with_himself():
    token = register_and_login("alex")
    with client.websocket_connect(ws_url(token)) as ws:
        event = ws.receive_json()
    assert event["type"] == "presence"
    assert [u["username"] for u in event["users"]] == ["alex"]
