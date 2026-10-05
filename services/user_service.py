from typing import List

from logging_config import logger
from models.user import User
from repositories.interfaces import IUserRepository
from schemas.user import UserCreate, UserUpdate
from services.exceptions import UserAlreadyExistsError, UserNotFoundError
from services.security import hash_password


class UserService:
    """Бизнес-логика работы с пользователями.

    Не знает ни про HTTP, ни про SQLAlchemy: получает репозиторий через
    конструктор (Dependency Injection) и бросает доменные исключения,
    которые превращает в HTTP-ответы слой роутеров.
    """

    def __init__(self, repository: IUserRepository):
        self.repository = repository

    def create_user(self, data: UserCreate) -> User:
        logger.info(f"Creating user: {data.username}")
        if self.repository.get_by_email_or_username(data.email, data.username):
            logger.warning(f"User already exists: {data.username}")
            raise UserAlreadyExistsError()

        user = User(
            username=data.username,
            email=data.email,
            password_hash=hash_password(data.password),
        )
        user = self.repository.add(user)
        logger.info(f"User created with id={user.id}")
        return user

    def list_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        logger.debug(f"Fetching users: skip={skip}, limit={limit}")
        return self.repository.list(skip=skip, limit=limit)

    def get_user(self, user_id: int) -> User:
        logger.debug(f"Fetching user id={user_id}")
        user = self.repository.get_by_id(user_id)
        if user is None:
            logger.warning(f"User not found: id={user_id}")
            raise UserNotFoundError()
        return user

    def update_user(self, user_id: int, data: UserUpdate) -> User:
        logger.info(f"Updating user id={user_id}")
        user = self.get_user(user_id)
        if data.username is not None:
            user.username = data.username
        if data.email is not None:
            user.email = data.email
        user = self.repository.update(user)
        logger.info(f"User updated: id={user_id}")
        return user

    def delete_user(self, user_id: int) -> None:
        logger.info(f"Deleting user id={user_id}")
        user = self.get_user(user_id)
        self.repository.delete(user)
        logger.info(f"User deleted: id={user_id}")
