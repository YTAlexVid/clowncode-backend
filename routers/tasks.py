from datetime import date
from typing import List, Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status

from pydantic import ValidationError

from dependencies import bearer_scheme, get_auth_service, get_task_service, require_role
from services.auth_service import AuthService
from services.exceptions import InvalidTokenError
from logging_config import logger
from models.user import User
from routers.errors import ERR_TASK_NOT_FOUND, ERR_UNAUTHORIZED, ERR_VALIDATION, TASK_NOT_FOUND
from schemas.task import TaskCreate, TaskResponse, TaskSearchFilters, TaskSearchResponse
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
    search: Optional[str] = Query(None, max_length=100),
    solved: bool = False,
    sort: Literal['id', 'title', 'difficulty'] = 'id',
    credentials = Depends(bearer_scheme),
    auth_service: AuthService = Depends(get_auth_service),
    service: TaskService = Depends(get_task_service),
):
    logger.debug(f"GET /tasks difficulty={difficulty} topic={topic} skip={skip} limit={limit}")
    user_id = None
    if solved:
        if credentials is None:
            raise HTTPException(status_code=401, detail='Authentication required')
        try:
            user_id = auth_service.get_user_by_token(credentials.credentials).id
        except InvalidTokenError as exc:
            raise HTTPException(status_code=401, detail='Invalid token') from exc
    return service.list_tasks(difficulty=difficulty, topic=topic, skip=skip, limit=limit,
                              search=search, solved_by=user_id, sort=sort)


@router.get("/search", response_model=TaskSearchResponse, summary="Полнотекстовый поиск задач")
def search_tasks(
    q: str = Query("", max_length=200),
    topic: Optional[str] = Query(None, max_length=30),
    author_id: Optional[int] = Query(None, gt=0),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    sort: Literal["relevance", "newest", "oldest", "title"] = "relevance",
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    service: TaskService = Depends(get_task_service),
):
    try:
        filters = TaskSearchFilters(
            q=q, topic=topic, author_id=author_id, date_from=date_from, date_to=date_to,
            sort=sort, skip=skip, limit=limit,
        )
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=exc.errors()[0]["msg"]) from exc

    items, total = service.search_tasks(filters)
    return {"items": items, "total": total}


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
    current_user: User = Depends(require_role('admin')),
    service: TaskService = Depends(get_task_service),
):
    logger.info(f"POST /tasks title={data.title} user_id={current_user.id}")
    return service.create_task(data, author_id=current_user.id)


@router.put('/{task_id}', response_model=TaskResponse)
def update_task(task_id: int, data: TaskCreate, current_user: User = Depends(require_role('admin')),
                service: TaskService = Depends(get_task_service)):
    try:
        return service.update_task(task_id, data)
    except TaskNotFoundError as exc:
        raise HTTPException(status_code=404, detail=TASK_NOT_FOUND) from exc


@router.delete('/{task_id}', status_code=204)
def delete_task(task_id: int, current_user: User = Depends(require_role('admin')),
                service: TaskService = Depends(get_task_service)):
    try:
        service.delete_task(task_id)
    except TaskNotFoundError as exc:
        raise HTTPException(status_code=404, detail=TASK_NOT_FOUND) from exc
