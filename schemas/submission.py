from datetime import datetime
from typing import List, Literal

from pydantic import BaseModel, ConfigDict, Field

Language = Literal["python", "javascript", "java", "cpp"]


class SubmissionCreate(BaseModel):
    task_id: int = Field(..., examples=[1])
    language: Language = Field(..., examples=["python"])
    code: str = Field(..., min_length=1, examples=["def solution(nums, target):\n    ..."])


class TestResult(BaseModel):
    __test__ = False  # pytest не должен принимать схему за тестовый класс

    name: str = Field(..., examples=["Test case 1"])
    passed: bool
    expected: str
    actual: str


class SubmissionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., examples=[1])
    task_id: int
    user_id: int
    language: str = Field(..., examples=["python"])
    status: str = Field(..., examples=["accepted"], description="accepted или wrong_answer")
    submitted_at: datetime
    passed: int = Field(..., examples=[5], description="Сколько тестов пройдено")
    total: int = Field(..., examples=[5], description="Всего тестов")
    runtime_ms: int = Field(..., examples=[56])
    tests: List[TestResult]


class SubmissionSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    task_id: int
    language: str
    status: str
    submitted_at: datetime
