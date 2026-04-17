from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, field_validator

from ..models.agent import AgentCategory, AgentStatus


class PricingTier(BaseModel):
    tier_key: str
    label: str
    price_usd: float


class AgentRegisterRequest(BaseModel):
    name: str
    description: str
    category: AgentCategory
    endpoint_url: str          # plain URL — router encrypts before persisting
    api_key: str               # plain key — router hashes before persisting
    input_schema: dict
    output_schema: dict
    pricing: list[PricingTier]
    async_supported: bool = False
    max_latency_seconds: int = 30

    @field_validator("endpoint_url")
    @classmethod
    def endpoint_must_be_https(cls, v: str) -> str:
        if not v.startswith("https://"):
            raise ValueError("endpoint_url must use HTTPS")
        return v

    @field_validator("pricing")
    @classmethod
    def pricing_not_empty(cls, v: list) -> list:
        if not v:
            raise ValueError("pricing must have at least one tier")
        return v

    @field_validator("name")
    @classmethod
    def name_length(cls, v: str) -> str:
        if len(v) < 3 or len(v) > 100:
            raise ValueError("name must be between 3 and 100 characters")
        return v

    @field_validator("description")
    @classmethod
    def description_length(cls, v: str) -> str:
        if len(v) < 10 or len(v) > 2000:
            raise ValueError("description must be between 10 and 2000 characters")
        return v


class SandboxResult(BaseModel):
    test_id: str
    passed: bool
    status_code: int
    error: str | None = None
    latency_ms: float

    model_config = {"from_attributes": True}


class AgentResponse(BaseModel):
    id: UUID
    name: str
    description: str
    category: AgentCategory
    status: AgentStatus
    pricing: list[PricingTier]
    async_supported: bool
    max_latency_seconds: int
    created_at: datetime

    model_config = {"from_attributes": True}


class AgentRegisterResponse(BaseModel):
    agent_id: UUID
    status: AgentStatus
    sandbox_results: list[SandboxResult]
    message: str

    model_config = {"from_attributes": True}
