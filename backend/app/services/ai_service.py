"""
ai-interview-coach/backend/app/services/ai_service.py
AI evaluation engine — supports OpenAI GPT, Google Gemini, and Ollama.
Uses a provider-abstraction so the caller never needs to know which LLM is used.
"""
import json
import re
from typing import Any, Dict

from app.core.config import settings
from app.core.logging import logger
from app.schemas.interview import EvaluationResult, EvaluationScore


EVALUATION_PROMPT_TEMPLATE = """
You are an expert technical interviewer and communication coach.

**Question:** {question}

**Candidate's Answer:** {answer}

**Interview Type:** {interview_type}
**Difficulty Level:** {difficulty}

Evaluate the answer strictly and fairly. Return a JSON object with exactly this structure:

{{
  "scores": {{
    "technical_accuracy": <0-10>,
    "communication": <0-10>,
    "confidence": <0-10>,
    "problem_solving": <0-10>,
    "clarity": <0-10>,
    "grammar": <0-10>,
    "completeness": <0-10>,
    "overall": <0-10>
  }},
  "strengths": ["...", "..."],
  "weaknesses": ["...", "..."],
  "suggested_improvements": ["...", "..."],
  "ideal_answer": "A comprehensive model answer...",
  "follow_up_questions": ["...", "..."],
  "detailed_feedback": "A 2-3 sentence narrative feedback..."
}}

Be concise. Do NOT include markdown fences — return raw JSON only.
"""


def _extract_json(raw: str) -> Dict[str, Any]:
    """Strip markdown fences and parse JSON from LLM output."""
    cleaned = re.sub(r"```(?:json)?", "", raw).strip()
    return json.loads(cleaned)


# ── OpenAI provider ───────────────────────────────────────────────────────────

def _evaluate_with_openai(prompt: str) -> Dict[str, Any]:
    import openai
    client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a precise JSON-returning interview evaluator."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
        max_tokens=1200,
        response_format={"type": "json_object"},
    )
    return json.loads(response.choices[0].message.content)


# ── Gemini provider ───────────────────────────────────────────────────────────

def _evaluate_with_gemini(prompt: str) -> Dict[str, Any]:
    import google.generativeai as genai
    genai.configure(api_key=settings.GEMINI_API_KEY)
    model = genai.GenerativeModel("gemini-2.0-flash")
    response = model.generate_content(
        prompt,
        generation_config={"temperature": 0.3, "max_output_tokens": 1200},
    )
    return _extract_json(response.text)


# ── Fallback / mock provider ──────────────────────────────────────────────────
print("===== NEW MOCK EVALUATOR IS RUNNING =====")
import re

def _evaluate_mock(question: str, answer: str) -> Dict[str, Any]:
    """
    Intelligent offline evaluator.
    Scores relevance and quality instead of answer length.
    """

    answer = (answer or "").strip()
    question = (question or "").strip()

    if not answer:
        return {
            "scores": {
                "technical_accuracy": 0,
                "communication": 0,
                "confidence": 0,
                "problem_solving": 0,
                "clarity": 0,
                "grammar": 0,
                "completeness": 0,
                "overall": 0,
            },
            "strengths": [],
            "weaknesses": ["No answer was provided."],
            "suggested_improvements": [
                "Answer the question with a clear explanation."
            ],
            "ideal_answer": "",
            "follow_up_questions": [],
            "detailed_feedback": "No response received."
        }

    # -----------------------------
    # Extract keywords from question
    # -----------------------------

    stop_words = {
        "what","why","how","when","where","which","who","is","are","was","were",
        "the","a","an","of","to","for","in","on","with","and","or","do","does",
        "did","your","you","can","tell","me","about","explain","describe"
    }

    question_words = {
        w.lower()
        for w in re.findall(r"[A-Za-z]+", question)
        if len(w) > 2 and w.lower() not in stop_words
    }

    answer_words = {
        w.lower()
        for w in re.findall(r"[A-Za-z]+", answer)
    }

    overlap = len(question_words & answer_words)

    if len(question_words) == 0:
        relevance = 70
    else:
        relevance = min(
            100,
            int(overlap / len(question_words) * 100)
        )

    # -----------------------------
    # STAR Detection
    # -----------------------------

    star_score = 0

    if re.search(r"situation|challenge|problem", answer, re.I):
        star_score += 25

    if re.search(r"task|responsibility|goal", answer, re.I):
        star_score += 25

    if re.search(r"action|implemented|developed|created|led|designed", answer, re.I):
        star_score += 25

    if re.search(r"result|outcome|improved|reduced|increased|completed", answer, re.I):
        star_score += 25

    # -----------------------------
    # Completeness
    # -----------------------------

    word_count = len(answer.split())

    if word_count < 10:
        completeness = 30
    elif word_count < 30:
        completeness = 60
    elif word_count < 60:
        completeness = 80
    else:
        completeness = 95

    # -----------------------------
    # Communication
    # -----------------------------

    sentences = max(1, len(re.findall(r"[.!?]", answer)))

    communication = min(
        100,
        60 + sentences * 8
    )

    # -----------------------------
    # Grammar (simple heuristic)
    # -----------------------------

    grammar = 90

    if answer[0].islower():
        grammar -= 10

    if not re.search(r"[.!?]$", answer):
        grammar -= 10

    grammar = max(grammar, 50)

    # -----------------------------
    # Technical Accuracy
    # -----------------------------

    technical_accuracy = relevance

    # -----------------------------
    # Confidence
    # -----------------------------

    confidence = 80

    weak_phrases = [
        "maybe",
        "i think",
        "probably",
        "not sure",
        "guess"
    ]

    for phrase in weak_phrases:
        if phrase in answer.lower():
            confidence -= 8

    confidence = max(confidence, 40)

    # -----------------------------
    # Problem Solving
    # -----------------------------

    problem_solving = max(relevance, star_score)

    # -----------------------------
    # Overall
    # -----------------------------

    overall = round(
        (
            relevance * 0.35 +
            technical_accuracy * 0.20 +
            communication * 0.10 +
            confidence * 0.10 +
            grammar * 0.05 +
            completeness * 0.10 +
            problem_solving * 0.10
        )
    )

    strengths = []

    if relevance >= 70:
        strengths.append("The answer is relevant to the question.")

    if completeness >= 80:
        strengths.append("The response contains sufficient detail.")

    if star_score >= 50:
        strengths.append("Good use of structured examples.")

    if communication >= 80:
        strengths.append("Communication is clear and easy to follow.")

    weaknesses = []

    if relevance < 50:
        weaknesses.append("The response is not closely related to the question.")

    if completeness < 60:
        weaknesses.append("More detail would improve the answer.")

    if star_score < 50 and any(
        x in question.lower()
        for x in ["experience", "lead", "team", "project"]
    ):
        weaknesses.append("Consider answering using the STAR method.")

    improvements = []

    if relevance < 70:
        improvements.append("Focus on answering exactly what the interviewer asked.")

    if completeness < 80:
        improvements.append("Include more explanation or examples.")

    if star_score < 50:
        improvements.append("Use Situation, Task, Action and Result where appropriate.")

    return {
        "scores": {
            "technical_accuracy": technical_accuracy / 10,
            "communication": communication / 10,
            "confidence": confidence / 10,
            "problem_solving": problem_solving / 10,
            "clarity": communication / 10,
            "grammar": grammar / 10,
            "completeness": completeness / 10,
            "overall": overall / 10,
        },
        "strengths": strengths,
        "weaknesses": weaknesses,
        "suggested_improvements": improvements,
        "ideal_answer":
            "A strong answer should directly address the question, explain the reasoning clearly, include a relevant example, and conclude with the outcome or impact.",
        "follow_up_questions": [
            "Can you provide a real-world example?",
            "Why did you choose that approach?"
        ],
        "detailed_feedback":
            "This is an enhanced offline evaluation based on relevance, structure, communication and completeness."
    }

