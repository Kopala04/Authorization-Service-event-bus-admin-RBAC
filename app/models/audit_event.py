from __future__ import annotations

from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
import uuid
from typing import Optional


class AuditEvent(SQLModel, table=True):
    __tablename__ = "audit_events"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True, index=True)
    user_id: Optional[uuid.UUID] = Field(default=None, index=True, nullable=True)

    event_type: str = Field(index=True, nullable=False)  # login_success, login_failed, refresh, logout
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)

    ip: Optional[str] = Field(default=None, nullable=True)
    user_agent: Optional[str] = Field(default=None, nullable=True)
    detail: Optional[str] = Field(default=None, nullable=True)
