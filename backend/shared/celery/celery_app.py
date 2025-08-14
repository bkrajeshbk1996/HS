"""
Celery application for background jobs (reports, notifications, sync)
"""
import os
from celery import Celery

broker_url = os.getenv("CELERY_BROKER_URL", os.getenv("REDIS_URL", "redis://localhost:6379/1"))
result_backend = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/2")

celery_app = Celery(
    "newust",
    broker=broker_url,
    backend=result_backend,
    include=[
        "tasks.reports",
        "tasks.notifications",
        "tasks.integrations",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone=os.getenv("CELERY_TIMEZONE", "UTC"),
    enable_utc=os.getenv("CELERY_ENABLE_UTC", "true").lower() == "true",
)


