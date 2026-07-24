"""
ai-interview-coach/backend/app/schemas/voice.py
Pydantic schemas for the WebSocket voice interview protocol.

Message flow (JSON over WebSocket):
─────────────────────────────────────────────────────────────
CLIENT → SERVER
  { "type": "start",    "session_id": "...", "config": {...} }
  { "type": "audio",    "data": "<base64-wav-chunk>" }
  { "type": "end_turn" }          # user stopped speaking
  { "type": "skip" }              # skip current question
  { "type": "end_session" }       # finish interview

SERVER → CLIENT
  { "type": "ready",    "question": "...", "question_num": 1, "total": 5 }
  { "type": "transcript", "text": "..." }     # partial/final STT
  { "type": "evaluation", ... }               # per-answer scores
  { "type": "ai_question", "text": "...", "audio_url": null }
  { "type": "session_complete", "summary": {...} }
  { "type": "error",    "detail": "..." }
─────────────────────────────────────────────────────────────
"""
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel


# ── Client → Server ───────────────────────────────────────────────────────────

class VoiceConfig(BaseModel):
    interview_type: str = "hr"
    difficulty: str = "medium"
    role: str = ""
    company: str = ""
    num_questions: int = 5
    language: str = "en"              # whisper language hint
    tts_enabled: bool = True          # send TTS audio back
    tts_voice: str = "alloy"         # OpenAI TTS voice


class ClientMessage(BaseModel):
    type: Literal["start", "audio", "end_turn", "skip", "end_session"]
    session_id: Optional[str] = None
    config: Optional[VoiceConfig] = None
    data: Optional[str] = None        # base64-encoded audio chunk


# ── Server → Client ───────────────────────────────────────────────────────────

class ReadyMessage(BaseModel):
    type: Literal["ready"] = "ready"
    question: str
    question_num: int
    total: int
    tts_audio: Optional[str] = None   # base64 mp3


class TranscriptMessage(BaseModel):
    type: Literal["transcript"] = "transcript"
    text: str
    is_final: bool = False


class EvaluationMessage(BaseModel):
    type: Literal["evaluation"] = "evaluation"
    question: str
    answer: str
    scores: Dict[str, float]
    strengths: List[str]
    weaknesses: List[str]
    suggested_improvements: List[str]
    ideal_answer: str
    follow_up_questions: List[str]
    detailed_feedback: str
    overall_score: float


class AIQuestionMessage(BaseModel):
    type: Literal["ai_question"] = "ai_question"
    text: str
    question_num: int
    total: int
    tts_audio: Optional[str] = None


class SessionCompleteMessage(BaseModel):
    type: Literal["session_complete"] = "session_complete"
    total_questions: int
    average_score: float
    strengths: List[str]
    weaknesses: List[str]
    recommendations: List[str]
    duration_seconds: int


class ErrorMessage(BaseModel):
    type: Literal["error"] = "error"
    detail: str
    recoverable: bool = True
