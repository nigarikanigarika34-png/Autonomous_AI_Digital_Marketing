"""Business & Website Analysis API endpoints."""

from typing import Any, Dict, List

from fastapi import APIRouter, BackgroundTasks, Depends, status
from sqlalchemy.orm import Session

from backend.agents.orchestrator import StrategyOrchestrator
from backend.api.helpers import get_owned_business, raise_mapped_error
from backend.core.rate_limit import enforce_ai_rate_limit, enforce_api_rate_limit
from backend.core.security import get_current_user
from backend.core.url_security import validate_public_url
from backend.database.session import get_db
from backend.models.business import Business, WebsiteAnalysis
from backend.models.competitor import Competitor
from backend.models.strategy import MarketingStrategy
from backend.models.user import User
from backend.schemas.business import (
    BusinessAnalyzeRequest,
    BusinessDetailResponse,
    BusinessResponse,
    WebsiteAnalysisResponse,
)
from backend.services.job_manager import create_job, run_job_in_background

router = APIRouter(
    prefix="/business",
    tags=["Business & Website Analysis"],
    dependencies=[Depends(enforce_api_rate_limit)],
)
orchestrator = StrategyOrchestrator()


@router.post("/analyze")
def analyze_business_website(
    payload: BusinessAnalyzeRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    _: None = Depends(enforce_ai_rate_limit),
) -> Dict[str, Any]:
    """
    Validate and crawl a business website, then generate a structured website intelligence report.
    Supports synchronous execution or asynchronous background job execution (`run_async=true`).
    """
    try:
        # Always validate SSRF synchronously before returning or queuing
        validate_public_url(payload.website_url, resolve_dns=True)
    except Exception as exc:
        raise_mapped_error(exc)

    if payload.run_async:
        job = create_job(db, user_id=current_user.id, job_type="website_analysis")
        user_id = current_user.id

        def _worker(bg_db: Session, progress_cb):
            bg_user = bg_db.query(User).filter(User.id == user_id).first()
            res = orchestrator.run_business_analysis(
                bg_db,
                user=bg_user,
                website_url=payload.website_url,
                business_name=payload.business_name,
                industry_hint=payload.industry_hint,
                location_hint=payload.location_hint,
                use_playwright=payload.use_playwright,
                progress_cb=progress_cb,
            )
            return {
                "business_id": res["business"].id,
                "analysis_id": res["analysis"].id,
            }

        background_tasks.add_task(run_job_in_background, job.id, _worker)
        return {"mode": "async", "job_id": job.id, "status": job.status}

    try:
        result = orchestrator.run_business_analysis(
            db,
            user=current_user,
            website_url=payload.website_url,
            business_name=payload.business_name,
            industry_hint=payload.industry_hint,
            location_hint=payload.location_hint,
            use_playwright=payload.use_playwright,
        )
        return {
            "mode": "sync",
            "business": BusinessResponse.model_validate(result["business"]),
            "analysis": WebsiteAnalysisResponse.model_validate(result["analysis"]),
        }
    except Exception as exc:
        raise_mapped_error(exc)


@router.get("", response_model=List[BusinessResponse])
def list_businesses(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all analyzed businesses belonging to the authenticated user."""
    items = (
        db.query(Business)
        .filter(Business.user_id == current_user.id)
        .order_by(Business.updated_at.desc())
        .all()
    )
    return [BusinessResponse.model_validate(b) for b in items]


@router.get("/{id}", response_model=BusinessDetailResponse)
def get_business_detail(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get business overview, latest website analysis, and module counts."""
    biz = get_owned_business(db, id, current_user.id)
    latest_analysis = (
        db.query(WebsiteAnalysis)
        .filter(WebsiteAnalysis.business_id == biz.id, WebsiteAnalysis.user_id == current_user.id)
        .order_by(WebsiteAnalysis.created_at.desc())
        .first()
    )
    comp_count = (
        db.query(Competitor)
        .filter(Competitor.business_id == biz.id, Competitor.user_id == current_user.id)
        .count()
    )
    strat_count = (
        db.query(MarketingStrategy)
        .filter(MarketingStrategy.business_id == biz.id, MarketingStrategy.user_id == current_user.id)
        .count()
    )
    return BusinessDetailResponse(
        **BusinessResponse.model_validate(biz).model_dump(),
        latest_analysis=(
            WebsiteAnalysisResponse.model_validate(latest_analysis) if latest_analysis else None
        ),
        competitors_count=comp_count,
        strategies_count=strat_count,
    )


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_business(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a business and all its associated analyses/strategies."""
    biz = get_owned_business(db, id, current_user.id)
    db.delete(biz)
    db.commit()
    return None
