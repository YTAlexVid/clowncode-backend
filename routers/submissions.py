from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status

from dependencies import get_current_user, get_submission_service
from logging_config import logger
from models.user import User
from routers.errors import (
    ERR_SUBMISSION_NOT_FOUND,
    ERR_TASK_NOT_FOUND,
    ERR_UNAUTHORIZED,
    ERR_VALIDATION,
    SUBMISSION_NOT_FOUND,
    TASK_NOT_FOUND,
)
from schemas.submission import SubmissionCreate, SubmissionResponse, SubmissionSummary
from services.exceptions import SubmissionNotFoundError, TaskNotFoundError
from services.submission_service import SubmissionService

router = APIRouter(prefix="/submissions", tags=["submissions"])


def _to_response(submission, result) -> SubmissionResponse:
    return SubmissionResponse(
        id=submission.id,
        task_id=submission.task_id,
        user_id=submission.user_id,
        language=submission.language,
        status=submission.status,
        submitted_at=submission.submitted_at,
        passed=result.passed,
        total=result.total,
        runtime_ms=result.runtime_ms,
        tests=[
            {"name": t.name, "passed": t.passed, "expected": t.expected, "actual": t.actual}
            for t in result.tests
        ],
    )


@router.get('/me/history')
def my_history(status_filter: Optional[str] = Query(None, alias='status'), task_id: Optional[int] = None,
               language: Optional[str] = None, since: Optional[datetime] = None, until: Optional[datetime] = None,
               skip: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=100),
               current_user: User = Depends(get_current_user), service: SubmissionService = Depends(get_submission_service)):
    total, rows = service.history(current_user.id, status=status_filter, task_id=task_id, language=language,
                                  since=since, until=until, skip=skip, limit=limit)
    return {'total': total, 'items': [SubmissionSummary.model_validate(row) for row in rows]}


@router.get('/me/stats')
def my_stats(current_user: User = Depends(get_current_user), service: SubmissionService = Depends(get_submission_service)):
    return service.statistics(current_user.id)


@router.post(
    "/",
    response_model=SubmissionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Отправить решение на проверку",
    description="Требует JWT. Языки: `python`, `javascript`, `java`, `cpp`. "
                "Docker judge проверяет Python по настроенным тестам; по умолчанию включена учебная заглушка.",
    responses={401: ERR_UNAUTHORIZED, 404: ERR_TASK_NOT_FOUND, 422: ERR_VALIDATION},
)
def create_submission(
    data: SubmissionCreate,
    current_user: User = Depends(get_current_user),
    service: SubmissionService = Depends(get_submission_service),
):
    logger.info(f"POST /submissions task_id={data.task_id} user_id={current_user.id}")
    try:
        submission, result = service.create_submission(data, current_user.id)
    except TaskNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=TASK_NOT_FOUND) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail='Judge unavailable') from exc
    return _to_response(submission, result)


@router.get(
    "/{submission_id}",
    response_model=SubmissionResponse,
    summary="Статус и результат решения",
    description="Требует JWT. Доступно только автору решения.",
    responses={401: ERR_UNAUTHORIZED, 404: ERR_SUBMISSION_NOT_FOUND},
)
def get_submission(
    submission_id: int,
    current_user: User = Depends(get_current_user),
    service: SubmissionService = Depends(get_submission_service),
):
    logger.debug(f"GET /submissions/{submission_id} user_id={current_user.id}")
    try:
        submission, result = service.get_submission(submission_id, current_user.id)
    except SubmissionNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=SUBMISSION_NOT_FOUND) from exc
    return _to_response(submission, result)
