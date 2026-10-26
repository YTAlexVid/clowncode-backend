"""Юнит-тесты сервисного слоя без БД: репозиторий подменяется фейком."""
from typing import List, Optional

import pytest

from models.user import User
from repositories.interfaces import IUserRepository
from schemas.user import UserCreate, UserUpdate
from services.exceptions import UserAlreadyExistsError, UserNotFoundError
from services.user_service import UserService


class FakeUserRepository(IUserRepository):
    def __init__(self):
        self.items: dict[int, User] = {}
        self._next_id = 1

    def get_by_id(self, user_id: int) -> Optional[User]:
        return self.items.get(user_id)

    def get_by_email(self, email: str) -> Optional[User]:
        for u in self.items.values():
            if u.email == email:
                return u
        return None

    def get_by_email_or_username(self, email: str, username: str) -> Optional[User]:
        for u in self.items.values():
            if u.email == email or u.username == username:
                return u
        return None

    def list(self, skip: int = 0, limit: int = 100) -> List[User]:
        return list(self.items.values())[skip:skip + limit]

    def add(self, user: User) -> User:
        user.id = self._next_id
        self._next_id += 1
        self.items[user.id] = user
        return user

    def update(self, user: User) -> User:
        return user

    def delete(self, user: User) -> None:
        del self.items[user.id]


@pytest.fixture
def service():
    return UserService(FakeUserRepository())


def make(username="alex", email="alex@example.com"):
    return UserCreate(username=username, email=email, password="secret123")


def test_create_user_hashes_password(service):
    user = service.create_user(make())
    assert user.id == 1
    assert user.password_hash != "secret123"


def test_create_duplicate_raises(service):
    service.create_user(make())
    duplicate = make()
    with pytest.raises(UserAlreadyExistsError):
        service.create_user(duplicate)


def test_get_missing_user_raises(service):
    with pytest.raises(UserNotFoundError):
        service.get_user(999)


def test_update_user(service):
    user = service.create_user(make())
    updated = service.update_user(user.id, UserUpdate(username="new_name"))
    assert updated.username == "new_name"


def test_delete_user(service):
    user = service.create_user(make())
    service.delete_user(user.id)
    with pytest.raises(UserNotFoundError):
        service.get_user(user.id)
