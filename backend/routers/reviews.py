from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID, uuid4

from fastapi import APIRouter, Header, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import AsyncSessionLocal as get_db
from ..models.review import Review
from ..models.task import Task, TaskStatus
from ..models.user import User, UserRole
from ..services.auth import verify_supabase_token
from ..services.badge import award_badge, compute_badge_eligibility

router = APIRouter(tags=["reviews"])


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


class ReviewCreate(BaseModel):
    task_id: UUID
    rating: int = Field(..., ge=1, le=5)
    comment: str | None = Field(None, max_length=1000)


class ReviewOut(BaseModel):
    id: str
    task_id: str
    agent_id: str
    rating: int
    comment: str | None
    created_at: str


@router.post("/reviews", status_code=status.HTTP_201_CREATED, response_model=ReviewOut)
async def create_review(
    payload: ReviewCreate,
    authorization: str = Header(...),
):
    async with get_db() as db:
        current_user = await get_current_user(authorization, db)

        if current_user.role != UserRole.CLIENT:
            raise HTTPException(status_code=403, detail="Only clients can leave reviews")

        task = await db.get(Task, payload.task_id)
        if task is None:
            raise HTTPException(status_code=404, detail="Task not found")
        if task.client_id != current_user.id:
            raise HTTPException(status_code=403, detail="You can only review your own tasks")
        if task.status != TaskStatus.COMPLETED:
            raise HTTPException(status_code=400, detail="Can only review completed tasks")

        existing = await db.scalar(
            select(Review).where(Review.task_id == payload.task_id)
        )
        if existing is not None:
            raise HTTPException(status_code=409, detail="Review already exists for this task")

        review = Review(
            id=uuid4(),
            task_id=payload.task_id,
            agent_id=task.agent_id,
            client_id=current_user.id,
            rating=payload.rating,
            comment=payload.comment,
            created_at=datetime.now(timezone.utc),
        )
        db.add(review)
        await db.commit()
        await db.refresh(review)

        if payload.rating <= 2:
            from ..models.agent import Agent
            from ..models.user import User as UserModel
            from ..services.notification import notify_bad_review
            agent = await db.get(Agent, task.agent_id)
            if agent is not None:
                developer = await db.get(UserModel, agent.developer_id)
                if developer is not None:
                    await notify_bad_review(
                        developer.email,
                        agent.name,
                        payload.rating,
                        payload.comment or "",
                    )

        eligible = await compute_badge_eligibility(task.agent_id, db)
        if eligible:
            await award_badge(task.agent_id, db)

        return ReviewOut(
            id=str(review.id),
            task_id=str(review.task_id),
            agent_id=str(review.agent_id),
            rating=review.rating,
            comment=review.comment,
            created_at=review.created_at.isoformat() if review.created_at else datetime.now(timezone.utc).isoformat(),
        )


@router.get("/agents/{agent_id}/reviews", response_model=list[ReviewOut])
async def list_agent_reviews(agent_id: UUID):
    async with get_db() as db:
        result = await db.execute(
            select(Review)
            .where(Review.agent_id == agent_id)
            .order_by(Review.created_at.desc())
        )
        reviews = result.scalars().all()
        return [
            ReviewOut(
                id=str(r.id),
                task_id=str(r.task_id),
                agent_id=str(r.agent_id),
                rating=r.rating,
                comment=r.comment,
                created_at=r.created_at.isoformat() if hasattr(r.created_at, "isoformat") else str(r.created_at or ""),
            )
            for r in reviews
        ]
