"""Core application configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BASE_DIR.parent


class Settings(BaseSettings):
    """Application settings validated via Pydantic Settings."""

    model_config = SettingsConfigDict(
        env_file=(str(ROOT_DIR / ".env"), str(BASE_DIR / ".env")),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "Autonomous AI Digital Marketing Strategist"
    APP_ENV: str = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api"

    # Security
    JWT_SECRET_KEY: str = Field(
        default="dev-only-insecure-secret-change-me-in-production-32chars"
    )
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # Database (PostgreSQL in production/Docker, SQLite fallback locally)
    DATABASE_URL: str = f"sqlite:///{(BASE_DIR / 'marketing_strategist.db').as_posix()}"

    # CORS
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    # AI / LLM Providers
    DEFAULT_AI_PROVIDER: str = "gemini"
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3.7-flash"
    ANTHROPIC_API_KEY: str = ""
    ANTHROPIC_MODEL: str = "claude-sonnet-4-20250514"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"

    # Optional external SEO metrics provider
    SEO_PROVIDER: str = ""
    SEO_API_KEY: str = ""

    # Crawling & SSRF settings
    CRAWL_TIMEOUT_SECONDS: int = 15
    CRAWL_MAX_PAGES: int = 6
    CRAWL_MAX_BYTES: int = 2 * 1024 * 1024
    CRAWL_USER_AGENT: str = (
        "AutonomousMarketingStrategistBot/1.0 (+https://example.com/bot)"
    )
    ENABLE_PLAYWRIGHT: bool = False

    # Rate Limiting
    RATE_LIMIT_REQUESTS_PER_MINUTE: int = 60
    RATE_LIMIT_AI_PER_MINUTE: int = 20

    # Storage
    REPORTS_DIR: str = str(BASE_DIR / "generated_reports")

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
