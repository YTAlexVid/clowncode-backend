from typing import List, Optional

from sqlalchemy.orm import Session

from models.user import User
from repositories.interfaces import IUserRepository


class SqlAlchemyUserRepository(IUserRepository):
    """Реализация IUserRepository поверх SQLAlchemy (PostgreSQL)."""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: int) -> Optional[User]:
        return self.db.query(User).filter(User.id == user_id).first()

    def get_by_email(self, email: str) -> Optional[User]:
        return self.db.query(User).filter(User.email == email).first()

    def get_by_email_or_username(self, email: str, username: str) -> Optional[User]:
        return self.db.query(User).filter(
            (User.email == email) | (User.username == username)
        ).first()

    def list(self, skip: int = 0, limit: int = 100) -> List[User]:
        return self.db.query(User).offset(skip).limit(limit).all()

    def add(self, user: User) -> User:
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def update(self, user: User) -> User:
        self.db.commit()
        self.db.refresh(user)
        return user

    def delete(self, user: User) -> None:
        self.db.delete(user)
        self.db.commit()
