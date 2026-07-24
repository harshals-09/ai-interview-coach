"""
ai-interview-coach/backend/app/api/v1/endpoints/interviews.py
Interview session management + answer submission endpoints.
"""
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user
from app.db.base import get_db
from app.models.user import User
from app.schemas.interview import (
    AnswerResponse, AnswerSubmit,
    QuestionCreate, QuestionResponse,
    SessionCreate, SessionResponse,
)
from app.services.interview_service import (
    complete_session, create_question, create_session,
    get_questions, get_session_by_id, get_user_sessions,
    submit_answer,
)

router = APIRouter(prefix="/interviews", tags=["Interviews"])


# ── Questions ─────────────────────────────────────────────────────────────────

@router.get("/questions", response_model=List[QuestionResponse])
def list_questions(
    interview_type: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    difficulty: Optional[str] = Query(None),
    company: Optional[str] = Query(None),
    limit: int = Query(10, ge=1, le=50),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """List questions from the bank with optional filters."""
    return get_questions(db, interview_type, category, difficulty, company, limit, offset)


@router.post("/questions", response_model=QuestionResponse, status_code=status.HTTP_201_CREATED)
def add_question(
    payload: QuestionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Add a question to the bank (admins and contributors)."""
    return create_question(db, payload.model_dump(), current_user.id)


# ── Sessions ──────────────────────────────────────────────────────────────────

@router.post("/sessions", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
def start_session(
    payload: SessionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Start a new interview session."""
    session = create_session(db, payload, current_user.id)
    return session


@router.get("/sessions", response_model=List[SessionResponse])
def list_sessions(
    status_filter: Optional[str] = Query(None, alias="status"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all sessions for the authenticated user."""
    return get_user_sessions(db, current_user.id, status_filter, limit, offset)


@router.get("/sessions/{session_id}", response_model=SessionResponse)
def get_session(
    session_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve a specific session by ID."""
    session = get_session_by_id(db, session_id, current_user.id)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found.")
    return session


@router.post("/sessions/{session_id}/complete", response_model=SessionResponse)
def finish_session(
    session_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Mark a session as completed and compute its aggregate score."""
    session = complete_session(db, session_id, current_user.id)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found.")
    return session


# ── Answer submission ─────────────────────────────────────────────────────────

@router.post("/answers", response_model=AnswerResponse, status_code=status.HTTP_201_CREATED)
def submit(
    payload: AnswerSubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Submit an answer for a question within a session.
    The AI evaluation runs synchronously and is returned in the response.
    """
    try:
        answer = submit_answer(db, payload, current_user.id)
        return answer
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
