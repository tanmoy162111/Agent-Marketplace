from __future__ import annotations

from uuid import UUID, uuid4

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import AsyncSessionLocal as get_db
from ..models.agent import Agent, AgentStatus
from ..models.user import User
from ..services.auth import verify_supabase_token
from ..services.badge import revoke_badge
from ..services.notification import notify_agent_suspended

router = APIRouter(tags=["reports"])

REPORT_THRESHOLD = 3


class ReportCreate(BaseModel):
    reason: str | None = None


async def get_current_user(authorization: str, db: AsyncSession) -> User:
    token = authorization.removeprefix("Bearer ")
    try:
        supabase_user = await verify_supabase_token(token)
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    result = await db.execute(select(User).where(User.supabase_uid == supabase_user["sub"]))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.post("/agents/{agent_id}/report", status_code=204)
async def report_agent(
    agent_id: UUID,
    payload: ReportCreate,
    authorization: str = Header(...),
):
    """
    Client submits a report against an agent.
    UNIQUE(agent_id, client_id) prevents duplicate reports.
    3 independent reports → immediate listing hold (SUSPENDED) + badge revocation.
    """
    from ..models.agent_report import AgentReport  # inline to avoid circular

    async with get_db() as db:
        current_user = await get_current_user(authorization, db)

        agent = await db.get(Agent, agent_id)
        if agent is None:
            raise HTTPException(status_code=404, detail="Agent not found")

        report = AgentReport(
            id=uuid4(),
            agent_id=agent_id,
            client_id=current_user.id,
            reason=payload.reason,
        )
        db.add(report)
        try:
            await db.flush()
        except IntegrityError:
            await db.rollback()
            raise HTTPException(status_code=409, detail="You have already reported this agent")

        total_reports = await db.scalar(
            select(func.count()).where(AgentReport.agent_id == agent_id)
        )

        if total_reports is not None and total_reports >= REPORT_THRESHOLD:
            agent.status = AgentStatus.SUSPENDED
            await revoke_badge(agent_id, db)
            developer = await db.get(User, agent.developer_id)
            if developer is not None:
                await notify_agent_suspended(
                    developer.email,
                    agent.name,
                    f"Received {total_reports} independent client reports",
                )

        await db.commit()
