from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    username: str = Field(..., examples=["alex"], description="Уникальное имя пользователя")
    email: EmailStr = Field(..., examples=["alex@example.com"], description="Уникальный email")
    password: str = Field(..., examples=["secret123"], description="Пароль (в ответах не возвращается)")


class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, examples=["alex2"])
    email: Optional[EmailStr] = Field(None, examples=["alex2@example.com"])


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., examples=[1])
    username: str = Field(..., examples=["alex"])
    email: str = Field(..., examples=["alex@example.com"])
    avatar_url: Optional[str] = None
    email_verified: bool = False
    role: str = "user"
    created_at: datetime


class UserPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    avatar_url: Optional[str] = None
