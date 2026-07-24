"""
ai-interview-coach/backend/app/api/v1/endpoints/ai_generate.py
AI-powered question generation and voice transcription endpoints.
"""
import os, tempfile
from typing import List

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from pydantic import BaseModel

from app.api.v1.deps import get_current_user
from app.models.user import User
from app.services.ai_service import generate_questions
from app.core.config import settings

router = APIRouter(prefix="/ai", tags=["AI"])


class GenerateQuestionsRequest(BaseModel):
    interview_type: str
    role: str
    difficulty: str = "medium"
    company: str = ""
    count: int = 5


class GenerateQuestionsResponse(BaseModel):
    questions: List[str]


@router.post("/generate-questions", response_model=GenerateQuestionsResponse)
def gen_questions(
    payload: GenerateQuestionsRequest,
    _: User = Depends(get_current_user),
):
    """Use the configured LLM to generate fresh interview questions."""
    questions = generate_questions(
        payload.interview_type,
        payload.role,
        payload.difficulty,
        payload.company,
        payload.count,
    )
    return {"questions": questions}


@router.post("/transcribe")
async def transcribe_audio(
    file: UploadFile = File(...),
    _: User = Depends(get_current_user),
):
    """
    Transcribe an uploaded audio file using OpenAI Whisper.
    Accepts: mp3, mp4, wav, webm, m4a, ogg.
    """
    if not settings.OPENAI_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Transcription requires an OpenAI API key.",
        )

    allowed = {".mp3", ".mp4", ".wav", ".webm", ".m4a", ".ogg"}
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in allowed:
        raise HTTPException(status_code=400, detail=f"Unsupported audio format: {ext}")

    import openai
    client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)

    with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    try:
        with open(tmp_path, "rb") as audio:
            result = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio,
                response_format="text",
            )
        return {"transcript": result}
    finally:
        os.unlink(tmp_path)
