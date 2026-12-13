"""End-to-end API workflow tests using mocked LLM provider and safe crawled payloads."""

from unittest.mock import patch

from backend.schemas.business import WebsiteAnalysisOutput
from backend.schemas.competitor import CompetitorAnalysisOutput, CompetitorComparisonOutput, CompetitorDiscoveryOutput, DiscoveredCompetitorItem
from backend.schemas.marketing_modules import (
    CampaignOutputItem,
    CampaignsOutput,
    ContentCalendarOutput,
    ContentCalendarOutputItem,
    KeywordItem,
    MetaSuggestionItem,
    SEOOutput,
    StrategyEvaluationOutput,
)
from backend.schemas.operations import FinalReportExecutiveOutput
from backend.schemas.strategy import (
    BrandPositioningOutput,
    CustomerPersonaOutputItem,
    CustomerPersonasOutput,
    MarketingStrategyOrchestrationOutput,
    PlatformStrategyOutputItem,
)


def _mock_crawl(url: str, use_playwright: bool = False):
    return {
        "normalized_url": url if url.startswith("http") else f"https://{url}",
        "domain": "example.com",
        "page_title": "Example SaaS Platform",
        "meta_description": "Workflow automation for modern teams.",
        "headings": ["Automate Workflows", "Pricing Plans"],
        "navigation_links": [{"label": "Pricing", "url": "https://example.com/pricing"}],
        "pricing_snippets": ["$49/month Starter Plan"],
        "contact_info": {"emails": ["hello@example.com"], "phones": [], "social_links": []},
        "structured_data": [],
        "crawled_pages": [{"url": "https://example.com/", "title": "Example SaaS", "meta_description": "Workflow automation", "headings_count": 2}],
        "combined_text": "Example SaaS Platform helps operations teams automate reporting workflows starting at $49/month.",
        "content_hash": "abc123hash",
        "crawl_notes": [],
    }


