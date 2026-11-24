from typing import Optional
import os

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from database import SessionLocal, get_db
from logging_config import logger
from models.user import User
from routers.errors import INVALID_TOKEN
from repositories.chat_message_repository import SqlAlchemyChatMessageRepository
from repositories.submission_repository import SqlAlchemySubmissionRepository
from repositories.task_repository import SqlAlchemyTaskRepository
from repositories.user_repository import SqlAlchemyUserRepository
from services.auth_service import AuthService
from services.chat_history_service import ChatHistoryService
from services.connection_manager import ConnectionManager
from services.exceptions import InvalidTokenError
from services.judge import PlaceholderJudge
from services.docker_judge import DockerJudge
from services.remote_judge import RemoteJudge
from services.submission_service import SubmissionService
from services.task_service import TaskService
from services.user_service import UserService

bearer_scheme = HTTPBearer(auto_error=False)


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    """Собирает цепочку Session -> Repository -> Service для одного запроса."""
    return UserService(SqlAlchemyUserRepository(db))


def get_task_service(db: Session = Depends(get_db)) -> TaskService:
    return TaskService(SqlAlchemyTaskRepository(db))


def get_submission_service(db: Session = Depends(get_db)) -> SubmissionService:
    mode = os.getenv('JUDGE_MODE', 'placeholder')
    judges = {'placeholder': PlaceholderJudge, 'docker': DockerJudge, 'remote': RemoteJudge}
    if mode not in judges:
        raise RuntimeError('Invalid JUDGE_MODE')
    return SubmissionService(
        SqlAlchemySubmissionRepository(db),
        SqlAlchemyTaskRepository(db),
        judges[mode](),
    )


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(SqlAlchemyUserRepository(db))


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    auth_service: AuthService = Depends(get_auth_service),
) -> User:
    """Зависимость для защищенных эндпоинтов: Authorization: Bearer <token>."""
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=INVALID_TOKEN,
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        logger.warning("Protected endpoint called without token")
        raise unauthorized
    try:
        return auth_service.get_user_by_token(credentials.credentials)
    except InvalidTokenError as exc:
        logger.warning("Protected endpoint called with invalid or expired token")
        raise unauthorized from exc


def require_role(*roles: str):
    """Authorize against the current database role, not stale JWT claims."""
    def check_role(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
        return user
    return check_role


def get_chat_history_service(db: Session = Depends(get_db)) -> ChatHistoryService:
    return ChatHistoryService(SqlAlchemyChatMessageRepository(db))


# Один менеджер на процесс: хранит все активные WebSocket-подключения чата
chat_manager = ConnectionManager()


def get_chat_manager() -> ConnectionManager:
    return chat_manager


def get_session_factory():
    """Фабрика сессий БД для WebSocket: сессия живет все подключение и закрывается в том же потоке."""
    return SessionLocal
