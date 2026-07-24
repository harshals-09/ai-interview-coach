"""
ai-interview-coach/backend/app/core/logging.py
Structured JSON logging for production; pretty console for development.
"""
import logging
import sys
from app.core.config import settings

LOG_FORMAT_DEV = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
LOG_FORMAT_PROD = '{"time":"%(asctime)s","level":"%(levelname)s","logger":"%(name)s","msg":"%(message)s"}'


def configure_logging() -> None:
    fmt = LOG_FORMAT_DEV if settings.DEBUG else LOG_FORMAT_PROD
    logging.basicConfig(
        level=logging.DEBUG if settings.DEBUG else logging.INFO,
        format=fmt,
        stream=sys.stdout,
    )
    # Suppress noisy third-party loggers
    for noisy in ("httpx", "httpcore", "uvicorn.access"):
        logging.getLogger(noisy).setLevel(logging.WARNING)


logger = logging.getLogger("ai_interview_coach")
