"""
ai-interview-coach/backend/tests/test_seed.py
Tests for seed data integrity and the seed runner.
"""
import pytest
from collections import Counter

from app.db.seed_data import SEED_QUESTIONS


# ── Structural tests (no DB needed) ──────────────────────────────────────────

REQUIRED_FIELDS = {"interview_type", "category", "difficulty", "text"}
VALID_TYPES = {"hr", "technical", "behavioral", "aptitude", "coding", "custom"}
VALID_DIFFICULTIES = {"easy", "medium", "hard"}


def test_seed_questions_not_empty():
    assert len(SEED_QUESTIONS) >= 50, "Seed should contain at least 50 questions"


def test_all_required_fields_present():
    for i, q in enumerate(SEED_QUESTIONS):
        missing = REQUIRED_FIELDS - set(q.keys())
        assert not missing, f"Question #{i} missing fields: {missing}"


def test_all_interview_types_valid():
    for i, q in enumerate(SEED_QUESTIONS):
        assert q["interview_type"] in VALID_TYPES, (
            f"Question #{i} has invalid type: {q['interview_type']}"
        )


def test_all_difficulties_valid():
    for i, q in enumerate(SEED_QUESTIONS):
        assert q["difficulty"] in VALID_DIFFICULTIES, (
            f"Question #{i} has invalid difficulty: {q['difficulty']}"
        )


def test_all_question_texts_non_empty():
    for i, q in enumerate(SEED_QUESTIONS):
        assert q["text"].strip(), f"Question #{i} has empty text"


def test_ideal_answers_non_empty_when_present():
    for i, q in enumerate(SEED_QUESTIONS):
        if "ideal_answer" in q and q["ideal_answer"] is not None:
            assert q["ideal_answer"].strip(), f"Question #{i} has empty ideal_answer"


def test_tags_are_lists_when_present():
    for i, q in enumerate(SEED_QUESTIONS):
        if "tags" in q and q["tags"] is not None:
            assert isinstance(q["tags"], list), f"Question #{i} tags must be a list"


def test_follow_up_questions_are_lists_when_present():
    for i, q in enumerate(SEED_QUESTIONS):
        if "follow_up_questions" in q and q["follow_up_questions"] is not None:
            assert isinstance(q["follow_up_questions"], list), (
                f"Question #{i} follow_up_questions must be a list"
            )


def test_test_cases_are_lists_when_present():
    for i, q in enumerate(SEED_QUESTIONS):
        if "test_cases" in q and q["test_cases"] is not None:
            assert isinstance(q["test_cases"], list), (
                f"Question #{i} test_cases must be a list"
            )
            for j, tc in enumerate(q["test_cases"]):
                assert "input" in tc and "output" in tc, (
                    f"Question #{i} test case #{j} missing 'input' or 'output'"
                )


def test_at_least_two_types_represented():
    types = {q["interview_type"] for q in SEED_QUESTIONS}
    assert len(types) >= 3, f"Only {len(types)} interview type(s) in seed — need ≥3"


def test_all_three_difficulties_represented():
    diffs = {q["difficulty"] for q in SEED_QUESTIONS}
    assert diffs == {"easy", "medium", "hard"}, (
        f"Not all difficulties represented: {diffs}"
    )


def test_coding_questions_have_starter_code():
    coding_qs = [q for q in SEED_QUESTIONS if q["interview_type"] == "coding"]
    assert coding_qs, "No coding questions in seed"
    missing = [i for i, q in enumerate(SEED_QUESTIONS)
               if q["interview_type"] == "coding" and not q.get("starter_code")]
    assert not missing, f"Coding questions #{missing} are missing starter_code"


def test_coding_questions_have_test_cases():
    missing = [
        i for i, q in enumerate(SEED_QUESTIONS)
        if q["interview_type"] == "coding" and not q.get("test_cases")
    ]
    assert not missing, f"Coding questions #{missing} are missing test_cases"


def test_seed_distribution_summary(capsys):
    """Print a summary of the distribution (informational, always passes)."""
    by_type = Counter(q["interview_type"] for q in SEED_QUESTIONS)
    by_diff = Counter(q["difficulty"] for q in SEED_QUESTIONS)
    print("\n\nSeed distribution:")
    for t, n in sorted(by_type.items()):
        print(f"  {t:<14} {n:>3}")
    print("  ─────────────────")
    for d, n in sorted(by_diff.items()):
        print(f"  {d:<14} {n:>3}")
    captured = capsys.readouterr()
    assert True  # always pass — just for visibility


# ── DB-integrated test ────────────────────────────────────────────────────────

def test_seed_runner_inserts_questions(client):
    """
    Full integration test: run_seed() inserts all questions into the test DB.
    Relies on the `client` fixture from conftest.py which provides a SQLite DB.
    """
    from app.db.seed import run_seed
    from app.db.base import get_db

    # Grab the overridden DB session via the test app
    # We call run_seed directly with force=True so the test DB is predictable
    result = run_seed(force=True, dry_run=False)

    assert result["inserted"] == len(SEED_QUESTIONS)
    assert result["skipped"] == 0


def test_seed_runner_skips_when_not_empty(client):
    """Second call without --force should be a no-op."""
    from app.db.seed import run_seed

    run_seed(force=True)   # first call
    result = run_seed()    # second call — should skip
    assert result["inserted"] == 0
    assert result["skipped"] > 0


def test_seed_runner_dry_run_makes_no_changes(client):
    """Dry run should not write any rows."""
    from app.db.seed import run_seed
    from app.models.interview import Question
    from app.db.base import SessionLocal

    run_seed(dry_run=True)
    db = SessionLocal()
    count = db.query(Question).count()
    db.close()
    # The conftest fixture always starts with an empty DB
    assert count == 0
