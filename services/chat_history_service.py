from typing import List, Optional

from logging_config import logger
from models.chat_message import ChatMessage
from repositories.interfaces import IChatMessageRepository

DEFAULT_HISTORY_LIMIT = 50
MAX_HISTORY_LIMIT = 100


class ChatHistoryService:
    """История группового чата: последние сообщения для тех, кто только что открыл страницу."""

    def __init__(self, repository: IChatMessageRepository):
        self.repository = repository

    def get_history(self, limit: int = DEFAULT_HISTORY_LIMIT, before_id: Optional[int] = None) -> List[ChatMessage]:
        """Возвращает сообщения от старых к новым. Лимит ограничивается MAX_HISTORY_LIMIT."""
        limit = max(1, min(limit, MAX_HISTORY_LIMIT))
        messages = self.repository.list_recent(limit=limit, before_id=before_id)
        logger.debug(f"Chat history requested: limit={limit} before_id={before_id} -> {len(messages)} messages")
        return messages
