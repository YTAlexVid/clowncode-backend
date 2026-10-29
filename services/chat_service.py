from typing import Any, Dict

from logging_config import logger
from models.chat_message import ChatMessage
from repositories.interfaces import IChatMessageRepository
from schemas.chat import MAX_MESSAGE_LENGTH, ChatMessageResponse
from services.connection_manager import ConnectionManager, ChatUser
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
