"""AI Strategy Evaluation Engine API endpoints (Module 9)."""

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
from backend.models.competitor import Competitor
from backend.models.marketing_modules import (
    ContentCalendarItem,
    MarketingCampaign,
    SEORecommendation,
    StrategyEvaluation,
)
from backend.models.strategy import PlatformStrategy
from backend.models.user import User
from backend.schemas.marketing_modules import (
    StrategyEvaluateRequest,
    StrategyEvaluationResponse,
)

router = APIRouter(
    prefix="/strategy",
    tags=["Strategy Evaluation"],
    dependencies=[Depends(enforce_api_rate_limit)],
)
orchestrator = StrategyOrchestrator()


@router.post("/evaluate", response_model=StrategyEvaluationResponse)
def evaluate_strategy(
    payload: StrategyEvaluateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    _: None = Depends(enforce_ai_rate_limit),
):
    """Critically evaluate a generated marketing strategy across 8 advisory dimensions."""
    strat = get_owned_strategy(db, payload.strategy_id, current_user.id)
    biz = get_owned_business(db, strat.business_id, current_user.id)
    biz_ctx = orchestrator.build_business_context(db, biz)

    platforms = (
        db.query(PlatformStrategy)
        .filter(PlatformStrategy.strategy_id == strat.id)
        .all()
    )
    calendar_count = (
        db.query(ContentCalendarItem)
        .filter(ContentCalendarItem.strategy_id == strat.id)
        .count()
    )
    has_seo = (
        db.query(SEORecommendation)
        .filter(SEORecommendation.business_id == biz.id)
        .count()
        > 0
    )
    campaigns = (
        db.query(MarketingCampaign)
        .filter(MarketingCampaign.strategy_id == strat.id)
        .all()
    )
    comp_count = (
        db.query(Competitor)
        .filter(Competitor.business_id == biz.id)
        .count()
    )

    try:
        eval_dict = orchestrator.strategy_evaluation.execute(
            business_profile=biz_ctx,
            strategy_data={
                "title": strat.title,
                "executive_summary": strat.executive_summary,
                "overall_objectives": strat.overall_objectives,
                "key_recommendations": strat.key_recommendations,
            },
            platform_strategies=[
                {
                    "platform": p.platform,
                    "organic_strategy": p.organic_strategy,
                    "paid_strategy": p.paid_strategy,
                    "kpis": p.kpis,
                }
                for p in platforms
            ],
            calendar_count=calendar_count,
            has_seo=has_seo,
            campaigns=[
                {
                    "campaign_name": c.campaign_name,
                    "platform": c.platform,
                    "recommended_budget": c.recommended_budget,
                    "currency": c.currency,
                }
                for c in campaigns
            ],
            competitors_count=comp_count,
            user=current_user,
        )
        row = StrategyEvaluation(
            strategy_id=strat.id,
            business_id=biz.id,
            user_id=current_user.id,
            **eval_dict,
        )
        db.add(row)
        db.commit()
        db.refresh(row)
        return StrategyEvaluationResponse.model_validate(row)
    except Exception as exc:
        raise_mapped_error(exc)


@router.get("/{strategy_id}/evaluation", response_model=List[StrategyEvaluationResponse])
def get_strategy_evaluations(
    strategy_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get evaluation history for a strategy."""
    get_owned_strategy(db, strategy_id, current_user.id)
    items = (
        db.query(StrategyEvaluation)
        .filter(
            StrategyEvaluation.strategy_id == strategy_id,
            StrategyEvaluation.user_id == current_user.id,
        )
        .order_by(StrategyEvaluation.created_at.desc())
        .all()
    )
    return [StrategyEvaluationResponse.model_validate(i) for i in items]
