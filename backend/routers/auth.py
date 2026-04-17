import uuid

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models.user import User
from ..schemas.auth import RegisterRequest, UserResponse
from ..services.auth import is_disposable_email, verify_supabase_token

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(
    request: RegisterRequest,
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_db),
):
    token = authorization.removeprefix("Bearer ")
    supabase_user = await verify_supabase_token(token)

    if is_disposable_email(supabase_user["email"]):
        raise HTTPException(status_code=400, detail="Disposable email domains are not allowed")

    result = await db.execute(select(User).where(User.supabase_uid == supabase_user["sub"]))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="User already registered")

    user = User(
        id=uuid.uuid4(),
        email=supabase_user["email"],
        role=request.role,
        supabase_uid=supabase_user["sub"],
        tos_accepted_at=request.tos_accepted_at,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


@router.get("/me", response_model=UserResponse)
async def get_me(
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_db),
):
    token = authorization.removeprefix("Bearer ")
    supabase_user = await verify_supabase_token(token)

    result = await db.execute(select(User).where(User.supabase_uid == supabase_user["sub"]))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found — complete registration first")
    return user
