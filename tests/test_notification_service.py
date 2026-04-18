import pytest
from unittest.mock import AsyncMock, patch, MagicMock


@pytest.mark.asyncio
async def test_notify_task_submitted_dev_mode_prints(capsys):
    """When resend_api_key is empty, prints to console instead of calling API."""
    with patch("backend.services.notification.settings") as mock_settings:
        mock_settings.resend_api_key = ""
        from backend.services.notification import notify_task_submitted
        await notify_task_submitted("dev@example.com", "MyAgent", "task-123")

    captured = capsys.readouterr()
    assert "[EMAIL DEV]" in captured.out
    assert "dev@example.com" in captured.out


@pytest.mark.asyncio
async def test_notify_task_completed_dev_mode_prints(capsys):
    with patch("backend.services.notification.settings") as mock_settings:
        mock_settings.resend_api_key = ""
        from backend.services.notification import notify_task_completed
        await notify_task_completed("client@example.com", "MyAgent", "task-456")

    captured = capsys.readouterr()
    assert "[EMAIL DEV]" in captured.out


@pytest.mark.asyncio
async def test_notify_bad_review_dev_mode_prints(capsys):
    with patch("backend.services.notification.settings") as mock_settings:
        mock_settings.resend_api_key = ""
        from backend.services.notification import notify_bad_review
        await notify_bad_review("dev@example.com", "MyAgent", 2, "Not great")

    captured = capsys.readouterr()
    assert "[EMAIL DEV]" in captured.out


@pytest.mark.asyncio
async def test_notify_sends_to_resend_when_key_present():
    """When resend_api_key is set, POSTs to Resend API."""
    with (
        patch("backend.services.notification.settings") as mock_settings,
        patch("backend.services.notification.httpx.AsyncClient") as mock_client_cls,
    ):
        mock_settings.resend_api_key = "re_live_abc123"
        mock_http = AsyncMock()
        mock_http.__aenter__ = AsyncMock(return_value=mock_http)
        mock_http.__aexit__ = AsyncMock(return_value=False)
        mock_http.post = AsyncMock()
        mock_client_cls.return_value = mock_http

        from backend.services.notification import notify_agent_suspended
        await notify_agent_suspended("dev@example.com", "MyAgent", "Policy violation")

        mock_http.post.assert_awaited_once()
        call_kwargs = mock_http.post.call_args
        assert "Authorization" in call_kwargs.kwargs.get("headers", {})


@pytest.mark.asyncio
async def test_notify_agent_installed_dev_mode_prints(capsys):
    with patch("backend.services.notification.settings") as mock_settings:
        mock_settings.resend_api_key = ""
        from backend.services.notification import notify_agent_installed
        await notify_agent_installed("dev@example.com", "MyAgent", 42)

    captured = capsys.readouterr()
    assert "[EMAIL DEV]" in captured.out


@pytest.mark.asyncio
async def test_notify_agent_uninstalled_dev_mode_prints(capsys):
    with patch("backend.services.notification.settings") as mock_settings:
        mock_settings.resend_api_key = ""
        from backend.services.notification import notify_agent_uninstalled
        await notify_agent_uninstalled("dev@example.com", "MyAgent")

    captured = capsys.readouterr()
    assert "[EMAIL DEV]" in captured.out
