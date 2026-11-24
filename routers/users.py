from typing import List

from fastapi import APIRouter, Depends, HTTPException, status

from dependencies import get_current_user, get_user_service, require_role
from models.user import User
from logging_config import logger
from routers.errors import ERR_NOT_FOUND, ERR_VALIDATION, USER_EXISTS, USER_NOT_FOUND
from schemas.user import UserCreate, UserPublic, UserResponse, UserUpdate
from services.exceptions import UserAlreadyExistsError, UserNotFoundError
from services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать пользователя",
    responses={400: {"description": USER_EXISTS}, 422: ERR_VALIDATION},
)
def create_user(user_data: UserCreate, service: UserService = Depends(get_user_service),
                current_user: User = Depends(require_role('admin'))):
    logger.info(f"POST /users username={user_data.username}")
    try:
        return service.create_user(user_data)
    except UserAlreadyExistsError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=USER_EXISTS) from exc


@router.get(
    "/",
    response_model=List[UserPublic],
    summary="Список пользователей",
    description="Постраничный список: `skip` - сколько записей пропустить, `limit` - сколько вернуть.",
)
def get_users(skip: int = 0, limit: int = 100, service: UserService = Depends(get_user_service),
              current_user: User = Depends(get_current_user)):
    logger.debug(f"GET /users skip={skip} limit={limit}")
    return service.list_users(skip=skip, limit=limit)


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Получить пользователя по id",
    responses={404: ERR_NOT_FOUND},
)
def get_user(user_id: int, service: UserService = Depends(get_user_service),
             current_user: User = Depends(get_current_user)):
    logger.debug(f"GET /users/{user_id}")
    if current_user.id != user_id and current_user.role != 'admin':
        raise HTTPException(status_code=403, detail='Insufficient permissions')
    try:
        return service.get_user(user_id)
    except UserNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=USER_NOT_FOUND) from exc


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="Обновить пользователя",
    description="Обновляет только переданные поля (`username`, `email`).",
    responses={404: ERR_NOT_FOUND, 422: ERR_VALIDATION},
)
def update_user(user_id: int, user_data: UserUpdate, service: UserService = Depends(get_user_service),
                current_user: User = Depends(get_current_user)):
    logger.info(f"PUT /users/{user_id}")
    if current_user.id != user_id and current_user.role != 'admin':
        raise HTTPException(status_code=403, detail='Insufficient permissions')
    if user_data.email is not None:
        raise HTTPException(status_code=400, detail='Use email verification flow to change email')
    try:
        return service.update_user(user_id, user_data)
    except UserNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=USER_NOT_FOUND) from exc


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить пользователя",
    responses={404: ERR_NOT_FOUND},
)
def delete_user(user_id: int, service: UserService = Depends(get_user_service),
                current_user: User = Depends(require_role('admin'))):
    logger.info(f"DELETE /users/{user_id}")
    try:
        service.delete_user(user_id)
    except UserNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=USER_NOT_FOUND) from exc
