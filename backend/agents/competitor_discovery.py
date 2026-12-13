"""Agent 3: Competitor Discovery Agent — discovers industry competitors and validates manual URLs."""

from typing import Any, Dict, List

from backend.agents.base import BaseAgent
from backend.schemas.competitor import CompetitorDiscoveryOutput


class CompetitorDiscoveryAgent(BaseAgent):
    name = "CompetitorDiscoveryAgent"
    responsibility = (
        "Discover relevant competing businesses based on industry, products/services, and location."
    )

    def execute(
        self,
        business_context: Dict[str, Any],
        *,
        max_discover: int = 4,
        existing_urls: Optional[List[str]] = None,
        user: Any = None,
    ) -> CompetitorDiscoveryOutput:
        system_prompt = (
            "You are a Market & Competitive Intelligence Researcher. Based on the target business profile, "
            f"identify up to {max_discover} real, well-known direct or indirect competitors operating in the same industry, "
            "product/service category, and geographic scope.\n"
            "Rules:\n"
            "- Provide real public company domain URLs (https://...). Do not invent fake domains.\n"
            "- Exclude the target business itself and any URLs already listed.\n"
            "- Explain clearly why each competitor is relevant and assign an honest confidence score (0.0 to 1.0)."
        )
        user_prompt = (
            f"Target Business Profile:\n{self.compact_json(business_context, 8000)}\n\n"
            f"Already Excluded URLs: {existing_urls or []}"
        )
        return self.run_llm(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            schema_cls=CompetitorDiscoveryOutput,
            user=user,
        )
