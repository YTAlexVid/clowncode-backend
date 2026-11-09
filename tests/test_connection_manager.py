"""Unit-тесты ConnectionManager: подключения, online-список, рассылка (без сети и БД)."""
import asyncio

from services.connection_manager import ChatUser, ConnectionManager
from tests.chat_fakes import FakeWebSocket

ALEX = ChatUser(user_id=1, username="alex")
ANN = ChatUser(user_id=2, username="Ann")


def run(coro):
    return asyncio.run(coro)


def test_connect_accepts_socket_and_marks_user_online():
    manager, ws = ConnectionManager(), FakeWebSocket()
    became_online = run(manager.connect(ws, ALEX))
    assert became_online is True
    assert ws.accepted
    assert manager.is_online(ALEX.user_id)
    assert manager.connections_count == 1


def test_second_connection_of_same_user_is_not_new_online():
    manager = ConnectionManager()
    run(manager.connect(FakeWebSocket(), ALEX))
    assert run(manager.connect(FakeWebSocket(), ALEX)) is False
    assert manager.connections_count == 2
    assert len(manager.online_users()) == 1


def test_disconnect_reports_offline_only_for_last_connection():
    manager = ConnectionManager()
    first, second = FakeWebSocket(), FakeWebSocket()
    run(manager.connect(first, ALEX))
    run(manager.connect(second, ALEX))
    assert manager.disconnect(first) is False
    assert manager.is_online(ALEX.user_id)
    assert manager.disconnect(second) is True
    assert not manager.is_online(ALEX.user_id)


def test_disconnect_unknown_socket_does_nothing():
    manager = ConnectionManager()
    assert manager.disconnect(FakeWebSocket()) is False


def test_online_users_are_unique_and_sorted_by_name():
    manager = ConnectionManager()
    run(manager.connect(FakeWebSocket(), ANN))
    run(manager.connect(FakeWebSocket(), ALEX))
    run(manager.connect(FakeWebSocket(), ALEX))
    assert [u.username for u in manager.online_users()] == ["alex", "Ann"]


def test_send_personal_goes_to_one_client():
    manager, first, second = ConnectionManager(), FakeWebSocket(), FakeWebSocket()
    run(manager.connect(first, ALEX))
    run(manager.connect(second, ANN))
    run(manager.send_personal(first, {"type": "presence"}))
    assert first.sent == [{"type": "presence"}]
    assert second.sent == []


def test_broadcast_reaches_everyone_and_returns_count():
    manager, first, second = ConnectionManager(), FakeWebSocket(), FakeWebSocket()
    run(manager.connect(first, ALEX))
    run(manager.connect(second, ANN))
    assert run(manager.broadcast({"type": "message"})) == 2
    assert first.sent == second.sent == [{"type": "message"}]


def test_broadcast_can_exclude_one_socket():
    manager, first, second = ConnectionManager(), FakeWebSocket(), FakeWebSocket()
    run(manager.connect(first, ALEX))
    run(manager.connect(second, ANN))
    assert run(manager.broadcast({"type": "user_joined"}, exclude=first)) == 1
    assert first.sent == []
    assert second.sent == [{"type": "user_joined"}]


def test_broadcast_drops_dead_connections():
    manager, alive, dead = ConnectionManager(), FakeWebSocket(), FakeWebSocket(broken=True)
    run(manager.connect(alive, ALEX))
    run(manager.connect(dead, ANN))
    assert run(manager.broadcast({"type": "message"})) == 1
    assert manager.connections_count == 1
    assert not manager.is_online(ANN.user_id)
