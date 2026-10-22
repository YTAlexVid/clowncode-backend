from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status

from dependencies import get_current_user, get_task_service
from logging_config import logger
from models.user import User
from routers.errors import ERR_TASK_NOT_FOUND, ERR_UNAUTHORIZED, ERR_VALIDATION, TASK_NOT_FOUND
from schemas.task import TaskCreate, TaskResponse
from services.exceptions import TaskNotFoundError
from services.task_service import TaskService

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get(
    "/",
    response_model=List[TaskResponse],
    summary="Каталог задач",
    description="Список задач с фильтрами по сложности (`Easy`, `Medium`, `Hard`) и теме "
                "и постраничной выдачей (`skip`, `limit`).",
    responses={422: ERR_VALIDATION},
)
def list_tasks(
    difficulty: Optional[str] = Query(None, examples=["Easy"]),
    topic: Optional[str] = Query(None, examples=["Arrays"]),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    service: TaskService = Depends(get_task_service),
):
    logger.debug(f"GET /tasks difficulty={difficulty} topic={topic} skip={skip} limit={limit}")
    return service.list_tasks(difficulty=difficulty, topic=topic, skip=skip, limit=limit)


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Задача по id",
    responses={404: ERR_TASK_NOT_FOUND},
)
def get_task(task_id: int, service: TaskService = Depends(get_task_service)):
    logger.debug(f"GET /tasks/{task_id}")
    try:
        return service.get_task(task_id)
    except TaskNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=TASK_NOT_FOUND) from exc


@router.post(
    "/",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать задачу",
    description="Требует JWT. Автором задачи становится текущий пользователь.",
    responses={401: ERR_UNAUTHORIZED, 422: ERR_VALIDATION},
)
def create_task(
    data: TaskCreate,
    current_user: User = Depends(get_current_user),
    service: TaskService = Depends(get_task_service),
):
    logger.info(f"POST /tasks title={data.title} user_id={current_user.id}")
    return service.create_task(data, author_id=current_user.id)
