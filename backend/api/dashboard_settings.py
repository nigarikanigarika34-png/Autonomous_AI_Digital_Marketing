"""Dashboard Summary, Background Jobs, and User Settings API endpoints."""

from collections import Counter
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.core.config import get_settings
from backend.core.crypto import decrypt_secret, encrypt_secret
from backend.core.rate_limit import enforce_api_rate_limit
from backend.core.security import get_current_user, hash_password, verify_password
from backend.database.session import get_db
from backend.models.business import Business
from backend.models.competitor import Competitor
from backend.models.marketing_modules import (
    ContentCalendarItem,
    SEORecommendation,
    StrategyEvaluation,
)
from backend.models.operations import AnalysisJob
from backend.models.strategy import MarketingStrategy
from backend.models.user import User
from backend.schemas.auth import UserSettingsResponse, UserSettingsUpdateRequest
from backend.schemas.operations import AnalysisJobResponse, DashboardSummaryResponse

router = APIRouter(
    tags=["Dashboard, Jobs & Settings"],
    dependencies=[Depends(enforce_api_rate_limit)],
)


@router.get("/dashboard/summary", response_model=DashboardSummaryResponse)
def get_dashboard_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Aggregate real metrics from the database for the main dashboard overview."""
    businesses = (
        db.query(Business)
        .filter(Business.user_id == current_user.id)
        .order_by(Business.updated_at.desc())
        .all()
    )
    competitors_count = (
        db.query(Competitor).filter(Competitor.user_id == current_user.id).count()
    )
    strategies = (
        db.query(MarketingStrategy)
        .filter(MarketingStrategy.user_id == current_user.id)
        .all()
    )
    cal_count = (
        db.query(ContentCalendarItem)
        .filter(ContentCalendarItem.user_id == current_user.id)
        .count()
    )
    expected_cal = max(1, len(strategies) * 30) if strategies else 0
    cal_progress = (
        round(min(100.0, (cal_count / expected_cal) * 100.0), 1)
        if expected_cal > 0
        else 0.0
    )

    seo_recs = (
        db.query(SEORecommendation)
        .filter(SEORecommendation.user_id == current_user.id)
        .all()
    )
    seo_opps = sum(
        len(r.primary_keywords or [])
        + len(r.secondary_keywords or [])
        + len(r.long_tail_keywords or [])
        for r in seo_recs
    )

    evals = (
        db.query(StrategyEvaluation)
        .filter(StrategyEvaluation.user_id == current_user.id)
        .order_by(StrategyEvaluation.created_at.asc())
        .all()
    )
    avg_eval = (
        round(sum(e.overall_score for e in evals) / len(evals), 1) if evals else None
    )

    industry_counter = Counter((b.industry or "Uncategorized") for b in businesses)
    businesses_by_industry = [
        {"industry": k, "count": v} for k, v in industry_counter.items()
    ]

    eval_history = [
        {
            "id": e.id,
            "strategy_id": e.strategy_id,
            "score": e.overall_score,
            "date": e.created_at.strftime("%Y-%m-%d"),
        }
        for e in evals[-10:]
    ]

    recent = [
        {
            "id": b.id,
            "name": b.name,
            "website_url": b.website_url,
            "industry": b.industry or "Pending classification",
            "updated_at": b.updated_at.isoformat(),
        }
        for b in businesses[:6]
    ]

    return DashboardSummaryResponse(
        total_analyzed_businesses=len(businesses),
        competitors_identified=competitors_count,
        generated_strategies=len(strategies),
        content_calendar_items_count=cal_count,
        content_calendar_progress_pct=cal_progress,
        seo_opportunities_count=seo_opps,
        average_evaluation_score=avg_eval,
        recent_analyses=recent,
        businesses_by_industry=businesses_by_industry,
        evaluation_score_history=eval_history,
    )


@router.get("/jobs", response_model=List[AnalysisJobResponse])
def list_jobs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List recent background analysis jobs for the authenticated user."""
    items = (
        db.query(AnalysisJob)
        .filter(AnalysisJob.user_id == current_user.id)
        .order_by(AnalysisJob.created_at.desc())
        .limit(20)
        .all()
    )
    return [AnalysisJobResponse.model_validate(j) for j in items]


@router.get("/jobs/{job_id}", response_model=AnalysisJobResponse)
def get_job_status(
    job_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Poll status and stage logs of a background job."""
    job = (
        db.query(AnalysisJob)
        .filter(AnalysisJob.id == job_id, AnalysisJob.user_id == current_user.id)
        .first()
    )
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis job not found.",
        )
    return AnalysisJobResponse.model_validate(job)


def _build_settings_response(user: User) -> UserSettingsResponse:
    settings = get_settings()
    return UserSettingsResponse(
        full_name=user.full_name,
        email=user.email,
        company_name=user.company_name,
        preferred_ai_provider=user.preferred_ai_provider,
        preferred_model=user.preferred_model,
        theme_preference=user.theme_preference,
        has_gemini_key=bool(decrypt_secret(user.encrypted_gemini_key or "")),
        has_anthropic_key=bool(decrypt_secret(user.encrypted_anthropic_key or "")),
        has_openai_key=bool(decrypt_secret(user.encrypted_openai_key or "")),
        server_has_gemini_key=bool(settings.GEMINI_API_KEY),
        server_has_anthropic_key=bool(settings.ANTHROPIC_API_KEY),
        server_has_openai_key=bool(settings.OPENAI_API_KEY),
    )


@router.get("/settings", response_model=UserSettingsResponse)
def get_user_settings(current_user: User = Depends(get_current_user)):
    """Fetch user preferences and masked provider key availability."""
    return _build_settings_response(current_user)


@router.put("/settings", response_model=UserSettingsResponse)
def update_user_settings(
    payload: UserSettingsUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update profile, AI provider/model preferences, theme, password, or encrypted API keys."""
    if payload.full_name is not None:
        current_user.full_name = payload.full_name.strip()
    if payload.company_name is not None:
        current_user.company_name = payload.company_name.strip()
    if payload.preferred_ai_provider is not None:
        current_user.preferred_ai_provider = payload.preferred_ai_provider
    if payload.preferred_model is not None:
        current_user.preferred_model = payload.preferred_model.strip() or None
    if payload.theme_preference is not None:
        current_user.theme_preference = payload.theme_preference

    if payload.gemini_api_key is not None:
        current_user.encrypted_gemini_key = (
            encrypt_secret(payload.gemini_api_key.strip())
            if payload.gemini_api_key.strip()
            else None
        )
    if payload.anthropic_api_key is not None:
        current_user.encrypted_anthropic_key = (
            encrypt_secret(payload.anthropic_api_key.strip())
            if payload.anthropic_api_key.strip()
            else None
        )
    if payload.openai_api_key is not None:
        current_user.encrypted_openai_key = (
            encrypt_secret(payload.openai_api_key.strip())
            if payload.openai_api_key.strip()
            else None
        )

    if payload.new_password:
        if not payload.current_password or not verify_password(
            payload.current_password, current_user.hashed_password
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect.",
            )
        current_user.hashed_password = hash_password(payload.new_password)

    db.commit()
    db.refresh(current_user)
    return _build_settings_response(current_user)
