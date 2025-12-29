from __future__ import annotations

from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
from typing import Optional
import uuid


class Event(SQLModel, table=True):
    __tablename__ = "events"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True, index=True)

    topic: str = Field(index=True, nullable=False)
    payload_json: str = Field(nullable=False)  # store JSON as string for simplicity
    idempotency_key: Optional[str] = Field(default=None, index=True)

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)

    # delivery state
    status: str = Field(default="pending", index=True, nullable=False)  # pending|inflight|acked|dead
    attempts: int = Field(default=0, nullable=False)

    locked_by: Optional[str] = Field(default=None, nullable=True)       # consumer name
    locked_until: Optional[datetime] = Field(default=None, nullable=True)

    last_error: Optional[str] = Field(default=None, nullable=True)
