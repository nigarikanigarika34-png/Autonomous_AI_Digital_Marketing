"""FastAPI main application entrypoint."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import backend.models  # noqa: F401 - ensure all ORM models are registered
from backend.api import api_router
from backend.core.config import get_settings
from backend.core.logging_config import setup_logging
from backend.database.base import Base
from backend.database.session import engine

settings = get_settings()
setup_logging(settings.DEBUG)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Path(settings.REPORTS_DIR).mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description=(
        "Production multi-agent AI digital marketing intelligence platform: "
        "website analysis, competitor intelligence, brand positioning, customer personas, "
        "channel strategies, 30-day content calendars, SEO intelligence, campaign planning, "
        "strategy evaluation, and PDF report generation."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "default_ai_provider": settings.DEFAULT_AI_PROVIDER,
    }
