"""
ai-interview-coach/backend/app/api/v1/endpoints/analytics.py
Analytics and progress tracking endpoints.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user
from app.db.base import get_db
from app.models.user import User
from app.schemas.interview import DashboardStats, SkillBreakdown
from app.services.interview_service import get_dashboard_stats, get_skill_breakdown
from typing import List

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/dashboard", response_model=DashboardStats)
def dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return aggregated stats for the dashboard."""
    return get_dashboard_stats(db, current_user.id)


@router.get("/skills", response_model=List[SkillBreakdown])
def skills(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return per-category skill scores."""
    return get_skill_breakdown(db, current_user.id)
