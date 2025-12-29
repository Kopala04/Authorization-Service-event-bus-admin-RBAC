from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from sqlmodel import Session, select
from fastapi import HTTPException
from app.models import Event


MAX_ATTEMPTS = 5


def publish_event(
    session: Session,
    *,
    topic: str,
    payload: dict,
    idempotency_key: str | None,
) -> Event:
    if idempotency_key:
        existing = session.exec(
            select(Event).where(Event.topic == topic, Event.idempotency_key == idempotency_key)
        ).first()
        if existing:
            return existing

    ev = Event(topic=topic, payload_json=json.dumps(payload), idempotency_key=idempotency_key)
    session.add(ev)
    session.commit()
    session.refresh(ev)
    return ev


def consume_events(
    session: Session,
    *,
    topic: str,
    consumer: str,
    max_messages: int,
    visibility_timeout_seconds: int,
) -> list[Event]:
    now = datetime.now(timezone.utc)
    lock_until = now + timedelta(seconds=visibility_timeout_seconds)

    # Fetch pending OR expired inflight
    q = (
        select(Event)
        .where(Event.topic == topic)
        .where(
            (Event.status == "pending")
            | ((Event.status == "inflight") & (Event.locked_until <= now))
        )
        .order_by(Event.created_at)
        .limit(max_messages)
    )

    events = list(session.exec(q).all())

    # Lock them
    for ev in events:
        ev.status = "inflight"
        ev.locked_by = consumer
        ev.locked_until = lock_until
        ev.attempts += 1
        if ev.attempts > MAX_ATTEMPTS:
            ev.status = "dead"
            ev.locked_by = None
            ev.locked_until = None

    session.add_all(events)
    session.commit()

    # Return only inflight ones (exclude dead)
    return [e for e in events if e.status == "inflight"]


def ack_events(session: Session, *, consumer: str, event_ids: list) -> int:
    if not event_ids:
        return 0

    q = select(Event).where(Event.id.in_(event_ids))
    events = list(session.exec(q).all())

    acked = 0
    for ev in events:
        if ev.status == "inflight" and ev.locked_by == consumer:
            ev.status = "acked"
            ev.locked_by = None
            ev.locked_until = None
            acked += 1

    session.add_all(events)
    session.commit()
    return acked
