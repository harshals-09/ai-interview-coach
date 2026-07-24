"""
ai-interview-coach/backend/app/api/v1/router.py
Aggregates all v1 endpoint routers into a single APIRouter.
"""
from fastapi import APIRouter

from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.users import router as users_router
from app.api.v1.endpoints.interviews import router as interviews_router
from app.api.v1.endpoints.analytics import router as analytics_router
from app.api.v1.endpoints.ai_generate import router as ai_router
from app.api.v1.endpoints.admin import router as admin_router
from app.api.v1.endpoints.coding import router as coding_router
from app.api.v1.endpoints.voice import router as voice_router
from app.api.v1.endpoints.reports import router as reports_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(interviews_router)
api_router.include_router(analytics_router)
api_router.include_router(ai_router)
api_router.include_router(admin_router)
api_router.include_router(coding_router)
api_router.include_router(voice_router)
api_router.include_router(reports_router)
