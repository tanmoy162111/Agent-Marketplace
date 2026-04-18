import enum
import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, Float, ForeignKey, Integer, String, func
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base


class AgentStatus(str, enum.Enum):
    PENDING_SANDBOX = "PENDING_SANDBOX"
    SANDBOX_FAILED = "SANDBOX_FAILED"
    ACTIVE = "ACTIVE"
    SUSPENDED = "SUSPENDED"
    REJECTED = "REJECTED"


class AgentCategory(str, enum.Enum):
    CONTENT_SEO = "content_seo"
    ECOMMERCE = "ecommerce"
    DATA_RESEARCH = "data_research"
    OTHER = "other"


class Agent(Base):
    __tablename__ = "agents"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    developer_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(String(2000), nullable=False)
    category: Mapped[AgentCategory] = mapped_column(Enum(AgentCategory), nullable=False)
    endpoint_url_encrypted: Mapped[str] = mapped_column(String(1000), nullable=False)
    api_key_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    input_schema: Mapped[dict] = mapped_column(JSON, nullable=False)
    output_schema: Mapped[dict] = mapped_column(JSON, nullable=False)
    pricing: Mapped[list] = mapped_column(JSON, nullable=False)
    async_supported: Mapped[bool] = mapped_column(Boolean, default=False)
    max_latency_seconds: Mapped[int] = mapped_column(Integer, default=30)
    status: Mapped[AgentStatus] = mapped_column(Enum(AgentStatus), default=AgentStatus.PENDING_SANDBOX)
    error_rate_24h: Mapped[float] = mapped_column(Float, default=0.0)
    is_circuit_broken: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )
