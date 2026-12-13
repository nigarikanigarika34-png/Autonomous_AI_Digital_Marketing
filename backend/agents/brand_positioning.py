"""Agent 5: Brand Positioning Agent (Module 3)."""

from typing import Any, Dict, List

from backend.agents.base import BaseAgent
from backend.schemas.strategy import BrandPositioningOutput


class BrandPositioningAgent(BaseAgent):
    name = "BrandPositioningAgent"
    responsibility = (
        "Analyze brand identity, USPs, SWOT strengths/weaknesses, differentiation, marketing gaps, and growth opportunities."
    )

    def execute(
        self,
        business_profile: Dict[str, Any],
        competitor_summaries: List[Dict[str, Any]],
        *,
        user: Any = None,
    ) -> BrandPositioningOutput:
        system_prompt = (
            "You are a Chief Brand Strategist. Evaluate the business's brand identity, positioning, USPs, "
            "strengths, weaknesses, market differentiation, marketing gaps, and growth opportunities relative to competitors. "
            "Provide concrete, actionable recommendations grounded in the provided business and competitor intelligence."
        )
        user_prompt = (
            f"Business Profile:\n{self.compact_json(business_profile, 6000)}\n\n"
            f"Competitor Intelligence:\n{self.compact_json(competitor_summaries, 4500)}"
        )
        return self.run_llm(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            schema_cls=BrandPositioningOutput,
            user=user,
        )
