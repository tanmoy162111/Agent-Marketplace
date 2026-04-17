from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from ..models.user import UserRole


class RegisterRequest(BaseModel):
    role: UserRole
    tos_accepted_at: datetime


class UserResponse(BaseModel):
    id: UUID
    email: str
    role: UserRole
    created_at: datetime

    model_config = {"from_attributes": True}
