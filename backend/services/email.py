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

    async with httpx.AsyncClient() as client:
        try:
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
                import sys
                print(
                    f"[email] Resend returned {response.status_code}: {response.text}",
                    file=sys.stderr,
                )
        except Exception as exc:
            import sys
            print(f"[email] Failed to send via Resend: {exc}", file=sys.stderr)
