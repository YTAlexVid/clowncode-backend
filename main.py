from fastapi import FastAPI
from database import Base, engine
from routers import users
import logging_config  # noqa: F401 — initializes loguru handlers

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ClownCode API",
    description="Backend for ClownCode — алгоритмическая практика",
    version="0.1.0"
)

app.include_router(users.router)


@app.get("/")
def root():
    return {"message": "ClownCode API is running"}
