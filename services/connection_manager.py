from dataclasses import dataclass
from typing import Any, Dict, List, Optional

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

    async def send_personal(self, websocket: WebSocket, payload: Dict[str, Any]) -> None:
        """Отправляет JSON одному клиенту."""
        await websocket.send_json(payload)

    async def send_to_user(self, user_id: int, payload: Dict[str, Any]) -> int:
        delivered = 0
        for websocket, user in list(self._connections.items()):
            if user.user_id != user_id:
                continue
            try:
                await websocket.send_json(payload)
                delivered += 1
            except Exception:
                self.disconnect(websocket)
        return delivered

    async def broadcast(self, payload: Dict[str, Any], exclude: Optional[WebSocket] = None) -> int:
        """Групповая рассылка JSON всем, кто online. Возвращает число доставленных сообщений.

        Подключения, в которые не удалось записать (клиент пропал без закрытия), удаляются.
        """
        delivered = 0
        stale: List[WebSocket] = []
        for websocket in list(self._connections):
            if websocket is exclude:
                continue
            try:
                await websocket.send_json(payload)
                delivered += 1
            except Exception:  # сокет уже закрыт или разорван сетью
                logger.warning("WS send failed, dropping connection")
                stale.append(websocket)
        for websocket in stale:
            self.disconnect(websocket)
        logger.debug(f"WS broadcast type={payload.get('type')} delivered={delivered}")
        return delivered
