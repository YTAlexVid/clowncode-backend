from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

MAX_MESSAGE_LENGTH = 1000


class ChatMessageCreate(BaseModel):
    """Входящее сообщение от клиента: {"type": "message", "text": "..."}."""

    text: str = Field(..., min_length=1, max_length=MAX_MESSAGE_LENGTH, examples=["Hello, I need help"])


class ChatMessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., examples=[1])
    user_id: int = Field(..., examples=[1])
    username: str = Field(..., examples=["alex"])
    text: str = Field(..., examples=["Hello, I need help"])
    created_at: datetime
