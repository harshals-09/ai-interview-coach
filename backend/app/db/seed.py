"""
ai-interview-coach/backend/app/db/seed.py

Idempotent seed runner — inserts the static question bank only if the
questions table is empty (or --force is passed).

Usage
-----
# From the backend/ directory with the venv active:
python -m app.db.seed              # insert only when table is empty
python -m app.db.seed --force      # truncate & re-seed
python -m app.db.seed --dry-run    # print stats without writing
"""
import argparse
import sys
from datetime import datetime, timezone

from sqlalchemy.exc import SQLAlchemyError

from app.db.base import SessionLocal, engine, Base
from app.db.seed_data import SEED_QUESTIONS
from app.models.interview import Question          # noqa – registers the model
from app.models.user import User                   # noqa – registers the model
from app.core.logging import logger


# ── Helpers ───────────────────────────────────────────────────────────────────

def _ensure_tables() -> None:
    """Create all tables if they don't exist (dev shortcut; use Alembic in prod)."""
    import app.models.interview  # noqa
    import app.models.user       # noqa
    Base.metadata.create_all(bind=engine)


def _question_count(db) -> int:
    return db.query(Question).count()


def _build_question(row: dict) -> Question:
    return Question(
        interview_type=row["interview_type"],
        category=row["category"],
        difficulty=row["difficulty"],
        text=row["text"],
        ideal_answer=row.get("ideal_answer"),
        tags=row.get("tags"),
        follow_up_questions=row.get("follow_up_questions"),
        starter_code=row.get("starter_code"),
        test_cases=row.get("test_cases"),
        time_complexity=row.get("time_complexity"),
        space_complexity=row.get("space_complexity"),
        company=row.get("company"),
        role=row.get("role"),
        is_active=True,
        created_at=datetime.now(timezone.utc),
    )


# ── Core seed logic ───────────────────────────────────────────────────────────

def run_seed(force: bool = False, dry_run: bool = False) -> dict:
    """
    Insert seed questions into the database.

    Returns a dict with counts:
        { "total": int, "inserted": int, "skipped": int }
    """
    _ensure_tables()
    db = SessionLocal()

    try:
        existing = _question_count(db)

        if existing > 0 and not force:
            logger.info(
                f"Seed skipped — {existing} questions already in DB. "
                "Use --force to re-seed."
            )
            return {"total": len(SEED_QUESTIONS), "inserted": 0, "skipped": existing}

        if dry_run:
            # Report what WOULD be inserted
            _print_dry_run_stats()
            return {"total": len(SEED_QUESTIONS), "inserted": 0, "skipped": existing}

        if force and existing > 0:
            logger.warning(f"--force: deleting {existing} existing questions…")
            db.query(Question).delete()
            db.commit()

        questions = [_build_question(row) for row in SEED_QUESTIONS]
        db.bulk_save_objects(questions)
        db.commit()

        inserted = len(questions)
        logger.info(f"✅  Seeded {inserted} questions into the database.")
        _print_summary(questions)
        return {"total": inserted, "inserted": inserted, "skipped": 0}

    except SQLAlchemyError as exc:
        db.rollback()
        logger.error(f"Seed failed: {exc}")
        raise
    finally:
        db.close()


# ── Pretty output ─────────────────────────────────────────────────────────────

def _print_summary(questions: list[Question]) -> None:
    from collections import Counter

    by_type: Counter = Counter(q.interview_type for q in questions)
    by_diff: Counter = Counter(q.difficulty for q in questions)
    by_cat:  Counter = Counter(q.category for q in questions)

    print("\n" + "═" * 56)
    print(f"  📚  Question Bank Seed — {len(questions)} questions")
    print("═" * 56)

    print("\n  By interview type:")
    for t, n in sorted(by_type.items()):
        bar = "█" * n
        print(f"    {t:<14} {bar}  ({n})")

    print("\n  By difficulty:")
    for d in ("easy", "medium", "hard"):
        n = by_diff.get(d, 0)
        bar = "█" * n
        print(f"    {d:<10} {bar}  ({n})")

    print("\n  By category (top 10):")
    for cat, n in by_cat.most_common(10):
        print(f"    {cat:<30} {n}")

    print("═" * 56 + "\n")


def _print_dry_run_stats() -> None:
    from collections import Counter
    by_type: Counter = Counter(q["interview_type"] for q in SEED_QUESTIONS)
    by_diff: Counter = Counter(q["difficulty"] for q in SEED_QUESTIONS)

    print("\n[DRY RUN] Would insert:")
    print(f"  Total questions : {len(SEED_QUESTIONS)}")
    print(f"  By type         : {dict(by_type)}")
    print(f"  By difficulty   : {dict(by_diff)}")
    print("  (no changes made)\n")


# ── CLI entry point ───────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Seed the AI Interview Coach question bank."
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Delete existing questions and re-seed from scratch.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be inserted without writing anything.",
    )
    args = parser.parse_args()

    result = run_seed(force=args.force, dry_run=args.dry_run)
    sys.exit(0)


if __name__ == "__main__":
    main()
