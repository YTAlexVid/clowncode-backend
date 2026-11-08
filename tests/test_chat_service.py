"""Unit-тесты ChatService: проверка текста, сохранение, рассылка, события присутствия (без сети и БД)."""
import asyncio

import pytest

from schemas.chat import MAX_MESSAGE_LENGTH
from services.chat_service import ChatService
from services.connection_manager import ChatUser, ConnectionManager
from services.exceptions import EmptyMessageError, MessageTooLongError
from tests.chat_fakes import FakeWebSocket, InMemoryChatRepository

ALEX = ChatUser(user_id=1, username="alex")
ANN = ChatUser(user_id=2, username="ann")


def run(coro):
    return asyncio.run(coro)


@pytest.fixture
def repo():
    return InMemoryChatRepository()


@pytest.fixture
def service(repo):
    return ChatService(repo, ConnectionManager())


def test_send_message_trims_text_and_saves_it(service, repo):
    ws = FakeWebSocket()
    run(service.join(ws, ALEX))
    message = run(service.send_message(ALEX, "  hello  "))
    assert message.text == "hello"
    assert [m.text for m in repo.items] == ["hello"]


def test_send_message_broadcasts_payload_to_online_users(service):
    alex_ws, ann_ws = FakeWebSocket(), FakeWebSocket()
    run(service.join(alex_ws, ALEX))
    run(service.join(ann_ws, ANN))
    run(service.send_message(ALEX, "hi all"))
    for ws in (alex_ws, ann_ws):
        payload = ws.sent[-1]
        assert payload["type"] == "message"
        assert payload["text"] == "hi all"
        assert payload["username"] == "alex"
        assert payload["id"] == 1


@pytest.mark.parametrize("text", ["", "   ", "\n\t"])
def test_empty_message_is_rejected_and_not_saved(service, repo, text):
    with pytest.raises(EmptyMessageError):
        run(service.send_message(ALEX, text))
    assert repo.items == []


def test_too_long_message_is_rejected_and_not_saved(service, repo):
    with pytest.raises(MessageTooLongError):
        run(service.send_message(ALEX, "x" * (MAX_MESSAGE_LENGTH + 1)))
    assert repo.items == []


def test_message_of_max_length_is_accepted(service):
    message = run(service.send_message(ALEX, "x" * MAX_MESSAGE_LENGTH))
    assert len(message.text) == MAX_MESSAGE_LENGTH


def test_join_sends_presence_to_new_user_and_joined_to_others(service):
    alex_ws, ann_ws = FakeWebSocket(), FakeWebSocket()
    run(service.join(alex_ws, ALEX))
    run(service.join(ann_ws, ANN))
    presence = ann_ws.sent[0]
    assert presence["type"] == "presence"
    assert [u["username"] for u in presence["users"]] == ["alex", "ann"]
    assert alex_ws.sent[-1] == {"type": "user_joined", "user_id": 2, "username": "ann", "online": 2}
    assert all(p["type"] != "user_joined" for p in ann_ws.sent)  # про себя новый пользователь не получает


def test_second_tab_does_not_send_user_joined(service):
    alex_ws = FakeWebSocket()
    run(service.join(alex_ws, ALEX))
    run(service.join(FakeWebSocket(), ALEX))
    assert [p["type"] for p in alex_ws.sent] == ["presence"]


def test_leave_sends_user_left_when_last_connection_closes(service):
    alex_ws, ann_ws = FakeWebSocket(), FakeWebSocket()
    run(service.join(alex_ws, ALEX))
    run(service.join(ann_ws, ANN))
    run(service.leave(ann_ws, ANN))
    assert alex_ws.sent[-1] == {"type": "user_left", "user_id": 2, "username": "ann", "online": 1}


def test_leave_with_another_tab_open_sends_nothing(service):
    alex_ws, ann_first, ann_second = FakeWebSocket(), FakeWebSocket(), FakeWebSocket()
    run(service.join(alex_ws, ALEX))
    run(service.join(ann_first, ANN))
    run(service.join(ann_second, ANN))
    before = len(alex_ws.sent)
    run(service.leave(ann_first, ANN))
    assert len(alex_ws.sent) == before


def test_join_with_connection_closed_during_handshake_leaves_no_ghost(service):
    """Клиент закрыл соединение сразу после подключения: сокет не должен остаться в менеджере."""
    with pytest.raises(RuntimeError):
        run(service.join(FakeWebSocket(broken=True), ALEX))
    assert service.manager.connections_count == 0
    assert not service.manager.is_online(ALEX.user_id)


def test_user_joined_is_sent_after_a_failed_handshake_of_another_connection(service):
    """Регрессия: «призрачное» подключение раньше скрывало вход пользователя (не приходил user_joined)."""
    alex_ws, ann_ws = FakeWebSocket(), FakeWebSocket()
    run(service.join(alex_ws, ALEX))
    with pytest.raises(RuntimeError):
        run(service.join(FakeWebSocket(broken=True), ANN))
    run(service.join(ann_ws, ANN))
    assert alex_ws.sent[-1] == {"type": "user_joined", "user_id": 2, "username": "ann", "online": 2}
