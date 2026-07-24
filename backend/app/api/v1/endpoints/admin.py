"""
ai-interview-coach/backend/app/api/v1/endpoints/admin.py
Admin-only endpoints: platform stats, user management, question moderation.
"""
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.v1.deps import require_admin
from app.db.base import get_db
from app.models.user import User
from app.models.interview import InterviewSession, Question
from app.schemas.user import UserResponse

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/users", response_model=List[UserResponse])
def list_users(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """List all registered users."""
    return db.query(User).offset(offset).limit(limit).all()


@router.patch("/users/{user_id}/deactivate", status_code=status.HTTP_204_NO_CONTENT)
def deactivate_user(
    user_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """Deactivate a user account."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")
    user.is_active = False
    db.commit()


@router.delete("/questions/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_question(
    question_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """Soft-delete a question from the bank."""
    q = db.query(Question).filter(Question.id == question_id).first()
    if not q:
        raise HTTPException(status_code=404, detail="Question not found.")
    q.is_active = False
    db.commit()


@router.get("/stats")
def platform_stats(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """Return high-level platform metrics."""
    return {
        "total_users": db.query(User).count(),
        "active_users": db.query(User).filter(User.is_active == True).count(),
        "total_sessions": db.query(InterviewSession).count(),
        "completed_sessions": db.query(InterviewSession).filter(
            InterviewSession.status == "completed"
        ).count(),
        "total_questions": db.query(Question).filter(Question.is_active == True).count(),
    }
