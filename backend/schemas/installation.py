from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class InstallRequest(BaseModel):
    agent_id: UUID


class InstallConfigUpdate(BaseModel):
    defaults: dict = Field(default_factory=dict)
    preferred_tier_key: str | None = None


class InstallConfigResponse(BaseModel):
    id: UUID
    defaults: dict
    preferred_tier_key: str | None

    model_config = {"from_attributes": True}


class InstallResponse(BaseModel):
    id: UUID
    agent_id: UUID
    client_id: UUID
    is_active: bool
    installed_at: datetime
    uninstalled_at: datetime | None
    config: InstallConfigResponse | None = None

    model_config = {"from_attributes": True}
