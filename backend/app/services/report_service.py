"""
ai-interview-coach/backend/app/services/report_service.py

Aggregates a user's weekly performance data into a WeeklyReportData object
ready for email rendering.  All DB queries are read-only.
"""
from datetime import datetime, timedelta, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.logging import logger
from app.models.interview import InterviewAnswer, InterviewSession, Question
from app.models.user import User
from app.utils.email_renderer import SkillRow, WeeklyReportData


def build_weekly_report_data(
    db: Session,
    user: User,
    week_offset: int = 0,    # 0 = current week, -1 = last week, etc.
) -> WeeklyReportData:
    """
    Pull all data needed for the weekly report email.

    week_offset lets us back-fill missed reports:
      0 = the 7 days ending today
     -1 = the 7 days before that
    """
    now = datetime.now(timezone.utc)
    week_end   = now + timedelta(weeks=week_offset + 1)
    week_start = week_end - timedelta(days=7)
    prev_start = week_start - timedelta(days=7)

    # ── All completed sessions ────────────────────────────────────────────────
    all_sessions = (
        db.query(InterviewSession)
        .filter(
            InterviewSession.user_id == user.id,
            InterviewSession.status == "completed",
        )
        .all()
    )

    this_week = [
        s for s in all_sessions
        if s.completed_at and week_start <= s.completed_at < week_end
    ]
    prev_week = [
        s for s in all_sessions
        if s.completed_at and prev_start <= s.completed_at < week_start
    ]

    # ── Scores ────────────────────────────────────────────────────────────────
    def avg_score(sessions: list) -> float:
        scores = [s.overall_score for s in sessions if s.overall_score is not None]
        return round(sum(scores) / len(scores), 2) if scores else 0.0

    this_avg = avg_score(this_week)
    prev_avg = avg_score(prev_week)
    trend = round(((this_avg - prev_avg) / max(prev_avg, 0.01)) * 100, 1) if prev_avg else 0.0

    # ── Per-category breakdown ────────────────────────────────────────────────
    answers = (
        db.query(InterviewAnswer)
        .filter(InterviewAnswer.user_id == user.id)
        .all()
    )

    # Build {category: [scores]} from all-time answers
    cat_scores: dict[str, list[float]] = {}
    for a in answers:
        if not a.evaluation:
            continue
        q = db.query(Question).filter(Question.id == a.question_id).first()
        if not q:
            continue
        overall = a.evaluation.get("scores", {}).get("overall", 0.0)
        cat_scores.setdefault(q.category, []).append(float(overall))

    # Previous week category scores for trend calculation
    prev_answers = (
        db.query(InterviewAnswer)
        .join(InterviewSession, InterviewAnswer.session_id == InterviewSession.id)
        .filter(
            InterviewAnswer.user_id == user.id,
            InterviewSession.completed_at >= prev_start,
            InterviewSession.completed_at < week_start,
        )
        .all()
    )
    prev_cat: dict[str, list[float]] = {}
    for a in prev_answers:
        if not a.evaluation:
            continue
        q = db.query(Question).filter(Question.id == a.question_id).first()
        if not q:
            continue
        overall = a.evaluation.get("scores", {}).get("overall", 0.0)
        prev_cat.setdefault(q.category, []).append(float(overall))

    def avg(lst: list[float]) -> float:
        return round(sum(lst) / len(lst), 2) if lst else 0.0

    skill_rows: list[SkillRow] = [
        SkillRow(
            category=cat,
            score=avg(scores),
            attempts=len(scores),
            trend=round(
                (avg(scores) - avg(prev_cat.get(cat, [avg(scores)]))) * 10, 1
            ),
        )
        for cat, scores in cat_scores.items()
    ]
    skill_rows.sort(key=lambda r: r.score, reverse=True)

    top_skills  = [r for r in skill_rows if r.score >= 6][:4]
    weak_skills = sorted([r for r in skill_rows if r.score < 6], key=lambda r: r.score)[:4]

    # ── Recommendations ───────────────────────────────────────────────────────
    recommendations: list[str] = []
    if weak_skills:
        worst = weak_skills[0]
        recommendations.append(
            f"Focus on {worst.category} — your current score is "
            f"{round(worst.score * 10)}%. Try 2–3 targeted sessions this week."
        )
    if this_week:
        recommendations.append(
            f"Great work completing {len(this_week)} session(s) this week. "
            "Aim for at least 5 next week to build momentum."
        )
    if trend < 0:
        recommendations.append(
            "Your score dipped slightly this week. Review AI feedback "
            "from your last session to identify patterns."
        )
    elif trend > 5:
        recommendations.append(
            f"Excellent! You improved by {trend:.1f}% this week. "
            "Try harder difficulty questions to keep challenging yourself."
        )
    # Fill from session-level recommendations
    for s in this_week[:2]:
        if s.recommendations:
            recommendations.extend(s.recommendations[:2])
    recommendations = list(dict.fromkeys(recommendations))[:5]   # dedupe, cap

    # ── Recent sessions ───────────────────────────────────────────────────────
    recent = sorted(all_sessions, key=lambda s: s.created_at, reverse=True)[:5]
    recent_dicts = [
        {
            "title": s.title,
            "score": s.overall_score,
            "date": s.completed_at.strftime("%b %d") if s.completed_at else "—",
            "type": s.interview_type,
        }
        for s in recent
    ]

    # ── Week label ────────────────────────────────────────────────────────────
    week_label = (
        f"{week_start.strftime('%b %d')} – {(week_end - timedelta(days=1)).strftime('%b %d, %Y')}"
    )

    # ── Total stats ───────────────────────────────────────────────────────────
    total_answered = sum(s.answered_questions for s in all_sessions)

    return WeeklyReportData(
        user_name=user.full_name,
        user_email=user.email,
        week_label=week_label,
        sessions_this_week=len(this_week),
        total_sessions=len(all_sessions),
        average_score=this_avg,
        improvement_trend=trend,
        total_questions_answered=total_answered,
        top_skills=top_skills,
        weak_skills=weak_skills,
        recommendations=recommendations,
        recent_sessions=recent_dicts,
        frontend_url=settings.FRONTEND_URL,
    )
