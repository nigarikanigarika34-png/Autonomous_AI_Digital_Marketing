"""Central Multi-Agent Orchestrator coordinating workflows, caching, and job progress."""

import logging
from typing import Any, Callable, Dict, List, Optional

from sqlalchemy.orm import Session

from backend.agents.brand_positioning import BrandPositioningAgent
from backend.agents.business_intelligence import BusinessIntelligenceAgent
from backend.agents.campaign_planning import CampaignPlanningAgent
from backend.agents.competitor_analysis import CompetitorAnalysisAgent
from backend.agents.competitor_discovery import CompetitorDiscoveryAgent
from backend.agents.content_calendar import ContentCalendarAgent
from backend.agents.customer_persona import CustomerPersonaAgent
from backend.agents.report_generation import FinalReportGenerationAgent
from backend.agents.seo_research import SEOResearchAgent
from backend.agents.social_strategy import SocialMediaStrategyAgent
from backend.agents.strategy_evaluation import StrategyEvaluationAgent
from backend.agents.website_research import WebsiteResearchAgent
from backend.core.url_security import validate_public_url
from backend.models.business import Business, WebsiteAnalysis
from backend.models.competitor import Competitor, CompetitorAnalysis, CompetitorComparison
from backend.models.marketing_modules import (
    ContentCalendarItem,
    MarketingCampaign,
    SEORecommendation,
    StrategyEvaluation,
)
from backend.models.strategy import (
    BrandPositioning,
    CustomerPersona,
    MarketingStrategy,
    PlatformStrategy,
)
from backend.schemas.business import WebsiteAnalysisOutput
from backend.services.cache_service import AnalysisCacheService

logger = logging.getLogger(__name__)

ProgressCallback = Optional[Callable[[str, int, str], None]]


