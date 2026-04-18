from celery import Celery
from ..config import settings

celery_app = Celery(
    "agentmarket",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["backend.workers.task_worker", "backend.workers.resandbox_worker"],
)
celery_app.conf.task_serializer = "json"
celery_app.conf.result_serializer = "json"
celery_app.conf.accept_content = ["json"]
celery_app.conf.task_track_started = True
celery_app.conf.task_acks_late = True
celery_app.conf.worker_prefetch_multiplier = 1

from celery.schedules import crontab

celery_app.conf.beat_schedule = {
    **getattr(celery_app.conf, "beat_schedule", {}),
    "resandbox-weekly": {
        "task": "backend.workers.resandbox_worker.resandbox_top_agents",
        "schedule": crontab(hour=2, minute=0, day_of_week=0),  # Sunday 02:00 UTC
    },
}
celery_app.conf.timezone = "UTC"
