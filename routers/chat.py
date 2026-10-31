from typing import Optional

from fastapi import APIRouter, Depends, Query, WebSocket, WebSocketDisconnect
from pydantic import ValidationError

from dependencies import get_chat_manager, get_session_factory
from logging_config import logger
from repositories.chat_message_repository import SqlAlchemyChatMessageRepository
from repositories.user_repository import SqlAlchemyUserRepository
from schemas.chat import ChatMessageCreate
from services.auth_service import AuthService
from services.chat_service import ChatService
from services.connection_manager import ChatUser, ConnectionManager
from services.exceptions import EmptyMessageError, InvalidTokenError, MessageTooLongError

router = APIRouter(tags=["chat"])

WS_UNAUTHORIZED = 4401  # закрытие соединения: неверный или просроченный токен


async def _reject(websocket: WebSocket, reason: str) -> None:
    await websocket.accept()
    await websocket.close(code=WS_UNAUTHORIZED, reason=reason)


@router.websocket("/ws/chat")
async def chat_endpoint(
    websocket: WebSocket,
    token: Optional[str] = Query(None, description="JWT из /auth/login"),
    manager: ConnectionManager = Depends(get_chat_manager),
    session_factory=Depends(get_session_factory),
):
    """Групповой чат: все сообщения рассылаются всем, кто online. JWT передается в query: ?token=..."""
    if not token:
        logger.warning("WS rejected: no token")
        await _reject(websocket, "Token required")
        return

    db = session_factory()
    try:
        try:
            user = AuthService(SqlAlchemyUserRepository(db)).get_user_by_token(token)
        except InvalidTokenError:
            logger.warning("WS rejected: invalid or expired token")
            await _reject(websocket, "Invalid or expired token")
            return

        chat_user = ChatUser(user_id=user.id, username=user.username)
        service = ChatService(SqlAlchemyChatMessageRepository(db), manager)
        await service.join(websocket, chat_user)
        try:
            while True:
                try:
                    data = await websocket.receive_json()
                except ValueError:  # пришел не JSON: сообщаем об ошибке, соединение не рвем
                    await manager.send_personal(websocket, {"type": "error", "detail": "Invalid JSON"})
                    continue
                await _handle_incoming(service, manager, websocket, chat_user, data)
        except WebSocketDisconnect:
            pass
        finally:
            await service.leave(websocket, chat_user)
    finally:
        db.close()


async def _handle_incoming(
    service: ChatService,
    manager: ConnectionManager,
    websocket: WebSocket,
    user: ChatUser,
    data,
) -> None:
    """Разбирает одно входящее сообщение клиента: {"type": "message", "text": "..."}."""
    if not isinstance(data, dict) or data.get("type") != "message":
        await manager.send_personal(websocket, {"type": "error", "detail": "Unknown message type"})
        return
    try:
        payload = ChatMessageCreate(text=data.get("text", ""))
        await service.send_message(user, payload.text)
    except ValidationError:
        await manager.send_personal(websocket, {"type": "error", "detail": "Message must be 1-1000 characters"})
    except EmptyMessageError:
        await manager.send_personal(websocket, {"type": "error", "detail": "Message is empty"})
    except MessageTooLongError:
        await manager.send_personal(websocket, {"type": "error", "detail": "Message is too long"})
