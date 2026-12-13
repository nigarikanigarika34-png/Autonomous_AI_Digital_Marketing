"""Agent 4: Competitor Analysis & Comparison Agent (Modules 2 & 10)."""

from typing import Any, Dict

from backend.agents.base import BaseAgent
from backend.schemas.competitor import CompetitorAnalysisOutput, CompetitorComparisonOutput


class CompetitorAnalysisAgent(BaseAgent):
    name = "CompetitorAnalysisAgent"
    responsibility = (
        "Analyze competitor websites and perform deep two-business strategic comparison without copying competitor content."
    )

    def analyze_competitor(
        self,
        *,
        target_business: Dict[str, Any],
        competitor_name: str,
        competitor_crawl: Dict[str, Any],
        user: Any = None,
    ) -> CompetitorAnalysisOutput:
        system_prompt = (
            "You are a Competitive Marketing Strategist. Analyze the crawled competitor website data "
            "in relation to the user's business.\n"
            "CRITICAL RULES:\n"
            "- NEVER copy competitor taglines, captions, paragraphs, or marketing materials verbatim.\n"
            "- Summarize positioning, products/services, USPs, observed marketing signals, and content/SEO gaps objectively.\n"
            "- Clearly place inferred strategic assumptions inside `ai_assumptions`."
        )
        user_prompt = (
            f"User's Business Summary:\n{self.compact_json(target_business, 4000)}\n\n"
            f"Competitor Name: {competitor_name}\n"
            f"Competitor Crawled Data:\n"
            f"URL: {competitor_crawl.get('normalized_url')}\n"
            f"Title: {competitor_crawl.get('page_title')}\n"
            f"Meta: {competitor_crawl.get('meta_description')}\n"
            f"Headings: {self.compact_json(competitor_crawl.get('headings', []), 2000)}\n"
            f"Text Excerpt:\n{competitor_crawl.get('combined_text', '')[:8000]}"
        )
        return self.run_llm(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            schema_cls=CompetitorAnalysisOutput,
            user=user,
        )

    def compare_businesses(
        self,
        *,
        business_profile: Dict[str, Any],
        competitor_profile: Dict[str, Any],
        user: Any = None,
    ) -> CompetitorComparisonOutput:
        system_prompt = (
            "You are a Principal Competitive Strategy Advisor. Compare the user's business against the selected competitor "
            "operating in the same industry.\n"
            "Provide structured comparisons across:\n"
            "- Brand positioning differences\n"
            "- Product and service differences\n"
            "- Content strategy differences\n"
            "- SEO keyword gaps\n"
            "- Target audience overlap\n"
            "- Customer persona differences\n"
            "- Competitive advantages & weaknesses\n"
            "- Untapped marketing opportunities\n"
            "- Original differentiated marketing strategy for the user's business.\n"
            "NEVER copy competitor copy or suggest cloning competitor campaigns."
        )
        user_prompt = (
            f"User's Business:\n{self.compact_json(business_profile, 5500)}\n\n"
            f"Competing Business:\n{self.compact_json(competitor_profile, 5500)}"
        )
        return self.run_llm(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            schema_cls=CompetitorComparisonOutput,
            user=user,
        )
