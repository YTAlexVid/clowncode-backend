from fastapi import APIRouter, HTTPException, status

from logging_config import logger
from routers.errors import ERR_NOT_IMPLEMENTED, NOT_IMPLEMENTED

router = APIRouter(prefix="/submissions", tags=["submissions"])


@router.post("/", summary="Отправить решение на проверку", responses={501: ERR_NOT_IMPLEMENTED})
def create_submission():
    # Планируется (SCRUM-77): отправка решения на проверку
    logger.warning("POST /submissions: not implemented")
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=NOT_IMPLEMENTED)


@router.get("/{submission_id}", summary="Статус решения", responses={501: ERR_NOT_IMPLEMENTED})
def get_submission(submission_id: int):
    # Планируется (SCRUM-77): статус и результат проверки решения
    logger.warning(f"GET /submissions/{submission_id}: not implemented")
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=NOT_IMPLEMENTED)
