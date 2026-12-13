"""Agent 10: Campaign Planning Agent (Module 8)."""

from typing import Any, Dict, List, Optional

from backend.agents.base import BaseAgent
from backend.schemas.marketing_modules import CampaignsOutput
from backend.utils.deterministic import compute_budget_allocations


class CampaignPlanningAgent(BaseAgent):
    name = "CampaignPlanningAgent"
    responsibility = (
        "Design multi-channel marketing campaigns with deterministic budget allocation math and KPI measurement plans."
    )

    def execute(
        self,
        *,
        business_profile: Dict[str, Any],
        strategy_summary: Dict[str, Any],
        personas: List[Dict[str, Any]],
        total_budget: float,
        currency: str = "USD",
        duration: str = "30 days",
        primary_goal: Optional[str] = None,
        user: Any = None,
    ) -> List[Dict[str, Any]]:
        system_prompt = (
            "You are a Performance Marketing & Media Buying Lead. Design 3 to 4 high-impact marketing campaigns "
            "tailored to the user's budget, currency, and channels (Instagram, Facebook, LinkedIn, Google Search & Google Ads).\n"
            "RULES:\n"
            "- Assign `recommended_budget_share_pct` to each campaign so the percentages represent relative budget weights.\n"
            "- Provide concrete campaign messaging, creative recommendations, KPIs, and measurement plan.\n"
            "- Do NOT promise guaranteed conversions, ROAS, or revenue figures."
        )
        user_prompt = (
            f"Total Marketing Budget: {total_budget} {currency}\n"
            f"Campaign Duration: {duration}\n"
            f"Primary Goal: {primary_goal or 'Balanced brand awareness & qualified lead generation'}\n\n"
            f"Business Profile:\n{self.compact_json(business_profile, 3500)}\n\n"
            f"Strategy Summary:\n{self.compact_json(strategy_summary, 3500)}\n\n"
            f"Personas:\n{self.compact_json(personas, 2000)}"
        )
        output = self.run_llm(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            schema_cls=CampaignsOutput,
            user=user,
        )
        campaigns = output.campaigns
        shares = [c.recommended_budget_share_pct for c in campaigns]
        exact_amounts = compute_budget_allocations(total_budget, shares)
        total_share = sum(max(0.0, s) for s in shares) or len(campaigns) or 1

        results: List[Dict[str, Any]] = []
        for idx, camp in enumerate(campaigns):
            normalized_pct = round(
                (max(0.0, camp.recommended_budget_share_pct) / total_share) * 100.0, 2
            )
            results.append(
                {
                    "campaign_name": camp.campaign_name,
                    "campaign_objective": camp.campaign_objective,
                    "target_audience": camp.target_audience,
                    "platform": camp.platform,
                    "duration": camp.duration or duration,
                    "total_budget": total_budget,
                    "currency": currency.upper(),
                    "recommended_budget": exact_amounts[idx],
                    "budget_allocation": {
                        "platform": camp.platform,
                        "share_percent": normalized_pct,
                        "allocated_amount": exact_amounts[idx],
                        "currency": currency.upper(),
                    },
                    "campaign_messaging": camp.campaign_messaging,
                    "creative_recommendations": camp.creative_recommendations,
                    "kpis": camp.kpis,
                    "measurement_plan": camp.measurement_plan,
                    "budget_disclaimer": (
                        "Budget allocations are strategic recommendations based on channel fit and user budget, "
                        "not guaranteed campaign performance or ROI outcomes."
                    ),
                }
            )
        return results
