"""
ai-interview-coach/backend/app/worker/celery_app.py

Celery application factory.
Broker  = Redis db 1
Backend = Redis db 2

Workers are started with:
  celery -A app.worker.celery_app.celery worker -l info
Beat scheduler:
  celery -A app.worker.celery_app.celery beat   -l info
"""
from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

celery = Celery(
    "ai_interview_coach",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.worker.tasks"],
)

celery.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,                     # re-queue on worker crash
    worker_prefetch_multiplier=1,            # fair dispatch
    result_expires=86_400,                   # clean results after 24h
    beat_schedule={
        # Run weekly report at WEEKLY_REPORT_HOUR:00 UTC every Monday
        "send-weekly-reports": {
            "task": "app.worker.tasks.send_weekly_reports_to_all_users",
            "schedule": crontab(
                hour=settings.WEEKLY_REPORT_HOUR,
                minute=0,
                day_of_week=settings.WEEKLY_REPORT_DAY,
            ),
        },
    } if settings.WEEKLY_REPORT_ENABLED else {},
)
