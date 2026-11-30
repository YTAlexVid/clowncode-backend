from datetime import date, datetime
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

Difficulty = Literal["Easy", "Medium", "Hard"]


class TaskExample(BaseModel):
    input: str = Field(..., examples=["nums = [2,7,11,15], target = 9"])
    output: str = Field(..., examples=["[0,1]"])
    explanation: Optional[str] = Field(None, examples=["Because nums[0] + nums[1] == 9, we return [0, 1]."])


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100, examples=["Two Sum"])
    description: str = Field(
        ..., min_length=1, examples=["Find two numbers in the array that add up to target."]
    )
    difficulty: Difficulty = Field(..., examples=["Easy"])
    topic: Optional[str] = Field(None, max_length=30, examples=["Arrays"])
    examples: List[TaskExample] = Field(default_factory=list)
    constraints: List[str] = Field(default_factory=list)
    starter_code: Dict[str, str] = Field(
        default_factory=dict, description="Шаблон решения по языкам: python, javascript, java, cpp"
    )
    test_cases: List[TaskExample] = Field(default_factory=list, max_length=20)


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., examples=[1])
    title: str = Field(..., examples=["Two Sum"])
    description: str
    difficulty: Optional[str] = Field(None, examples=["Easy"])
    topic: Optional[str] = Field(None, examples=["Arrays"])
    examples: List[TaskExample] = Field(default_factory=list)
    constraints: List[str] = Field(default_factory=list)
    starter_code: Dict[str, str] = Field(default_factory=dict)
    created_by: Optional[int] = Field(None, examples=[1])

    @field_validator("examples", "constraints", "starter_code", mode="before")
    @classmethod
    def _none_to_empty(cls, value, info):
        # в старых строках БД эти колонки пустые (NULL)
        if value is None:
            return {} if info.field_name == "starter_code" else []
        return value


class TaskSearchFilters(BaseModel):
    q: str = Field(default="", max_length=200)
    topic: Optional[str] = Field(default=None, max_length=30)
    author_id: Optional[int] = Field(default=None, gt=0)
    date_from: Optional[date] = None
    date_to: Optional[date] = None
    sort: Literal["relevance", "newest", "oldest", "title"] = "relevance"
    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=20, ge=1, le=100)

    @field_validator("q")
    @classmethod
    def normalize_search_phrase(cls, value: str) -> str:
        if "\x00" in value:
            raise ValueError("Search phrase contains an invalid character")
        return value.strip()

    @model_validator(mode="after")
    def validate_dates(self):
        if self.date_from and self.date_to and self.date_from > self.date_to:
            raise ValueError("date_from must be on or before date_to")
        return self


class TaskSearchItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    difficulty: Optional[str]
    topic: Optional[str]
    created_by: Optional[int]
    created_at: Optional[datetime]


class TaskSearchResponse(BaseModel):
    items: List[TaskSearchItem]
    total: int
