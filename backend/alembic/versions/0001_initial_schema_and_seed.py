"""
ai-interview-coach/backend/alembic/versions/0001_initial_schema_and_seed.py

Initial migration: creates users, questions, interview_sessions,
and interview_answers tables, then seeds the question bank.

Generated with:
    alembic revision --autogenerate -m "initial_schema_and_seed"
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


# ── Up migration ──────────────────────────────────────────────────────────────

def upgrade() -> None:
    # ── users ─────────────────────────────────────────────────────────────────
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("username", sa.String(50), nullable=False),
        sa.Column("full_name", sa.String(120), nullable=False),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("avatar_url", sa.String(512), nullable=True),
        sa.Column("bio", sa.Text, nullable=True),
        sa.Column("target_role", sa.String(120), nullable=True),
        sa.Column("experience_years", sa.Integer, nullable=True),
        sa.Column("skills", sa.Text, nullable=True),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default="true"),
        sa.Column("is_verified", sa.Boolean, nullable=False, server_default="false"),
        sa.Column("role", sa.String(20), nullable=False, server_default="user"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_login", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_index("ix_users_username", "users", ["username"], unique=True)

    # ── questions ─────────────────────────────────────────────────────────────
    op.create_table(
        "questions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("interview_type", sa.String(30), nullable=False),
        sa.Column("category", sa.String(60), nullable=False),
        sa.Column("difficulty", sa.String(20), nullable=False, server_default="medium"),
        sa.Column("company", sa.String(120), nullable=True),
        sa.Column("role", sa.String(120), nullable=True),
        sa.Column("text", sa.Text, nullable=False),
        sa.Column("ideal_answer", sa.Text, nullable=True),
        sa.Column("tags", sa.JSON, nullable=True),
        sa.Column("follow_up_questions", sa.JSON, nullable=True),
        sa.Column("starter_code", sa.Text, nullable=True),
        sa.Column("test_cases", sa.JSON, nullable=True),
        sa.Column("time_complexity", sa.String(50), nullable=True),
        sa.Column("space_complexity", sa.String(50), nullable=True),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default="true"),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_questions_interview_type", "questions", ["interview_type"])
    op.create_index("ix_questions_category", "questions", ["category"])
    op.create_index("ix_questions_difficulty", "questions", ["difficulty"])
    op.create_index("ix_questions_company", "questions", ["company"])

    # ── interview_sessions ────────────────────────────────────────────────────
    op.create_table(
        "interview_sessions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("interview_type", sa.String(30), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("company", sa.String(120), nullable=True),
        sa.Column("role", sa.String(120), nullable=True),
        sa.Column("difficulty", sa.String(20), nullable=False, server_default="medium"),
        sa.Column("duration_minutes", sa.Integer, nullable=True),
        sa.Column("overall_score", sa.Float, nullable=True),
        sa.Column("total_questions", sa.Integer, nullable=False, server_default="0"),
        sa.Column("answered_questions", sa.Integer, nullable=False, server_default="0"),
        sa.Column("status", sa.String(20), nullable=False, server_default="in_progress"),
        sa.Column("summary", sa.JSON, nullable=True),
        sa.Column("strengths", sa.JSON, nullable=True),
        sa.Column("weaknesses", sa.JSON, nullable=True),
        sa.Column("recommendations", sa.JSON, nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )

    # ── interview_answers ─────────────────────────────────────────────────────
    op.create_table(
        "interview_answers",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("session_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("question_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("answer_text", sa.Text, nullable=True),
        sa.Column("answer_audio_url", sa.String(512), nullable=True),
        sa.Column("answer_code", sa.Text, nullable=True),
        sa.Column("language", sa.String(30), nullable=True),
        sa.Column("time_taken_seconds", sa.Integer, nullable=True),
        sa.Column("evaluation", sa.JSON, nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.ForeignKeyConstraint(
            ["session_id"], ["interview_sessions.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["question_id"], ["questions.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    # ── Seed question bank ────────────────────────────────────────────────────
    _seed_questions(op)


def _seed_questions(op) -> None:
    """Bulk-insert the static question bank inside the migration."""
    import uuid
    from datetime import datetime, timezone
    from app.db.seed_data import SEED_QUESTIONS

    now = datetime.now(timezone.utc).isoformat()
    rows = [
        {
            "id": str(uuid.uuid4()),
            "interview_type": q["interview_type"],
            "category": q["category"],
            "difficulty": q["difficulty"],
            "company": q.get("company"),
            "role": q.get("role"),
            "text": q["text"],
            "ideal_answer": q.get("ideal_answer"),
            "tags": q.get("tags"),
            "follow_up_questions": q.get("follow_up_questions"),
            "starter_code": q.get("starter_code"),
            "test_cases": q.get("test_cases"),
            "time_complexity": q.get("time_complexity"),
            "space_complexity": q.get("space_complexity"),
            "is_active": True,
            "created_by": None,
            "created_at": now,
        }
        for q in SEED_QUESTIONS
    ]
    op.bulk_insert(
        sa.table(
            "questions",
            sa.column("id"),
            sa.column("interview_type"),
            sa.column("category"),
            sa.column("difficulty"),
            sa.column("company"),
            sa.column("role"),
            sa.column("text"),
            sa.column("ideal_answer"),
            sa.column("tags"),
            sa.column("follow_up_questions"),
            sa.column("starter_code"),
            sa.column("test_cases"),
            sa.column("time_complexity"),
            sa.column("space_complexity"),
            sa.column("is_active"),
            sa.column("created_by"),
            sa.column("created_at"),
        ),
        rows,
    )


# ── Down migration ────────────────────────────────────────────────────────────

def downgrade() -> None:
    op.drop_table("interview_answers")
    op.drop_table("interview_sessions")
    op.drop_table("questions")
    op.drop_table("users")
