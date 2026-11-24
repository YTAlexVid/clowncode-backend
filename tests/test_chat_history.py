"""Тесты GET /chat/messages: история группового чата (TestClient + SQLite)."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database import Base, get_db
from main import app
from models.chat_message import ChatMessage
from models.user import User

engine = create_engine("sqlite:///./test_chat_history.db", connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True)
def setup_db():
    previous = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = override_get_db
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    if previous is not None:
        app.dependency_overrides[get_db] = previous
    else:
        app.dependency_overrides.pop(get_db, None)


client = TestClient(app)
USER = {"username": "alex", "email": "alex@example.com", "password": "secret123"}


def auth_header():
    client.post("/auth/register", json=USER)
    with TestingSessionLocal() as db:
        db.query(User).filter_by(email=USER['email']).one().email_verified = True
        db.commit()
    token = client.post("/auth/login", json={"email": USER["email"], "password": USER["password"]})
    return {"Authorization": f"Bearer {token.json()['access_token']}"}


def fill_messages(count):
    db = TestingSessionLocal()
    try:
        for i in range(1, count + 1):
            db.add(ChatMessage(user_id=1, username="alex", text=f"message {i}"))
        db.commit()
    finally:
        db.close()


def test_history_requires_token():
    response = client.get("/chat/messages")
    assert response.status_code == 401


def test_history_empty_chat():
    response = client.get("/chat/messages", headers=auth_header())
    assert response.status_code == 200
    assert response.json() == []


def test_history_returns_messages_from_old_to_new():
    headers = auth_header()
    fill_messages(3)
    response = client.get("/chat/messages", headers=headers)
    assert response.status_code == 200
    assert [m["text"] for m in response.json()] == ["message 1", "message 2", "message 3"]
    assert set(response.json()[0]) == {"id", "user_id", "username", "text", "created_at"}


def test_history_limit_returns_the_latest_messages():
    headers = auth_header()
    fill_messages(10)
    response = client.get("/chat/messages", params={"limit": 3}, headers=headers)
    assert [m["text"] for m in response.json()] == ["message 8", "message 9", "message 10"]


def test_history_before_id_loads_older_messages():
    headers = auth_header()
    fill_messages(10)
    first_page = client.get("/chat/messages", params={"limit": 4}, headers=headers).json()
    oldest_id = first_page[0]["id"]
    second_page = client.get("/chat/messages", params={"limit": 4, "before_id": oldest_id}, headers=headers).json()
    assert [m["text"] for m in second_page] == ["message 3", "message 4", "message 5", "message 6"]
    assert all(m["id"] < oldest_id for m in second_page)


@pytest.mark.parametrize("params", [{"limit": 0}, {"limit": 101}, {"before_id": 0}, {"limit": "abc"}])
def test_history_rejects_invalid_params(params):
    response = client.get("/chat/messages", params=params, headers=auth_header())
    assert response.status_code == 422
