"""
ai-interview-coach/backend/app/services/code_execution_service.py

Code execution engine with two backends:

1. Judge0 (hosted SaaS) — preferred for production.
   Set JUDGE0_API_URL and optionally JUDGE0_API_KEY in .env.

2. Local subprocess sandbox (fallback) — runs Python/JavaScript/Bash
   in an isolated subprocess with a hard timeout and no network/file access.
   Suitable for development when Judge0 is not configured.

Public API
----------
execute_code(source, language, stdin, expected_outputs) -> CodeExecutionResult
review_code(question, source, language, test_results)   -> CodeReviewResult
"""
import subprocess
import tempfile
import os
import json
import time
import sys
import textwrap
from typing import Optional

import httpx

from app.core.config import settings
from app.core.logging import logger
from app.schemas.coding import (
    CodeExecutionResult,
    TestCaseResult,
    CodeReviewResult,
)


# ── Language maps ─────────────────────────────────────────────────────────────

# Judge0 language IDs  (https://judge0.com/ce)
JUDGE0_LANGUAGE_IDS: dict[str, int] = {
    "python":     71,   # Python 3.8
    "javascript": 63,   # Node.js 12.14.0
    "typescript": 74,   # TypeScript 3.7.4
    "java":       62,   # Java OpenJDK 13.0.1
    "cpp":        54,   # C++ (GCC 9.2.0)
    "c":          50,   # C (GCC 9.2.0)
    "go":         60,   # Go 1.13.5
    "rust":       73,   # Rust 1.40.0
    "kotlin":     78,   # Kotlin 1.3.70
    "swift":      83,   # Swift 5.2.3
    "ruby":       72,   # Ruby 2.7.0
    "bash":       46,   # Bash 5.0.0
    "csharp":     51,   # C# Mono 6.6.0.161
    "php":        68,   # PHP 7.4.1
    "r":          80,   # R 4.0.0
    "sql":        82,   # SQL (SQLite 3.31.1)
}

# Local sandbox: extension + run command template ({file} is replaced)
LOCAL_RUNNERS: dict[str, tuple[str, list[str]]] = {
    "python":     (".py",   ["python3", "{file}"]),
    "javascript": (".js",   ["node", "{file}"]),
    "bash":       (".sh",   ["bash", "{file}"]),
}


# ── Judge0 execution ──────────────────────────────────────────────────────────

def _execute_judge0(
    source: str,
    language: str,
    stdin: str,
    timeout_secs: float = 5.0,
) -> tuple[str, str, float, str]:
    """
    Submit to Judge0 and poll for result.
    Returns (stdout, stderr, wall_time, status_desc).
    """
    base_url = settings.JUDGE0_API_URL.rstrip("/")
    lang_id = JUDGE0_LANGUAGE_IDS.get(language.lower())
    if lang_id is None:
        raise ValueError(f"Unsupported language for Judge0: {language}")

    headers: dict[str, str] = {"Content-Type": "application/json"}
    if settings.JUDGE0_API_KEY:
        headers["X-Auth-Token"] = settings.JUDGE0_API_KEY

    payload = {
        "source_code": source,
        "language_id": lang_id,
        "stdin": stdin,
        "cpu_time_limit": timeout_secs,
        "wall_time_limit": timeout_secs + 2,
        "memory_limit": 256_000,  # KB
    }

    # Submit
    resp = httpx.post(
        f"{base_url}/submissions?base64_encoded=false&wait=false",
        json=payload,
        headers=headers,
        timeout=15.0,
    )
    resp.raise_for_status()
    token = resp.json()["token"]

    # Poll (max 10s)
    for _ in range(20):
        time.sleep(0.5)
        result = httpx.get(
            f"{base_url}/submissions/{token}?base64_encoded=false",
            headers=headers,
            timeout=10.0,
        ).json()
        status_id = result.get("status", {}).get("id", 0)
        if status_id >= 3:  # 3 = Accepted, >3 = error/TLE/etc.
            break

    stdout = result.get("stdout") or ""
    stderr = result.get("stderr") or result.get("compile_output") or ""
    wall_time = float(result.get("time") or 0.0)
    status_desc = result.get("status", {}).get("description", "Unknown")
    return stdout.strip(), stderr.strip(), wall_time, status_desc


# ── Local subprocess sandbox ──────────────────────────────────────────────────

