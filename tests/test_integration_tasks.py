"""Интеграционные тесты /auth, /tasks и /submissions (TestClient + SQLite)."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import scripts.seed_tasks as seed_module
from database import Base, get_db
from models.user import User
from main import app
from models.user import User

engine = create_engine("sqlite:///./test_tasks.db", connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True)
def setup_db(monkeypatch):
    previous = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = override_get_db
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    # seed-скрипт должен работать с тестовой БД, а не с боевой
    monkeypatch.setattr(seed_module, "engine", engine)
    monkeypatch.setattr(seed_module, "SessionLocal", TestingSessionLocal)
    yield
    if previous is not None:
        app.dependency_overrides[get_db] = previous
    else:
        app.dependency_overrides.pop(get_db, None)


client = TestClient(app)

USER = {"username": "alex", "email": "alex@example.com", "password": "secret123"}
OTHER = {"username": "ann", "email": "ann@example.com", "password": "secret456"}
GOOD_CODE = "def two_sum(nums, target):\n    seen = {}\n    return seen"


def auth_header(user=USER):
    client.post("/auth/register", json=user)
    with TestingSessionLocal() as db:
        db.query(User).filter_by(email=user['email']).one().email_verified = True
        db.commit()
    token = client.post("/auth/login", json={"email": user["email"], "password": user["password"]})
    return {"Authorization": f"Bearer {token.json()['access_token']}"}


def admin_header():
    headers = auth_header()
    with TestingSessionLocal() as db:
        db.query(User).filter_by(email=USER['email']).one().role = 'admin'
        db.commit()
    return headers


# ---------- /auth ----------

def test_auth_register_login_me_flow():
    headers = auth_header()
    me = client.get("/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == USER["email"]


def test_auth_wrong_password_is_401():
    client.post("/auth/register", json=USER)
    response = client.post("/auth/login", json={"email": USER["email"], "password": "wrong"})
    assert response.status_code == 401


# ---------- seed ----------

def test_seed_is_idempotent():
    first = seed_module.seed()
    second = seed_module.seed()
    assert first == len(seed_module.TASKS)
    assert second == 0
    assert len(client.get("/tasks/?limit=200").json()) == len(seed_module.TASKS)


# ---------- /tasks ----------

def test_tasks_empty_catalog():
    response = client.get("/tasks/")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize("params,expected_count", [
    ("", 12),
    ("?difficulty=Easy", 4),
    ("?difficulty=Medium", 5),
    ("?difficulty=Hard", 3),
    ("?topic=DP", 4),
    ("?difficulty=Easy&topic=Arrays", 2),
    ("?difficulty=Hard&topic=Stack", 0),
    ("?limit=5", 5),
    ("?skip=10", 2),
])
def test_tasks_filters_and_pagination(params, expected_count):
    seed_module.seed()
    response = client.get(f"/tasks/{params}")
    assert response.status_code == 200
    assert len(response.json()) == expected_count


@pytest.mark.parametrize("params", ["?limit=0", "?limit=500", "?skip=-1"])
def test_tasks_invalid_pagination_is_422(params):
    assert client.get(f"/tasks/{params}").status_code == 422


def test_task_by_id():
    seed_module.seed()
    first = client.get("/tasks/").json()[0]
    response = client.get(f"/tasks/{first['id']}")
    assert response.status_code == 200
    assert response.json()["title"] == first["title"]


def test_task_not_found_is_404():
    assert client.get("/tasks/999").status_code == 404


def test_create_task_requires_token():
    payload = {"title": "FizzBuzz", "description": "Print numbers", "difficulty": "Easy"}
    assert client.post("/tasks/", json=payload).status_code == 401


def test_create_task_sets_author():
    headers = admin_header()
    payload = {"title": "FizzBuzz", "description": "Print numbers", "difficulty": "Easy", "topic": "Strings"}
    response = client.post("/tasks/", json=payload, headers=headers)
    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "FizzBuzz"
    assert body["created_by"] == client.get("/auth/me", headers=headers).json()["id"]


@pytest.mark.parametrize("payload", [
    {"title": "", "description": "x", "difficulty": "Easy"},
    {"title": "T", "description": "", "difficulty": "Easy"},
    {"title": "T", "description": "x", "difficulty": "Impossible"},
    {"description": "x", "difficulty": "Easy"},
])
def test_create_task_validation_is_422(payload):
    headers = admin_header()
    assert client.post("/tasks/", json=payload, headers=headers).status_code == 422


def test_task_admin_permissions_and_crud():
    user_headers = auth_header()
    payload = {"title": "New Task", "description": "Description", "difficulty": "Easy"}
    assert client.post('/tasks/', json=payload, headers=user_headers).status_code == 403
    with TestingSessionLocal() as db:
        db.query(User).filter_by(email=USER['email']).one().role = 'admin'
        db.commit()
    task = client.post('/tasks/', json=payload, headers=user_headers).json()
    assert client.get('/tasks/', params={'search': 'New'}).json()[0]['id'] == task['id']
    payload['title'] = 'Updated'
    assert client.put(f"/tasks/{task['id']}", json=payload, headers=user_headers).json()['title'] == 'Updated'
    assert client.delete(f"/tasks/{task['id']}", headers=user_headers).status_code == 204
    assert client.get(f"/tasks/{task['id']}").status_code == 404


# ---------- /submissions ----------

def _task_id():
    seed_module.seed()
    return client.get("/tasks/").json()[0]["id"]


def test_submission_requires_token():
    response = client.post("/submissions/", json={"task_id": 1, "language": "python", "code": GOOD_CODE})
    assert response.status_code == 401


def test_submission_accepted_and_readable():
    task_id = _task_id()
    headers = auth_header()
    created = client.post(
        "/submissions/",
        json={"task_id": task_id, "language": "python", "code": GOOD_CODE},
        headers=headers,
    )
    assert created.status_code == 201
    body = created.json()
    assert body["status"] == "accepted"
    assert body["passed"] == body["total"] == 5

    fetched = client.get(f"/submissions/{body['id']}", headers=headers)
    assert fetched.status_code == 200
    assert fetched.json() == body


def test_submission_with_todo_is_wrong_answer():
    task_id = _task_id()
    headers = auth_header()
    code = "class Solution:\n    def twoSum(self, nums, target):\n        # TODO\n        pass\n"
    response = client.post(
        "/submissions/", json={"task_id": task_id, "language": "python", "code": code}, headers=headers
    )
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "wrong_answer"
    assert body["passed"] < body["total"]
    assert any(not t["passed"] for t in body["tests"])


def test_submission_unknown_task_is_404():
    headers = auth_header()
    response = client.post(
        "/submissions/", json={"task_id": 999, "language": "python", "code": GOOD_CODE}, headers=headers
    )
    assert response.status_code == 404


@pytest.mark.parametrize("payload", [
    {"task_id": 1, "language": "ruby", "code": "puts 1"},
    {"task_id": 1, "language": "python", "code": ""},
    {"language": "python", "code": GOOD_CODE},
])
def test_submission_validation_is_422(payload):
    headers = auth_header()
    assert client.post("/submissions/", json=payload, headers=headers).status_code == 422


def test_foreign_submission_is_hidden():
    task_id = _task_id()
    owner = auth_header(USER)
    created = client.post(
        "/submissions/", json={"task_id": task_id, "language": "java", "code": GOOD_CODE}, headers=owner
    ).json()
    stranger = auth_header(OTHER)
    assert client.get(f"/submissions/{created['id']}", headers=stranger).status_code == 404


def test_submission_not_found_is_404():
    headers = auth_header()
    assert client.get("/submissions/999", headers=headers).status_code == 404


def test_history_and_stats_are_filtered_to_the_current_user():
    task_id = _task_id()
    owner = auth_header(USER)
    stranger = auth_header(OTHER)
    client.post('/submissions/', json={'task_id': task_id, 'language': 'python', 'code': GOOD_CODE}, headers=owner)
    client.post('/submissions/', json={'task_id': task_id, 'language': 'java', 'code': 'TODO'}, headers=owner)
    client.post('/submissions/', json={'task_id': task_id, 'language': 'python', 'code': GOOD_CODE}, headers=stranger)
    history = client.get('/submissions/me/history?status=accepted&language=python', headers=owner).json()
    assert history['total'] == 1
    assert len(history['items']) == 1
    stats = client.get('/submissions/me/stats', headers=owner).json()
    assert stats == {'total': 2, 'accepted': 1, 'solved_tasks': 1, 'success_rate': 0.5}
