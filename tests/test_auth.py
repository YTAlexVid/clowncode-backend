import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database import Base, get_db
from main import app
from models.user import User
from services.security import create_access_token, hash_password, verify_password

engine = create_engine("sqlite:///./test_auth.db", connect_args={"check_same_thread": False})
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
    # возвращаем override, который выставил test_users.py (общий app)
    if previous is not None:
        app.dependency_overrides[get_db] = previous
    else:
        app.dependency_overrides.pop(get_db, None)


client = TestClient(app)

USER = {"username": "alex", "email": "alex@example.com", "password": "secret123"}


def register():
    return client.post("/auth/register", json=USER)


def login(password="secret123"):
    with TestingSessionLocal() as db:
        user = db.query(User).filter_by(email=USER['email']).first()
        if user:
            user.email_verified = True
            db.commit()
    return client.post("/auth/login", json={"email": USER["email"], "password": password})


def test_unverified_user_cannot_log_in_until_email_confirmed(capsys, monkeypatch):
    from urllib.parse import parse_qs, urlsplit
    monkeypatch.delenv('SMTP_HOST', raising=False)
    register()
    output = capsys.readouterr().out
    link = next(line.rsplit(' ', 1)[-1] for line in output.splitlines() if 'Development verification link' in line)
    token = parse_qs(urlsplit(link).query)['token'][0]
    assert client.post('/auth/login', json={'email': USER['email'], 'password': USER['password']}).status_code == 403
    assert client.get('/auth/verify-email', params={'token': token}).status_code == 200
    assert client.post('/auth/login', json={'email': USER['email'], 'password': USER['password']}).status_code == 200


def test_password_hash_is_salted_and_verifiable():
    h1, h2 = hash_password("secret123"), hash_password("secret123")
    assert h1 != h2
    assert verify_password("secret123", h1)
    assert not verify_password("wrong", h1)


def test_register_success_hides_password():
    response = register()
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == USER["email"]
    assert "password" not in body
    assert "password_hash" not in body


def test_register_duplicate_returns_400():
    register()
    assert register().status_code == 400


def test_login_success_returns_token():
    register()
    response = login()
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


def test_login_wrong_password_returns_401():
    register()
    assert login("wrong-password").status_code == 401


def test_login_unknown_user_returns_401():
    assert login().status_code == 401


def test_me_with_valid_token():
    register()
    token = login().json()["access_token"]
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["email"] == USER["email"]


def test_me_without_token_returns_401():
    assert client.get("/auth/me").status_code == 401


def test_me_with_garbage_token_returns_401():
    response = client.get("/auth/me", headers={"Authorization": "Bearer not-a-token"})
    assert response.status_code == 401


def test_me_with_expired_token_returns_401():
    register()
    expired = create_access_token(1, expires_minutes=-1)
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {expired}"})
    assert response.status_code == 401
