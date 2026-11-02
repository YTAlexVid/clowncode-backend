from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.sql import func
from database import Base


class ChatMessage(Base):
    """Сообщение группового чата поддержки."""

    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    username = Column(String(50), nullable=False)  # имя автора на момент отправки
    text = Column(Text, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
