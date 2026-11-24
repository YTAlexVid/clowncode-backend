import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from database import Base, get_db
from dependencies import get_current_user
from types import SimpleNamespace

# In-memory SQLite for tests
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
Base.metadata.create_all(bind=engine)
client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    previous = app.dependency_overrides.get(get_current_user)
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=999, role='admin')
    yield
    if previous is None:
        app.dependency_overrides.pop(get_current_user, None)
    else:
        app.dependency_overrides[get_current_user] = previous


def test_create_user():
    response = client.post("/users/", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "secret123"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "testuser"
    assert data["email"] == "test@example.com"
    assert "id" in data


def test_create_duplicate_user():
    client.post("/users/", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "secret123"
    })
    response = client.post("/users/", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "secret123"
    })
    assert response.status_code == 400


def test_get_users():
    client.post("/users/", json={
        "username": "user1",
        "email": "user1@example.com",
        "password": "pass1"
    })
    response = client.get("/users/")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_user_by_id():
    create = client.post("/users/", json={
        "username": "user2",
        "email": "user2@example.com",
        "password": "pass2"
    })
    user_id = create.json()["id"]
    response = client.get(f"/users/{user_id}")
    assert response.status_code == 200
    assert response.json()["id"] == user_id


def test_get_user_not_found():
    response = client.get("/users/999")
    assert response.status_code == 404


def test_update_user():
    create = client.post("/users/", json={
        "username": "user3",
        "email": "user3@example.com",
        "password": "pass3"
    })
    user_id = create.json()["id"]
    response = client.put(f"/users/{user_id}", json={"username": "updated_user"})
    assert response.status_code == 200
    assert response.json()["username"] == "updated_user"


def test_delete_user():
    create = client.post("/users/", json={
        "username": "user4",
        "email": "user4@example.com",
        "password": "pass4"
    })
    user_id = create.json()["id"]
    response = client.delete(f"/users/{user_id}")
    assert response.status_code == 204
    get = client.get(f"/users/{user_id}")
    assert get.status_code == 404
