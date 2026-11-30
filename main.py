import os
import time

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

import logging_config  # noqa: F401 — инициализирует обработчики loguru
from database import Base, engine
import models  # noqa: F401 — регистрирует все ORM-модели в Base.metadata
from logging_config import logger
from routers import auth, chat, client_logs, preferences, submissions, task_tests, tasks, users
from services.task_search_schema import upgrade_task_search_schema

# Create tables
Base.metadata.create_all(bind=engine)
upgrade_task_search_schema(engine)

TAGS_METADATA = [
    {"name": "auth", "description": "Регистрация, вход по email/паролю, JWT и текущий пользователь."},
    {"name": "users", "description": "CRUD пользователей."},
    {"name": "tasks", "description": "Каталог задач: список с фильтрами, задача по id, создание (JWT)."},
    {"name": "submissions", "description": "Отправка решений и результат проверки (JWT). Режим judge задаётся конфигурацией."},
    {"name": "chat", "description": "История группового чата `GET /chat/messages` (JWT). Сам чат работает на WebSocket `/ws/chat?token=<JWT>`, в Swagger UI он не отображается, протокол описан в docs/chat-protocol.md."},
]

app = FastAPI(
    title="ClownCode API",
    description="Backend for ClownCode — алгоритмическая практика. "
                "Защищенные эндпоинты принимают JWT в заголовке `Authorization: Bearer <token>` "
                "(кнопка **Authorize** в Swagger UI).",
    version="0.3.0",
    openapi_tags=TAGS_METADATA,
    # За nginx сервер доступен под префиксом /api (в Compose ROOT_PATH=/api): Swagger UI берёт схему с /api/openapi.json
    root_path=os.getenv("ROOT_PATH", ""),
)

# CORS: клиент (Vite, порт 5173) может работать на другой машине.
# Список источников задается переменной CORS_ORIGINS через запятую, по умолчанию "*".
# Cookie настроек доступна для явно перечисленных источников.
_origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "*").split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_credentials="*" not in _origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    started = time.perf_counter()
    logger.trace(f"--> {request.method} {request.url.path}")
    response = await call_next(request)
    elapsed_ms = (time.perf_counter() - started) * 1000
    level = "WARNING" if response.status_code >= 400 else "INFO"
    client = request.client.host if request.client else "-"
    logger.log(level, f"{client} {request.method} {request.url.path} -> {response.status_code} ({elapsed_ms:.1f} ms)")
    return response


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    # Непредвиденная ошибка: уровень CRITICAL (fatal) со стеком в файл логов.
    logger.opt(exception=exc).critical(f"Unhandled error on {request.method} {request.url.path}")
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


app.include_router(auth.router)
app.include_router(users.router)
app.include_router(preferences.router)
app.include_router(tasks.router)
app.include_router(task_tests.router)
app.include_router(submissions.router)
app.include_router(chat.router)
app.mount('/media', StaticFiles(directory=os.getenv('MEDIA_DIR', 'media'), check_dir=False), name='media')
app.include_router(client_logs.router)


@app.get("/", tags=["health"], summary="Проверка работоспособности")
def root():
    return {"message": "ClownCode API is running"}


@app.get(
    "/health",
    tags=["health"],
    summary="Состояние сервиса и базы данных",
    responses={503: {"description": "База данных недоступна", "content": {"application/json": {"example": {"status": "DOWN"}}}}},
)
def health():
    """Возвращает 200 `{"status": "UP"}`, если сервер отвечает и база данных доступна
    (выполняется `SELECT 1`), иначе 503 `{"status": "DOWN"}`. Авторизация не требуется."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception as exc:  # noqa: BLE001 — любая ошибка подключения означает DOWN
        logger.warning(f"Health check failed: {exc.__class__.__name__}")
        return JSONResponse(status_code=503, content={"status": "DOWN"})
    return {"status": "UP"}
