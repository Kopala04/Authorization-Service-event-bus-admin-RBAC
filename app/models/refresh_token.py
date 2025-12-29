from __future__ import annotations

from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
import uuid
from typing import Optional


class RefreshToken(SQLModel, table=True):
    __tablename__ = "refresh_tokens"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True, index=True)
    user_id: uuid.UUID = Field(index=True, nullable=False)

    token_hash: str = Field(index=True, nullable=False)
    expires_at: datetime = Field(nullable=False)

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)
    revoked_at: Optional[datetime] = Field(default=None, nullable=True)

    ip: Optional[str] = Field(default=None, nullable=True)
    user_agent: Optional[str] = Field(default=None, nullable=True)
