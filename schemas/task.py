from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

Difficulty = Literal["Easy", "Medium", "Hard"]


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100, examples=["Two Sum"])
    description: str = Field(
        ..., min_length=1, examples=["Find two numbers in the array that add up to target."]
    )
    difficulty: Difficulty = Field(..., examples=["Easy"])
    topic: Optional[str] = Field(None, max_length=30, examples=["Arrays"])


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., examples=[1])
    title: str = Field(..., examples=["Two Sum"])
    description: str
    difficulty: Optional[str] = Field(None, examples=["Easy"])
    topic: Optional[str] = Field(None, examples=["Arrays"])
    created_by: Optional[int] = Field(None, examples=[1])
