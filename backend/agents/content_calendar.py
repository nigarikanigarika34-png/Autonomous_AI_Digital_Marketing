"""Agent 9: Content Calendar Agent (Module 6)."""

from typing import Any, Dict, List, Optional

from backend.agents.base import BaseAgent
from backend.schemas.marketing_modules import ContentCalendarOutput, ContentCalendarOutputItem
from backend.utils.deterministic import deduplicate_calendar_items, generate_date_sequence


class ContentCalendarAgent(BaseAgent):
    name = "ContentCalendarAgent"
    responsibility = (
        "Generate a non-repetitive 30-day multi-platform content calendar across Reels, Carousels, Static posts, Stories, LinkedIn, Facebook, and Blogs."
    )

    def execute(
        self,
        *,
        business_profile: Dict[str, Any],
        strategy_summary: Dict[str, Any],
        personas: List[Dict[str, Any]],
        start_date: Optional[str] = None,
        days: int = 30,
        user: Any = None,
    ) -> List[Dict[str, Any]]:
        dates = generate_date_sequence(start_date, days)
        system_prompt = (
            f"You are a Content Marketing Director. Generate a complete {days}-day content calendar.\n"
            "RULES:\n"
            f"- Output exactly {days} entries (day_number 1 through {days}).\n"
            "- Rotate across platforms: Instagram, Facebook, LinkedIn, Blog.\n"
            "- Include diverse formats: Instagram Reels, Carousels, Static posts, Stories, LinkedIn posts, Facebook posts, Blog articles.\n"
            "- Every single day MUST have a unique `content_topic` and unique `caption`. Never repeat identical topics or captions.\n"
            "- Align every post with a concrete marketing objective, target audience persona, hashtags, and CTA."
        )
        user_prompt = (
            f"Scheduled Dates Sequence: {dates[0]} to {dates[-1]}\n\n"
            f"Business Profile:\n{self.compact_json(business_profile, 3500)}\n\n"
            f"Strategy & Channels:\n{self.compact_json(strategy_summary, 4000)}\n\n"
            f"Target Personas:\n{self.compact_json(personas, 2500)}"
        )
        output = self.run_llm(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            schema_cls=ContentCalendarOutput,
            user=user,
        )
        raw_items = [item.model_dump() for item in output.items[:days]]
        # Ensure deterministic day numbering and ISO dates
        normalized: List[Dict[str, Any]] = []
        for idx in range(min(days, len(raw_items))):
            entry = dict(raw_items[idx])
            entry["day_number"] = idx + 1
            entry["scheduled_date"] = dates[idx]
            normalized.append(entry)
        return deduplicate_calendar_items(normalized)

    def regenerate_single(
        self,
        *,
        business_profile: Dict[str, Any],
        existing_item: Dict[str, Any],
        avoid_topics: List[str],
        user: Any = None,
    ) -> ContentCalendarOutputItem:
        system_prompt = (
            "You are a Content Marketing Director. Regenerate a fresh, original single content calendar entry "
            "for the specified day and platform. Avoid all previously used topics."
        )
        user_prompt = (
            f"Business Profile:\n{self.compact_json(business_profile, 3000)}\n\n"
            f"Slot to Regenerate:\n{self.compact_json(existing_item, 1500)}\n\n"
            f"Topics to Avoid:\n{self.compact_json(avoid_topics[:30], 2000)}"
        )
        return self.run_llm(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            schema_cls=ContentCalendarOutputItem,
            user=user,
        )
