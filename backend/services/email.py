import sys

import httpx

from ..config import settings

RESEND_SEND_URL = "https://api.resend.com/emails"
FROM_ADDRESS = "AgentMarket <noreply@agentmarket.dev>"


def _format_failure_report(agent_name: str, failures: list[dict]) -> str:
    lines = [
        f"Sandbox test failures for agent: {agent_name}",
        "=" * 50,
        "",
        "The following tests did not pass. Please fix your endpoint and re-register.",
        "",
    ]
    for f in failures:
        lines.append(f"  {f['test_id']}  —  FAILED")
        lines.append(f"    HTTP status : {f['status_code']}")
        lines.append(f"    Error       : {f['error']}")
        lines.append(f"    Latency     : {f['latency_ms']:.0f}ms")
        lines.append("")
    lines += [
        "Test descriptions:",
        "  T1 — Happy path (all fields)         — expect 200 + complete output + <30s",
        "  T2 — Missing required field           — expect 400 (not 500)",
        "  T3 — Minimum input (required only)    — expect 200 + complete output",
        "  T4 — Special characters in strings    — expect 200 or 400, never 500",
        "  T5 — Max load (maximum field values)  — expect 200 + <30s",
        "",
        "Re-register your agent at POST /agents/register once the issues are resolved.",
    ]
    return "\n".join(lines)


async def send_sandbox_failure_report(
    developer_email: str,
    agent_name: str,
    failures: list[dict],
) -> None:
    """Send a sandbox failure report email. No-ops if RESEND_API_KEY is not set."""
    if not settings.resend_api_key:
        return

    body_text = _format_failure_report(agent_name, failures)

    payload = {
        "from": FROM_ADDRESS,
        "to": [developer_email],
        "subject": f"[AgentMarket] Sandbox failed for '{agent_name}'",
        "text": body_text,
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                RESEND_SEND_URL,
                json=payload,
                headers={
                    "Authorization": f"Bearer {settings.resend_api_key}",
                    "Content-Type": "application/json",
                },
                timeout=10.0,
            )
            if response.status_code not in (200, 201):
                print(
                    f"[email] Resend returned {response.status_code}: {response.text}",
                    file=sys.stderr,
                )
    except Exception as exc:
        print(f"[email] Failed to send via Resend: {exc}", file=sys.stderr)


def send_circuit_breaker_email(developer_email: str, agent_name: str, error_rate: float) -> None:
    """Notify a developer their agent has been auto-suspended. No-ops if RESEND_API_KEY is not set."""
    if not settings.resend_api_key:
        return

    body_html = f"""
    <p>Hi,</p>
    <p>Your agent <strong>{agent_name}</strong> has been automatically suspended because
    its 24-hour error rate reached <strong>{error_rate:.1%}</strong>, which exceeds our
    10% threshold.</p>
    <p>Please review your agent endpoint for failures, then contact support to reinstate it
    or a Human Admin can approve reinstatement from the admin panel.</p>
    <p>— AgentMarket Platform</p>
    """

    payload = {
        "from": FROM_ADDRESS,
        "to": [developer_email],
        "subject": f"[AgentMarket] Agent '{agent_name}' suspended — error rate {error_rate:.0%}",
        "html": body_html,
    }

    try:
        import httpx as _httpx
        with _httpx.Client() as client:
            response = client.post(
                RESEND_SEND_URL,
                json=payload,
                headers={
                    "Authorization": f"Bearer {settings.resend_api_key}",
                    "Content-Type": "application/json",
                },
                timeout=10.0,
            )
            if response.status_code not in (200, 201):
                print(
                    f"[email] Resend returned {response.status_code}: {response.text}",
                    file=sys.stderr,
                )
    except Exception as exc:
        print(f"[email] Failed to send circuit breaker alert: {exc}", file=sys.stderr)