# ── Public interface ──────────────────────────────────────────────────────────

def evaluate_answer(
    question: str,
    answer: str,
    interview_type: str = "technical",
    difficulty: str = "medium",
) -> EvaluationResult:
    """
    Main entry point.  Selects the configured LLM provider and returns
    a strongly-typed EvaluationResult.
    """
    prompt = EVALUATION_PROMPT_TEMPLATE.format(
        question=question,
        answer=answer or "(no answer provided)",
        interview_type=interview_type,
        difficulty=difficulty,
    )

    try:
        provider = settings.DEFAULT_AI_PROVIDER
        if provider == "openai" and settings.OPENAI_API_KEY:
            raw = _evaluate_with_openai(prompt)
        elif provider == "gemini" and settings.GEMINI_API_KEY:
            raw = _evaluate_with_gemini(prompt)
        else:
            logger.warning("No AI API key configured — using mock evaluator.")
            raw = _evaluate_mock(question, answer)
    except Exception as exc:
        logger.error(f"AI evaluation failed: {exc} — falling back to mock.")
        raw = _evaluate_mock(question, answer)

    return EvaluationResult(
        scores=EvaluationScore(**raw["scores"]),
        strengths=raw.get("strengths", []),
        weaknesses=raw.get("weaknesses", []),
        suggested_improvements=raw.get("suggested_improvements", []),
        ideal_answer=raw.get("ideal_answer", ""),
        follow_up_questions=raw.get("follow_up_questions", []),
        detailed_feedback=raw.get("detailed_feedback", ""),
    )


def generate_questions(
    interview_type: str,
    role: str,
    difficulty: str,
    company: str = "",
    count: int = 5,
) -> list[str]:
    """
    Dynamically generate interview questions for a given role/type.
    Returns a list of question strings.
    """
    prompt = f"""
Generate exactly {count} {difficulty}-level {interview_type} interview questions
for a {role} position{f' at {company}' if company else ''}.

Return a JSON array of strings. Example: ["Q1?", "Q2?", ...]
Return raw JSON only — no markdown.
"""
    try:
        provider = settings.DEFAULT_AI_PROVIDER
        if provider == "openai" and settings.OPENAI_API_KEY:
            import openai
            client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                response_format={"type": "json_object"},
            )
            # GPT json_object mode always returns an object, so we wrap
            raw = json.loads(response.choices[0].message.content)
            if isinstance(raw, list):
                return raw
            return raw.get("questions", list(raw.values())[0] if raw else [])
        elif provider == "gemini" and settings.GEMINI_API_KEY:
            import google.generativeai as genai
            genai.configure(api_key=settings.GEMINI_API_KEY)
            model = genai.GenerativeModel("gemini-1.5-flash")
            response = model.generate_content(prompt)
            return json.loads(_extract_json.__wrapped__(response.text))  # type: ignore
    except Exception as exc:
        logger.error(f"Question generation failed: {exc}")

    # Fallback questions
    defaults = {
        "technical": ["Explain the difference between a process and a thread.",
                       "What is Big-O notation?", "Describe REST vs GraphQL."],
        "hr": ["Tell me about yourself.", "Where do you see yourself in 5 years?",
               "Describe a challenge you overcame."],
        "behavioral": ["Tell me about a time you led a team.",
                        "Describe a conflict at work and how you resolved it."],
    }
    return defaults.get(interview_type, defaults["hr"])[:count]
