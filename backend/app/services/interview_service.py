"""
ai-interview-coach/backend/app/services/interview_service.py
Business logic for managing interview sessions, questions, and answers.
"""
import uuid
from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.interview import InterviewAnswer, InterviewSession, Question
from app.models.user import User
from app.schemas.interview import (
    AnswerSubmit, DashboardStats, EvaluationResult,
    SessionCreate, SessionResponse, SkillBreakdown,
)
from app.services.ai_service import evaluate_answer
from app.core.logging import logger


# ── Question bank ─────────────────────────────────────────────────────────────

def get_questions(
    db: Session,
    interview_type: Optional[str] = None,
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    company: Optional[str] = None,
    limit: int = 10,
    offset: int = 0,
) -> List[Question]:
    q = db.query(Question).filter(Question.is_active == True)
    if interview_type:
        q = q.filter(Question.interview_type == interview_type)
    if category:
        q = q.filter(Question.category == category)
    if difficulty:
        q = q.filter(Question.difficulty == difficulty)
    if company:
        q = q.filter(Question.company.ilike(f"%{company}%"))
    return q.offset(offset).limit(limit).all()


def get_question_by_id(db: Session, question_id: UUID) -> Optional[Question]:
    return db.query(Question).filter(Question.id == question_id).first()


def create_question(db: Session, data: dict, created_by: UUID) -> Question:
    q = Question(**data, created_by=created_by)
    db.add(q)
    db.commit()
    db.refresh(q)
    return q


# ── Session management ────────────────────────────────────────────────────────

