from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/tasks", tags=["tasks"])

NOT_IMPLEMENTED = "Not implemented yet"


@router.get("/")
def list_tasks(difficulty: str | None = None):
    # TODO (SCRUM-20): каталог задач с фильтрацией по сложности и тегам
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=NOT_IMPLEMENTED)


@router.get("/{task_id}")
def get_task(task_id: int):
    # TODO (SCRUM-20): получить задачу по id
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=NOT_IMPLEMENTED)


@router.post("/")
def create_task():
    # TODO (SCRUM-20): создать задачу
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=NOT_IMPLEMENTED)
