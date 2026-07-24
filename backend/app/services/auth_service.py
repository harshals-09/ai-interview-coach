"""
ai-interview-coach/backend/app/services/auth_service.py
Business logic for user registration, login, token refresh.
"""
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.security import (
    hash_password, verify_password,
    create_access_token, create_refresh_token, decode_token,
)
from app.models.user import User
from app.schemas.auth import LoginRequest, TokenResponse
from app.schemas.user import UserCreate
from app.core.logging import logger


class AuthError(Exception):
    """Raised for authentication / authorization failures."""


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.query(User).filter(User.email == email).first()


def get_user_by_id(db: Session, user_id: UUID) -> Optional[User]:
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    return db.query(User).filter(User.username == username).first()


def register_user(db: Session, payload: UserCreate) -> User:
    """Create a new user. Raises AuthError on duplicate email/username."""
    if get_user_by_email(db, payload.email):
        raise AuthError("A user with this email already exists.")
    if get_user_by_username(db, payload.username):
        raise AuthError("Username is already taken.")

    user = User(
        email=payload.email,
        username=payload.username,
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    logger.info(f"New user registered: {user.email}")

    # Dispatch welcome email asynchronously (non-blocking, best-effort)
    try:
        from app.worker.tasks import send_welcome_email
        send_welcome_email.delay(str(user.id))
    except Exception:
        pass   # Celery may not be running in dev — silent skip

    return user


def login_user(db: Session, payload: LoginRequest) -> TokenResponse:
    """Authenticate and return JWT tokens. Raises AuthError on failure."""
    user = get_user_by_email(db, payload.email)
    if not user or not verify_password(payload.password, user.hashed_password):
        raise AuthError("Invalid email or password.")
    if not user.is_active:
        raise AuthError("Account is deactivated. Contact support.")

    # Update last login
    user.last_login = datetime.now(timezone.utc)
    db.commit()

    access = create_access_token(str(user.id))
    refresh = create_refresh_token(str(user.id))
    logger.info(f"User logged in: {user.email}")
    return TokenResponse(access_token=access, refresh_token=refresh)


def refresh_access_token(db: Session, refresh_token: str) -> TokenResponse:
    """Issue a new access token from a valid refresh token."""
    payload = decode_token(refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise AuthError("Invalid or expired refresh token.")

    user = get_user_by_id(db, UUID(payload["sub"]))
    if not user or not user.is_active:
        raise AuthError("User not found or deactivated.")

    access = create_access_token(str(user.id))
    new_refresh = create_refresh_token(str(user.id))
    return TokenResponse(access_token=access, refresh_token=new_refresh)
