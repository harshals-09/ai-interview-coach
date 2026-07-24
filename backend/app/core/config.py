"""
ai-interview-coach/backend/app/core/config.py
Central application settings using Pydantic BaseSettings.
All values are read from environment variables / .env file.
"""
from functools import lru_cache
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # ── App ──────────────────────────────────────────────────────────────────
    APP_NAME: str = "AI Interview Coach"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "production"

    # ── Database ─────────────────────────────────────────────────────────────
    DATABASE_URL: str

    # ── JWT ──────────────────────────────────────────────────────────────────
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # ── AI Providers ─────────────────────────────────────────────────────────
    OPENAI_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None
    DEFAULT_AI_PROVIDER: str = "openai"  # openai | gemini | ollama

    # ── Redis ────────────────────────────────────────────────────────────────
    REDIS_URL: str = "redis://localhost:6379/0"

    # ── Code Execution (Judge0) ───────────────────────────────────────────────
    JUDGE0_API_URL: Optional[str] = None   # e.g. https://judge0-ce.p.rapidapi.com
    JUDGE0_API_KEY: Optional[str] = None   # X-Auth-Token header value

    # ── Storage ──────────────────────────────────────────────────────────────
    STORAGE_BACKEND: str = "local"
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    AWS_REGION: str = "us-east-1"
    AWS_BUCKET_NAME: Optional[str] = None

    # ── Email / SMTP ──────────────────────────────────────────────────────────
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM_NAME: str = "AI Interview Coach"
    SMTP_FROM_EMAIL: str = "noreply@ai-interview-coach.app"
    SMTP_USE_TLS: bool = True

    # ── Frontend base URL (used in email links) ───────────────────────────────
    FRONTEND_URL: str = "http://localhost:3000"

    # ── Celery ────────────────────────────────────────────────────────────────
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    # ── Weekly report schedule ────────────────────────────────────────────────
    WEEKLY_REPORT_DAY: int = 0        # 0 = Monday (crontab weekday)
    WEEKLY_REPORT_HOUR: int = 8       # 08:00 UTC
    WEEKLY_REPORT_ENABLED: bool = True

    # ── CORS ─────────────────────────────────────────────────────────────────
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
