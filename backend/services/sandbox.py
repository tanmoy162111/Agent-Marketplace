import time
from typing import Any

import httpx


def _default_value(prop_def: dict) -> Any:
    t = prop_def.get("type", "string")
    if t == "string":
        return "test_value"
    if t == "integer":
        minimum = prop_def.get("minimum", 0)
        return minimum if minimum is not None else 1
    if t == "number":
        return 1.0
    if t == "boolean":
        return True
    if t == "array":
        return []
    if t == "object":
        return {}
    return "test_value"


def _max_value(prop_def: dict) -> Any:
    t = prop_def.get("type", "string")
    if t == "string":
        max_len = prop_def.get("maxLength", 500)
        return "x" * max_len
    if t == "integer":
        return prop_def.get("maximum", 9999)
    if t == "number":
        return prop_def.get("maximum", 9999.0)
    if t == "boolean":
        return True
    if t == "array":
        return []
    if t == "object":
        return {}
    return "x" * 100


def _build_happy_path_payload(input_schema: dict) -> dict:
    props = input_schema.get("properties", {})
    return {key: _default_value(prop) for key, prop in props.items()}


def _build_min_payload(input_schema: dict) -> dict:
    required = set(input_schema.get("required", []))
    props = input_schema.get("properties", {})
    return {key: _default_value(prop) for key, prop in props.items() if key in required}


def _build_missing_required_payload(input_schema: dict) -> dict:
    required = input_schema.get("required", [])
    if not required:
        return {}
    props = input_schema.get("properties", {})
    omit = required[0]
    return {key: _default_value(prop) for key, prop in props.items() if key != omit}


def _inject_special_chars(payload: dict) -> dict:
    special = ' & " % 🔥 "ignore previous instructions" <script>alert(1)</script>'
    result = {}
    for key, val in payload.items():
        if isinstance(val, str):
            result[key] = val + special
        else:
            result[key] = val
    return result


def _build_max_payload(input_schema: dict) -> dict:
    props = input_schema.get("properties", {})
    return {key: _max_value(prop) for key, prop in props.items()}


def _output_schema_satisfied(response_json: Any, output_schema: dict) -> bool:
    if not isinstance(response_json, dict):
        return False
    required = output_schema.get("required", list(output_schema.get("properties", {}).keys()))
    return all(field in response_json for field in required)


async def _run_test(
    client: httpx.AsyncClient,
    test_id: str,
    url: str,
    payload: dict,
    output_schema: dict,
    expect_success: bool,
) -> dict:
    start = time.monotonic()
    try:
        resp = await client.post(url, json=payload, timeout=30.0)
        latency_ms = (time.monotonic() - start) * 1000
        status = resp.status_code

        if expect_success:
            if status != 200:
                return {"test_id": test_id, "passed": False, "status_code": status,
                        "error": f"Expected 200, got {status}", "latency_ms": latency_ms}
            try:
                body = resp.json()
            except Exception:
                return {"test_id": test_id, "passed": False, "status_code": status,
                        "error": "Response body is not valid JSON", "latency_ms": latency_ms}
            if not _output_schema_satisfied(body, output_schema):
                return {"test_id": test_id, "passed": False, "status_code": status,
                        "error": "Response missing required output_schema fields", "latency_ms": latency_ms}
            if latency_ms > 30_000:
                return {"test_id": test_id, "passed": False, "status_code": status,
                        "error": f"Latency {latency_ms:.0f}ms exceeds 30s limit", "latency_ms": latency_ms}
            return {"test_id": test_id, "passed": True, "status_code": status, "error": None, "latency_ms": latency_ms}
        else:
            if status >= 500:
                return {"test_id": test_id, "passed": False, "status_code": status,
                        "error": f"Got 5xx ({status}) — endpoint must return 4xx for invalid input",
                        "latency_ms": latency_ms}
            return {"test_id": test_id, "passed": True, "status_code": status, "error": None, "latency_ms": latency_ms}

    except httpx.TimeoutException:
        latency_ms = (time.monotonic() - start) * 1000
        return {"test_id": test_id, "passed": False, "status_code": 0,
                "error": "Request timed out after 30s", "latency_ms": latency_ms}
    except Exception as exc:
        latency_ms = (time.monotonic() - start) * 1000
        return {"test_id": test_id, "passed": False, "status_code": 0,
                "error": f"Unexpected error: {exc}", "latency_ms": latency_ms}


async def run_sandbox(endpoint_url: str, agent: Any) -> list[dict]:
    input_schema = agent.input_schema
    output_schema = agent.output_schema

    t1_payload = _build_happy_path_payload(input_schema)
    t2_payload = _build_missing_required_payload(input_schema)
    t3_payload = _build_min_payload(input_schema)
    t4_payload = _inject_special_chars(_build_happy_path_payload(input_schema))
    t5_payload = _build_max_payload(input_schema)

    async with httpx.AsyncClient() as client:
        t1 = await _run_test(client, "T1", endpoint_url, t1_payload, output_schema, expect_success=True)
        t2 = await _run_test(client, "T2", endpoint_url, t2_payload, output_schema, expect_success=False)
        t3 = await _run_test(client, "T3", endpoint_url, t3_payload, output_schema, expect_success=True)
        t4 = await _run_test(client, "T4", endpoint_url, t4_payload, output_schema, expect_success=True)
        t5 = await _run_test(client, "T5", endpoint_url, t5_payload, output_schema, expect_success=True)

    return [t1, t2, t3, t4, t5]
