"""Agent 6: Customer Persona Agent (Module 4)."""

from typing import Any, Dict

from backend.agents.base import BaseAgent
from backend.schemas.strategy import CustomerPersonasOutput


class CustomerPersonaAgent(BaseAgent):
    name = "CustomerPersonaAgent"
    responsibility = (
        "Generate detailed customer personas while explicitly marking all estimated demographic and behavioral attributes."
    )

    def execute(
        self,
        business_profile: Dict[str, Any],
        brand_positioning: Dict[str, Any],
        *,
        persona_count: int = 3,
        user: Any = None,
    ) -> CustomerPersonasOutput:
        system_prompt = (
            f"You are a Consumer Insights & Audience Strategist. Generate {persona_count} distinct, realistic customer personas "
            "for the business.\n"
            "CRITICAL RULE: Because these personas are derived from website and market intelligence rather than primary CRM/survey data, "
            "set `is_estimated: true` on every persona and explain the estimation basis honestly in `estimation_basis`."
        )
        user_prompt = (
            f"Business Profile:\n{self.compact_json(business_profile, 5500)}\n\n"
            f"Brand Positioning:\n{self.compact_json(brand_positioning, 3500)}"
        )
        output = self.run_llm(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            schema_cls=CustomerPersonasOutput,
            user=user,
        )
        for p in output.personas:
            p.is_estimated = True
            if not p.estimation_basis:
                p.estimation_basis = (
                    "AI-estimated persona inferred from website offerings and industry norms (not verified primary customer data)."
                )
        return output
