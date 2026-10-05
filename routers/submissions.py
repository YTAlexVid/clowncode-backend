from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/submissions", tags=["submissions"])

NOT_IMPLEMENTED = "Not implemented yet"


@router.post("/")
def create_submission():
    # TODO: отправка решения на проверку (Judge0)
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=NOT_IMPLEMENTED)


@router.get("/{submission_id}")
def get_submission(submission_id: int):
    # TODO: статус и результат проверки решения
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=NOT_IMPLEMENTED)
