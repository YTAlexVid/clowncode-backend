from fastapi import FastAPI

from database import Base, engine
import models  # noqa: F401 — регистрирует все ORM-модели в Base.metadata
import logging_config  # noqa: F401 — initializes loguru handlers
from routers import auth, submissions, tasks, users

# Create tables
Base.metadata.create_all(bind=engine)

TAGS_METADATA = [
    {"name": "auth", "description": "Регистрация, вход по email/паролю, JWT и текущий пользователь."},
    {"name": "users", "description": "CRUD пользователей."},
    {"name": "tasks", "description": "Каталог задач (в разработке, возвращает 501)."},
    {"name": "submissions", "description": "Отправка решений на проверку (в разработке, возвращает 501)."},
]

app = FastAPI(
    title="ClownCode API",
    description="Backend for ClownCode — алгоритмическая практика. "
                "Защищенные эндпоинты принимают JWT в заголовке `Authorization: Bearer <token>` "
                "(кнопка **Authorize** в Swagger UI).",
    version="0.2.0",
    openapi_tags=TAGS_METADATA,
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(tasks.router)
app.include_router(submissions.router)


@app.get("/", tags=["health"], summary="Проверка работоспособности")
def root():
    return {"message": "ClownCode API is running"}
