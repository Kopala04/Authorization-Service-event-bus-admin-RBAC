from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.db import get_session
from app.auth.roles import require_roles
from app.models import User
from app.schemas import UserResponse, SetRoleRequest, SetActiveRequest, AdminCreateUserRequest
from app.auth.hashing import hash_password

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/users", response_model=list[UserResponse])
def list_users(
    session: Session = Depends(get_session),
    admin: User = Depends(require_roles("admin")),
):
    users = list(session.exec(select(User)).all())
    return [UserResponse.model_validate(u, from_attributes=True) for u in users]

@router.post("/users/create", response_model=UserResponse)
def create_user(
    payload: AdminCreateUserRequest,
    session: Session = Depends(get_session),
    admin: User = Depends(require_roles("admin")),
):
    email_n = payload.email.strip().lower()
    existing = session.exec(select(User).where(User.email == email_n)).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email already exists")

    u = User(
        email=email_n,
        password_hash=hash_password(payload.password),
        role=payload.role,
        is_active=True,
    )
    session.add(u)
    session.commit()
    session.refresh(u)
    return UserResponse.model_validate(u, from_attributes=True)

@router.post("/users/set-role")
def set_role(
    payload: SetRoleRequest,
    session: Session = Depends(get_session),
    admin: User = Depends(require_roles("admin")),
):
    u = session.exec(select(User).where(User.id == payload.user_id)).first()
    if not u:
        raise HTTPException(status_code=404, detail="User not found")

    u.role = payload.role
    session.add(u)
    session.commit()
    return {"ok": True}

@router.post("/users/set-active")
def set_active(
    payload: SetActiveRequest,
    session: Session = Depends(get_session),
    admin: User = Depends(require_roles("admin")),
):
    u = session.exec(select(User).where(User.id == payload.user_id)).first()
    if not u:
        raise HTTPException(status_code=404, detail="User not found")

    u.is_active = payload.is_active
    session.add(u)
    session.commit()
    return {"ok": True}
