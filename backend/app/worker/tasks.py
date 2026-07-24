"""
ai-interview-coach/backend/app/worker/tasks.py

Celery tasks:
  send_weekly_report_to_user(user_id)         — per-user report
  send_weekly_reports_to_all_users()          — scheduled batch
  send_welcome_email(user_id)                 — triggered on registration
"""
import uuid
from datetime import datetime, timezone

from app.worker.celery_app import celery
from app.core.logging import logger


# ── Per-user weekly report ────────────────────────────────────────────────────

@celery.task(
    name="app.worker.tasks.send_weekly_report_to_user",
    bind=True,
    max_retries=3,
    default_retry_delay=300,   # 5 min backoff
    acks_late=True,
)
def send_weekly_report_to_user(self, user_id: str) -> dict:
    """
    Build and email the weekly progress report for a single user.
    Retries up to 3× on failure (e.g. transient SMTP error).
    """
    from app.db.base import SessionLocal
    from app.models.user import User
    from app.services.report_service import build_weekly_report_data
    from app.utils.email_renderer import render_weekly_report
    from app.utils.email_sender import send_email

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == uuid.UUID(user_id)).first()
        if not user or not user.is_active:
            logger.info(f"Weekly report skipped — user {user_id} not found or inactive.")
            return {"skipped": True, "reason": "user_not_found"}

        # Build report data
        report_data = build_weekly_report_data(db, user)

        # Render HTML + plain text
        html, text = render_weekly_report(report_data)

        subject = (
            f"Your Weekly Progress Report — {report_data.week_label} 📊"
        )

        success = send_email(
            to_email=user.email,
            to_name=user.full_name,
            subject=subject,
            html_body=html,
            text_body=text,
        )

        result = {
            "user_id": user_id,
            "email": user.email,
            "sent": success,
            "week": report_data.week_label,
            "sessions_this_week": report_data.sessions_this_week,
            "avg_score": report_data.average_score,
        }
        logger.info(f"Weekly report {'sent' if success else 'FAILED'}: {user.email}")
        return result

    except Exception as exc:
        logger.error(f"Weekly report task error for {user_id}: {exc}")
        raise self.retry(exc=exc)
    finally:
        db.close()


# ── Batch scheduler task ──────────────────────────────────────────────────────

@celery.task(name="app.worker.tasks.send_weekly_reports_to_all_users")
def send_weekly_reports_to_all_users() -> dict:
    """
    Dispatched by Celery Beat every Monday at 08:00 UTC.
    Fans out individual send_weekly_report_to_user tasks.
    """
    from app.db.base import SessionLocal
    from app.models.user import User

    db = SessionLocal()
    try:
        active_users = (
            db.query(User)
            .filter(User.is_active == True)
            .all()
        )

        dispatched = 0
        skipped = 0
        for user in active_users:
            # Fan-out — each user report runs independently
            send_weekly_report_to_user.delay(str(user.id))
            dispatched += 1

        logger.info(
            f"Weekly report batch dispatched: {dispatched} tasks, {skipped} skipped."
        )
        return {"dispatched": dispatched, "skipped": skipped}
    finally:
        db.close()


# ── Welcome email ─────────────────────────────────────────────────────────────

@celery.task(
    name="app.worker.tasks.send_welcome_email",
    bind=True,
    max_retries=2,
    default_retry_delay=60,
)
def send_welcome_email(self, user_id: str) -> dict:
    """Sends the welcome email immediately after registration."""
    from app.db.base import SessionLocal
    from app.models.user import User
    from app.core.config import settings
    from app.utils.email_renderer import render_welcome
    from app.utils.email_sender import send_email

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == uuid.UUID(user_id)).first()
        if not user:
            return {"skipped": True}

        login_url = f"{settings.FRONTEND_URL}/login"
        html, text = render_welcome(user.full_name, login_url, settings.FRONTEND_URL)

        success = send_email(
            to_email=user.email,
            to_name=user.full_name,
            subject=f"Welcome to AI Interview Coach, {user.full_name.split()[0]}! 🎯",
            html_body=html,
            text_body=text,
        )
        return {"user_id": user_id, "sent": success}
    except Exception as exc:
        raise self.retry(exc=exc)
    finally:
        db.close()
