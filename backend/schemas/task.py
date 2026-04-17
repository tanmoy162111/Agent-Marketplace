from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from ..models.task import EscrowState, TaskStatus


class TaskSubmitRequest(BaseModel):
    agent_id: UUID
    tier_key: str
    input_payload: dict


class TaskResponse(BaseModel):
    id: UUID
    agent_id: UUID
    status: TaskStatus
    escrow_state: EscrowState
    output_payload: dict | None
    error_message: str | None
    created_at: datetime
    completed_at: datetime | None

    model_config = {"from_attributes": True}


class TaskStatusResponse(BaseModel):
    id: UUID
    status: TaskStatus
    escrow_state: EscrowState
    completed_at: datetime | None

    model_config = {"from_attributes": True}