class StrategyOrchestrator:
    """Coordinates all 12 specialized agents and persists verified outputs."""

    def __init__(self) -> None:
        self.website_research = WebsiteResearchAgent()
        self.business_intel = BusinessIntelligenceAgent()
        self.competitor_discovery = CompetitorDiscoveryAgent()
        self.competitor_analysis = CompetitorAnalysisAgent()
        self.brand_positioning = BrandPositioningAgent()
        self.customer_persona = CustomerPersonaAgent()
        self.social_strategy = SocialMediaStrategyAgent()
        self.seo_research = SEOResearchAgent()
        self.content_calendar = ContentCalendarAgent()
        self.campaign_planning = CampaignPlanningAgent()
        self.strategy_evaluation = StrategyEvaluationAgent()
        self.report_generation = FinalReportGenerationAgent()

    def _notify(
        self, cb: ProgressCallback, stage: str, percent: int, message: str
    ) -> None:
        logger.info("[Orchestrator] %s (%d%%): %s", stage, percent, message)
        if cb:
            cb(stage, percent, message)

    def run_business_analysis(
        self,
        db: Session,
        *,
        user: Any,
        website_url: str,
        business_name: Optional[str] = None,
        industry_hint: Optional[str] = None,
        location_hint: Optional[str] = None,
        use_playwright: bool = False,
        progress_cb: ProgressCallback = None,
    ) -> Dict[str, Any]:
        self._notify(progress_cb, "WebsiteResearchAgent", 15, "Validating URL and crawling public pages...")
        crawled = self.website_research.execute(
            website_url, use_playwright=use_playwright
        )

        cache_key = f"biz_intel:{user.preferred_ai_provider}:{crawled['normalized_url']}"
        cached = AnalysisCacheService.get_cached(db, cache_key, crawled["content_hash"])

        if cached:
            self._notify(progress_cb, "BusinessIntelligenceAgent", 70, "Loaded verified cached intelligence...")
            intel = WebsiteAnalysisOutput.model_validate(cached)
        else:
            self._notify(progress_cb, "BusinessIntelligenceAgent", 55, "Extracting structured business intelligence via AI...")
            intel = self.business_intel.execute(
                crawled,
                business_name_hint=business_name,
                industry_hint=industry_hint,
                location_hint=location_hint,
                user=user,
            )
            AnalysisCacheService.set_cached(
                db, cache_key, crawled["content_hash"], intel.model_dump()
            )

        self._notify(progress_cb, "Persistence", 85, "Saving business and website analysis...")
        business = (
            db.query(Business)
            .filter(
                Business.user_id == user.id,
                Business.website_url == crawled["normalized_url"],
            )
            .first()
        )
        resolved_name = business_name or intel.business_name or crawled["domain"]
        if business is None:
            business = Business(
                user_id=user.id,
                name=resolved_name,
                website_url=crawled["normalized_url"],
                industry=industry_hint or intel.industry_detected,
                location=location_hint,
                description=crawled.get("meta_description") or "",
            )
            db.add(business)
            db.flush()
        else:
            business.name = resolved_name
            business.industry = industry_hint or intel.industry_detected or business.industry
            if location_hint:
                business.location = location_hint
            if crawled.get("meta_description"):
                business.description = crawled["meta_description"]

        analysis = WebsiteAnalysis(
            business_id=business.id,
            user_id=user.id,
            normalized_url=crawled["normalized_url"],
            page_title=crawled.get("page_title"),
            meta_description=crawled.get("meta_description"),
            industry_detected=intel.industry_detected,
            products_services=intel.products_services,
            pricing_info=intel.pricing_info,
            brand_messaging=intel.brand_messaging,
            value_propositions=intel.value_propositions,
            target_customers=intel.target_customers,
            site_structure=intel.site_structure,
            contact_info=intel.contact_info,
            extracted_facts=intel.extracted_facts,
            ai_assumptions=intel.ai_assumptions,
            crawled_pages=crawled.get("crawled_pages", []),
            content_hash=crawled.get("content_hash"),
        )
        db.add(analysis)
        db.commit()
        db.refresh(business)
        db.refresh(analysis)
        self._notify(progress_cb, "Completed", 100, "Website analysis completed.")
        return {"business": business, "analysis": analysis}

    @staticmethod
    def build_business_context(db: Session, business: Business) -> Dict[str, Any]:
        latest_analysis = (
            db.query(WebsiteAnalysis)
            .filter(WebsiteAnalysis.business_id == business.id)
            .order_by(WebsiteAnalysis.created_at.desc())
            .first()
        )
        return {
            "id": business.id,
            "name": business.name,
            "website_url": business.website_url,
            "industry": business.industry,
            "location": business.location,
            "description": business.description,
            "analysis": (
                {
                    "products_services": latest_analysis.products_services,
                    "pricing_info": latest_analysis.pricing_info,
                    "brand_messaging": latest_analysis.brand_messaging,
                    "value_propositions": latest_analysis.value_propositions,
                    "target_customers": latest_analysis.target_customers,
                    "extracted_facts": latest_analysis.extracted_facts,
                    "ai_assumptions": latest_analysis.ai_assumptions,
                }
                if latest_analysis
                else {}
            ),
        }

    def run_competitor_discovery(
        self,
        db: Session,
        *,
        user: Any,
        business: Business,
        manual_urls: List[str],
        max_discover: int = 4,
    ) -> List[Competitor]:
        existing = (
            db.query(Competitor)
            .filter(Competitor.business_id == business.id, Competitor.user_id == user.id)
            .all()
        )
        existing_urls = [c.website_url for c in existing] + [business.website_url]
        saved: List[Competitor] = []

        # Process manual competitor URLs first (always works deterministically with SSRF validation)
        for raw_url in manual_urls:
            norm_url, domain = validate_public_url(raw_url, resolve_dns=True)
            if norm_url in existing_urls:
                continue
            comp = Competitor(
                business_id=business.id,
                user_id=user.id,
                name=domain,
                website_url=norm_url,
                industry=business.industry,
                discovery_source="manual_input",
                discovery_confidence=1.0,
                rationale="Manually added by user for competitive benchmarking.",
            )
            db.add(comp)
            saved.append(comp)
            existing_urls.append(norm_url)

        if max_discover > 0:
            context = self.build_business_context(db, business)
            discovered = self.competitor_discovery.execute(
                context, max_discover=max_discover, existing_urls=existing_urls, user=user
            )
            for item in discovered.competitors:
                try:
                    norm_url, _ = validate_public_url(item.website_url, resolve_dns=False)
                except Exception:
                    continue
                if norm_url in existing_urls:
                    continue
                comp = Competitor(
                    business_id=business.id,
                    user_id=user.id,
                    name=item.name,
                    website_url=norm_url,
                    industry=item.industry or business.industry,
                    discovery_source="ai_discovery",
                    discovery_confidence=item.discovery_confidence,
                    rationale=item.rationale,
                )
                db.add(comp)
                saved.append(comp)
                existing_urls.append(norm_url)

        db.commit()
        for c in saved:
            db.refresh(c)
        return saved

    def run_competitor_analysis(
        self,
        db: Session,
        *,
        user: Any,
        business: Business,
        competitor: Competitor,
        use_playwright: bool = False,
    ) -> CompetitorAnalysis:
        crawled = self.website_research.execute(
            competitor.website_url, use_playwright=use_playwright
        )
        if crawled.get("page_title") and competitor.name == crawled["domain"]:
            competitor.name = crawled["page_title"].split("|")[0].split("-")[0].strip()[:120] or competitor.name

        target_context = self.build_business_context(db, business)
        analysis_out = self.competitor_analysis.analyze_competitor(
            target_business=target_context,
            competitor_name=competitor.name,
            competitor_crawl=crawled,
            user=user,
        )
        record = CompetitorAnalysis(
            competitor_id=competitor.id,
            business_id=business.id,
            user_id=user.id,
            products_services=analysis_out.products_services,
            brand_positioning=analysis_out.brand_positioning,
            messaging_usps=analysis_out.messaging_usps,
            marketing_strategies=analysis_out.marketing_strategies,
            content_seo_gaps=analysis_out.content_seo_gaps,
            competitive_advantages=analysis_out.competitive_advantages,
            extracted_facts={
                "normalized_url": crawled["normalized_url"],
                "page_title": crawled.get("page_title", ""),
                "meta_description": crawled.get("meta_description", ""),
                "crawled_pages_count": len(crawled.get("crawled_pages", [])),
            },
            ai_assumptions=analysis_out.ai_assumptions,
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return record

    def run_competitor_comparison(
        self,
        db: Session,
        *,
        user: Any,
        business: Business,
        competitor: Competitor,
    ) -> CompetitorComparison:
        biz_ctx = self.build_business_context(db, business)
        comp_analysis = (
            db.query(CompetitorAnalysis)
            .filter(CompetitorAnalysis.competitor_id == competitor.id)
            .order_by(CompetitorAnalysis.created_at.desc())
            .first()
        )
        comp_ctx = {
            "name": competitor.name,
            "website_url": competitor.website_url,
            "industry": competitor.industry,
            "rationale": competitor.rationale,
            "analysis": (
                {
                    "products_services": comp_analysis.products_services,
                    "brand_positioning": comp_analysis.brand_positioning,
                    "messaging_usps": comp_analysis.messaging_usps,
                    "marketing_strategies": comp_analysis.marketing_strategies,
                    "content_seo_gaps": comp_analysis.content_seo_gaps,
                    "competitive_advantages": comp_analysis.competitive_advantages,
                }
                if comp_analysis
                else {"note": "Competitor website not deeply crawled yet; compare based on known profile."}
            ),
        }
        compared = self.competitor_analysis.compare_businesses(
            business_profile=biz_ctx, competitor_profile=comp_ctx, user=user
        )
        record = CompetitorComparison(
            business_id=business.id,
            competitor_id=competitor.id,
            user_id=user.id,
            positioning_differences=compared.positioning_differences,
            product_service_differences=compared.product_service_differences,
            content_strategy_differences=compared.content_strategy_differences,
            seo_keyword_gaps=compared.seo_keyword_gaps,
            audience_overlap=compared.audience_overlap,
            persona_differences=compared.persona_differences,
            competitive_advantages=compared.competitive_advantages,
            weaknesses=compared.weaknesses,
            untapped_opportunities=compared.untapped_opportunities,
            differentiated_strategy=compared.differentiated_strategy,
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return record

    def run_full_strategy_generation(
        self,
        db: Session,
        *,
        user: Any,
        business: Business,
        include_brand_positioning: bool = True,
        include_personas: bool = True,
        include_platform_strategies: bool = True,
        persona_count: int = 3,
        progress_cb: ProgressCallback = None,
    ) -> Dict[str, Any]:
        biz_ctx = self.build_business_context(db, business)
        comp_rows = (
            db.query(Competitor)
            .filter(Competitor.business_id == business.id, Competitor.user_id == user.id)
            .all()
        )
        comp_summaries = [
            {"name": c.name, "website_url": c.website_url, "rationale": c.rationale}
            for c in comp_rows
        ]

        bp_record: Optional[BrandPositioning] = None
        if include_brand_positioning:
            self._notify(progress_cb, "BrandPositioningAgent", 25, "Analyzing brand positioning and differentiation...")
            bp_out = self.brand_positioning.execute(biz_ctx, comp_summaries, user=user)
            bp_record = BrandPositioning(
                business_id=business.id,
                user_id=user.id,
                brand_identity=bp_out.brand_identity,
                positioning_statement=bp_out.positioning_statement,
                unique_selling_propositions=bp_out.unique_selling_propositions,
                strengths=bp_out.strengths,
                weaknesses=bp_out.weaknesses,
                market_differentiation=bp_out.market_differentiation,
                marketing_gaps=bp_out.marketing_gaps,
                growth_opportunities=bp_out.growth_opportunities,
                recommendations=bp_out.recommendations,
            )
            db.add(bp_record)
            db.flush()

        bp_dict = (
            {
                "positioning_statement": bp_record.positioning_statement,
                "usps": bp_record.unique_selling_propositions,
                "strengths": bp_record.strengths,
                "weaknesses": bp_record.weaknesses,
                "growth_opportunities": bp_record.growth_opportunities,
            }
            if bp_record
            else {}
        )

        persona_records: List[CustomerPersona] = []
        if include_personas:
            self._notify(progress_cb, "CustomerPersonaAgent", 50, "Generating customer personas with explicit estimation metadata...")
            personas_out = self.customer_persona.execute(
                biz_ctx, bp_dict, persona_count=persona_count, user=user
            )
            for p in personas_out.personas:
                rec = CustomerPersona(
                    business_id=business.id,
                    user_id=user.id,
                    name=p.name,
                    age_range=p.age_range,
                    occupation=p.occupation,
                    location=p.location,
                    interests=p.interests,
                    pain_points=p.pain_points,
                    buying_motivations=p.buying_motivations,
                    online_behavior=p.online_behavior,
                    preferred_social_platforms=p.preferred_social_platforms,
                    purchase_decision_factors=p.purchase_decision_factors,
                    communication_preferences=p.communication_preferences,
                    is_estimated=True,
                    estimation_basis=p.estimation_basis,
                )
                db.add(rec)
                persona_records.append(rec)
            db.flush()

        persona_dicts = [
            {
                "name": p.name,
                "occupation": p.occupation,
                "pain_points": p.pain_points,
                "preferred_social_platforms": p.preferred_social_platforms,
            }
            for p in persona_records
        ]

        self._notify(progress_cb, "SocialMediaStrategyAgent", 80, "Creating platform-specific organic & paid strategies...")
        strat_out = self.social_strategy.execute(
            business_profile=biz_ctx,
            brand_positioning=bp_dict,
            personas=persona_dicts,
            competitors=comp_summaries,
            user=user,
        )

        strategy_record = MarketingStrategy(
            business_id=business.id,
            user_id=user.id,
            title=strat_out.title,
            executive_summary=strat_out.executive_summary,
            overall_objectives=strat_out.overall_objectives,
            target_segments=strat_out.target_segments,
            key_recommendations=strat_out.key_recommendations,
            status="generated",
        )
        db.add(strategy_record)
        db.flush()

        platform_records: List[PlatformStrategy] = []
        if include_platform_strategies:
            for ps in strat_out.platform_strategies:
                ps_rec = PlatformStrategy(
                    strategy_id=strategy_record.id,
                    business_id=business.id,
                    user_id=user.id,
                    platform=ps.platform,
                    marketing_objectives=ps.marketing_objectives,
                    target_audience=ps.target_audience,
                    organic_strategy=ps.organic_strategy,
                    paid_strategy=ps.paid_strategy,
                    content_strategy=ps.content_strategy,
                    recommended_formats=ps.recommended_formats,
                    posting_frequency=ps.posting_frequency,
                    engagement_strategy=ps.engagement_strategy,
                    campaign_recommendations=ps.campaign_recommendations,
                    kpis=ps.kpis,
                    expected_outcomes_assumptions=ps.expected_outcomes_assumptions,
                )
                db.add(ps_rec)
                platform_records.append(ps_rec)

        db.commit()
        db.refresh(strategy_record)
        self._notify(progress_cb, "Completed", 100, "Marketing strategy generation complete.")
        return {
            "strategy": strategy_record,
            "brand_positioning": bp_record,
            "personas": persona_records,
            "platform_strategies": platform_records,
        }
