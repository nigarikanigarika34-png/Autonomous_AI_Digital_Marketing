"""Marketing Campaign Planner API endpoints (Module 8)."""

from typing import List

from fastapi import APIRouter, Depends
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
from backend.models.marketing_modules import MarketingCampaign
from backend.models.strategy import CustomerPersona, PlatformStrategy
from backend.models.user import User
from backend.schemas.marketing_modules import (
    CampaignGenerateRequest,
    MarketingCampaignResponse,
)

router = APIRouter(
    prefix="/campaign",
    tags=["Marketing Campaign Planner"],
    dependencies=[Depends(enforce_api_rate_limit)],
)
orchestrator = StrategyOrchestrator()


@router.post("/generate", response_model=List[MarketingCampaignResponse])
def generate_campaigns(
    payload: CampaignGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    _: None = Depends(enforce_ai_rate_limit),
):
    """Generate multi-channel campaigns and deterministic budget allocations for a user's budget."""
    strat = get_owned_strategy(db, payload.strategy_id, current_user.id)
    biz = get_owned_business(db, strat.business_id, current_user.id)
    biz_ctx = orchestrator.build_business_context(db, biz)

    platforms = (
        db.query(PlatformStrategy)
        .filter(PlatformStrategy.strategy_id == strat.id)
        .all()
    )
    personas = (
        db.query(CustomerPersona)
        .filter(CustomerPersona.business_id == biz.id)
        .all()
    )

    try:
        camp_dicts = orchestrator.campaign_planning.execute(
            business_profile=biz_ctx,
            strategy_summary={
                "title": strat.title,
                "objectives": strat.overall_objectives,
                "platforms": [p.platform for p in platforms],
            },
            personas=[
                {"name": p.name, "pain_points": p.pain_points, "platforms": p.preferred_social_platforms}
                for p in personas
            ],
            total_budget=payload.total_budget,
            currency=payload.currency,
            duration=payload.duration,
            primary_goal=payload.primary_goal,
            user=current_user,
        )

        # Replace previous campaign batch for this strategy so totals always match user's latest budget
        db.query(MarketingCampaign).filter(
            MarketingCampaign.strategy_id == strat.id,
            MarketingCampaign.user_id == current_user.id,
        ).delete()

        created: List[MarketingCampaign] = []
        for c in camp_dicts:
            row = MarketingCampaign(
                strategy_id=strat.id,
                business_id=biz.id,
                user_id=current_user.id,
                **c,
            )
            db.add(row)
            created.append(row)
        db.commit()
        for row in created:
            db.refresh(row)
        return [MarketingCampaignResponse.model_validate(r) for r in created]
    except Exception as exc:
        raise_mapped_error(exc)


@router.get("/{strategy_id}", response_model=List[MarketingCampaignResponse])
def list_campaigns(
    strategy_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Fetch planned marketing campaigns for a strategy."""
    get_owned_strategy(db, strategy_id, current_user.id)
    items = (
        db.query(MarketingCampaign)
        .filter(
            MarketingCampaign.strategy_id == strategy_id,
            MarketingCampaign.user_id == current_user.id,
        )
        .order_by(MarketingCampaign.recommended_budget.desc())
        .all()
    )
    return [MarketingCampaignResponse.model_validate(i) for i in items]