def _mock_generate_structured(*, system_prompt, user_prompt, schema_cls, user=None):
    if schema_cls is WebsiteAnalysisOutput:
        return WebsiteAnalysisOutput(
            business_name="Example SaaS",
            industry_detected="B2B SaaS",
            products_services=[{"name": "Workflow Engine", "description": "Automated reporting"}],
            pricing_info={"public_pricing_available": True, "tiers": ["$49/mo Starter"]},
            brand_messaging={"tone": "Clear and technical"},
            value_propositions=["Save 10 hours weekly on reporting"],
            target_customers=["Operations Managers"],
            site_structure={"pages": ["Home", "Pricing"]},
            contact_info={"emails": ["hello@example.com"]},
            extracted_facts={"pricing_detected": ["$49/mo"]},
            ai_assumptions={"market_segment": "Mid-market B2B"},
        )
    if schema_cls is CompetitorDiscoveryOutput:
        return CompetitorDiscoveryOutput(
            competitors=[
                DiscoveredCompetitorItem(
                    name="RivalFlow",
                    website_url="https://rivalflow.example.org",
                    industry="B2B SaaS",
                    discovery_confidence=0.85,
                    rationale="Direct workflow automation competitor.",
                )
            ]
        )
    if schema_cls is CompetitorAnalysisOutput:
        return CompetitorAnalysisOutput(
            products_services=[{"name": "Rival Engine"}],
            brand_positioning={"focus": "Enterprise"},
            messaging_usps=["Enterprise compliance"],
            marketing_strategies=["LinkedIn thought leadership"],
            content_seo_gaps=["Lacks mid-market pricing transparency"],
            competitive_advantages=["Strong integrations"],
            ai_assumptions={"pricing_tier": "Higher price point"},
        )
    if schema_cls is CompetitorComparisonOutput:
        return CompetitorComparisonOutput(
            positioning_differences={"summary": "Example SaaS wins on self-serve onboarding"},
            product_service_differences={"summary": "Lighter setup"},
            content_strategy_differences={"summary": "More tutorial-focused"},
            seo_keyword_gaps=["no-code workflow reporting"],
            audience_overlap={"overlap": "Operations leaders"},
            persona_differences={"summary": "SMB vs Enterprise"},
            competitive_advantages=["Transparent $49/mo pricing"],
            weaknesses=["Fewer enterprise case studies"],
            untapped_opportunities=["Comparison landing pages"],
            differentiated_strategy={"core_angle": "Fastest 15-minute setup for ops teams"},
        )
    if schema_cls is BrandPositioningOutput:
        return BrandPositioningOutput(
            brand_identity={"archetype": "Pragmatic Enabler"},
            positioning_statement="For ops teams tired of manual spreadsheets, Example SaaS delivers 15-minute automation.",
            unique_selling_propositions=["Transparent pricing", "15-minute setup"],
            strengths=["Clear pricing"],
            weaknesses=["Low brand awareness"],
            market_differentiation=["Self-serve speed"],
            marketing_gaps=["Missing video tutorials"],
            growth_opportunities=["Bottom-of-funnel SEO"],
            recommendations=["Launch comparison hubs"],
        )
    if schema_cls is CustomerPersonasOutput:
        return CustomerPersonasOutput(
            personas=[
                CustomerPersonaOutputItem(
                    name="Ops Olivia",
                    age_range="30-42",
                    occupation="Head of Operations",
                    location="North America",
                    interests=["Process automation"],
                    pain_points=["Manual CSV exports"],
                    buying_motivations=["Save team hours"],
                    online_behavior=["Reads LinkedIn & G2 reviews"],
                    preferred_social_platforms=["LinkedIn", "Google Search"],
                    purchase_decision_factors=["Clear pricing", "Fast setup"],
                    communication_preferences=["Concise ROI case studies"],
                )
            ]
        )
    if schema_cls is MarketingStrategyOrchestrationOutput:
        return MarketingStrategyOrchestrationOutput(
            title="Example SaaS 90-Day Growth Strategy",
            executive_summary="Balanced organic authority and high-intent search capture.",
            overall_objectives=["Increase qualified demo signups"],
            target_segments=["Mid-market Operations Teams"],
            key_recommendations=["Separate organic education from retargeting ads"],
            platform_strategies=[
                PlatformStrategyOutputItem(
                    platform=p,
                    marketing_objectives=["Drive qualified leads"],
                    target_audience="Operations Managers",
                    organic_strategy={"focus": "Educational tutorials"},
                    paid_strategy={"focus": "Retargeting & high-intent capture"},
                    content_strategy="Weekly case-based storytelling",
                    recommended_formats=["Carousels", "Short Video"],
                    posting_frequency="3x/week",
                    engagement_strategy=["Reply to comments within 2h"],
                    campaign_recommendations=["Free workflow audit lead magnet"],
                    kpis=["CTR", "Qualified Signups"],
                    expected_outcomes_assumptions=["Advisory projection based on channel benchmarks"],
                )
                for p in ["Instagram", "Facebook", "LinkedIn", "Google Search and Google Ads"]
            ],
        )
    if schema_cls is ContentCalendarOutput:
        return ContentCalendarOutput(
            items=[
                ContentCalendarOutputItem(
                    day_number=i,
                    scheduled_date=f"2026-02-{i:02d}",
                    platform="LinkedIn" if i % 2 == 0 else "Instagram",
                    content_theme="Workflow Efficiency",
                    content_topic=f"Automation Tip #{i}",
                    content_format="LinkedIn post" if i % 2 == 0 else "Instagram Reels",
                    caption=f"Discover automation workflow #{i} to reclaim team time.",
                    hashtags=["#Automation", "#SaaS"],
                    call_to_action="Start free trial",
                    marketing_objective="Lead Generation",
                    target_audience="Ops Olivia",
                )
                for i in range(1, 31)
            ]
        )
    if schema_cls is SEOOutput:
        return SEOOutput(
            primary_keywords=[KeywordItem(keyword="workflow automation software", search_intent="Commercial")],
            secondary_keywords=[KeywordItem(keyword="automated reporting tool", search_intent="Commercial")],
            long_tail_keywords=[KeywordItem(keyword="best workflow automation for small ops teams", search_intent="Transactional")],
            content_topics=["How to eliminate manual CSV reporting"],
            blog_titles=["10 Workflows Every Ops Team Should Automate"],
            on_page_recommendations=["Add FAQ schema on pricing page"],
            meta_suggestions=[MetaSuggestionItem(page_type="Homepage", meta_title="Example SaaS | Workflow Automation", meta_description="Automate reporting in 15 minutes.")],
            competitor_keyword_gaps=["self-serve workflow automation"],
        )
    if schema_cls is CampaignsOutput:
        return CampaignsOutput(
            campaigns=[
                CampaignOutputItem(
                    campaign_name="High-Intent Google Search",
                    campaign_objective="Conversions",
                    target_audience="Ops Managers",
                    platform="Google Search and Google Ads",
                    duration="30 days",
                    recommended_budget_share_pct=60.0,
                    campaign_messaging={"headline": "Automate Ops in 15 Mins"},
                    creative_recommendations=["Responsive search ads with pricing extension"],
                    kpis=["CPA", "Conversion Rate"],
                    measurement_plan=["Track UTM signups in GA4"],
                ),
                CampaignOutputItem(
                    campaign_name="LinkedIn Retargeting",
                    campaign_objective="Lead Generation",
                    target_audience="Website Visitors",
                    platform="LinkedIn",
                    duration="30 days",
                    recommended_budget_share_pct=40.0,
                    campaign_messaging={"headline": "See How Ops Teams Save 10h/Week"},
                    creative_recommendations=["Single-image customer proof ads"],
                    kpis=["CPL", "CTR"],
                    measurement_plan=["LinkedIn Insight Tag"],
                ),
            ]
        )
    if schema_cls is StrategyEvaluationOutput:
        return StrategyEvaluationOutput(
            category_scores={
                "audience_relevance": 88,
                "brand_alignment": 86,
                "competitor_differentiation": 84,
                "content_quality": 85,
                "seo_opportunities": 82,
                "campaign_feasibility": 87,
                "budget_suitability": 84,
                "platform_relevance": 89,
            },
            strengths=["Clear organic vs paid separation"],
            weaknesses=["Needs more video asset templates"],
            missing_elements=[],
            improvement_suggestions=["Add weekly A/B creative testing"],
        )
    if schema_cls is FinalReportExecutiveOutput:
        return FinalReportExecutiveOutput(
            executive_summary="Ready-to-execute multi-channel growth roadmap.",
            top_priorities_30_days=["Launch Google Search campaign", "Publish 30-day calendar"],
            final_actionable_recommendations=["Review CPL weekly and iterate ad copy"],
        )
    raise AssertionError(f"Unhandled schema in mock: {schema_cls}")


