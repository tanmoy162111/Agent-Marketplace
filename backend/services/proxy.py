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
_SCRIPT_RE = re.compile(r"<script[\s/>]", re.IGNORECASE)

_MAX_PAYLOAD_BYTES = 1024 * 1024  # 1 MB


def _sanitise_string(value: str) -> str:
    value = _HTML_TAG_RE.sub("", value)
    for pattern in _INJECTION_PATTERNS:
        value = pattern.sub("", value)
    return value


def sanitise_input(payload: dict) -> dict:
    raw = json.dumps(payload, ensure_ascii=False)
    if len(raw.encode("utf-8")) > _MAX_PAYLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Payload exceeds 1MB limit")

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


def _stringify(obj: Any) -> str:
    if isinstance(obj, str):
        return obj
    return json.dumps(obj, ensure_ascii=False)


def scan_output(response_body: Any) -> None:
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
