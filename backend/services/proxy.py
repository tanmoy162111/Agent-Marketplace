import html
import json
import re
from typing import Any

import httpx
from fastapi import HTTPException

_HTML_TAG_RE = re.compile(r"<[^>]+>")
_INJECTION_PATTERNS = [
    re.compile(r"ignore\s+previous\s+instructions", re.IGNORECASE),
    re.compile(r"DROP\s+TABLE", re.IGNORECASE),
    re.compile(r"SELECT\s+\*", re.IGNORECASE),
    re.compile(r"INSERT\s+INTO", re.IGNORECASE),
    re.compile(r"DELETE\s+FROM", re.IGNORECASE),
    re.compile(r"UPDATE\s+\w+\s+SET", re.IGNORECASE),
    re.compile(r"UNION\s+SELECT", re.IGNORECASE),
    re.compile(r"\bEXEC(?:UTE)?\b", re.IGNORECASE),
    re.compile(r"javascript:", re.IGNORECASE),
]

_EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")
_PHONE_RE = re.compile(r"\b\d{3}[-.\s]\d{3}[-.\s]\d{4}\b")
_SSN_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
_SCRIPT_RE = re.compile(r"<script[\s\S]*?>", re.IGNORECASE)

_MAX_PAYLOAD_BYTES = 1024 * 1024  # 1 MB

# Prompt injection patterns (used in strict mode for string sanitisation)
_PROMPT_INJECTION_PATTERNS = re.compile(
    r"(ignore\s+(all\s+)?(previous|prior)\s+instructions"
    r"|forget\s+(all\s+)?prior\s+context"
    r"|you\s+are\s+now\s+\w+"
    r"|system\s*:\s*)",
    re.IGNORECASE,
)

# SQL token patterns for string sanitisation
_SQL_TOKENS_RE = re.compile(
    r"(--|;|\b(DROP|INSERT|UPDATE|DELETE|SELECT|UNION|EXEC|CAST|CONVERT)\b)",
    re.IGNORECASE,
)


def _sanitise_string(value: str) -> str:
    value = _HTML_TAG_RE.sub("", value)
    for pattern in _INJECTION_PATTERNS:
        value = pattern.sub("", value)
    return value


def sanitise_input(payload, strict: bool = False):
    """Sanitise input.

    When called with a str: strips HTML tags, SQL tokens, and (if strict=True)
    raises ValueError on prompt injection patterns.

    When called with a dict: existing behaviour — validates size and recursively
    sanitises string values.
    """
    if isinstance(payload, str):
        # String path
        value = html.unescape(payload)
        value = _HTML_TAG_RE.sub("", value)
        value = _SQL_TOKENS_RE.sub("", value)
        for pattern in _INJECTION_PATTERNS:
            value = pattern.sub("", value)
        if strict and _PROMPT_INJECTION_PATTERNS.search(value):
            raise ValueError("Prompt injection detected in input.")
        # Also check against original payload for injection patterns that may
        # have been obscured by the stripping above (belt-and-suspenders).
        if strict and _PROMPT_INJECTION_PATTERNS.search(payload):
            raise ValueError("Prompt injection detected in input.")
        return value

    # Dict path (existing behaviour — unchanged)
    raw = json.dumps(payload, ensure_ascii=False)
    if len(raw.encode("utf-8")) > _MAX_PAYLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Payload too large (max 1 MB).")

    result = {}
    for key, value in payload.items():
        if isinstance(value, str):
            result[key] = _sanitise_string(value)
        elif isinstance(value, dict):
            result[key] = sanitise_input(value)
        elif isinstance(value, list):
            result[key] = [_sanitise_string(v) if isinstance(v, str) else v for v in value]
        else:
            result[key] = value
    return result


async def validate_payload_size(payload: str, max_bytes: int = 1_048_576) -> None:
    """Raise HTTP 413 if payload exceeds max_bytes (default 1 MB)."""
    if len(payload.encode("utf-8")) > max_bytes:
        raise HTTPException(status_code=413, detail="Payload too large (max 1 MB).")


def _stringify(obj: Any) -> str:
    if isinstance(obj, str):
        return obj
    return json.dumps(obj, ensure_ascii=False)


def scan_output(response_body):
    """Scan output for PII and XSS.

    When called with a str: returns a dict:
        {"pii_detected": bool, "pii_types": list[str], "xss_detected": bool}

    When called with a non-str (dict/other): existing behaviour — raises
    HTTPException on PII or XSS.
    """
    if isinstance(response_body, str):
        text = response_body
        pii_types = []
        if _EMAIL_RE.search(text):
            pii_types.append("email")
        if _PHONE_RE.search(text):
            pii_types.append("phone")
        if _SSN_RE.search(text):
            pii_types.append("ssn")
        xss_detected = bool(_SCRIPT_RE.search(text))
        return {
            "pii_detected": len(pii_types) > 0,
            "pii_types": pii_types,
            "xss_detected": xss_detected,
        }

    # Non-str path (existing behaviour — unchanged)
    text = _stringify(response_body)

    if _EMAIL_RE.search(text):
        raise HTTPException(status_code=502, detail="Response contains email address (PII)")
    if _PHONE_RE.search(text):
        raise HTTPException(status_code=502, detail="Response contains phone number (PII)")
    if _SSN_RE.search(text):
        raise HTTPException(status_code=502, detail="Response contains SSN pattern (PII)")
    if _SCRIPT_RE.search(text):
        raise HTTPException(status_code=502, detail="Response contains <script> tag")


async def forward_to_agent(url: str, payload: dict, timeout: int = 30) -> Any:
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, timeout=float(timeout))
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail=f"Agent endpoint timed out after {timeout}s")
    except httpx.RequestError as exc:
        raise HTTPException(status_code=502, detail=f"Failed to reach agent endpoint: {exc}")

    if response.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail=f"Agent endpoint returned HTTP {response.status_code}",
        )

    try:
        return response.json()
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=502, detail="Agent endpoint returned non-JSON response")


async def run_proxy(url: str, payload: dict, timeout: int = 30) -> Any:
    clean_payload = sanitise_input(payload)
    response_body = await forward_to_agent(url, clean_payload, timeout=timeout)
    scan_output(response_body)
    return response_body


# ── Sync wrapper for Celery workers ──────────────────────────────────────────

def proxy_request_sync(agent_id, payload: dict, db) -> dict:
    """
    Synchronous version of run_proxy for use inside Celery tasks.
    Fetches agent from DB, decrypts endpoint, applies input sanitisation,
    forwards payload, scans output, returns output dict.
    Raises on non-2xx, JSON parse failure, or PII in output.
    """
    from sqlalchemy import select as _select
    from ..models.agent import Agent as _Agent
    from ..services.encryption import decrypt_url as _decrypt_url

    agent = db.execute(
        _select(_Agent).where(_Agent.id == agent_id)
    ).scalar_one()

    endpoint_url = _decrypt_url(agent.endpoint_url_encrypted)
    clean_payload = sanitise_input(payload)

    response = httpx.post(
        endpoint_url,
        json=clean_payload,
        timeout=float(agent.max_latency_seconds),
        headers={"Content-Type": "application/json"},
    )
    response.raise_for_status()
    output = response.json()
    scan_output(output)
    return output
