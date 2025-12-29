from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Any, Optional
import uuid
from datetime import datetime


class PublishEventRequest(BaseModel):
    topic: str = Field(min_length=1, max_length=120)
    payload: dict[str, Any]
    idempotency_key: Optional[str] = Field(default=None, max_length=200)


class EventOut(BaseModel):
    id: uuid.UUID
    topic: str
    payload: dict[str, Any]
    created_at: datetime
    attempts: int

    class Config:
        from_attributes = True


class ConsumeRequest(BaseModel):
    topic: str = Field(..., examples=["user.registered"])
    consumer: str = Field(..., examples=["worker-1"])
    max_messages: int = Field(default=5, ge=1, le=50)
    visibility_timeout_seconds: int = Field(default=30, ge=5, le=600)

class AckRequest(BaseModel):
    consumer: str = Field(..., examples=["worker-1"])
    event_ids: list[uuid.UUID]
