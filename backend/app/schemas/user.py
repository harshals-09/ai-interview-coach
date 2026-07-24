"""
ai-interview-coach/backend/app/schemas/user.py
Pydantic schemas for User — request bodies and response models.
"""
import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator


class UserBase(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_]+$")
    full_name: str = Field(..., min_length=2, max_length=120)


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=128)

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v


class UserUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=120)
    bio: Optional[str] = Field(None, max_length=500)
    target_role: Optional[str] = Field(None, max_length=120)
    experience_years: Optional[int] = Field(None, ge=0, le=50)
    skills: Optional[str] = None  # JSON-encoded list


class UserResponse(UserBase):
    id: uuid.UUID
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    target_role: Optional[str] = None
    experience_years: Optional[int] = None
    skills: Optional[str] = None
    role: str
    is_active: bool
    is_verified: bool
    created_at: datetime
    last_login: Optional[datetime] = None

    model_config = {"from_attributes": True}


class UserPublic(BaseModel):
    """Slim public-facing user representation."""
    id: uuid.UUID
    username: str
    full_name: str
    avatar_url: Optional[str] = None
    role: str

    model_config = {"from_attributes": True}
