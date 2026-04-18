from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import AsyncSessionLocal as get_db
from ..models.user import User, UserRole
from ..services.auth import verify_supabase_token
from ..services.dispute import open_dispute, resolve_dispute

router = APIRouter(tags=["disputes"])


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


class DisputeCreate(BaseModel):
    reason: str


class DisputeResolve(BaseModel):
    upheld: bool


@router.post("/tasks/{task_id}/dispute", status_code=204)
async def create_dispute(
    task_id: UUID,
    payload: DisputeCreate,
    authorization: str = Header(...),
):
    """Client marks their completed task as failed. Holds escrow for 72 h."""
    async with get_db() as db:
        current_user = await get_current_user(authorization, db)
        if current_user.role != UserRole.CLIENT:
            raise HTTPException(status_code=403, detail="Only clients can open disputes")
        await open_dispute(task_id, current_user.id, payload.reason, db)


@router.post("/disputes/{task_id}/resolve", status_code=204)
async def resolve_dispute_endpoint(
    task_id: UUID,
    payload: DisputeResolve,
    authorization: str = Header(...),
):
    """Human admin resolves a dispute. upheld=True refunds client."""
    async with get_db() as db:
        current_user = await get_current_user(authorization, db)
        if current_user.role != UserRole.HUMAN_ADMIN:
            raise HTTPException(status_code=403, detail="Admin only")
        await resolve_dispute(task_id, payload.upheld, db)
