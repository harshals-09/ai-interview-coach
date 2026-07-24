"""
ai-interview-coach/backend/app/main.py
FastAPI application factory.
"""
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.websockets import WebSocketState

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.logging import configure_logging, logger
from app.db.base import Base, engine

# ── Bootstrap ─────────────────────────────────────────────────────────────────

configure_logging()


def create_tables() -> None:
    """Create all ORM-defined tables if they don't exist (dev shortcut).
    In production use Alembic migrations instead."""
    import app.models.user       # noqa — ensure models are registered
    import app.models.interview  # noqa
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables ensured.")


def _auto_seed() -> None:
    """
    Automatically seed the question bank on first startup.
    Runs only when the questions table is empty — safe to call on every boot.
    Respects the AUTO_SEED env variable (default True in non-production).
    """
    import os
    auto = os.getenv("AUTO_SEED", "true").lower() not in ("false", "0", "no")
    if not auto:
        return
    try:
        from app.db.seed import run_seed
        result = run_seed(force=False)
        if result["inserted"] > 0:
            logger.info(f"Auto-seeded {result['inserted']} questions into the bank.")
    except Exception as exc:
        # Never crash startup due to seed failure
        logger.warning(f"Auto-seed skipped (non-fatal): {exc}")


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="Production-ready AI Interview Coach API",
        docs_url="/docs" if settings.DEBUG else None,
        redoc_url="/redoc" if settings.DEBUG else None,
        openapi_url="/openapi.json" if settings.DEBUG else None,
    )

    # ── Middleware ────────────────────────────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(GZipMiddleware, minimum_size=1000)

    # ── Routes ────────────────────────────────────────────────────────────────
    app.include_router(api_router)

    # ── Events ───────────────────────────────────────────────────────────────
    @app.on_event("startup")
    def on_startup():
        create_tables()
        _auto_seed()
        logger.info(f"🚀 {settings.APP_NAME} started [{settings.ENVIRONMENT}]")

    @app.on_event("shutdown")
    def on_shutdown():
        logger.info("Shutting down...")

    # ── Health check ─────────────────────────────────────────────────────────
    @app.get("/health", tags=["Health"])
    def health():
        return {"status": "ok", "version": settings.APP_VERSION}

    return app


app = create_app()
