"""
ai-interview-coach/backend/app/services/voice_session.py

Manages a single voice interview WebSocket session.

Responsibilities:
  • Maintain conversation state (questions asked, answers collected)
  • Buffer incoming audio chunks → call Whisper for transcription
  • Send each transcribed answer to the AI evaluation engine
  • Optionally synthesise AI questions with OpenAI TTS
  • Produce a final session summary

One VoiceSession instance lives for the lifetime of a single WS connection.
"""
import asyncio
import base64
import io
import json
import tempfile
import os
import time
from typing import AsyncGenerator, Callable, Optional

from app.core.config import settings
from app.core.logging import logger
from app.schemas.voice import (
    AIQuestionMessage, EvaluationMessage,
    ReadyMessage, SessionCompleteMessage,
    TranscriptMessage, VoiceConfig,
)
from app.services.ai_service import evaluate_answer, generate_questions


# ── TTS helper ────────────────────────────────────────────────────────────────

async def _tts_base64(text: str, voice: str = "alloy") -> Optional[str]:
    """
    Convert text to speech via OpenAI TTS.
    Returns base64-encoded MP3 or None if TTS is unavailable.
    """
    if not settings.OPENAI_API_KEY:
        return None
    try:
        import openai
        client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        resp = client.audio.speech.create(
            model="tts-1",
            voice=voice,
            input=text,
            response_format="mp3",
        )
        audio_bytes = resp.content
        return base64.b64encode(audio_bytes).decode("utf-8")
    except Exception as exc:
        logger.warning(f"TTS failed (non-fatal): {exc}")
        return None


# ── STT helper ────────────────────────────────────────────────────────────────

async def _transcribe_audio(audio_bytes: bytes, language: str = "en") -> str:
    """
    Transcribe audio bytes (webm/wav/mp3) using OpenAI Whisper API.
    Falls back to empty string if API key is missing.
    """
    if not settings.OPENAI_API_KEY:
        logger.warning("Whisper transcription skipped — OPENAI_API_KEY not set.")
        return ""

    try:
        import openai

        client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

        with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name

        try:
            with open(tmp_path, "rb") as f:
                result = await client.audio.transcriptions.create(
                    model="whisper-1",
                    file=f,
                    language=language if language != "auto" else None,
                    response_format="text",
                )
            return result.strip() if isinstance(result, str) else str(result).strip()
        finally:
            os.unlink(tmp_path)
    except Exception as exc:
        logger.error(f"Whisper transcription error: {exc}")
        return ""


# ── Voice Session ─────────────────────────────────────────────────────────────

class VoiceSession:
    """
    Stateful voice interview session tied to a single WebSocket connection.

    Usage:
        session = VoiceSession(config, send_fn)
        await session.start()
        await session.push_audio_chunk(base64_data)
        await session.end_turn()
        await session.end_session()
    """

    def __init__(self, config: VoiceConfig, send: Callable):
        self.config = config
        self._send = send               # async callable: send(dict) → None

        self.questions: list[str] = []
        self.current_idx: int = 0
        self.answers: list[str] = []
        self.evaluations: list[dict] = []
        self._audio_buffer: bytearray = bytearray()
        self._started_at: float = time.time()
        self._done: bool = False

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    async def start(self) -> None:
        """Generate questions and send the first one."""
        self.questions = await asyncio.to_thread(
            generate_questions,
            self.config.interview_type,
            self.config.role or "General",
            self.config.difficulty,
            self.config.company,
            self.config.num_questions,
        )

        if not self.questions:
            await self._send_error("Could not generate questions. Check AI provider config.")
            return

        await self._send_question(0)

    async def push_audio_chunk(self, b64_data: str) -> None:
        """Buffer a base64-encoded audio chunk from the client."""
        try:
            chunk = base64.b64decode(b64_data)
            self._audio_buffer.extend(chunk)
        except Exception as exc:
            logger.warning(f"Invalid audio chunk: {exc}")

    async def end_turn(self) -> None:
        """
        User stopped speaking — transcribe buffer, evaluate answer, advance.
        """
        if self._done:
            return

        audio_bytes = bytes(self._audio_buffer)
        self._audio_buffer = bytearray()

        # Transcribe
        if audio_bytes:
            transcript = await _transcribe_audio(audio_bytes, self.config.language)
        else:
            transcript = ""

        # Send transcript back immediately
        await self._send(TranscriptMessage(text=transcript, is_final=True).model_dump())

        # Evaluate (run in thread so WS event loop stays free)
        question_text = self.questions[self.current_idx]
        eval_result = await asyncio.to_thread(
            evaluate_answer,
            question_text,
            transcript or "(no answer provided)",
            self.config.interview_type,
            self.config.difficulty,
        )

        self.answers.append(transcript)
        eval_dict = eval_result.model_dump()
        self.evaluations.append(eval_dict)

        # Send evaluation
        await self._send(EvaluationMessage(
            question=question_text,
            answer=transcript,
            scores=eval_dict["scores"],
            strengths=eval_dict["strengths"],
            weaknesses=eval_dict["weaknesses"],
            suggested_improvements=eval_dict["suggested_improvements"],
            ideal_answer=eval_dict["ideal_answer"],
            follow_up_questions=eval_dict["follow_up_questions"],
            detailed_feedback=eval_dict["detailed_feedback"],
            overall_score=eval_dict["scores"]["overall"],
        ).model_dump())

        # Advance to next question or finish
        self.current_idx += 1
        if self.current_idx < len(self.questions):
            await self._send_question(self.current_idx)
        else:
            await self._finish()

    async def skip(self) -> None:
        """Skip the current question without transcribing."""
        self._audio_buffer = bytearray()
        self.answers.append("")
        self.evaluations.append({})
        self.current_idx += 1
        if self.current_idx < len(self.questions):
            await self._send_question(self.current_idx)
        else:
            await self._finish()

    async def end_session(self) -> None:
        """Client requested early termination."""
        await self._finish()

    # ── Internal helpers ──────────────────────────────────────────────────────

    async def _send_question(self, idx: int) -> None:
        question_text = self.questions[idx]
        tts_audio: Optional[str] = None

        if self.config.tts_enabled:
            tts_audio = await _tts_base64(question_text, self.config.tts_voice)

        msg = AIQuestionMessage(
            text=question_text,
            question_num=idx + 1,
            total=len(self.questions),
            tts_audio=tts_audio,
        )
        await self._send(msg.model_dump())

    async def _finish(self) -> None:
        if self._done:
            return
        self._done = True

        scores = [
            e.get("scores", {}).get("overall", 0)
            for e in self.evaluations
            if e.get("scores")
        ]
        avg = round(sum(scores) / len(scores), 2) if scores else 0.0

        all_strengths: list[str] = []
        all_weaknesses: list[str] = []
        all_recommendations: list[str] = []
        for e in self.evaluations:
            all_strengths.extend(e.get("strengths", []))
            all_weaknesses.extend(e.get("weaknesses", []))
            all_recommendations.extend(e.get("suggested_improvements", []))

        duration = int(time.time() - self._started_at)

        await self._send(SessionCompleteMessage(
            total_questions=len(self.evaluations),
            average_score=avg,
            strengths=list(dict.fromkeys(all_strengths))[:5],
            weaknesses=list(dict.fromkeys(all_weaknesses))[:5],
            recommendations=list(dict.fromkeys(all_recommendations))[:5],
            duration_seconds=duration,
        ).model_dump())

    async def _send_error(self, detail: str, recoverable: bool = True) -> None:
        from app.schemas.voice import ErrorMessage
        await self._send(ErrorMessage(detail=detail, recoverable=recoverable).model_dump())
