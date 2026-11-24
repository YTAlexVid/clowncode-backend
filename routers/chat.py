from typing import List, Optional

from fastapi import APIRouter, Depends, Query, WebSocket, WebSocketDisconnect
from pydantic import ValidationError
from sqlalchemy.orm import Session

from dependencies import get_chat_history_service, get_chat_manager, get_current_user, get_session_factory
from database import get_db
from logging_config import logger
from repositories.chat_message_repository import SqlAlchemyChatMessageRepository
from repositories.private_message_repository import SqlAlchemyPrivateMessageRepository
from models.user import User
from repositories.user_repository import SqlAlchemyUserRepository
from routers.errors import ERR_UNAUTHORIZED, ERR_VALIDATION
from schemas.chat import ChatMessageCreate, ChatMessageResponse
from schemas.private_message import PrivateMessageCreate, PrivateMessageResponse
from services.auth_service import AuthService
from services.chat_history_service import DEFAULT_HISTORY_LIMIT, MAX_HISTORY_LIMIT, ChatHistoryService
from services.chat_service import ChatService
from services.connection_manager import ChatUser, ConnectionManager
from services.exceptions import EmptyMessageError, InvalidTokenError, MessageTooLongError

router = APIRouter(tags=["chat"])

WS_UNAUTHORIZED = 4401  # закрытие соединения: неверный или просроченный токен


@router.get("/chat/dialogs")
def list_dialogs(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    dialogs = SqlAlchemyPrivateMessageRepository(db).dialogs(current_user.id)
    users = SqlAlchemyUserRepository(db)
    return [{"user_id": item["user_id"],
             "username": getattr(users.get_by_id(item["user_id"]), "username", "Unknown"),
             "unread": item["unread"],
             "last_message": PrivateMessageResponse.model_validate(item["last_message"]).model_dump(mode="json")}
            for item in dialogs]


@router.get("/chat/dialogs/{other_id}/messages", response_model=List[PrivateMessageResponse])
def private_history(other_id: int, limit: int = Query(50, ge=1, le=100),
                    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return SqlAlchemyPrivateMessageRepository(db).list_conversation(current_user.id, other_id, limit)


@router.post("/chat/dialogs/{other_id}/read")
def mark_private_read(other_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return {"updated": SqlAlchemyPrivateMessageRepository(db).mark_read(current_user.id, other_id)}


@router.get(
    "/chat/messages",
    response_model=List[ChatMessageResponse],
    summary="История чата",
    description="Последние сообщения группового чата от старых к новым. Клиент запрашивает историю при открытии "
                "страницы, а новые сообщения получает по WebSocket `/ws/chat`. Для подгрузки более старых "
                "сообщений передайте `before_id` (id самого старого из уже загруженных). Нужен JWT.",
    responses={401: ERR_UNAUTHORIZED, 422: ERR_VALIDATION},
)
def get_chat_history(
    limit: int = Query(DEFAULT_HISTORY_LIMIT, ge=1, le=MAX_HISTORY_LIMIT, description="Сколько сообщений вернуть"),
    before_id: Optional[int] = Query(None, ge=1, description="Вернуть только сообщения с id меньше этого"),
    current_user: User = Depends(get_current_user),
    service: ChatHistoryService = Depends(get_chat_history_service),
):
    logger.debug(f"GET /chat/messages user id={current_user.id} limit={limit} before_id={before_id}")
    return service.get_history(limit=limit, before_id=before_id)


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
        try:
            await service.join(websocket, chat_user)
            private_repo = SqlAlchemyPrivateMessageRepository(db)
            for message in private_repo.undelivered(chat_user.user_id):
                payload = {"type": "private_message", **PrivateMessageResponse.model_validate(message).model_dump(mode="json")}
                await manager.send_personal(websocket, payload)
                private_repo.mark_delivered(message)
        except Exception:  # клиент закрыл соединение, пока шло подключение: сервис уже убрал сокет
            return
        try:
            while True:
                try:
                    data = await websocket.receive_json()
                except ValueError:  # пришел не JSON: сообщаем об ошибке, соединение не рвем
                    logger.warning(f"WS bad frame from user id={chat_user.user_id}: not a JSON")
                    await manager.send_personal(websocket, {"type": "error", "detail": "Invalid JSON"})
                    continue
                if isinstance(data, dict) and data.get("type") == "private_message":
                    await _handle_private(service, manager, websocket, chat_user, data, db)
                else:
                    await _handle_incoming(service, manager, websocket, chat_user, data)
        except WebSocketDisconnect:
            pass
        finally:
            await service.leave(websocket, chat_user)
    finally:
        db.close()


async def _handle_private(service, manager, websocket, user, data, db):
    try:
        payload = PrivateMessageCreate(recipient_id=data.get("recipient_id"), text=data.get("text", ""))
        result = await service.send_private(user, payload.recipient_id, payload.text,
                                            SqlAlchemyPrivateMessageRepository(db), SqlAlchemyUserRepository(db))
        await manager.send_personal(websocket, {"type": "ack", "message": result})
    except (ValidationError, EmptyMessageError, MessageTooLongError, ValueError) as exc:
        detail = "Recipient not found" if isinstance(exc, ValueError) and not isinstance(exc, ValidationError) else "Invalid private message"
        await manager.send_personal(websocket, {"type": "error", "detail": detail})


async def _handle_incoming(
    service: ChatService,
    manager: ConnectionManager,
    websocket: WebSocket,
    user: ChatUser,
    data,
) -> None:
    """Разбирает одно входящее сообщение клиента: {"type": "message", "text": "..."}."""
    if not isinstance(data, dict) or data.get("type") != "message":
        logger.warning(f"WS unknown message type from user id={user.user_id}")
        await manager.send_personal(websocket, {"type": "error", "detail": "Unknown message type"})
        return
    try:
        payload = ChatMessageCreate(text=data.get("text", ""))
        await service.send_message(user, payload.text)
    except ValidationError:
        logger.warning(f"WS invalid message from user id={user.user_id}: text must be 1-1000 characters")
        await manager.send_personal(websocket, {"type": "error", "detail": "Message must be 1-1000 characters"})
    except EmptyMessageError:
        await manager.send_personal(websocket, {"type": "error", "detail": "Message is empty"})
    except MessageTooLongError:
        await manager.send_personal(websocket, {"type": "error", "detail": "Message is too long"})
