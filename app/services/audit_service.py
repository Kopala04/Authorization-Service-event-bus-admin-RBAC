from __future__ import annotations

from sqlmodel import Session
from app.models import AuditEvent
from typing import Optional
import uuid


def log_event(
    session: Session,
    *,
    event_type: str,
    user_id: Optional[uuid.UUID] = None,
    ip: Optional[str] = None,
    user_agent: Optional[str] = None,
    detail: Optional[str] = None,
) -> None:
    session.add(
        AuditEvent(
            event_type=event_type,
            user_id=user_id,
            ip=ip,
            user_agent=user_agent,
            detail=detail,
        )
    )
    session.commit()
