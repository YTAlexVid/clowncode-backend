from typing import List
import os
import uuid
from io import BytesIO
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile, status
from PIL import Image, UnidentifiedImageError
from sqlalchemy.orm import Session
from database import get_db
from models.user import User

from dependencies import get_current_user, get_user_service, require_role
from logging_config import logger
from routers.errors import ERR_NOT_FOUND, ERR_VALIDATION, USER_EXISTS, USER_NOT_FOUND
from schemas.user import UserCreate, UserPublic, UserResponse, UserUpdate
from services.exceptions import UserAlreadyExistsError, UserNotFoundError
from services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])
MEDIA_DIR = Path(os.getenv("MEDIA_DIR", "media"))
MAX_AVATAR_SIZE = 2 * 1024 * 1024


@router.post('/me/avatar', response_model=UserResponse)
async def upload_avatar(request: Request, file: UploadFile = File(...),
                        current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    data = await file.read(MAX_AVATAR_SIZE + 1)
    if len(data) > MAX_AVATAR_SIZE:
        raise HTTPException(status_code=413, detail='Image is too large')
    try:
        with Image.open(BytesIO(data)) as image:
            if image.format not in ('PNG', 'JPEG', 'WEBP') or image.width * image.height > 16_000_000:
                raise ValueError('Unsupported image')
            image.verify()
            extension = {'PNG': 'png', 'JPEG': 'jpg', 'WEBP': 'webp'}[image.format]
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError) as exc:
        raise HTTPException(status_code=422, detail='Invalid or unsupported image') from exc
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    filename = f'{uuid.uuid4().hex}.{extension}'
    (MEDIA_DIR / filename).write_bytes(data)
    old_url = current_user.avatar_url
    current_user.avatar_url = f"{request.scope.get('root_path', '').rstrip('/')}/media/{filename}"
    try:
        db.commit()
        db.refresh(current_user)
    except Exception:
        (MEDIA_DIR / filename).unlink(missing_ok=True)
        db.rollback()
        raise
    if old_url:
        (MEDIA_DIR / Path(old_url).name).unlink(missing_ok=True)
    return current_user


@router.delete('/me/avatar', response_model=UserResponse)
def delete_avatar(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    old_url = current_user.avatar_url
    current_user.avatar_url = None
    db.commit()
    db.refresh(current_user)
    if old_url:
        (MEDIA_DIR / Path(old_url).name).unlink(missing_ok=True)
    return current_user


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
