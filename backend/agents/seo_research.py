"""Agent 8: SEO Research Agent (Module 7)."""

from typing import Any, Dict, List

from backend.agents.base import BaseAgent
from backend.core.config import get_settings
from backend.schemas.marketing_modules import SEOOutput


class SEOResearchAgent(BaseAgent):
    name = "SEOResearchAgent"
    responsibility = (
        "Generate keyword clusters, search intent, blog titles, meta suggestions, and competitor keyword gaps "
        "without fabricating live search volume or ranking metrics."
    )

    def execute(
        self,
        *,
        business_profile: Dict[str, Any],
        competitors: List[Dict[str, Any]],
        focus_topics: List[str] | None = None,
        user: Any = None,
    ) -> SEOOutput:
        settings = get_settings()
        has_seo_provider = bool(settings.SEO_PROVIDER and settings.SEO_API_KEY)

        system_prompt = (
            "You are a Technical & Content SEO Strategist. Generate comprehensive SEO recommendations.\n"
            "STRICT METRIC INTEGRITY RULE:\n"
            "- NEVER invent numeric search volumes (like '12,400/mo') or exact keyword difficulty scores (like '47/100').\n"
            "- Set `difficulty_label` to qualitative estimates like 'Estimated: Moderate competition (no live SEO API configured)' "
            "and `search_volume_label` to 'Unavailable (requires external SEO data provider)'.\n"
            "- Provide actionable primary, secondary, and long-tail keywords, search intent, blog titles, on-page SEO fixes, "
            "meta title/description suggestions, and competitor keyword gaps."
        )
        user_prompt = (
            f"Business Profile:\n{self.compact_json(business_profile, 5000)}\n\n"
            f"Competitor Intelligence:\n{self.compact_json(competitors, 4000)}\n\n"
            f"Focus Topics: {focus_topics or []}\n"
            f"External SEO API Configured: {has_seo_provider}"
        )
        output = self.run_llm(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            schema_cls=SEOOutput,
            user=user,
        )
        if not has_seo_provider:
            for kw_group in (
                output.primary_keywords,
                output.secondary_keywords,
                output.long_tail_keywords,
            ):
                for kw in kw_group:
                    if "unavailable" not in kw.search_volume_label.lower():
                        kw.search_volume_label = "Unavailable (no external SEO volume API configured)"
                    if "estimate" not in kw.difficulty_label.lower():
                        kw.difficulty_label = f"Estimated ({kw.difficulty_label})"
            output.metrics_disclaimer = (
                "Search volume and keyword difficulty metrics are NOT measured via a live SEO data provider. "
                "Volume is marked unavailable and difficulty labels are qualitative AI estimates."
            )
        return output
