"""Competitor Discovery, Analysis, and Two-Business Comparison API endpoints (Modules 2 & 10)."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.agents.orchestrator import StrategyOrchestrator
from backend.api.helpers import (
    get_owned_business,
    get_owned_competitor,
    raise_mapped_error,
)
from backend.core.rate_limit import enforce_ai_rate_limit, enforce_api_rate_limit
from backend.core.security import get_current_user
from backend.core.url_security import validate_public_url
from backend.database.session import get_db
from backend.models.competitor import Competitor, CompetitorAnalysis, CompetitorComparison
from backend.models.user import User
from backend.schemas.competitor import (
    CompetitorAnalysisResponse,
    CompetitorAnalyzeRequest,
    CompetitorCompareRequest,
    CompetitorComparisonResponse,
    CompetitorDiscoverRequest,
    CompetitorResponse,
)

router = APIRouter(
    prefix="/competitors",
    tags=["Competitor Intelligence"],
    dependencies=[Depends(enforce_api_rate_limit)],
)
orchestrator = StrategyOrchestrator()


def _serialize_competitor(db: Session, comp: Competitor) -> CompetitorResponse:
    latest = (
        db.query(CompetitorAnalysis)
        .filter(CompetitorAnalysis.competitor_id == comp.id)
        .order_by(CompetitorAnalysis.created_at.desc())
        .first()
    )
    return CompetitorResponse(
        id=comp.id,
        business_id=comp.business_id,
        name=comp.name,
        website_url=comp.website_url,
        industry=comp.industry,
        discovery_source=comp.discovery_source,
        discovery_confidence=comp.discovery_confidence,
        rationale=comp.rationale,
        created_at=comp.created_at,
        latest_analysis=(
            CompetitorAnalysisResponse.model_validate(latest) if latest else None
        ),
    )


@router.post("/discover", response_model=List[CompetitorResponse])
def discover_competitors(
    payload: CompetitorDiscoverRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    _: None = Depends(enforce_ai_rate_limit),
):
    """Discover industry competitors using AI and/or register manually supplied competitor URLs."""
    biz = get_owned_business(db, payload.business_id, current_user.id)
    try:
        saved = orchestrator.run_competitor_discovery(
            db,
            user=current_user,
            business=biz,
            manual_urls=payload.manual_urls,
            max_discover=payload.max_discover,
        )
        return [_serialize_competitor(db, c) for c in saved]
    except Exception as exc:
        raise_mapped_error(exc)


@router.post("/analyze", response_model=CompetitorAnalysisResponse)
def analyze_competitor(
    payload: CompetitorAnalyzeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    _: None = Depends(enforce_ai_rate_limit),
):
    """Crawl and analyze a competitor website (by competitor_id or competitor_url)."""
    biz = get_owned_business(db, payload.business_id, current_user.id)

    try:
        if payload.competitor_id:
            comp = get_owned_competitor(db, payload.competitor_id, current_user.id)
        elif payload.competitor_url:
            norm_url, domain = validate_public_url(payload.competitor_url, resolve_dns=True)
            comp = (
                db.query(Competitor)
                .filter(
                    Competitor.business_id == biz.id,
                    Competitor.user_id == current_user.id,
                    Competitor.website_url == norm_url,
                )
                .first()
            )
            if not comp:
                comp = Competitor(
                    business_id=biz.id,
                    user_id=current_user.id,
                    name=payload.competitor_name or domain,
                    website_url=norm_url,
                    industry=biz.industry,
                    discovery_source="manual_input",
                    discovery_confidence=1.0,
                    rationale="Manually added competitor URL.",
                )
                db.add(comp)
                db.commit()
                db.refresh(comp)
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Provide either competitor_id or competitor_url.",
            )

        analysis = orchestrator.run_competitor_analysis(
            db,
            user=current_user,
            business=biz,
            competitor=comp,
            use_playwright=payload.use_playwright,
        )
        return CompetitorAnalysisResponse.model_validate(analysis)
    except HTTPException:
        raise
    except Exception as exc:
        raise_mapped_error(exc)


@router.post("/compare", response_model=CompetitorComparisonResponse)
def compare_businesses(
    payload: CompetitorCompareRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    _: None = Depends(enforce_ai_rate_limit),
):
    """Module 10: Deep strategic comparison between user's business and a competing business."""
    biz = get_owned_business(db, payload.business_id, current_user.id)
    comp = get_owned_competitor(db, payload.competitor_id, current_user.id)
    if comp.business_id != biz.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Competitor does not belong to the selected business.",
        )
    try:
        comparison = orchestrator.run_competitor_comparison(
            db, user=current_user, business=biz, competitor=comp
        )
        return CompetitorComparisonResponse.model_validate(comparison)
    except Exception as exc:
        raise_mapped_error(exc)


@router.get("/{business_id}/comparisons", response_model=List[CompetitorComparisonResponse])
def list_comparisons(
    business_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List saved two-business comparisons for a business."""
    get_owned_business(db, business_id, current_user.id)
    items = (
        db.query(CompetitorComparison)
        .filter(
            CompetitorComparison.business_id == business_id,
            CompetitorComparison.user_id == current_user.id,
        )
        .order_by(CompetitorComparison.created_at.desc())
        .all()
    )
    return [CompetitorComparisonResponse.model_validate(x) for x in items]


@router.get("/{business_id}", response_model=List[CompetitorResponse])
def list_competitors(
    business_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all discovered or manually added competitors for a business."""
    get_owned_business(db, business_id, current_user.id)
    comps = (
        db.query(Competitor)
        .filter(Competitor.business_id == business_id, Competitor.user_id == current_user.id)
        .order_by(Competitor.created_at.desc())
        .all()
    )
    return [_serialize_competitor(db, c) for c in comps]
