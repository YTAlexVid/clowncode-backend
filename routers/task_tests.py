"""Administrator-only access to hidden judge test cases."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.task import Task
from models.user import User

router = APIRouter(prefix='/tasks', tags=['tasks'])


class JudgeCase(BaseModel):
    input: str = Field(max_length=4096)
    output: str = Field(max_length=65536)


class JudgeCases(BaseModel):
    test_cases: list[JudgeCase] = Field(max_length=20)


def admin_task(task_id: int, db: Session, user: User):
    if getattr(user, 'role', 'user') != 'admin':
        raise HTTPException(status_code=403, detail='Insufficient permissions')
    task = db.query(Task).filter_by(id=task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail='Task not found')
    return task


@router.get('/{task_id}/test-cases', response_model=JudgeCases)
def get_test_cases(task_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return {'test_cases': admin_task(task_id, db, user).test_cases or []}


@router.put('/{task_id}/test-cases', response_model=JudgeCases)
def set_test_cases(task_id: int, data: JudgeCases, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    task = admin_task(task_id, db, user)
    task.test_cases = [case.model_dump() for case in data.test_cases]
    db.commit()
    return {'test_cases': task.test_cases}
