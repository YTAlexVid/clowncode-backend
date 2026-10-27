from typing import List

from sqlalchemy.orm import Session

from logging_config import logger
from models.chat_message import ChatMessage
from repositories.interfaces import IChatMessageRepository


class SqlAlchemyChatMessageRepository(IChatMessageRepository):
    """Реализация IChatMessageRepository поверх SQLAlchemy."""

    def __init__(self, db: Session):
        self.db = db

    def add(self, message: ChatMessage) -> ChatMessage:
        logger.debug(f"DB insert: chat message user={message.user_id}")
        try:
            self.db.add(message)
            self.db.commit()
        except Exception:
            self.db.rollback()
            logger.exception("DB insert failed for chat message")
            raise
        self.db.refresh(message)
        return message

    def list_recent(self, limit: int = 50) -> List[ChatMessage]:
        logger.debug(f"DB query: chat_messages ORDER BY id DESC LIMIT {limit}")
        rows = self.db.query(ChatMessage).order_by(ChatMessage.id.desc()).limit(limit).all()
        return list(reversed(rows))  # от старых к новым
