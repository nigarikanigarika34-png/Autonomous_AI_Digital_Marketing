"""User ORM model for authentication, user isolation, and AI preferences."""

from typing import Optional

from sqlalchemy import Boolean, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database.base import Base, TimestampMixin


class User(TimestampMixin, Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    company_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # User-level preferences & encrypted server-side optional API keys
    preferred_ai_provider: Mapped[str] = mapped_column(String(50), default="gemini", nullable=False)
    preferred_model: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    theme_preference: Mapped[str] = mapped_column(String(20), default="dark", nullable=False)
    encrypted_gemini_key: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    encrypted_anthropic_key: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    encrypted_openai_key: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    businesses = relationship("Business", back_populates="owner", cascade="all, delete-orphan")
    jobs = relationship("AnalysisJob", back_populates="user", cascade="all, delete-orphan")
