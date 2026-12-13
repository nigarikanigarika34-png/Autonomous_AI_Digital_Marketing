"""Agent 7: Social Media & Channel Strategy Agent (Module 5)."""

from typing import Any, Dict, List

from backend.agents.base import BaseAgent
from backend.schemas.strategy import MarketingStrategyOrchestrationOutput


class SocialMediaStrategyAgent(BaseAgent):
    name = "SocialMediaStrategyAgent"
    responsibility = (
        "Create channel-specific strategies for Instagram, Facebook, LinkedIn, and Google Search & Google Ads, "
        "keeping organic and paid marketing strictly separated."
    )

    REQUIRED_PLATFORMS = [
        "Instagram",
        "Facebook",
        "LinkedIn",
        "Google Search and Google Ads",
    ]

    def execute(
        self,
        *,
        business_profile: Dict[str, Any],
        brand_positioning: Dict[str, Any],
        personas: List[Dict[str, Any]],
        competitors: List[Dict[str, Any]],
        user: Any = None,
    ) -> MarketingStrategyOrchestrationOutput:
        system_prompt = (
            "You are a VP of Digital Marketing Strategy. Build a comprehensive multi-channel strategy.\n"
            "CRITICAL REQUIREMENTS:\n"
            "1. Generate exactly 4 entries in `platform_strategies` covering:\n"
            "   - 'Instagram'\n"
            "   - 'Facebook'\n"
            "   - 'LinkedIn'\n"
            "   - 'Google Search and Google Ads'\n"
            "2. In EVERY platform strategy, keep `organic_strategy` (e.g., {'focus': ..., 'pillars': [...], 'tactics': [...]}) "
            "and `paid_strategy` (e.g., {'focus': ..., 'ad_formats': [...], 'targeting': [...], 'bidding_approach': ...}) strictly separate.\n"
            "3. Clearly state `expected_outcomes_assumptions` as advisory hypotheses, never guaranteed ROI."
        )
        user_prompt = (
            f"Business Profile:\n{self.compact_json(business_profile, 4000)}\n\n"
            f"Brand Positioning:\n{self.compact_json(brand_positioning, 2500)}\n\n"
            f"Customer Personas:\n{self.compact_json(personas, 2500)}\n\n"
            f"Competitors:\n{self.compact_json(competitors, 2000)}"
        )
        return self.run_llm(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            schema_cls=MarketingStrategyOrchestrationOutput,
            user=user,
        )
