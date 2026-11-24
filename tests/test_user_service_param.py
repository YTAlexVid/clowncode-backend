"""Параметризованные unit-тесты UserService и AuthService.

БД не используется: репозиторий подменяется фейком (см. test_user_service.py).
Категории входных данных: корректные, граничные, дубликаты, несуществующие id,
частичное обновление, пагинация, неверные учетные данные, некорректные токены.
"""
import jwt
import pytest

from schemas.auth import LoginRequest
from schemas.user import UserCreate, UserUpdate
from services.auth_service import AuthService
from services.exceptions import (
    InvalidCredentialsError,
    InvalidTokenError,
    UserAlreadyExistsError,
    UserNotFoundError,
)
from services.security import ALGORITHM, SECRET_KEY, create_access_token
from services.user_service import UserService
from tests.test_user_service import FakeUserRepository


@pytest.fixture
def repo():
    return FakeUserRepository()


@pytest.fixture
def service(repo):
    return UserService(repo)


@pytest.fixture
def auth(repo):
    return AuthService(repo)


def create(service, username="alex", email="alex@example.com", password="secret123"):
    return service.create_user(UserCreate(username=username, email=email, password=password))


# ---------- create_user ----------

@pytest.mark.parametrize("username,email,password", [
    ("alex", "alex@example.com", "secret123"),          # обычные данные
    ("a", "a@b.co", "p"),                               # минимальные значения
    ("u" * 50, "long@example.com", "x" * 200),          # длинные значения
    ("Имя_юзера", "ru@example.com", "пароль123"),        # кириллица
    ("user.name-1", "user+tag@example.com", "p@$$w0rd!"),  # спецсимволы
])
def test_create_user_valid_data(service, username, email, password):
    user = create(service, username, email, password)
    assert user.id is not None
    assert user.username == username
    assert user.email == email
    assert user.password_hash != password       # пароль не хранится в открытом виде
    assert "$" in user.password_hash            # формат salt$hash


@pytest.mark.parametrize("second_username,second_email", [
    ("alex", "other@example.com"),     # совпадает username
    ("other", "alex@example.com"),     # совпадает email
    ("alex", "alex@example.com"),      # совпадают оба поля
])
def test_create_user_duplicate_raises(service, second_username, second_email):
    create(service, "alex", "alex@example.com")
    with pytest.raises(UserAlreadyExistsError):
        create(service, second_username, second_email)


def test_create_user_same_password_gives_different_hashes(service):
    first = create(service, "u1", "u1@example.com", "samepass")
    second = create(service, "u2", "u2@example.com", "samepass")
    assert first.password_hash != second.password_hash  # разная соль


# ---------- get_user ----------

@pytest.mark.parametrize("user_id", [0, -1, 999, 10**9])
def test_get_user_not_found(service, user_id):
    with pytest.raises(UserNotFoundError):
        service.get_user(user_id)


def test_get_user_returns_existing(service):
    created = create(service)
    assert service.get_user(created.id) is created


# ---------- list_users (пагинация) ----------

@pytest.mark.parametrize("total,skip,limit,expected", [
    (0, 0, 100, 0),     # пустой список
    (5, 0, 100, 5),     # все записи
    (5, 0, 2, 2),       # ограничение limit
    (5, 3, 100, 2),     # пропуск skip
    (5, 5, 10, 0),      # skip за пределами списка
    (5, 0, 0, 0),       # limit = 0
])
def test_list_users_pagination(service, total, skip, limit, expected):
    for i in range(total):
        create(service, f"user{i}", f"user{i}@example.com")
    assert len(service.list_users(skip=skip, limit=limit)) == expected


# ---------- update_user ----------

@pytest.mark.parametrize("update,expected_username,expected_email", [
    (UserUpdate(username="new_name"), "new_name", "alex@example.com"),
    (UserUpdate(email="new@example.com"), "alex", "new@example.com"),
    (UserUpdate(username="n", email="n@example.com"), "n", "n@example.com"),
    (UserUpdate(), "alex", "alex@example.com"),   # пустое обновление ничего не меняет
])
def test_update_user_partial(service, update, expected_username, expected_email):
    user = create(service)
    updated = service.update_user(user.id, update)
    assert updated.username == expected_username
    assert updated.email == expected_email


@pytest.mark.parametrize("user_id", [0, 42, -5])
def test_update_missing_user_raises(service, user_id):
    update = UserUpdate(username="x")
    with pytest.raises(UserNotFoundError):
        service.update_user(user_id, update)


# ---------- delete_user ----------

def test_delete_user_removes_it(service):
    user = create(service)
    service.delete_user(user.id)
    assert service.list_users() == []


@pytest.mark.parametrize("user_id", [0, 7, -1])
def test_delete_missing_user_raises(service, user_id):
    with pytest.raises(UserNotFoundError):
        service.delete_user(user_id)


# ---------- AuthService.login ----------

def test_login_returns_token_with_user_id(service, auth):
    user = create(service)
    user.email_verified = True
    token = auth.login(LoginRequest(email="alex@example.com", password="secret123"))
    assert auth.get_user_by_token(token) is user


@pytest.mark.parametrize("email,password", [
    ("alex@example.com", "wrong"),          # неверный пароль
    ("alex@example.com", ""),               # пустой пароль
    ("alex@example.com", "SECRET123"),      # другой регистр
    ("nobody@example.com", "secret123"),    # несуществующий email
])
def test_login_invalid_credentials(service, auth, email, password):
    create(service)
    request = LoginRequest(email=email, password=password)
    with pytest.raises(InvalidCredentialsError):
        auth.login(request)


# ---------- AuthService.get_user_by_token ----------

@pytest.mark.parametrize("token", [
    "",
    "not-a-jwt",
    "a.b.c",
    jwt.encode({"sub": "1"}, "wrong-secret", algorithm=ALGORITHM),     # чужая подпись
    jwt.encode({"exp": 9999999999}, SECRET_KEY, algorithm=ALGORITHM),   # нет sub
    jwt.encode({"sub": "abc", "exp": 9999999999}, SECRET_KEY, algorithm=ALGORITHM),  # sub не число
])
def test_get_user_by_token_invalid(auth, token):
    with pytest.raises(InvalidTokenError):
        auth.get_user_by_token(token)


def test_get_user_by_token_expired(service, auth):
    user = create(service)
    expired = create_access_token(user.id, expires_minutes=-1)
    with pytest.raises(InvalidTokenError):
        auth.get_user_by_token(expired)


def test_get_user_by_token_unknown_user(auth):
    token = create_access_token(12345)
    with pytest.raises(InvalidTokenError):
        auth.get_user_by_token(token)
