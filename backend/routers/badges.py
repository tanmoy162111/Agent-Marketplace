from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from ..database import AsyncSessionLocal as get_db
from ..models.agent import Agent, AgentStatus

router = APIRouter(tags=["badges"])


class BadgeOut(BaseModel):
    is_verified: bool
    verified_at: str | None
    agent_name: str


@router.get("/agents/{agent_id}/badge", response_model=BadgeOut)
async def get_badge_json(agent_id: UUID):
    """JSON badge status for programmatic use."""
    async with get_db() as db:
        agent = await db.get(Agent, agent_id)
        if agent is None:
            raise HTTPException(status_code=404, detail="Agent not found")
        return BadgeOut(
            is_verified=agent.is_verified,
            verified_at=agent.verified_at.isoformat() if agent.verified_at else None,
            agent_name=agent.name,
        )


@router.get("/badge-embed/{agent_id}", response_class=HTMLResponse)
async def get_badge_embed(agent_id: UUID):
    """
    Embeddable HTML+SVG badge.
    Verified + ACTIVE → green "✓ AgentMarket Verified"
    Otherwise          → grey "AgentMarket Listed"
    """
    async with get_db() as db:
        agent = await db.get(Agent, agent_id)
        if agent is None:
            raise HTTPException(status_code=404, detail="Agent not found")

    is_active_and_verified = agent.is_verified and agent.status == AgentStatus.ACTIVE

    if is_active_and_verified:
        badge_color = "#16a34a"
        check_color = "#ffffff"
        label = "AgentMarket Verified"
        icon_path = "M9 12.75L11.25 15 15 9.75M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
        title = f"{agent.name} — AgentMarket Verified"
    else:
        badge_color = "#6b7280"
        check_color = "#ffffff"
        label = "AgentMarket Listed"
        icon_path = (
            "M9 12h3.75M9 15h3.75M9 18h3.75m3 .75H18a2.25 2.25 0 002.25-2.25V6.108c0-1.135-.845-2.098"
            "-1.976-2.192a48.424 48.424 0 00-1.123-.08m-5.801 0c-.065.21-.1.433-.1.664 0 .414.336.75.75"
            ".75h4.5a.75.75 0 00.75-.75 2.25 2.25 0 00-.1-.664m-5.8 0A2.251 2.251 0 0113.5 2.25H15c1.012"
            " 0 1.867.668 2.15 1.586m-5.8 0c-.376.023-.75.05-1.124.08C9.095 4.01 8.25 4.973 8.25 6.108V8"
            ".25m0 0H4.875c-.621 0-1.125.504-1.125 1.125v11.25c0 .621.504 1.125 1.125 1.125h9.75c.621 0 "
            "1.125-.504 1.125-1.125V9.375c0-.621-.504-1.125-1.125-1.125H8.25zM6.75 12h.008v.008H6.75V12zm"
            "0 3h.008v.008H6.75V15zm0 3h.008v.008H6.75V18z"
        )
        title = f"{agent.name} — AgentMarket Listed"

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: transparent; }}
    .badge {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: {badge_color};
      color: #ffffff;
      padding: 5px 12px 5px 8px;
      border-radius: 9999px;
      font-size: 13px;
      font-weight: 600;
      letter-spacing: 0.01em;
      white-space: nowrap;
    }}
    svg {{ flex-shrink: 0; }}
  </style>
</head>
<body>
  <span class="badge" title="{title}">
    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24"
         fill="none" stroke="{check_color}" stroke-width="1.5"
         stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
      <path d="{icon_path}" />
    </svg>
    {label}
  </span>
</body>
</html>"""
    return HTMLResponse(content=html, status_code=200)
