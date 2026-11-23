from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class PrivateMessageCreate(BaseModel):
    recipient_id: int = Field(gt=0)
    text: str = Field(min_length=1, max_length=1000)


class PrivateMessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sender_id: int
    recipient_id: int
    text: str
    created_at: datetime
    delivered_at: Optional[datetime] = None
    read_at: Optional[datetime] = None
