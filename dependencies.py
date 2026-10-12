from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from repositories.user_repository import SqlAlchemyUserRepository
from services.auth_service import AuthService
from services.exceptions import InvalidTokenError
from services.user_service import UserService

bearer_scheme = HTTPBearer(auto_error=False)


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    """Собирает цепочку Session -> Repository -> Service для одного запроса."""
    return UserService(SqlAlchemyUserRepository(db))


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(SqlAlchemyUserRepository(db))


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    auth_service: AuthService = Depends(get_auth_service),
) -> User:
    """Зависимость для защищенных эндпоинтов: Authorization: Bearer <token>."""
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or missing token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise unauthorized
    try:
        return auth_service.get_user_by_token(credentials.credentials)
    except InvalidTokenError:
        raise unauthorized
