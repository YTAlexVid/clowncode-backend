"""Authorization regression tests against an isolated, seeded SQLite database."""
from contextlib import contextmanager

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from database import Base, get_db
from main import app
from models.private_message import PrivateMessage
from models.submission import Submission
from models.task import Task
from models.user import User
from services.security import create_access_token


@pytest.fixture
def access_client(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'access.db'}")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all(User(id=i, username=f"user{i}", email=f"u{i}@example.org",
                             password_hash="fixture", email_verified=True, role=role)
                        for i, role in [(11, "user"), (22, "user"), (33, "admin")])
        session.add(Task(id=23, title="Sample", description="Public task", created_by=33))
        session.add(Submission(id=29, user_id=11, task_id=23, code="print(1)",
                               language="python", status="accepted"))
        session.add(PrivateMessage(sender_id=11, recipient_id=33, text="Private fixture"))
        session.commit()

    @contextmanager
    def override_session():
        with Session(engine) as session:
            yield session

    def get_test_db():
        with override_session() as session:
            yield session

    previous = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = get_test_db
    try:
        with TestClient(app) as client:
            yield client
    finally:
        if previous is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous
        engine.dispose()


def auth(user_id, role="user"):
    return {"Authorization": f"Bearer {create_access_token(user_id, role=role)}"}


SIGN_IN_REQUIRED = [
    ("GET", "/auth/me", None), ("PUT", "/auth/email", {"email": "new@example.org"}),
    ("GET", "/users/", None), ("GET", "/users/11", None),
    ("PUT", "/users/11", {"username": "Changed"}), ("DELETE", "/users/11", None),
    ("POST", "/users/", {"username": "New", "email": "new@example.org", "password": "valid-test-pass"}),
    ("DELETE", "/users/me/avatar", None),
    ("GET", "/tasks/23/test-cases", None),
    ("PUT", "/tasks/23/test-cases", {"test_cases": []}),
    ("GET", "/tasks/?solved=true", None),
    ("POST", "/tasks/", {"title": "New task", "description": "Description", "difficulty": "Easy"}),
    ("PUT", "/tasks/23", {"title": "New task", "description": "Description", "difficulty": "Easy"}),
    ("DELETE", "/tasks/23", None),
    ("POST", "/submissions/", {"task_id": 23, "language": "python", "code": "print(1)"}),
    ("GET", "/submissions/29", None), ("GET", "/submissions/me/history", None),
    ("GET", "/submissions/me/stats", None), ("GET", "/chat/messages", None),
    ("GET", "/chat/dialogs", None), ("GET", "/chat/dialogs/11/messages", None),
    ("POST", "/chat/dialogs/11/read", None),
]
ADMIN_ONLY = [
    ("POST", "/users/", {"username": "New", "email": "new@example.org", "password": "valid-test-pass"}),
    ("DELETE", "/users/11", None),
    ("GET", "/tasks/23/test-cases", None),
    ("PUT", "/tasks/23/test-cases", {"test_cases": []}),
    ("POST", "/tasks/", {"title": "New task", "description": "Description", "difficulty": "Easy"}),
    ("PUT", "/tasks/23", {"title": "New task", "description": "Description", "difficulty": "Easy"}),
    ("DELETE", "/tasks/23", None),
]


@pytest.mark.parametrize("method,path,body", SIGN_IN_REQUIRED)
def test_guest_protected_operation(access_client, method, path, body):
    assert access_client.request(method, path, json=body).status_code == 401


@pytest.mark.parametrize("method,path,body", ADMIN_ONLY)
def test_member_admin_operation(access_client, method, path, body):
    assert access_client.request(method, path, json=body, headers=auth(22)).status_code == 403


def test_guest_cannot_upload_avatar(access_client):
    response = access_client.post("/users/me/avatar", files={"file": ("sample.png", b"fixture", "image/png")})
    assert response.status_code == 401


@pytest.mark.parametrize("method,body", [("GET", None), ("PUT", {"username": "Changed"}), ("DELETE", None)])
def test_member_other_user(access_client, method, body):
    assert access_client.request(method, "/users/11", json=body, headers=auth(22)).status_code == 403


def test_submission_and_dialog_scope(access_client):
    assert access_client.get("/submissions/29", headers=auth(22)).status_code == 404
    assert access_client.get("/submissions/me/history", headers=auth(22)).json()["items"] == []
    peer_history = access_client.get("/chat/dialogs/33/messages", headers=auth(22))
    assert peer_history.status_code == 200 and peer_history.json() == []
    assert access_client.get("/chat/dialogs/33/messages", headers=auth(11)).json()[0]["text"] == "Private fixture"
