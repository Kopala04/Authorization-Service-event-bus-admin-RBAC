from __future__ import annotations
from pydantic import BaseModel, EmailStr, ConfigDict
import uuid
from datetime import datetime


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    role: str
    is_active: bool
    created_at: datetime
