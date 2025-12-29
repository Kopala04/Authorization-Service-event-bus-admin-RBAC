from __future__ import annotations
from typing import Iterable
from fastapi import Depends, HTTPException
from app.auth.deps import get_current_user
from app.models import User

def require_roles(*allowed: str):
    allowed_set = set(allowed)

    def _dep(user: User = Depends(get_current_user)) -> User:
        if user.role not in allowed_set:
            raise HTTPException(status_code=403, detail="Forbidden")
        return user

    return _dep
