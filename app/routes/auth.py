from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from sqlmodel import Session, select
from app.db import get_session
from app.schemas import RegisterRequest, LoginRequest, TokenPairResponse, RefreshRequest, UserResponse
from app.services.auth_service import (
    register_user,
    login_user,
    rotate_refresh_token,
    logout_refresh_token,
)
from app.auth.jwt import decode_token
from app.models import User

router = APIRouter(prefix="/auth", tags=["auth"])


def _client_ip(req: Request) -> str | None:
    # If behind proxy, you’d use X-Forwarded-For safely. For local dev: fine.
    return req.client.host if req.client else None


def _user_agent(req: Request) -> str | None:
    return req.headers.get("user-agent")


@router.post("/register", response_model=UserResponse)
def register(payload: RegisterRequest, session: Session = Depends(get_session)):
    user = register_user(session, email=str(payload.email), password=payload.password)
    return UserResponse.model_validate(user)


@router.post("/login", response_model=TokenPairResponse)
def login(payload: LoginRequest, req: Request, session: Session = Depends(get_session)):
    access, refresh = login_user(
        session,
        email=str(payload.email),
        password=payload.password,
        ip=_client_ip(req),
        user_agent=_user_agent(req),
    )
    return TokenPairResponse(access_token=access, refresh_token=refresh)


@router.post("/refresh", response_model=TokenPairResponse)
def refresh(payload: RefreshRequest, req: Request, session: Session = Depends(get_session)):
    access, new_refresh = rotate_refresh_token(
        session,
        refresh_token_raw=payload.refresh_token,
        ip=_client_ip(req),
        user_agent=_user_agent(req),
    )
    return TokenPairResponse(access_token=access, refresh_token=new_refresh)


@router.post("/logout")
def logout(payload: RefreshRequest, req: Request, session: Session = Depends(get_session)):
    logout_refresh_token(session, refresh_token_raw=payload.refresh_token, ip=_client_ip(req), user_agent=_user_agent(req))
    return {"ok": True}


# --- Protected demo route ---

def bearer_token(req: Request) -> str:
    auth = req.headers.get("authorization") or ""
    if not auth.lower().startswith("bearer "):
        raise ValueError("Missing bearer")
    return auth.split(" ", 1)[1].strip()


@router.get("/me", response_model=UserResponse)
def me(req: Request, session: Session = Depends(get_session)):
    try:
        token = bearer_token(req)
        payload = decode_token(token)
        if payload.get("type") != "access":
            raise ValueError("Wrong token type")
        user_id = payload.get("sub")
    except Exception:
        from fastapi import HTTPException
        raise HTTPException(status_code=401, detail="Unauthorized")

    user = session.exec(select(User).where(User.id == user_id)).first()
    if not user:
        from fastapi import HTTPException
        raise HTTPException(status_code=401, detail="Unauthorized")

    return UserResponse.model_validate(user)
