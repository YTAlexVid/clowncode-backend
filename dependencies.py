from fastapi import Depends
from sqlalchemy.orm import Session

from database import get_db
from repositories.user_repository import SqlAlchemyUserRepository
from services.user_service import UserService


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    """Собирает цепочку Session -> Repository -> Service для одного запроса."""
    return UserService(SqlAlchemyUserRepository(db))
