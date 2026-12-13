"""API Router registry."""

from fastapi import APIRouter

from backend.api import (
    auth,
    business,
    campaign,
    competitors,
    content_calendar,
    dashboard_settings,
    evaluation,
    reports,
    seo,
    strategy,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(business.router)
api_router.include_router(competitors.router)
api_router.include_router(strategy.router)
api_router.include_router(content_calendar.router)
api_router.include_router(seo.router)
api_router.include_router(campaign.router)
api_router.include_router(evaluation.router)
api_router.include_router(reports.router)
api_router.include_router(dashboard_settings.router)
