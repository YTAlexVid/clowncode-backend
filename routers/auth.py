from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db

from dependencies import bearer_scheme, get_auth_service, get_current_user, get_user_service
from logging_config import logger
from models.user import User
from routers.errors import BAD_CREDENTIALS, ERR_UNAUTHORIZED, ERR_VALIDATION, USER_EXISTS
from schemas.auth import ChangeEmailRequest, LoginRequest, ResendVerificationRequest, TokenResponse
from schemas.user import UserCreate, UserResponse
from services.auth_service import AuthService
from services.exceptions import EmailNotVerifiedError, InvalidCredentialsError, InvalidTokenError, UserAlreadyExistsError
from services.user_service import UserService
from services.email_service import EmailService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Регистрация пользователя",
    description="Создает пользователя. Пароль хранится только в виде PBKDF2-хеша "
                "и никогда не возвращается в ответе.",
    responses={400: {"description": USER_EXISTS}, 422: ERR_VALIDATION},
)
def register(user_data: UserCreate, service: UserService = Depends(get_user_service), db: Session = Depends(get_db)):
    logger.info(f"POST /auth/register username={user_data.username}")
    try:
        user = service.create_user(user_data)
        try:
            EmailService(db).issue_verification(user)
        except (OSError, RuntimeError):
            logger.exception('Verification email delivery failed; user can request a resend')
        return user
    except UserAlreadyExistsError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=USER_EXISTS) from exc


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Вход по email и паролю",
    description="Проверяет учетные данные и выдает JWT (HS256, срок жизни 60 минут). "
                "Токен передается в заголовке `Authorization: Bearer <token>`.",
    responses={401: {"description": BAD_CREDENTIALS}, 422: ERR_VALIDATION},
)
def login(data: LoginRequest, service: AuthService = Depends(get_auth_service)):
    logger.info("POST /auth/login")
    try:
        token = service.login(data)
    except InvalidCredentialsError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=BAD_CREDENTIALS,
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    except EmailNotVerifiedError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Email not verified') from exc
    return TokenResponse(access_token=token)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Текущий пользователь",
    description="Возвращает пользователя, которому принадлежит переданный JWT.",
    responses={401: ERR_UNAUTHORIZED},
)
def me(current_user: User = Depends(get_current_user)):
    logger.debug(f"GET /auth/me user_id={current_user.id}")
    return current_user


@router.get("/verify-email")
def verify_email(token: str, db: Session = Depends(get_db)):
    if not EmailService(db).verify(token):
        raise HTTPException(status_code=400, detail="Invalid or expired verification token")
    return {"verified": True}


@router.post("/resend-verification")
def resend_verification(data: ResendVerificationRequest | None = None, credentials=Depends(bearer_scheme),
                        auth_service: AuthService = Depends(get_auth_service), db: Session = Depends(get_db)):
    current_user = None
    if credentials:
        try:
            current_user = auth_service.get_user_by_token(credentials.credentials)
        except InvalidTokenError:
            pass
    if current_user is None and data:
        current_user = db.query(User).filter(User.email == data.email).first()
    if current_user and not current_user.email_verified:
        try:
            EmailService(db).issue_verification(current_user)
        except (OSError, RuntimeError):
            logger.exception('Verification email delivery failed')
    return {"sent": True}


@router.put("/email", response_model=UserResponse)
def change_email(data: ChangeEmailRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == data.email, User.id != current_user.id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already in use")
    current_user.email = data.email
    current_user.email_verified = False
    db.commit()
    db.refresh(current_user)
    EmailService(db).issue_verification(current_user)
    return current_user
