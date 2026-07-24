"""
ai-interview-coach/backend/app/api/v1/endpoints/reports.py

Admin and user-facing report endpoints:
  POST /reports/weekly/trigger/{user_id}  — dispatch report now (admin)
  POST /reports/weekly/trigger/me         — request my own report (self)
  GET  /reports/preview/me                — preview report data (JSON)
"""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user, require_admin
from app.db.base import get_db
from app.models.user import User
from app.services.report_service import build_weekly_report_data
from app.core.logging import logger

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.post("/weekly/trigger/me", status_code=status.HTTP_202_ACCEPTED)
def trigger_my_report(
    current_user: User = Depends(get_current_user),
):
    """
    Queue a weekly report email for the authenticated user.
    Dispatches a Celery task asynchronously.
    """
    try:
        from app.worker.tasks import send_weekly_report_to_user
        task = send_weekly_report_to_user.delay(str(current_user.id))
        return {"message": "Report queued.", "task_id": task.id}
    except Exception as exc:
        logger.error(f"Failed to queue report task: {exc}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Could not queue report. Is the Celery worker running?",
        )


@router.post("/weekly/trigger/{user_id}", status_code=status.HTTP_202_ACCEPTED)
def trigger_user_report(
    user_id: UUID,
    _admin: User = Depends(require_admin),
):
    """
    Admin: manually dispatch a weekly report for any user.
    Useful for debugging or back-filling missed reports.
    """
    try:
        from app.worker.tasks import send_weekly_report_to_user
        task = send_weekly_report_to_user.delay(str(user_id))
        return {"message": "Report queued.", "task_id": task.id, "user_id": str(user_id)}
    except Exception as exc:
        logger.error(f"Admin report trigger failed: {exc}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Could not queue report. Is the Celery worker running?",
        )


@router.post("/weekly/batch", status_code=status.HTTP_202_ACCEPTED)
def trigger_batch_report(
    _admin: User = Depends(require_admin),
):
    """
    Admin: dispatch weekly reports to ALL active users right now.
    """
    try:
        from app.worker.tasks import send_weekly_reports_to_all_users
        task = send_weekly_reports_to_all_users.delay()
        return {"message": "Batch report dispatch queued.", "task_id": task.id}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=str(exc))


@router.get("/preview/me")
def preview_my_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Return the weekly report data as JSON (no email sent).
    Useful for previewing the report in the frontend dashboard.
    """
    data = build_weekly_report_data(db, current_user)
    return {
        "week_label": data.week_label,
        "sessions_this_week": data.sessions_this_week,
        "total_sessions": data.total_sessions,
        "average_score": data.average_score,
        "improvement_trend": data.improvement_trend,
        "total_questions_answered": data.total_questions_answered,
        "top_skills": [
            {"category": s.category, "score": s.score, "attempts": s.attempts, "trend": s.trend}
            for s in data.top_skills
        ],
        "weak_skills": [
            {"category": s.category, "score": s.score, "attempts": s.attempts, "trend": s.trend}
            for s in data.weak_skills
        ],
        "recommendations": data.recommendations,
        "recent_sessions": data.recent_sessions,
    }
