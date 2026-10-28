from dataclasses import dataclass
from typing import Dict, List

from fastapi import WebSocket

from logging_config import logger


@dataclass(frozen=True)
class ChatUser:
    """Участник чата: кто подключен к WebSocket."""

    user_id: int
    username: str


class ConnectionManager:
    """Хранит активные WebSocket-подключения чата.

    Один пользователь может быть подключен несколько раз (например, две вкладки),
    поэтому подключения хранятся по сокету, а список online считается по user_id.
    """

    def __init__(self) -> None:
        self._connections: Dict[WebSocket, ChatUser] = {}

    async def connect(self, websocket: WebSocket, user: ChatUser) -> bool:
        """Принимает подключение. Возвращает True, если пользователь только что стал online."""
        await websocket.accept()
        became_online = not self.is_online(user.user_id)
        self._connections[websocket] = user
        logger.info(f"WS connected: user id={user.user_id}, online connections={len(self._connections)}")
        return became_online

    def disconnect(self, websocket: WebSocket) -> bool:
        """Удаляет подключение. Возвращает True, если у пользователя не осталось подключений."""
        user = self._connections.pop(websocket, None)
        if user is None:
            return False
        went_offline = not self.is_online(user.user_id)
        logger.info(f"WS disconnected: user id={user.user_id}, online connections={len(self._connections)}")
        return went_offline

    def is_online(self, user_id: int) -> bool:
        return any(u.user_id == user_id for u in self._connections.values())

    def online_users(self) -> List[ChatUser]:
        """Уникальные пользователи, которые сейчас online (по имени)."""
        unique = {u.user_id: u for u in self._connections.values()}
        return sorted(unique.values(), key=lambda u: u.username.lower())

    @property
    def connections_count(self) -> int:
        return len(self._connections)
