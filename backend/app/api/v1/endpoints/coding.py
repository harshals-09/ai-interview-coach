"""
ai-interview-coach/backend/app/api/v1/endpoints/coding.py
Coding interview endpoints: run code, validate against test cases, AI review.
"""
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user
from app.db.base import get_db
from app.models.user import User
from app.schemas.coding import (
    CodeExecutionResult,
    CodeReviewRequest,
    CodeReviewResult,
    CodeRunRequest,
    LanguageInfo,
    SUPPORTED_LANGUAGES,
)
from app.services.code_execution_service import execute_code, review_code
from app.services.interview_service import get_question_by_id

router = APIRouter(prefix="/coding", tags=["Coding"])


# ── Language catalogue ────────────────────────────────────────────────────────

@router.get("/languages", response_model=List[LanguageInfo])
def list_languages(_: User = Depends(get_current_user)):
    """Return all supported programming languages with metadata."""
    return SUPPORTED_LANGUAGES


# ── Code execution ────────────────────────────────────────────────────────────

@router.post("/run", response_model=CodeExecutionResult)
def run_code(
    payload: CodeRunRequest,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """
    Execute code.

    - If `question_id` is provided, runs against the question's test cases.
    - Otherwise performs a free-run with the provided `stdin`.

    Uses Judge0 when JUDGE0_API_URL is configured, else local subprocess sandbox.
    """
    test_cases = None

    if payload.question_id:
        question = get_question_by_id(db, UUID(payload.question_id))
        if not question:
            raise HTTPException(status_code=404, detail="Question not found.")
        if question.test_cases:
            test_cases = question.test_cases

    try:
        result = execute_code(
            source=payload.source_code,
            language=payload.language,
            stdin=payload.stdin,
            test_cases=test_cases,
            timeout_secs=payload.timeout_secs,
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Execution engine error: {e}",
        )


# ── AI code review ────────────────────────────────────────────────────────────

@router.post("/review", response_model=CodeReviewResult)
def ai_review(
    payload: CodeReviewRequest,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """
    Submit code for AI review.
    Optionally accepts a pre-computed execution result; if not provided,
    executes the code against the question's test cases first.
    """
    question = get_question_by_id(db, UUID(payload.question_id))
    if not question:
        raise HTTPException(status_code=404, detail="Question not found.")

    # Execute if no result supplied
    exec_result = payload.execution_result
    if exec_result is None:
        test_cases = question.test_cases or []
        exec_result = execute_code(
            source=payload.source_code,
            language=payload.language,
            test_cases=test_cases if test_cases else None,
        )

    try:
        review = review_code(
            question=question.text,
            code=payload.source_code,
            language=payload.language,
            test_results=exec_result,
        )
        return review
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Code review error: {e}",
        )
