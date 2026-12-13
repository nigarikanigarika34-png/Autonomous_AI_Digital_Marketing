"""PDF Report Generation and Download API endpoints."""

import os
import uuid
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from backend.agents.orchestrator import StrategyOrchestrator
from backend.api.helpers import (
    get_owned_business,
    get_owned_strategy,
    raise_mapped_error,
)
from backend.core.rate_limit import enforce_api_rate_limit
from backend.core.security import get_current_user
from backend.database.session import get_db
from backend.models.business import WebsiteAnalysis
from backend.models.competitor import Competitor
from backend.models.marketing_modules import (
    ContentCalendarItem,
    MarketingCampaign,
    SEORecommendation,
    StrategyEvaluation,
)
from backend.models.operations import GeneratedReport
from backend.models.strategy import (
    BrandPositioning,
    CustomerPersona,
    MarketingStrategy,
    PlatformStrategy,
)
from backend.models.user import User
from backend.schemas.operations import GeneratedReportResponse, ReportGenerateRequest
from backend.services.llm_provider import MissingAIKeyError
from backend.services.pdf_report import PDFReportService

router = APIRouter(
    prefix="/reports",
    tags=["Reports & Exports"],
    dependencies=[Depends(enforce_api_rate_limit)],
)
orchestrator = StrategyOrchestrator()
pdf_service = PDFReportService()


def _assemble_dossier(
    db: Session,
    *,
    business_id: int,
    strategy_id: int | None,
    user_id: int,
) -> Dict[str, Any]:
    biz = get_owned_business(db, business_id, user_id)
    analysis = (
        db.query(WebsiteAnalysis)
        .filter(WebsiteAnalysis.business_id == biz.id)
        .order_by(WebsiteAnalysis.created_at.desc())
        .first()
    )
    competitors = db.query(Competitor).filter(Competitor.business_id == biz.id).all()
    bp = (
        db.query(BrandPositioning)
        .filter(BrandPositioning.business_id == biz.id)
        .order_by(BrandPositioning.created_at.desc())
        .first()
    )
    personas = db.query(CustomerPersona).filter(CustomerPersona.business_id == biz.id).all()
    seo = (
        db.query(SEORecommendation)
        .filter(SEORecommendation.business_id == biz.id)
        .order_by(SEORecommendation.created_at.desc())
        .first()
    )

    strat = None
    if strategy_id:
        strat = get_owned_strategy(db, strategy_id, user_id)
    else:
        strat = (
            db.query(MarketingStrategy)
            .filter(MarketingStrategy.business_id == biz.id)
            .order_by(MarketingStrategy.created_at.desc())
            .first()
        )

    platform_strategies = []
    calendar_items = []
    campaigns = []
    evaluation = None
    if strat:
        platform_strategies = (
            db.query(PlatformStrategy).filter(PlatformStrategy.strategy_id == strat.id).all()
        )
        calendar_items = (
            db.query(ContentCalendarItem)
            .filter(ContentCalendarItem.strategy_id == strat.id)
            .order_by(ContentCalendarItem.day_number.asc())
            .all()
        )
        campaigns = (
            db.query(MarketingCampaign).filter(MarketingCampaign.strategy_id == strat.id).all()
        )
        evaluation = (
            db.query(StrategyEvaluation)
            .filter(StrategyEvaluation.strategy_id == strat.id)
            .order_by(StrategyEvaluation.created_at.desc())
            .first()
        )

    return {
        "strategy_id": strat.id if strat else None,
        "business": {
            "id": biz.id,
            "name": biz.name,
            "website_url": biz.website_url,
            "industry": biz.industry,
            "location": biz.location,
        },
        "website_analysis": (
            {
                "page_title": analysis.page_title,
                "meta_description": analysis.meta_description,
                "industry_detected": analysis.industry_detected,
                "value_propositions": analysis.value_propositions,
                "products_services": analysis.products_services,
            }
            if analysis
            else {}
        ),
        "competitors": [
            {
                "name": c.name,
                "website_url": c.website_url,
                "discovery_source": c.discovery_source,
                "rationale": c.rationale,
            }
            for c in competitors
        ],
        "brand_positioning": (
            {
                "positioning_statement": bp.positioning_statement,
                "strengths": bp.strengths,
                "weaknesses": bp.weaknesses,
                "growth_opportunities": bp.growth_opportunities,
            }
            if bp
            else {}
        ),
        "personas": [
            {
                "name": p.name,
                "occupation": p.occupation,
                "age_range": p.age_range,
                "location": p.location,
                "pain_points": p.pain_points,
                "preferred_social_platforms": p.preferred_social_platforms,
            }
            for p in personas
        ],
        "strategy": (
            {
                "title": strat.title,
                "executive_summary": strat.executive_summary,
                "overall_objectives": strat.overall_objectives,
            }
            if strat
            else {}
        ),
        "platform_strategies": [
            {
                "platform": ps.platform,
                "posting_frequency": ps.posting_frequency,
                "organic_strategy": ps.organic_strategy,
                "paid_strategy": ps.paid_strategy,
                "content_strategy": ps.content_strategy,
                "kpis": ps.kpis,
            }
            for ps in platform_strategies
        ],
        "content_calendar": [
            {
                "day_number": item.day_number,
                "scheduled_date": item.scheduled_date,
                "platform": item.platform,
                "content_format": item.content_format,
                "content_topic": item.content_topic,
                "call_to_action": item.call_to_action,
            }
            for item in calendar_items
        ],
        "seo": (
            {
                "primary_keywords": seo.primary_keywords,
                "blog_titles": seo.blog_titles,
                "metrics_disclaimer": seo.metrics_disclaimer,
            }
            if seo
            else {}
        ),
        "campaigns": [
            {
                "campaign_name": c.campaign_name,
                "platform": c.platform,
                "currency": c.currency,
                "recommended_budget": c.recommended_budget,
                "budget_disclaimer": c.budget_disclaimer,
            }
            for c in campaigns
        ],
        "evaluation": (
            {
                "overall_score": evaluation.overall_score,
                "category_scores": evaluation.category_scores,
                "advisory_disclaimer": evaluation.advisory_disclaimer,
            }
            if evaluation
            else {}
        ),
    }


