import pytest
import respx
import httpx


SIMPLE_INPUT_SCHEMA = {
    "required": ["topic"],
    "properties": {
        "topic": {"type": "string"},
        "length": {"type": "integer", "maximum": 5000},
    },
}

SIMPLE_OUTPUT_SCHEMA = {
    "required": ["content"],
    "properties": {"content": {"type": "string"}},
}


def make_agent(input_schema=None, output_schema=None):
    from types import SimpleNamespace
    a = SimpleNamespace()
    a.input_schema = input_schema or SIMPLE_INPUT_SCHEMA
    a.output_schema = output_schema or SIMPLE_OUTPUT_SCHEMA
    return a


def test_build_happy_path_payload_includes_required():
    from backend.services.sandbox import _build_happy_path_payload
    payload = _build_happy_path_payload(SIMPLE_INPUT_SCHEMA)
    assert "topic" in payload


def test_build_happy_path_payload_includes_optional():
    from backend.services.sandbox import _build_happy_path_payload
    payload = _build_happy_path_payload(SIMPLE_INPUT_SCHEMA)
    assert "length" in payload


def test_build_min_payload_required_only():
    from backend.services.sandbox import _build_min_payload
    payload = _build_min_payload(SIMPLE_INPUT_SCHEMA)
    assert "topic" in payload
    assert "length" not in payload


def test_inject_special_chars_into_strings():
    from backend.services.sandbox import _inject_special_chars
    payload = _inject_special_chars({"topic": "hello", "count": 5})
    assert "&" in payload["topic"] or "🔥" in payload["topic"]
    assert payload["count"] == 5  # non-string fields left alone


def test_build_max_payload_uses_max_for_integers():
    from backend.services.sandbox import _build_max_payload
    payload = _build_max_payload(SIMPLE_INPUT_SCHEMA)
    assert payload["length"] == 5000


@pytest.mark.asyncio
@respx.mock
async def test_run_sandbox_all_pass():
    from backend.services.sandbox import run_sandbox

    url = "https://agent.example.com/run"
    agent = make_agent()

    respx.post(url).mock(
        return_value=httpx.Response(200, json={"content": "great blog post"})
    )

    results = await run_sandbox(url, agent)
    assert len(results) == 5
    assert all(r["passed"] for r in results)


@pytest.mark.asyncio
@respx.mock
async def test_run_sandbox_t2_fail_on_500():
    from backend.services.sandbox import run_sandbox

    url = "https://agent.example.com/run"
    agent = make_agent()

    call_count = 0

    def side_effect(request):
        nonlocal call_count
        call_count += 1
        if call_count == 2:
            return httpx.Response(500, json={"error": "server error"})
        return httpx.Response(200, json={"content": "ok"})

    respx.post(url).mock(side_effect=side_effect)

    results = await run_sandbox(url, agent)
    t2 = next(r for r in results if r["test_id"] == "T2")
    assert t2["passed"] is False
    assert "500" in t2["error"]


@pytest.mark.asyncio
@respx.mock
async def test_run_sandbox_returns_latency():
    from backend.services.sandbox import run_sandbox

    url = "https://agent.example.com/run"
    agent = make_agent()

    respx.post(url).mock(
        return_value=httpx.Response(200, json={"content": "ok"})
    )

    results = await run_sandbox(url, agent)
    for r in results:
        assert "latency_ms" in r
        assert r["latency_ms"] >= 0