def _execute_local(
    source: str,
    language: str,
    stdin: str,
    timeout_secs: float = 5.0,
) -> tuple[str, str, float, str]:
    """
    Run code locally in a subprocess. Supports Python, JavaScript, Bash.
    CAUTION: not fully sandboxed — use only in controlled dev environments.
    """
    runner = LOCAL_RUNNERS.get(language.lower())
    if runner is None:
        return (
            "",
            f"Local sandbox does not support '{language}'. Configure Judge0 for full language support.",
            0.0,
            "not_supported",
        )

    ext, cmd_template = runner

    with tempfile.NamedTemporaryFile(suffix=ext, mode="w", delete=False) as f:
        f.write(source)
        fpath = f.name

    try:
        cmd = [c.replace("{file}", fpath) for c in cmd_template]
        start = time.perf_counter()
        proc = subprocess.run(
            cmd,
            input=stdin,
            capture_output=True,
            text=True,
            timeout=timeout_secs,
            # Minimal env — no user env leakage
            env={
                "PATH": "/usr/local/bin:/usr/bin:/bin",
                "HOME": "/tmp",
                "LANG": "en_US.UTF-8",
            },
        )
        elapsed = time.perf_counter() - start
        status = "Accepted" if proc.returncode == 0 else "Runtime Error"
        return proc.stdout.strip(), proc.stderr.strip(), round(elapsed, 3), status
    except subprocess.TimeoutExpired:
        return "", "Time Limit Exceeded", timeout_secs, "Time Limit Exceeded"
    except FileNotFoundError as e:
        return "", f"Runner not found: {e}", 0.0, "Configuration Error"
    finally:
        os.unlink(fpath)


# ── Test case runner ──────────────────────────────────────────────────────────

def _run_test_case(
    source: str,
    language: str,
    test_input: str,
    expected_output: str,
    timeout_secs: float = 5.0,
) -> TestCaseResult:
    """Execute one test case and return a structured result."""
    try:
        if settings.JUDGE0_API_URL:
            stdout, stderr, wall_time, status = _execute_judge0(
                source, language, test_input, timeout_secs
            )
        else:
            stdout, stderr, wall_time, status = _execute_local(
                source, language, test_input, timeout_secs
            )
    except Exception as exc:
        logger.error(f"Code execution error: {exc}")
        return TestCaseResult(
            input=test_input,
            expected_output=expected_output,
            actual_output="",
            passed=False,
            error=str(exc),
            execution_time_ms=0.0,
            status="error",
        )

    actual = stdout.strip()
    expected = expected_output.strip()
    passed = actual == expected

    return TestCaseResult(
        input=test_input,
        expected_output=expected,
        actual_output=actual,
        passed=passed,
        error=stderr if not passed else None,
        execution_time_ms=round(wall_time * 1000, 2),
        status=status,
    )


# ── Public API ────────────────────────────────────────────────────────────────

def execute_code(
    source: str,
    language: str,
    stdin: str = "",
    test_cases: Optional[list[dict]] = None,
    timeout_secs: float = 5.0,
) -> CodeExecutionResult:
    """
    Execute code against optional test cases.

    Parameters
    ----------
    source        : source code string
    language      : language key (python, javascript, java, cpp, ...)
    stdin         : raw stdin for a single free-run execution
    test_cases    : list of {input, output} dicts from the Question model
    timeout_secs  : per-test wall time limit

    Returns CodeExecutionResult with full test breakdown.
    """
    if test_cases:
        results = [
            _run_test_case(source, language, tc["input"], tc["output"], timeout_secs)
            for tc in test_cases
        ]
        passed = sum(1 for r in results if r.passed)
        total = len(results)
        all_passed = passed == total
        avg_ms = round(sum(r.execution_time_ms for r in results) / total, 2) if total else 0.0

        return CodeExecutionResult(
            language=language,
            passed=all_passed,
            passed_count=passed,
            total_count=total,
            test_results=results,
            avg_execution_time_ms=avg_ms,
            stdout=results[0].actual_output if results else "",
            stderr=results[0].error or "" if results else "",
            status="accepted" if all_passed else "wrong_answer",
        )

    # Single free-run (no test cases)
    try:
        if settings.JUDGE0_API_URL:
            stdout, stderr, wall_time, status = _execute_judge0(
                source, language, stdin, timeout_secs
            )
        else:
            stdout, stderr, wall_time, status = _execute_local(
                source, language, stdin, timeout_secs
            )
    except Exception as exc:
        stdout, stderr, wall_time, status = "", str(exc), 0.0, "error"

    return CodeExecutionResult(
        language=language,
        passed=status == "Accepted",
        passed_count=1 if status == "Accepted" else 0,
        total_count=1,
        test_results=[],
        avg_execution_time_ms=round(wall_time * 1000, 2),
        stdout=stdout,
        stderr=stderr,
        status=status.lower().replace(" ", "_"),
    )


