"""
ai-interview-coach/backend/app/schemas/interview.py
Pydantic schemas for interview sessions, questions, answers, and evaluations.
"""
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


# ── Question ─────────────────────────────────────────────────────────────────

class QuestionBase(BaseModel):
    interview_type: str
    category: str
    difficulty: str = "medium"
    company: Optional[str] = None
    role: Optional[str] = None
    text: str
    ideal_answer: Optional[str] = None
    tags: Optional[List[str]] = None
    follow_up_questions: Optional[List[str]] = None
    starter_code: Optional[str] = None
    test_cases: Optional[List[Dict[str, Any]]] = None
    time_complexity: Optional[str] = None
    space_complexity: Optional[str] = None


class QuestionCreate(QuestionBase):
    pass


class QuestionResponse(QuestionBase):
    id: uuid.UUID
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Session ───────────────────────────────────────────────────────────────────

class SessionCreate(BaseModel):
    interview_type: str
    title: str
    company: Optional[str] = None
    role: Optional[str] = None
    difficulty: str = "medium"
    num_questions: int = Field(default=5, ge=1, le=20)


class SessionResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    interview_type: str
    title: str
    company: Optional[str] = None
    role: Optional[str] = None
    difficulty: str
    overall_score: Optional[float] = None
    total_questions: int
    answered_questions: int
    status: str
    summary: Optional[Dict[str, Any]] = None
    strengths: Optional[List[str]] = None
    weaknesses: Optional[List[str]] = None
    recommendations: Optional[List[str]] = None
    created_at: datetime
    completed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


# ── Answer & Evaluation ───────────────────────────────────────────────────────

class AnswerSubmit(BaseModel):
    session_id: uuid.UUID
    question_id: uuid.UUID
    answer_text: Optional[str] = None
    answer_code: Optional[str] = None
    language: Optional[str] = None
    time_taken_seconds: Optional[int] = None


class EvaluationScore(BaseModel):
    technical_accuracy: float = Field(..., ge=0, le=10)
    communication: float = Field(..., ge=0, le=10)
    confidence: float = Field(..., ge=0, le=10)
    problem_solving: float = Field(..., ge=0, le=10)
    clarity: float = Field(..., ge=0, le=10)
    grammar: float = Field(..., ge=0, le=10)
    completeness: float = Field(..., ge=0, le=10)
    overall: float = Field(..., ge=0, le=10)


class EvaluationResult(BaseModel):
    scores: EvaluationScore
    strengths: List[str]
    weaknesses: List[str]
    suggested_improvements: List[str]
    ideal_answer: str
    follow_up_questions: List[str]
    detailed_feedback: str


class AnswerResponse(BaseModel):
    id: uuid.UUID
    session_id: uuid.UUID
    question_id: uuid.UUID
    answer_text: Optional[str] = None
    answer_code: Optional[str] = None
    language: Optional[str] = None
    time_taken_seconds: Optional[int] = None
    evaluation: Optional[Dict[str, Any]] = None
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Analytics ─────────────────────────────────────────────────────────────────

class DashboardStats(BaseModel):
    total_sessions: int
    completed_sessions: int
    average_score: float
    total_questions_answered: int
    strongest_category: Optional[str] = None
    weakest_category: Optional[str] = None
    sessions_this_week: int
    improvement_trend: float  # % change from last week


class SkillBreakdown(BaseModel):
    category: str
    average_score: float
    total_attempts: int


class WeeklyReport(BaseModel):
    week_start: datetime
    sessions_count: int
    average_score: float
    top_skill: str
    bottom_skill: str
    recommendations: List[str]