def test_full_end_to_end_authenticated_workflow(client):
    # 1. Register & Login
    reg = client.post(
        "/api/auth/register",
        json={
            "email": "founder@example.com",
            "full_name": "Test Founder",
            "password": "Password123!",
            "company_name": "Example SaaS",
        },
    )
    assert reg.status_code == 201
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Verify /auth/me
    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "founder@example.com"

    # Verify missing AI key produces graceful 422 API_KEY_MISSING before mocking LLM
    with patch("backend.api.business.validate_public_url", return_value=("https://example.com/", "example.com")), \
         patch("backend.core.url_security.validate_public_url", return_value=("https://example.com/", "example.com")), \
         patch("backend.services.crawler.SafeWebsiteCrawler.crawl") as mock_crawl_obj:
        from backend.services.crawler import CrawledWebsiteData
        mock_crawl_obj.return_value = CrawledWebsiteData(
            normalized_url="https://example.com/",
            domain="example.com",
            page_title="Example",
            combined_text="Example text",
            content_hash="hash1",
        )
        missing_res = client.post(
            "/api/business/analyze",
            json={"website_url": "https://example.com"},
            headers=headers,
        )
        assert missing_res.status_code == 422
        assert missing_res.json()["detail"]["error"] == "API_KEY_MISSING"

    # Now execute full workflow with mocked crawler & mocked structured LLM
    with patch("backend.api.business.validate_public_url", return_value=("https://example.com/", "example.com")), \
         patch("backend.agents.website_research.WebsiteResearchAgent.execute", side_effect=_mock_crawl), \
         patch("backend.services.llm_provider.LLMProviderService.generate_structured", side_effect=_mock_generate_structured), \
         patch("backend.agents.orchestrator.validate_public_url", return_value=("https://rivalflow.example.org/", "rivalflow.example.org")):

        # 2. Analyze Business
        biz_res = client.post(
            "/api/business/analyze",
            json={"website_url": "https://example.com", "run_async": False},
            headers=headers,
        )
        assert biz_res.status_code == 200
        business_id = biz_res.json()["business"]["id"]

        # 3. Discover & Compare Competitors (Module 2 & 10)
        disc_res = client.post(
            "/api/competitors/discover",
            json={"business_id": business_id, "manual_urls": [], "max_discover": 2},
            headers=headers,
        )
        assert disc_res.status_code == 200
        comp_id = disc_res.json()[0]["id"]

        comp_analyze = client.post(
            "/api/competitors/analyze",
            json={"business_id": business_id, "competitor_id": comp_id},
            headers=headers,
        )
        assert comp_analyze.status_code == 200

        comp_compare = client.post(
            "/api/competitors/compare",
            json={"business_id": business_id, "competitor_id": comp_id},
            headers=headers,
        )
        assert comp_compare.status_code == 200
        assert "seo_keyword_gaps" in comp_compare.json()

        # 4. Generate Strategy (Brand Positioning, Personas, 4 Platform Strategies)
        strat_res = client.post(
            "/api/strategy/generate",
            json={"business_id": business_id, "run_async": False},
            headers=headers,
        )
        assert strat_res.status_code == 200
        strategy_id = strat_res.json()["strategy"]["id"]
        assert len(strat_res.json()["strategy"]["platform_strategies"]) == 4

        # 5. Generate 30-Day Content Calendar & Edit Entry
        cal_res = client.post(
            "/api/content-calendar/generate",
            json={"strategy_id": strategy_id, "days": 30},
            headers=headers,
        )
        assert cal_res.status_code == 200
        assert len(cal_res.json()) == 30
        first_item_id = cal_res.json()[0]["id"]

        edit_res = client.put(
            f"/api/content-calendar/{first_item_id}",
            json={"content_topic": "Updated Launch Topic"},
            headers=headers,
        )
        assert edit_res.status_code == 200
        assert edit_res.json()["content_topic"] == "Updated Launch Topic"

        # 6. SEO Analysis
        seo_res = client.post(
            "/api/seo/analyze",
            json={"business_id": business_id},
            headers=headers,
        )
        assert seo_res.status_code == 200
        assert "Unavailable" in seo_res.json()["primary_keywords"][0]["search_volume_label"]

        # 7. Campaign Planner (deterministic budget allocation)
        camp_res = client.post(
            "/api/campaign/generate",
            json={"strategy_id": strategy_id, "total_budget": 10000, "currency": "USD"},
            headers=headers,
        )
        assert camp_res.status_code == 200
        campaigns = camp_res.json()
        assert round(sum(c["recommended_budget"] for c in campaigns), 2) == 10000.0

        # 8. Strategy Evaluation
        eval_res = client.post(
            "/api/strategy/evaluate",
            json={"strategy_id": strategy_id},
            headers=headers,
        )
        assert eval_res.status_code == 200
        assert eval_res.json()["overall_score"] > 0

        # 9. Generate & Download PDF Report
        rep_res = client.post(
            "/api/reports/generate",
            json={"business_id": business_id, "strategy_id": strategy_id},
            headers=headers,
        )
        assert rep_res.status_code == 200
        rep_id = rep_res.json()["id"]

        dl_res = client.get(f"/api/reports/{rep_id}/download", headers=headers)
        assert dl_res.status_code == 200
        assert dl_res.headers["content-type"] == "application/pdf"
        assert dl_res.content[:4] == b"%PDF"

        # 10. Dashboard Summary
        dash = client.get("/api/dashboard/summary", headers=headers)
        assert dash.status_code == 200
        assert dash.json()["total_analyzed_businesses"] == 1
        assert dash.json()["content_calendar_items_count"] == 30


def test_user_data_isolation(client):
    reg2 = client.post(
        "/api/auth/register",
        json={
            "email": "other@example.com",
            "full_name": "Other User",
            "password": "Password123!",
        },
    )
    assert reg2.status_code == 201
    other_headers = {"Authorization": f"Bearer {reg2.json()['access_token']}"}

    # Other user cannot see first user's business
    res = client.get("/api/business/1", headers=other_headers)
    assert res.status_code == 404