@router.post("/generate", response_model=GeneratedReportResponse)
def generate_report(
    payload: ReportGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Compile a professional downloadable PDF report from all saved intelligence modules."""
    try:
        dossier = _assemble_dossier(
            db,
            business_id=payload.business_id,
            strategy_id=payload.strategy_id,
            user_id=current_user.id,
        )
        title = (
            payload.title
            or f"Digital Marketing Strategy Report — {dossier['business']['name']}"
        )

        # Try FinalReportGenerationAgent if an AI key is configured; gracefully compile saved dossier even without AI key
        exec_brief = None
        try:
            brief_out = orchestrator.report_generation.execute(
                full_dossier=dossier, user=current_user
            )
            exec_brief = brief_out.model_dump()
        except MissingAIKeyError:
            exec_brief = {
                "executive_summary": (
                    dossier.get("strategy", {}).get("executive_summary")
                    or "Compiled report from existing stored business, competitor, SEO, campaign, and strategy records."
                ),
                "top_priorities_30_days": [],
                "final_actionable_recommendations": [],
            }

        file_name = f"strategy_report_{payload.business_id}_{uuid.uuid4().hex[:8]}.pdf"
        file_path = pdf_service.generate_pdf(
            file_name=file_name,
            title=title,
            dossier=dossier,
            executive_brief=exec_brief,
        )

        row = GeneratedReport(
            business_id=payload.business_id,
            strategy_id=dossier.get("strategy_id"),
            user_id=current_user.id,
            title=title,
            file_name=file_name,
            file_path=file_path,
            report_summary={
                "competitors_count": len(dossier["competitors"]),
                "personas_count": len(dossier["personas"]),
                "calendar_items_count": len(dossier["content_calendar"]),
                "campaigns_count": len(dossier["campaigns"]),
                "evaluation_score": dossier["evaluation"].get("overall_score"),
                **(exec_brief or {}),
            },
        )
        db.add(row)
        db.commit()
        db.refresh(row)
        return GeneratedReportResponse.model_validate(row)
    except HTTPException:
        raise
    except Exception as exc:
        raise_mapped_error(exc)


@router.get("", response_model=List[GeneratedReportResponse])
def list_reports(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all generated PDF reports for the authenticated user."""
    items = (
        db.query(GeneratedReport)
        .filter(GeneratedReport.user_id == current_user.id)
        .order_by(GeneratedReport.created_at.desc())
        .all()
    )
    return [GeneratedReportResponse.model_validate(i) for i in items]


@router.get("/{id}/download")
def download_report(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Download a generated PDF report file."""
    report = (
        db.query(GeneratedReport)
        .filter(GeneratedReport.id == id, GeneratedReport.user_id == current_user.id)
        .first()
    )
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found or access denied.",
        )
    if not os.path.exists(report.file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report PDF file missing from storage.",
        )
    return FileResponse(
        path=report.file_path,
        media_type="application/pdf",
        filename=report.file_name,
    )
