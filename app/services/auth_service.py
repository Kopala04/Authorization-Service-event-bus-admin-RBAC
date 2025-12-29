from __future__ import annotations

from datetime import datetime, timezone
from fastapi import HTTPException, status
from sqlmodel import Session, select
from app.models import User, RefreshToken
from app.auth.hashing import hash_password, verify_password
from app.auth.jwt import create_access_token
from app.auth.refresh import generate_refresh_token, hash_refresh_token, refresh_expires_at
from app.services.audit_service import log_event
from typing import Optional
from app.services.event_service import publish_event




def register_user(session: Session, *, email: str, password: str) -> User:
    email_n = email.strip().lower()

    existing = session.exec(select(User).where(User.email == email_n)).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")


    try:    
        pwd_hash = hash_password(password)
    except ValueError as e:
        # 422 = validation error
        raise HTTPException(status_code=422, detail=str(e))

    user = User(email=email_n, password_hash=pwd_hash)

    session.add(user)
    session.commit()
    session.refresh(user)
    publish_event(
        session,
        topic="auth.user_registered",
        payload={
            "user_id": str(user.id),
            "email": user.email,
            "role": user.role,
        },
        idempotency_key=f"auth.user_registered:{user.id}",
    )
    return user


def login_user(
    session: Session,
    *,
    email: str,
    password: str,
    ip: Optional[str],
    user_agent: Optional[str],
):
    email_n = email.strip().lower()
    user = session.exec(select(User).where(User.email == email_n)).first()

    # Make long/invalid passwords always fail safely (no 500)
    try:
        ok = user is not None and verify_password(password, user.password_hash)
    except Exception:
        ok = False

    if not ok:
        log_event(
            session,
            event_type="login_failed",
            user_id=user.id if user else None,
            ip=ip,
            user_agent=user_agent,
            detail="Invalid credentials",
        )
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="User disabled")

    access = create_access_token(subject=str(user.id), role=user.role)

    refresh_raw = generate_refresh_token()
    rt = RefreshToken(
        user_id=user.id,
        token_hash=hash_refresh_token(refresh_raw),
        expires_at=refresh_expires_at(),
        ip=ip,
        user_agent=user_agent,
    )
    session.add(rt)
    session.commit()

    publish_event(
        session,
        topic="auth.user_logged_in",
        payload={
            "user_id": str(user.id),
            "email": user.email,
            "role": user.role,
        },
        idempotency_key=None,  # logins can happen multiple times
   )


    log_event(
        session,
        event_type="login_success",
        user_id=user.id,
        ip=ip,
        user_agent=user_agent,
    )

    return access, refresh_raw

def rotate_refresh_token(
    session: Session,
    *,
    refresh_token_raw: str,
    ip: Optional[str],
    user_agent: Optional[str],
):
    token_h = hash_refresh_token(refresh_token_raw)
    rt = session.exec(select(RefreshToken).where(RefreshToken.token_hash == token_h)).first()
    if not rt:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    now = datetime.now(timezone.utc)

    if rt.revoked_at is not None:
        raise HTTPException(status_code=401, detail="Refresh token revoked")
    if rt.expires_at <= now:
        raise HTTPException(status_code=401, detail="Refresh token expired")

    user = session.exec(select(User).where(User.id == rt.user_id)).first()
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="Invalid user")

    # Revoke old token (rotation)
    rt.revoked_at = now
    session.add(rt)

    # Issue new refresh token
    new_refresh_raw = generate_refresh_token()
    new_rt = RefreshToken(
        user_id=user.id,
        token_hash=hash_refresh_token(new_refresh_raw),
        expires_at=refresh_expires_at(),
        ip=ip,
        user_agent=user_agent,
    )
    session.add(new_rt)
    session.commit()

    access = create_access_token(subject=str(user.id), role=user.role)
    log_event(session, event_type="refresh", user_id=user.id, ip=ip, user_agent=user_agent)

    return access, new_refresh_raw


def logout_refresh_token(session: Session, *, refresh_token_raw: str, ip: Optional[str], user_agent: Optional[str]) -> None:
    token_h = hash_refresh_token(refresh_token_raw)
    rt = session.exec(select(RefreshToken).where(RefreshToken.token_hash == token_h)).first()
    if not rt:
        # logout should be idempotent
        return

    if rt.revoked_at is None:
        rt.revoked_at = datetime.now(timezone.utc)
        session.add(rt)
        session.commit()

        log_event(session, event_type="logout", user_id=rt.user_id, ip=ip, user_agent=user_agent)
