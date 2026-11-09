from typing import List, Optional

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

    def list_recent(self, limit: int = 50, before_id: Optional[int] = None) -> List[ChatMessage]:
        logger.debug(f"DB query: chat_messages before_id={before_id} ORDER BY id DESC LIMIT {limit}")
        query = self.db.query(ChatMessage)
        if before_id is not None:
            query = query.filter(ChatMessage.id < before_id)
        rows = query.order_by(ChatMessage.id.desc()).limit(limit).all()
        return list(reversed(rows))  # от старых к новым
