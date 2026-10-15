from typing import Optional

from fastapi import APIRouter, HTTPException, status

from logging_config import logger
from routers.errors import ERR_NOT_IMPLEMENTED, NOT_IMPLEMENTED

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("/", summary="Каталог задач", responses={501: ERR_NOT_IMPLEMENTED})
def list_tasks(difficulty: Optional[str] = None):
    # Планируется (SCRUM-76): каталог задач с фильтрацией по сложности и тегам
    logger.warning(f"GET /tasks difficulty={difficulty}: not implemented")
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=NOT_IMPLEMENTED)


@router.get("/{task_id}", summary="Задача по id", responses={501: ERR_NOT_IMPLEMENTED})
def get_task(task_id: int):
    # Планируется (SCRUM-76): получить задачу по id
    logger.warning(f"GET /tasks/{task_id}: not implemented")
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=NOT_IMPLEMENTED)


@router.post("/", summary="Создать задачу", responses={501: ERR_NOT_IMPLEMENTED})
def create_task():
    # Планируется (SCRUM-76): создать задачу
    logger.warning("POST /tasks: not implemented")
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=NOT_IMPLEMENTED)
