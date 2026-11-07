"""Проверка логирования событий чата: нужные записи есть, текст сообщений в лог не попадает."""
import asyncio

import pytest
from loguru import logger

from services.chat_service import ChatService
from services.connection_manager import ChatUser, ConnectionManager
from services.exceptions import EmptyMessageError
from tests.chat_fakes import FakeWebSocket, InMemoryChatRepository

ALEX = ChatUser(user_id=1, username="alex")
SECRET_TEXT = "my private message"


@pytest.fixture
def records():
    """Собирает записи loguru (уровень, текст) на время теста."""
    collected = []
    sink_id = logger.add(lambda m: collected.append((m.record["level"].name, m.record["message"])), level="DEBUG")
    yield collected
    logger.remove(sink_id)


@pytest.fixture
def service():
    return ChatService(InMemoryChatRepository(), ConnectionManager())


def run(coro):
    return asyncio.run(coro)


def test_join_and_leave_are_logged_as_info(service, records):
    ws = FakeWebSocket()
    run(service.join(ws, ALEX))
    run(service.leave(ws, ALEX))
    infos = [text for level, text in records if level == "INFO"]
    assert any("Chat join: user id=1" in t for t in infos)
    assert any("Chat leave: user id=1" in t for t in infos)


def test_sent_message_is_logged_without_its_text(service, records):
    run(service.join(FakeWebSocket(), ALEX))
    run(service.send_message(ALEX, SECRET_TEXT))
    infos = [text for level, text in records if level == "INFO"]
    assert any("Chat message id=1 from user id=1 delivered to 1 clients" in t for t in infos)
    assert all(SECRET_TEXT not in text for _, text in records)


def test_empty_message_is_logged_as_warning(service, records):
    with pytest.raises(EmptyMessageError):
        run(service.send_message(ALEX, "   "))
    warnings = [text for level, text in records if level == "WARNING"]
    assert any("Empty chat message from user id=1" in t for t in warnings)


def test_dead_connection_is_logged_as_warning(records):
    manager = ConnectionManager()
    run(manager.connect(FakeWebSocket(broken=True), ALEX))
    run(manager.broadcast({"type": "message"}))
    warnings = [text for level, text in records if level == "WARNING"]
    assert any("WS send failed" in t for t in warnings)
