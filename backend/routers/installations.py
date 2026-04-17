import sys
import uuid
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models.agent import Agent, AgentStatus
from ..models.agent_installation import AgentInstallation
from ..models.install_config import InstallConfig
from ..models.user import User
from ..schemas.installation import (
    InstallConfigResponse,
    InstallConfigUpdate,
    InstallRequest,
    InstallResponse,
)
from ..services.auth import verify_supabase_token

router = APIRouter()


async def _get_current_user(
    authorization: str,
    db: AsyncSession,
) -> User:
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
        raise HTTPException(status_code=404, detail="User not found — complete registration first")
    return user


async def _fetch_active_agent(agent_id: uuid.UUID, db: AsyncSession) -> Agent | None:
    result = await db.execute(
        select(Agent).where(Agent.id == agent_id, Agent.status == AgentStatus.ACTIVE)
    )
    return result.scalar_one_or_none()


async def _fetch_installation(
    installation_id: uuid.UUID, client_id: uuid.UUID, db: AsyncSession
) -> AgentInstallation | None:
    result = await db.execute(
        select(AgentInstallation).where(
            AgentInstallation.id == installation_id,
            AgentInstallation.client_id == client_id,
            AgentInstallation.is_active == True,  # noqa: E712
        )
    )
    return result.scalar_one_or_none()


async def _list_installations(client_id: uuid.UUID, db: AsyncSession) -> list[dict]:
    result = await db.execute(
        select(AgentInstallation).where(
            AgentInstallation.client_id == client_id,
            AgentInstallation.is_active == True,  # noqa: E712
        )
    )
    installations = list(result.scalars().all())
    output = []
    for inst in installations:
        config_result = await db.execute(
            select(InstallConfig).where(InstallConfig.installation_id == inst.id)
        )
        config = config_result.scalar_one_or_none()
        row = {
            "id": inst.id,
            "agent_id": inst.agent_id,
            "client_id": inst.client_id,
            "is_active": inst.is_active,
            "installed_at": inst.installed_at,
            "uninstalled_at": inst.uninstalled_at,
            "config": {
                "id": config.id,
                "defaults": config.defaults,
                "preferred_tier_key": config.preferred_tier_key,
            } if config else None,
        }
        output.append(row)
    return output


@router.post("", response_model=InstallResponse, status_code=201)
async def install_agent(
    request: InstallRequest,
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_db),
) -> Any:
    module = sys.modules[__name__]
    current_user = await module._get_current_user(authorization=authorization, db=db)

    agent = await module._fetch_active_agent(request.agent_id, db)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found or not active")

    existing_result = await db.execute(
        select(AgentInstallation).where(
            AgentInstallation.agent_id == request.agent_id,
            AgentInstallation.client_id == current_user.id,
            AgentInstallation.is_active == True,  # noqa: E712
        )
    )
    if existing_result.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Agent already installed")

    installation = AgentInstallation(
        id=uuid.uuid4(),
        agent_id=request.agent_id,
        client_id=current_user.id,
        is_active=True,
    )
    db.add(installation)
    await db.flush()

    config = InstallConfig(
        id=uuid.uuid4(),
        installation_id=installation.id,
        defaults={},
        preferred_tier_key=None,
    )
    db.add(config)
    await db.commit()
    await db.refresh(installation)
    await db.refresh(config)

    return InstallResponse(
        id=installation.id,
        agent_id=installation.agent_id,
        client_id=installation.client_id,
        is_active=installation.is_active,
        installed_at=installation.installed_at,
        uninstalled_at=installation.uninstalled_at,
        config=InstallConfigResponse(
            id=config.id,
            defaults=config.defaults,
            preferred_tier_key=config.preferred_tier_key,
        ),
    )


@router.delete("/{installation_id}", status_code=204)
async def uninstall_agent(
    installation_id: uuid.UUID,
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_db),
) -> None:
    module = sys.modules[__name__]
    current_user = await module._get_current_user(authorization=authorization, db=db)
    installation = await module._fetch_installation(installation_id, current_user.id, db)
    if not installation:
        raise HTTPException(status_code=404, detail="Installation not found")

    installation.is_active = False
    installation.uninstalled_at = datetime.now(timezone.utc)
    await db.commit()


@router.get("", response_model=list[InstallResponse])
async def list_installations(
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_db),
) -> Any:
    module = sys.modules[__name__]
    current_user = await module._get_current_user(authorization=authorization, db=db)
    rows = await module._list_installations(current_user.id, db)
    return rows


@router.put("/{installation_id}/config", response_model=InstallConfigResponse)
async def update_config(
    installation_id: uuid.UUID,
    body: InstallConfigUpdate,
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_db),
) -> Any:
    module = sys.modules[__name__]
    current_user = await module._get_current_user(authorization=authorization, db=db)
    installation = await module._fetch_installation(installation_id, current_user.id, db)
    if not installation:
        raise HTTPException(status_code=404, detail="Installation not found")

    config_result = await db.execute(
        select(InstallConfig).where(InstallConfig.installation_id == installation_id)
    )
    config = config_result.scalar_one_or_none()
    if not config:
        raise HTTPException(status_code=404, detail="Config not found for this installation")

    config.defaults = body.defaults
    config.preferred_tier_key = body.preferred_tier_key
    await db.commit()
    await db.refresh(config)
    return InstallConfigResponse(
        id=config.id,
        defaults=config.defaults,
        preferred_tier_key=config.preferred_tier_key,
    )
