from sqlalchemy import and_, or_
from sqlalchemy.orm import Session
from datetime import datetime, timezone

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

    def undelivered(self, recipient_id: int):
        return (self.db.query(PrivateMessage).filter_by(recipient_id=recipient_id, delivered_at=None)
                .order_by(PrivateMessage.id).all())

    def mark_delivered(self, message):
        if message.delivered_at is None:
            message.delivered_at = datetime.now(timezone.utc)
            self.db.commit()

    def mark_read(self, user_id: int, other_id: int):
        now = datetime.now(timezone.utc)
        rows = (self.db.query(PrivateMessage).filter_by(sender_id=other_id, recipient_id=user_id, read_at=None).all())
        for row in rows:
            row.read_at = now
            if row.delivered_at is None:
                row.delivered_at = now
        self.db.commit()
        return len(rows)

    def dialogs(self, user_id: int):
        rows = (self.db.query(PrivateMessage).filter(or_(PrivateMessage.sender_id == user_id,
                PrivateMessage.recipient_id == user_id)).order_by(PrivateMessage.id.desc()).all())
        result = {}
        for row in rows:
            other = row.recipient_id if row.sender_id == user_id else row.sender_id
            if other not in result:
                result[other] = {"user_id": other, "last_message": row, "unread": 0}
            if row.recipient_id == user_id and row.read_at is None:
                result[other]["unread"] += 1
        return list(result.values())
