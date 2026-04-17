from celery import Celery
from ..config import settings

celery_app = Celery(
    "agentmarket",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["backend.workers.task_worker"],
)
celery_app.conf.task_serializer = "json"
celery_app.conf.result_serializer = "json"
celery_app.conf.accept_content = ["json"]
celery_app.conf.task_track_started = True
celery_app.conf.task_acks_late = True
celery_app.conf.worker_prefetch_multiplier = 1
