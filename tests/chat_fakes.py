"""Заглушки для unit-тестов чата: поддельный WebSocket и репозиторий сообщений в памяти."""
from datetime import datetime
from typing import List, Optional

from models.chat_message import ChatMessage
from repositories.interfaces import IChatMessageRepository


class FakeWebSocket:
    """Минимальная замена fastapi.WebSocket: запоминает принятые кадры, может имитировать обрыв."""

    def __init__(self, broken: bool = False):
        self.accepted = False
        self.sent: List[dict] = []
        self.broken = broken

    async def accept(self):
        self.accepted = True

    async def send_json(self, payload):
        if self.broken:
            raise RuntimeError("connection lost")
        self.sent.append(payload)


class InMemoryChatRepository(IChatMessageRepository):
    def __init__(self):
        self.items: List[ChatMessage] = []

    def add(self, message: ChatMessage) -> ChatMessage:
        message.id = len(self.items) + 1
        message.created_at = datetime(2026, 11, 5, 12, 0, 0)
        self.items.append(message)
        return message

    def list_recent(self, limit: int = 50, before_id: Optional[int] = None) -> List[ChatMessage]:
        rows = [m for m in self.items if before_id is None or m.id < before_id]
        return rows[-limit:]
