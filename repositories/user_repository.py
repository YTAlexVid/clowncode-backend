from typing import List, Optional

from sqlalchemy.orm import Session

from logging_config import logger
from models.user import User
from repositories.interfaces import IUserRepository


class SqlAlchemyUserRepository(IUserRepository):
    """Реализация IUserRepository поверх SQLAlchemy (PostgreSQL)."""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: int) -> Optional[User]:
        logger.trace(f"DB query: users WHERE id={user_id}")
        return self.db.query(User).filter(User.id == user_id).first()

    def get_by_email(self, email: str) -> Optional[User]:
        logger.trace("DB query: users WHERE email=<hidden>")
        return self.db.query(User).filter(User.email == email).first()

    def get_by_email_or_username(self, email: str, username: str) -> Optional[User]:
        logger.trace(f"DB query: users WHERE email=<hidden> OR username={username}")
        return self.db.query(User).filter(
            (User.email == email) | (User.username == username)
        ).first()

    def list(self, skip: int = 0, limit: int = 100) -> List[User]:
        logger.debug(f"DB query: users OFFSET {skip} LIMIT {limit}")
        return self.db.query(User).offset(skip).limit(limit).all()

    def add(self, user: User) -> User:
        logger.debug(f"DB insert: user {user.username}")
        try:
            self.db.add(user)
            self.db.commit()
        except Exception:
            self.db.rollback()
            logger.exception(f"DB insert failed for user {user.username}")
            raise
        self.db.refresh(user)
        return user

    def update(self, user: User) -> User:
        logger.debug(f"DB update: user id={user.id}")
        try:
            self.db.commit()
        except Exception:
            self.db.rollback()
            logger.exception(f"DB update failed for user id={user.id}")
            raise
        self.db.refresh(user)
        return user

    def delete(self, user: User) -> None:
        logger.debug(f"DB delete: user id={user.id}")
        try:
            self.db.delete(user)
            self.db.commit()
        except Exception:
            self.db.rollback()
            logger.exception(f"DB delete failed for user id={user.id}")
            raise
