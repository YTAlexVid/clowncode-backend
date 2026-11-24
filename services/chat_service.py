from typing import Any, Dict

from fastapi import WebSocket

from logging_config import logger
from models.chat_message import ChatMessage
from models.private_message import PrivateMessage
from schemas.private_message import PrivateMessageResponse
from repositories.interfaces import IChatMessageRepository
from schemas.chat import MAX_MESSAGE_LENGTH, ChatMessageResponse
from services.connection_manager import ChatUser, ConnectionManager
from services.exceptions import EmptyMessageError, MessageTooLongError


class ChatService:
    """Бизнес-логика группового чата: проверка текста, сохранение и рассылка всем online."""

    def __init__(self, repository: IChatMessageRepository, manager: ConnectionManager):
        self.repository = repository
        self.manager = manager

    async def send_message(self, user: ChatUser, text: str) -> ChatMessage:
        clean = text.strip()
        if not clean:
            logger.warning(f"Empty chat message from user id={user.user_id}")
            raise EmptyMessageError()
        if len(clean) > MAX_MESSAGE_LENGTH:
            logger.warning(f"Too long chat message from user id={user.user_id}: {len(clean)} chars")
            raise MessageTooLongError()
        message = self.repository.add(ChatMessage(user_id=user.user_id, username=user.username, text=clean))
        payload: Dict[str, Any] = {"type": "message", **ChatMessageResponse.model_validate(message).model_dump(mode="json")}
        delivered = await self.manager.broadcast(payload)
        logger.info(f"Chat message id={message.id} from user id={user.user_id} delivered to {delivered} clients")
        return message

    async def send_private(self, user: ChatUser, recipient_id: int, text: str, private_repo, users):
        clean = text.strip()
        if not clean:
            raise EmptyMessageError()
        if len(clean) > MAX_MESSAGE_LENGTH:
            raise MessageTooLongError()
        if users.get_by_id(recipient_id) is None:
            raise ValueError("Recipient not found")
        message = private_repo.add(PrivateMessage(sender_id=user.user_id, recipient_id=recipient_id, text=clean))
        payload = {"type": "private_message", **PrivateMessageResponse.model_validate(message).model_dump(mode="json")}
        if await self.manager.send_to_user(recipient_id, payload):
            private_repo.mark_delivered(message)
        return payload

    def _presence_payload(self) -> Dict[str, Any]:
        users = [{"user_id": u.user_id, "username": u.username} for u in self.manager.online_users()]
        return {"type": "presence", "users": users}

    async def join(self, websocket: WebSocket, user: ChatUser) -> None:
        """Подключает пользователя: присылает ему список online и сообщает остальным."""
        became_online = await self.manager.connect(websocket, user)
        try:
            await self.manager.send_personal(websocket, self._presence_payload())
        except Exception:
            # клиент закрыл соединение сразу после подключения: убираем сокет, иначе он останется
            # «призрачным» подключением, пользователь будет считаться online и другие не получат user_joined
            self.manager.disconnect(websocket)
            logger.warning(f"Chat join aborted: user id={user.user_id} closed the connection during handshake")
            raise
        if became_online:
            logger.info(f"Chat join: user id={user.user_id} is online, online users={len(self.manager.online_users())}")
            await self.manager.broadcast(
                {
                    "type": "user_joined",
                    "user_id": user.user_id,
                    "username": user.username,
                    "online": len(self.manager.online_users()),
                },
                exclude=websocket,
            )

    async def leave(self, websocket: WebSocket, user: ChatUser) -> None:
        """Отключает пользователя и сообщает остальным, если он ушел полностью."""
        went_offline = self.manager.disconnect(websocket)
        if went_offline:
            logger.info(f"Chat leave: user id={user.user_id} is offline, online users={len(self.manager.online_users())}")
            await self.manager.broadcast(
                {
                    "type": "user_left",
                    "user_id": user.user_id,
                    "username": user.username,
                    "online": len(self.manager.online_users()),
                }
            )
