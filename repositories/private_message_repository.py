from sqlalchemy import and_, or_
from sqlalchemy.orm import Session

from models.private_message import PrivateMessage
from repositories.interfaces import IPrivateMessageRepository


class SqlAlchemyPrivateMessageRepository(IPrivateMessageRepository):
    def __init__(self, db: Session):
        self.db = db

    def add(self, message: PrivateMessage) -> PrivateMessage:
        try:
            self.db.add(message)
            self.db.commit()
            self.db.refresh(message)
            return message
        except Exception:
            self.db.rollback()
            raise

    def list_conversation(self, user_id: int, other_id: int, limit: int = 50):
        rows = (self.db.query(PrivateMessage).filter(or_(
            and_(PrivateMessage.sender_id == user_id, PrivateMessage.recipient_id == other_id),
            and_(PrivateMessage.sender_id == other_id, PrivateMessage.recipient_id == user_id),
        )).order_by(PrivateMessage.id.desc()).limit(limit).all())
        return list(reversed(rows))
