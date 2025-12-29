from __future__ import annotations

import json
from fastapi import APIRouter, Depends
from sqlmodel import Session
from app.db import get_session
from app.auth.deps import get_current_user
from app.models import User
from app.schemas import PublishEventRequest, EventOut, ConsumeRequest, AckRequest
from app.services.event_service import publish_event, consume_events, ack_events

router = APIRouter(prefix="/events", tags=["events"])


@router.post("/publish", response_model=EventOut)
def publish(
    payload: PublishEventRequest,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    ev = publish_event(
        session,
        topic=payload.topic,
        payload=payload.payload,
        idempotency_key=payload.idempotency_key,
    )
    return EventOut(
        id=ev.id,
        topic=ev.topic,
        payload=json.loads(ev.payload_json),
        created_at=ev.created_at,
        attempts=ev.attempts,
    )


@router.post("/consume", response_model=list[EventOut])
def consume(
    payload: ConsumeRequest,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    events = consume_events(
        session,
        topic=payload.topic,
        consumer=payload.consumer,
        max_messages=payload.max_messages,
        visibility_timeout_seconds=payload.visibility_timeout_seconds,
    )
    return [
        EventOut(
            id=e.id,
            topic=e.topic,
            payload=json.loads(e.payload_json),
            created_at=e.created_at,
            attempts=e.attempts,
        )
        for e in events
    ]


@router.post("/ack")
def ack(
    payload: AckRequest,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    count = ack_events(session, consumer=payload.consumer, event_ids=payload.event_ids)
    return {"acked": count}
