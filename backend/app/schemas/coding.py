"""
ai-interview-coach/backend/app/schemas/coding.py
Pydantic schemas for the Coding Interview module.
"""
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


# ── Execution ─────────────────────────────────────────────────────────────────

class CodeRunRequest(BaseModel):
    language: str = Field(..., description="Language key: python, javascript, java, cpp, go, …")
    source_code: str = Field(..., description="Full source code to execute")
    stdin: str = Field(default="", description="Optional stdin for free-run mode")
    question_id: Optional[str] = Field(None, description="Attach to a question for test-case validation")
    timeout_secs: float = Field(default=5.0, ge=1.0, le=30.0)


class TestCaseResult(BaseModel):
    input: str
    expected_output: str
    actual_output: str
    passed: bool
    error: Optional[str] = None
    execution_time_ms: float
    status: str


class CodeExecutionResult(BaseModel):
    language: str
    passed: bool
    passed_count: int
    total_count: int
    test_results: List[TestCaseResult]
    avg_execution_time_ms: float
    stdout: str
    stderr: str
    status: str  # accepted | wrong_answer | runtime_error | time_limit_exceeded | …


# ── AI Code Review ────────────────────────────────────────────────────────────

class CodeReviewRequest(BaseModel):
    question_id: str
    language: str
    source_code: str
    execution_result: Optional[CodeExecutionResult] = None


class CodeReviewResult(BaseModel):
    correctness_score: float = Field(..., ge=0, le=10)
    efficiency_score: float = Field(..., ge=0, le=10)
    readability_score: float = Field(..., ge=0, le=10)
    overall_score: float = Field(..., ge=0, le=10)
    time_complexity: str
    space_complexity: str
    strengths: List[str]
    issues: List[str]
    suggestions: List[str]
    optimised_solution: str
    detailed_feedback: str


# ── Supported languages metadata ──────────────────────────────────────────────

class LanguageInfo(BaseModel):
    id: str
    label: str
    judge0_id: Optional[int] = None
    local_supported: bool
    default_snippet: str


SUPPORTED_LANGUAGES: List[LanguageInfo] = [
    LanguageInfo(
        id="python",
        label="Python 3",
        judge0_id=71,
        local_supported=True,
        default_snippet='def solution():\n    pass\n\nprint(solution())\n',
    ),
    LanguageInfo(
        id="javascript",
        label="JavaScript (Node.js)",
        judge0_id=63,
        local_supported=True,
        default_snippet='function solution() {\n  // your code\n}\n\nconsole.log(solution());\n',
    ),
    LanguageInfo(
        id="typescript",
        label="TypeScript",
        judge0_id=74,
        local_supported=False,
        default_snippet='function solution(): void {\n  // your code\n}\n\nsolution();\n',
    ),
    LanguageInfo(
        id="java",
        label="Java",
        judge0_id=62,
        local_supported=False,
        default_snippet=(
            'public class Solution {\n'
            '    public static void main(String[] args) {\n'
            '        // your code\n'
            '    }\n'
            '}\n'
        ),
    ),
    LanguageInfo(
        id="cpp",
        label="C++",
        judge0_id=54,
        local_supported=False,
        default_snippet='#include <bits/stdc++.h>\nusing namespace std;\n\nint main() {\n    // your code\n    return 0;\n}\n',
    ),
    LanguageInfo(
        id="go",
        label="Go",
        judge0_id=60,
        local_supported=False,
        default_snippet='package main\n\nimport "fmt"\n\nfunc main() {\n    fmt.Println("Hello")\n}\n',
    ),
    LanguageInfo(
        id="rust",
        label="Rust",
        judge0_id=73,
        local_supported=False,
        default_snippet='fn main() {\n    println!("Hello, world!");\n}\n',
    ),
    LanguageInfo(
        id="csharp",
        label="C#",
        judge0_id=51,
        local_supported=False,
        default_snippet='using System;\n\nclass Solution {\n    static void Main() {\n        // your code\n    }\n}\n',
    ),
    LanguageInfo(
        id="kotlin",
        label="Kotlin",
        judge0_id=78,
        local_supported=False,
        default_snippet='fun main() {\n    // your code\n}\n',
    ),
    LanguageInfo(
        id="bash",
        label="Bash",
        judge0_id=46,
        local_supported=True,
        default_snippet='#!/bin/bash\n# your code here\n',
    ),
]
