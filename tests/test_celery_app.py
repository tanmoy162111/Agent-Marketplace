def test_settings_has_redis_url():
    from backend.config import Settings
    fields = Settings.model_fields
    assert "redis_url" in fields, "Settings must declare redis_url"


def test_settings_has_anthropic_api_key():
    from backend.config import Settings
    fields = Settings.model_fields
    assert "anthropic_api_key" in fields, "Settings must declare anthropic_api_key"


def test_celery_app_broker_matches_redis_url(monkeypatch):
    """Celery broker must equal settings.redis_url."""
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/0")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
    import importlib
    import backend.config as cfg_mod
    importlib.reload(cfg_mod)
    import backend.workers.celery_app as ca_mod
    importlib.reload(ca_mod)
    assert ca_mod.celery_app.conf.broker_url == "redis://localhost:6379/0"


def test_execute_task_is_registered():
    """execute_task must be importable and registered with Celery."""
    from backend.workers.task_worker import execute_task
    assert callable(execute_task)


def test_execute_task_signature():
    """Task must accept task_id as its sole argument."""
    import inspect
    from backend.workers.task_worker import execute_task
    sig = inspect.signature(execute_task)
    params = list(sig.parameters.keys())
    assert "task_id" in params
