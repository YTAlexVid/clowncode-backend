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
from models.user import User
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
    with TestingSessionLocal() as db:
        db.query(User).filter_by(email=data['email']).one().email_verified = True
        db.commit()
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


# --- сообщения ---

def test_message_is_saved_and_returned_to_sender():
    token = register_and_login("alex")
    with client.websocket_connect(ws_url(token)) as ws:
        ws.receive_json()  # presence
        ws.send_json({"type": "message", "text": "  Hello, I need help  "})
        event = ws.receive_json()
    assert event["type"] == "message"
    assert event["text"] == "Hello, I need help"
    assert event["username"] == "alex"
    db = TestingSessionLocal()
    try:
        assert [m.text for m in db.query(ChatMessage).all()] == ["Hello, I need help"]
    finally:
        db.close()


def test_message_is_broadcast_to_all_online_users():
    alex_token = register_and_login("alex")
    ann_token = register_and_login("ann")
    with client.websocket_connect(ws_url(alex_token)) as alex, client.websocket_connect(ws_url(ann_token)) as ann:
        alex.receive_json()  # presence для alex
        alex.receive_json()  # user_joined (ann)
        ann.receive_json()  # presence для ann
        alex.send_json({"type": "message", "text": "Hi, Ann"})
        for ws in (alex, ann):
            event = ws.receive_json()
            assert event["type"] == "message"
            assert event["text"] == "Hi, Ann"
            assert event["username"] == "alex"


def test_private_offline_delivery_and_read_receipt():
    alex_token = register_and_login('alex')
    ann_token = register_and_login('ann')
    alex_headers = {'Authorization': f'Bearer {alex_token}'}
    ann_headers = {'Authorization': f'Bearer {ann_token}'}
    alex_id = client.get('/auth/me', headers=alex_headers).json()['id']
    ann_id = client.get('/auth/me', headers=ann_headers).json()['id']
    with client.websocket_connect(ws_url(alex_token)) as alex:
        alex.receive_json()
        alex.send_json({'type': 'private_message', 'recipient_id': ann_id, 'text': 'private'})
        ack = alex.receive_json()
        assert ack['type'] == 'ack'
        assert ack['message']['text'] == 'private'
    dialogs = client.get('/chat/dialogs', headers=ann_headers).json()
    assert dialogs[0]['user_id'] == alex_id
    assert dialogs[0]['unread'] == 1
    with client.websocket_connect(ws_url(ann_token)) as ann:
        assert ann.receive_json()['type'] == 'presence'
        assert ann.receive_json()['text'] == 'private'
    assert client.post(f'/chat/dialogs/{alex_id}/read', headers=ann_headers).json()['updated'] == 1
    assert client.get('/chat/dialogs', headers=ann_headers).json()[0]['unread'] == 0
    assert client.get(f'/chat/dialogs/{alex_id}/messages', headers=ann_headers).json()[0]['text'] == 'private'


# --- события присутствия ---

def test_user_joined_and_user_left_events():
    alex_token = register_and_login("alex")
    ann_token = register_and_login("ann")
    with client.websocket_connect(ws_url(alex_token)) as alex:
        alex.receive_json()  # presence
        with client.websocket_connect(ws_url(ann_token)) as ann:
            ann_presence = ann.receive_json()
            assert sorted(u["username"] for u in ann_presence["users"]) == ["alex", "ann"]
            joined = alex.receive_json()
            assert joined == {"type": "user_joined", "user_id": joined["user_id"], "username": "ann", "online": 2}
        left = alex.receive_json()
        assert left["type"] == "user_left"
        assert left["username"] == "ann"
        assert left["online"] == 1


def test_second_tab_does_not_duplicate_user_in_online_list():
    token = register_and_login("alex")
    with client.websocket_connect(ws_url(token)) as first:
        first.receive_json()
        with client.websocket_connect(ws_url(token)) as second:
            presence = second.receive_json()
    assert [u["username"] for u in presence["users"]] == ["alex"]


# --- ошибки ---

@pytest.mark.parametrize("text", ["", "   ", "x" * 1001])
def test_invalid_text_returns_error_and_keeps_connection(text):
    token = register_and_login("alex")
    with client.websocket_connect(ws_url(token)) as ws:
        ws.receive_json()
        ws.send_json({"type": "message", "text": text})
        assert ws.receive_json()["type"] == "error"
        ws.send_json({"type": "message", "text": "still connected"})
        assert ws.receive_json()["text"] == "still connected"


def test_unknown_message_type_returns_error():
    token = register_and_login("alex")
    with client.websocket_connect(ws_url(token)) as ws:
        ws.receive_json()
        ws.send_json({"type": "ping"})
        assert ws.receive_json() == {"type": "error", "detail": "Unknown message type"}


def test_non_json_frame_returns_error_and_keeps_connection():
    token = register_and_login("alex")
    with client.websocket_connect(ws_url(token)) as ws:
        ws.receive_json()
        ws.send_text("this is not json")
        assert ws.receive_json() == {"type": "error", "detail": "Invalid JSON"}
        ws.send_json({"type": "message", "text": "ok"})
        assert ws.receive_json()["type"] == "message"
