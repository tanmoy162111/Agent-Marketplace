from __future__ import annotations

import httpx

from ..config import settings

RESEND_URL = "https://api.resend.com/emails"
FROM_EMAIL = "noreply@agentmarket.io"


async def _send(to: str, subject: str, text: str) -> None:
    """Send email via Resend. Falls back to console print when API key is absent."""
    if not settings.resend_api_key:
        print(f"[EMAIL DEV] To: {to} | Subject: {subject}\n{text}")
        return
    async with httpx.AsyncClient() as client:
        await client.post(
            RESEND_URL,
            headers={"Authorization": f"Bearer {settings.resend_api_key}"},
            json={"from": FROM_EMAIL, "to": [to], "subject": subject, "text": text},
        )


async def notify_task_submitted(developer_email: str, agent_name: str, task_id: str) -> None:
    """Notify developer that a client has submitted a new task to their agent."""
    await _send(
        developer_email,
        f"New task for {agent_name}",
        f"Task ID: {task_id}\nA client has submitted a task to your agent.",
    )


async def notify_task_completed(client_email: str, agent_name: str, task_id: str) -> None:
    """Notify client that their task result is ready."""
    await _send(
        client_email,
        "Your task is complete",
        f"Agent: {agent_name}\nTask ID: {task_id}\nYour result is ready.",
    )


async def notify_bad_review(
    developer_email: str, agent_name: str, rating: int, comment: str
) -> None:
    """Notify developer of a low-rating review."""
    await _send(
        developer_email,
        f"New {rating}-star review on {agent_name}",
        f"Rating: {rating}/5\nComment: {comment or 'No comment'}",
    )


async def notify_agent_suspended(
    developer_email: str, agent_name: str, reason: str
) -> None:
    """Notify developer their agent has been suspended."""
    await _send(
        developer_email,
        f"Your agent {agent_name} has been suspended",
        f"Reason: {reason}\nLog in to appeal.",
    )


async def notify_agent_installed(
    developer_email: str, agent_name: str, install_count: int
) -> None:
    """Notify developer of a new installation."""
    await _send(
        developer_email,
        f"{agent_name} was installed",
        f"Total installs: {install_count}",
    )


async def notify_agent_uninstalled(developer_email: str, agent_name: str) -> None:
    """Notify developer their agent was uninstalled."""
    await _send(
        developer_email,
        f"{agent_name} was uninstalled",
        "A client has removed your agent from their workspace.",
    )
