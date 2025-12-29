from __future__ import annotations

from fastapi import Depends
from sqlmodel import Session
from app.db import get_session

SessionDep = Depends(get_session)
