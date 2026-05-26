from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class MessageBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=1000)
    author: Optional[str] = Field(default="anonymous", max_length=100)
    parent_id: Optional[int] = Field(default=None)


class MessageCreate(MessageBase):
    pass


class MessageUpdate(BaseModel):
    content: Optional[str] = Field(None, min_length=1, max_length=1000)


class Message(MessageBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
