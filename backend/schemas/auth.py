"""Pydantic schemas for authentication and user settings."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserRegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=255)
    password: str = Field(min_length=8, max_length=128)
    company_name: Optional[str] = Field(default=None, max_length=255)


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    full_name: str
    company_name: Optional[str] = None
    is_active: bool
    preferred_ai_provider: str
    preferred_model: Optional[str] = None
    theme_preference: str
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class UserSettingsResponse(BaseModel):
    full_name: str
    email: EmailStr
    company_name: Optional[str] = None
    preferred_ai_provider: str
    preferred_model: Optional[str] = None
    theme_preference: str
    has_gemini_key: bool
    has_anthropic_key: bool
    has_openai_key: bool
    server_has_gemini_key: bool
    server_has_anthropic_key: bool
    server_has_openai_key: bool


class UserSettingsUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=255)
    company_name: Optional[str] = Field(default=None, max_length=255)
    preferred_ai_provider: Optional[str] = Field(
        default=None, pattern="^(gemini|anthropic|openai)$"
    )
    preferred_model: Optional[str] = Field(default=None, max_length=100)
    theme_preference: Optional[str] = Field(default=None, pattern="^(light|dark)$")
    gemini_api_key: Optional[str] = Field(default=None, max_length=512)
    anthropic_api_key: Optional[str] = Field(default=None, max_length=512)
    openai_api_key: Optional[str] = Field(default=None, max_length=512)
    current_password: Optional[str] = None
    new_password: Optional[str] = Field(default=None, min_length=8, max_length=128)
