"""Marketing Strategy, Brand Positioning, and Customer Persona API endpoints."""

from typing import Any, Dict, List

from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy.orm import Session

from backend.agents.orchestrator import StrategyOrchestrator
from backend.api.helpers import (
    get_owned_business,
    get_owned_strategy,
    raise_mapped_error,
)
from backend.core.rate_limit import enforce_ai_rate_limit, enforce_api_rate_limit
from backend.core.security import get_current_user
from backend.database.session import get_db
from backend.models.strategy import (
    BrandPositioning,
    CustomerPersona,
    MarketingStrategy,
    PlatformStrategy,
)
from backend.models.user import User
from backend.schemas.strategy import (
    BrandPositioningResponse,
    CustomerPersonaResponse,
    MarketingStrategyResponse,
    PlatformStrategyResponse,
    StrategyGenerateRequest,
)
from backend.services.job_manager import create_job, run_job_in_background

router = APIRouter(
    prefix="/strategy",
    tags=["Marketing Strategy, Brand & Personas"],
    dependencies=[Depends(enforce_api_rate_limit)],
)
orchestrator = StrategyOrchestrator()


def _serialize_strategy(db: Session, strat: MarketingStrategy) -> MarketingStrategyResponse:
    platforms = (
        db.query(PlatformStrategy)
        .filter(PlatformStrategy.strategy_id == strat.id)
        .all()
    )
    bp = (
        db.query(BrandPositioning)
        .filter(BrandPositioning.business_id == strat.business_id)
        .order_by(BrandPositioning.created_at.desc())
        .first()
    )
    personas = (
        db.query(CustomerPersona)
        .filter(CustomerPersona.business_id == strat.business_id)
        .order_by(CustomerPersona.created_at.desc())
        .all()
    )
    return MarketingStrategyResponse(
        id=strat.id,
        business_id=strat.business_id,
        title=strat.title,
        executive_summary=strat.executive_summary,
        overall_objectives=strat.overall_objectives,
        target_segments=strat.target_segments,
        key_recommendations=strat.key_recommendations,
        status=strat.status,
        created_at=strat.created_at,
        platform_strategies=[PlatformStrategyResponse.model_validate(p) for p in platforms],
        brand_positioning=BrandPositioningResponse.model_validate(bp) if bp else None,
        personas=[CustomerPersonaResponse.model_validate(p) for p in personas],
    )


@router.post("/generate")
def generate_strategy(
    payload: StrategyGenerateRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    _: None = Depends(enforce_ai_rate_limit),
) -> Dict[str, Any]:
    """Generate brand positioning, customer personas, and platform-specific marketing strategies."""
    biz = get_owned_business(db, payload.business_id, current_user.id)

    if payload.run_async:
        job = create_job(
            db,
            user_id=current_user.id,
            business_id=biz.id,
            job_type="strategy_generation",
        )
        user_id = current_user.id
        biz_id = biz.id

        def _worker(bg_db: Session, progress_cb):
            bg_user = bg_db.query(User).filter(User.id == user_id).first()
            bg_biz = get_owned_business(bg_db, biz_id, user_id)
            res = orchestrator.run_full_strategy_generation(
                bg_db,
                user=bg_user,
                business=bg_biz,
                include_brand_positioning=payload.include_brand_positioning,
                include_personas=payload.include_personas,
                include_platform_strategies=payload.include_platform_strategies,
                persona_count=payload.persona_count,
                progress_cb=progress_cb,
            )
            return {"business_id": biz_id, "strategy_id": res["strategy"].id}

        background_tasks.add_task(run_job_in_background, job.id, _worker)
        return {"mode": "async", "job_id": job.id, "status": job.status}

    try:
        res = orchestrator.run_full_strategy_generation(
            db,
            user=current_user,
            business=biz,
            include_brand_positioning=payload.include_brand_positioning,
            include_personas=payload.include_personas,
            include_platform_strategies=payload.include_platform_strategies,
            persona_count=payload.persona_count,
        )
        return {
            "mode": "sync",
            "strategy": _serialize_strategy(db, res["strategy"]),
        }
    except Exception as exc:
        raise_mapped_error(exc)


@router.get("/business/{business_id}", response_model=List[MarketingStrategyResponse])
def list_business_strategies(
    business_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all marketing strategies for a specific business."""
    get_owned_business(db, business_id, current_user.id)
    strategies = (
        db.query(MarketingStrategy)
        .filter(
            MarketingStrategy.business_id == business_id,
            MarketingStrategy.user_id == current_user.id,
        )
        .order_by(MarketingStrategy.created_at.desc())
        .all()
    )
    return [_serialize_strategy(db, s) for s in strategies]


@router.get("/business/{business_id}/brand-positioning", response_model=List[BrandPositioningResponse])
def list_brand_positioning(
    business_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    get_owned_business(db, business_id, current_user.id)
    items = (
        db.query(BrandPositioning)
        .filter(
            BrandPositioning.business_id == business_id,
            BrandPositioning.user_id == current_user.id,
        )
        .order_by(BrandPositioning.created_at.desc())
        .all()
    )
    return [BrandPositioningResponse.model_validate(i) for i in items]


@router.get("/business/{business_id}/personas", response_model=List[CustomerPersonaResponse])
def list_personas(
    business_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    get_owned_business(db, business_id, current_user.id)
    items = (
        db.query(CustomerPersona)
        .filter(
            CustomerPersona.business_id == business_id,
            CustomerPersona.user_id == current_user.id,
        )
        .order_by(CustomerPersona.created_at.desc())
        .all()
    )
    return [CustomerPersonaResponse.model_validate(i) for i in items]


@router.get("/{id}", response_model=MarketingStrategyResponse)
def get_strategy_by_id(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve a single marketing strategy along with platform strategies, brand positioning, and personas."""
    strat = get_owned_strategy(db, id, current_user.id)
    return _serialize_strategy(db, strat)
