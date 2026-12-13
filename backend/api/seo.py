"""SEO Intelligence Engine API endpoints (Module 7)."""

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.agents.orchestrator import StrategyOrchestrator
from backend.api.helpers import get_owned_business, raise_mapped_error
from backend.core.rate_limit import enforce_ai_rate_limit, enforce_api_rate_limit
from backend.core.security import get_current_user
from backend.database.session import get_db
from backend.models.competitor import Competitor
from backend.models.marketing_modules import SEORecommendation
from backend.models.user import User
from backend.schemas.marketing_modules import SEOAnalyzeRequest, SEORecommendationResponse

router = APIRouter(
    prefix="/seo",
    tags=["SEO Intelligence"],
    dependencies=[Depends(enforce_api_rate_limit)],
)
orchestrator = StrategyOrchestrator()


@router.post("/analyze", response_model=SEORecommendationResponse)
def analyze_seo(
    payload: SEOAnalyzeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    _: None = Depends(enforce_ai_rate_limit),
):
    """Generate SEO keywords, intent, meta suggestions, blog titles, and competitor keyword gaps."""
    biz = get_owned_business(db, payload.business_id, current_user.id)
    biz_ctx = orchestrator.build_business_context(db, biz)
    comps = (
        db.query(Competitor)
        .filter(Competitor.business_id == biz.id, Competitor.user_id == current_user.id)
        .all()
    )
    comp_list = [
        {"name": c.name, "website_url": c.website_url, "rationale": c.rationale}
        for c in comps
    ]

    try:
        seo_out = orchestrator.seo_research.execute(
            business_profile=biz_ctx,
            competitors=comp_list,
            focus_topics=payload.focus_topics,
            user=current_user,
        )
        rec = SEORecommendation(
            business_id=biz.id,
            user_id=current_user.id,
            primary_keywords=[k.model_dump() for k in seo_out.primary_keywords],
            secondary_keywords=[k.model_dump() for k in seo_out.secondary_keywords],
            long_tail_keywords=[k.model_dump() for k in seo_out.long_tail_keywords],
            content_topics=seo_out.content_topics,
            blog_titles=seo_out.blog_titles,
            on_page_recommendations=seo_out.on_page_recommendations,
            meta_suggestions=[m.model_dump() for m in seo_out.meta_suggestions],
            competitor_keyword_gaps=seo_out.competitor_keyword_gaps,
            data_source="ai_semantic_analysis",
            metrics_disclaimer=seo_out.metrics_disclaimer,
        )
        db.add(rec)
        db.commit()
        db.refresh(rec)
        return SEORecommendationResponse.model_validate(rec)
    except Exception as exc:
        raise_mapped_error(exc)


@router.get("/{business_id}", response_model=List[SEORecommendationResponse])
def get_seo_recommendations(
    business_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Fetch SEO recommendation reports for a business."""
    get_owned_business(db, business_id, current_user.id)
    items = (
        db.query(SEORecommendation)
        .filter(
            SEORecommendation.business_id == business_id,
            SEORecommendation.user_id == current_user.id,
        )
        .order_by(SEORecommendation.created_at.desc())
        .all()
    )
    return [SEORecommendationResponse.model_validate(i) for i in items]