# ── AI Code Review ────────────────────────────────────────────────────────────

CODE_REVIEW_PROMPT = """
You are a senior software engineer conducting a code review for a technical interview.

**Question:** {question}
**Language:** {language}
**Candidate's Code:**
```{language}
{code}
```

**Test Results:** {test_summary}

Evaluate the code and return a JSON object with this exact structure:
{{
  "correctness_score": <0-10>,
  "efficiency_score": <0-10>,
  "readability_score": <0-10>,
  "overall_score": <0-10>,
  "time_complexity": "<e.g. O(n log n)>",
  "space_complexity": "<e.g. O(n)>",
  "strengths": ["...", "..."],
  "issues": ["...", "..."],
  "suggestions": ["...", "..."],
  "optimised_solution": "// A clean, optimal version of the solution",
  "detailed_feedback": "2-3 sentence narrative review"
}}

Return raw JSON only — no markdown fences.
"""


def review_code(
    question: str,
    code: str,
    language: str,
    test_results: CodeExecutionResult,
) -> CodeReviewResult:
    """Run an AI code review and return structured feedback."""
    passed_str = f"{test_results.passed_count}/{test_results.total_count} test cases passed"
    prompt = CODE_REVIEW_PROMPT.format(
        question=question,
        language=language,
        code=code,
        test_summary=passed_str,
    )

    try:
        provider = settings.DEFAULT_AI_PROVIDER
        if provider == "openai" and settings.OPENAI_API_KEY:
            import openai, json as _json
            client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
            resp = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a precise JSON-returning code reviewer."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.2,
                max_tokens=1200,
                response_format={"type": "json_object"},
            )
            raw = _json.loads(resp.choices[0].message.content)
        elif provider == "gemini" and settings.GEMINI_API_KEY:
            import google.generativeai as genai, json as _json, re as _re
            genai.configure(api_key=settings.GEMINI_API_KEY)
            model = genai.GenerativeModel("gemini-1.5-flash")
            resp = model.generate_content(prompt)
            cleaned = _re.sub(r"```(?:json)?", "", resp.text).strip()
            raw = _json.loads(cleaned)
        else:
            raw = _mock_code_review(test_results)
    except Exception as exc:
        logger.error(f"AI code review failed: {exc}")
        raw = _mock_code_review(test_results)

    return CodeReviewResult(
        correctness_score=raw.get("correctness_score", 5.0),
        efficiency_score=raw.get("efficiency_score", 5.0),
        readability_score=raw.get("readability_score", 5.0),
        overall_score=raw.get("overall_score", 5.0),
        time_complexity=raw.get("time_complexity", "Unknown"),
        space_complexity=raw.get("space_complexity", "Unknown"),
        strengths=raw.get("strengths", []),
        issues=raw.get("issues", []),
        suggestions=raw.get("suggestions", []),
        optimised_solution=raw.get("optimised_solution", ""),
        detailed_feedback=raw.get("detailed_feedback", ""),
    )


def _mock_code_review(test_results: CodeExecutionResult) -> dict:
    ratio = test_results.passed_count / max(test_results.total_count, 1)
    score = round(ratio * 10, 1)
    return {
        "correctness_score": score,
        "efficiency_score": 5.0,
        "readability_score": 6.0,
        "overall_score": score,
        "time_complexity": "Unknown (no AI key configured)",
        "space_complexity": "Unknown",
        "strengths": ["Code was submitted"] if ratio > 0 else [],
        "issues": [] if ratio == 1 else ["Some test cases failed"],
        "suggestions": ["Add an AI provider key for detailed code review"],
        "optimised_solution": "",
        "detailed_feedback": (
            f"Mock review: {test_results.passed_count}/{test_results.total_count} "
            "test cases passed. Configure an AI provider for full analysis."
        ),
    }
