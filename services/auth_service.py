import jwt

from logging_config import logger
from models.user import User
from repositories.interfaces import IUserRepository
from schemas.auth import LoginRequest
from services.exceptions import EmailNotVerifiedError, InvalidCredentialsError, InvalidTokenError
from services.security import create_access_token, decode_access_token, verify_password


class AuthService:
    """Аутентификация: проверка пароля, выдача и проверка JWT.

    Регистрация выполняется через UserService.create_user.
    """

    def __init__(self, repository: IUserRepository):
        self.repository = repository

    def login(self, data: LoginRequest) -> str:
        user = self.repository.get_by_email(data.email)
        if user is None or not verify_password(data.password, user.password_hash):
            logger.warning(f"Failed login for email: {data.email}")
            raise InvalidCredentialsError()
        if not user.email_verified:
            raise EmailNotVerifiedError()
        logger.info(f"User logged in: id={user.id}")
        return create_access_token(user.id, role=user.role or "user")

    def get_user_by_token(self, token: str) -> User:
        try:
            user_id = decode_access_token(token)
        except (jwt.PyJWTError, KeyError, ValueError) as exc:
            raise InvalidTokenError() from exc
        user = self.repository.get_by_id(user_id)
        if user is None or not user.email_verified:
            raise InvalidTokenError()
        return user
