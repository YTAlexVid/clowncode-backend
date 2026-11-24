import asyncio
from datetime import datetime
from types import SimpleNamespace

import pytest

from services.chat_service import ChatService
from services.connection_manager import ChatUser, ConnectionManager
from services.exceptions import EmptyMessageError


class Socket:
    def __init__(self):
        self.messages = []

    async def accept(self):
        pass

    async def send_json(self, payload):
        self.messages.append(payload)


def test_private_message_goes_only_to_recipient():
    async def scenario():
        manager = ConnectionManager()
        receiver, stranger = Socket(), Socket()
        await manager.connect(receiver, ChatUser(2, "recipient"))
        await manager.connect(stranger, ChatUser(3, "stranger"))
        def save(message):
            message.id = 1
            message.created_at = datetime(2026, 1, 1)
            return message
        repo = SimpleNamespace(add=save, mark_delivered=lambda message: None)
        users = SimpleNamespace(get_by_id=lambda user_id: object() if user_id == 2 else None)
        service = ChatService(None, manager)
        result = await service.send_private(ChatUser(1, "sender"), 2, " hello ", repo, users)
        assert result["text"] == "hello"
        assert receiver.messages == [result]
        assert stranger.messages == []
        with pytest.raises(ValueError):
            await service.send_private(ChatUser(1, "sender"), 4, "hello", repo, users)
        with pytest.raises(EmptyMessageError):
            await service.send_private(ChatUser(1, "sender"), 2, "  ", repo, users)
    asyncio.run(scenario())
