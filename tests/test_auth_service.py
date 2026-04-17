import pytest


def test_disposable_email_blocked():
    from backend.services.auth import is_disposable_email
    assert is_disposable_email("user@mailinator.com") is True


def test_disposable_email_case_insensitive():
    from backend.services.auth import is_disposable_email
    assert is_disposable_email("user@MAILINATOR.COM") is True


def test_legitimate_email_allowed():
    from backend.services.auth import is_disposable_email
    assert is_disposable_email("user@gmail.com") is False
    assert is_disposable_email("dev@company.io") is False


def test_disposable_email_tempmail():
    from backend.services.auth import is_disposable_email
    assert is_disposable_email("temp@tempmail.com") is True


@pytest.mark.asyncio
async def test_verify_token_invalid_raises_401(httpx_mock):
    from backend.services.auth import verify_supabase_token
    from fastapi import HTTPException
    httpx_mock.add_response(status_code=401)
    with pytest.raises(HTTPException) as exc_info:
        await verify_supabase_token("bad-token")
    assert exc_info.value.status_code == 401
