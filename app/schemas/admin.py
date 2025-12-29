from __future__ import annotations
from pydantic import BaseModel, EmailStr, Field
from typing import Literal
import uuid

class SetRoleRequest(BaseModel):
    user_id: uuid.UUID
    role: Literal["user", "admin"]

class SetActiveRequest(BaseModel):
    user_id: uuid.UUID
    is_active: bool

class AdminCreateUserRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    role: Literal["user", "admin"] = "user"
