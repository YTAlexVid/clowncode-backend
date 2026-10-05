from fastapi import FastAPI
from database import Base, engine
import models  # noqa: F401 — регистрирует все ORM-модели в Base.metadata
from routers import auth, submissions, tasks, users
import logging_config  # noqa: F401 — initializes loguru handlers

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ClownCode API",
    description="Backend for ClownCode — алгоритмическая практика",
    version="0.1.0"
)

app.include_router(users.router)
app.include_router(auth.router)
app.include_router(tasks.router)
app.include_router(submissions.router)


@app.get("/")
def root():
    return {"message": "ClownCode API is running"}