def create_session(db: Session, payload: SessionCreate, user_id: UUID) -> InterviewSession:
    # Pull questions for this session
    questions = get_questions(
        db,
        interview_type=payload.interview_type,
        difficulty=payload.difficulty,
        company=payload.company,
        limit=payload.num_questions,
    )
    session = InterviewSession(
        user_id=user_id,
        interview_type=payload.interview_type,
        title=payload.title,
        company=payload.company,
        role=payload.role,
        difficulty=payload.difficulty,
        total_questions=len(questions),
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    logger.info(f"Created session {session.id} for user {user_id}")
    return session


def get_user_sessions(
    db: Session,
    user_id: UUID,
    status: Optional[str] = None,
    limit: int = 20,
    offset: int = 0,
) -> List[InterviewSession]:
    q = db.query(InterviewSession).filter(InterviewSession.user_id == user_id)
    if status:
        q = q.filter(InterviewSession.status == status)
    return q.order_by(InterviewSession.created_at.desc()).offset(offset).limit(limit).all()


def get_session_by_id(db: Session, session_id: UUID, user_id: UUID) -> Optional[InterviewSession]:
    return (
        db.query(InterviewSession)
        .filter(InterviewSession.id == session_id, InterviewSession.user_id == user_id)
        .first()
    )


def complete_session(db: Session, session_id: UUID, user_id: UUID) -> Optional[InterviewSession]:
    session = get_session_by_id(db, session_id, user_id)
    if not session:
        return None

    # Compute aggregate score from answers
    answers = (
        db.query(InterviewAnswer)
        .filter(InterviewAnswer.session_id == session_id)
        .all()
    )
    scores = [
        a.evaluation["scores"]["overall"]
        for a in answers
        if a.evaluation and "scores" in a.evaluation
    ]
    session.overall_score = sum(scores) / len(scores) if scores else None
    session.answered_questions = len(answers)
    session.status = "completed"
    session.completed_at = datetime.now(timezone.utc)

    # Aggregate strengths / weaknesses from all answer evaluations
    all_strengths, all_weaknesses, all_recommendations = [], [], []
    for a in answers:
        if a.evaluation:
            all_strengths.extend(a.evaluation.get("strengths", []))
            all_weaknesses.extend(a.evaluation.get("weaknesses", []))
            all_recommendations.extend(a.evaluation.get("suggested_improvements", []))

    session.strengths = list(dict.fromkeys(all_strengths))[:5]
    session.weaknesses = list(dict.fromkeys(all_weaknesses))[:5]
    session.recommendations = list(dict.fromkeys(all_recommendations))[:5]
    session.summary = {
        "total_answers": len(answers),
        "average_score": session.overall_score,
        "duration_minutes": None,
    }
    db.commit()
    db.refresh(session)
    return session


# ── Answer submission & evaluation ────────────────────────────────────────────

def submit_answer(
    db: Session,
    payload: AnswerSubmit,
    user_id: UUID,
) -> InterviewAnswer:
    question = get_question_by_id(db, payload.question_id)
    if not question:
        raise ValueError("Question not found")

    answer_text = payload.answer_text or payload.answer_code or ""
    evaluation: EvaluationResult = evaluate_answer(
        question=question.text,
        answer=answer_text,
        interview_type=question.interview_type,
        difficulty=question.difficulty,
    )

    answer = InterviewAnswer(
        session_id=payload.session_id,
        question_id=payload.question_id,
        user_id=user_id,
        answer_text=payload.answer_text,
        answer_code=payload.answer_code,
        language=payload.language,
        time_taken_seconds=payload.time_taken_seconds,
        evaluation=evaluation.model_dump(),
    )
    db.add(answer)

    # Update answered count on session
    session = (
        db.query(InterviewSession)
        .filter(InterviewSession.id == payload.session_id, InterviewSession.user_id == user_id)
        .first()
    )
    if session:
        session.answered_questions = (session.answered_questions or 0) + 1

    db.commit()
    db.refresh(answer)
    logger.info(f"Answer submitted for question {payload.question_id} in session {payload.session_id}")
    return answer


# ── Analytics ─────────────────────────────────────────────────────────────────

def get_dashboard_stats(db: Session, user_id: UUID) -> DashboardStats:
    all_sessions = db.query(InterviewSession).filter(InterviewSession.user_id == user_id).all()
    completed = [s for s in all_sessions if s.status == "completed"]
    scores = [s.overall_score for s in completed if s.overall_score is not None]

    from datetime import timedelta
    week_ago = datetime.now(timezone.utc) - timedelta(days=7)
    two_weeks_ago = datetime.now(timezone.utc) - timedelta(days=14)

    this_week = [s for s in completed if s.completed_at and s.completed_at >= week_ago]
    last_week = [s for s in completed if s.completed_at and two_weeks_ago <= s.completed_at < week_ago]

    this_avg = sum(s.overall_score for s in this_week if s.overall_score) / max(len(this_week), 1)
    last_avg = sum(s.overall_score for s in last_week if s.overall_score) / max(len(last_week), 1)
    trend = ((this_avg - last_avg) / max(last_avg, 1)) * 100 if last_avg else 0.0

    total_answered = sum(s.answered_questions for s in all_sessions)

    return DashboardStats(
        total_sessions=len(all_sessions),
        completed_sessions=len(completed),
        average_score=round(sum(scores) / len(scores), 2) if scores else 0.0,
        total_questions_answered=total_answered,
        sessions_this_week=len(this_week),
        improvement_trend=round(trend, 2),
    )


def get_skill_breakdown(db: Session, user_id: UUID) -> List[SkillBreakdown]:
    answers = (
        db.query(InterviewAnswer)
        .filter(InterviewAnswer.user_id == user_id)
        .all()
    )
    category_scores: dict[str, list[float]] = {}
    for a in answers:
        if not a.evaluation:
            continue
        q = get_question_by_id(db, a.question_id)
        if not q:
            continue
        overall = a.evaluation.get("scores", {}).get("overall", 0)
        category_scores.setdefault(q.category, []).append(overall)

    return [
        SkillBreakdown(
            category=cat,
            average_score=round(sum(s) / len(s), 2),
            total_attempts=len(s),
        )
        for cat, s in category_scores.items()
    ]
