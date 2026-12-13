"""Deterministic calculations for budget allocation, calendar validation, and scoring."""

from datetime import date, timedelta
from typing import Any, Dict, List, Sequence, Tuple


def compute_budget_allocations(
    total_budget: float, shares: Sequence[float]
) -> List[float]:
    """
    Deterministically convert percentage shares into exact currency amounts
    whose sum matches total_budget (to 2 decimal places).
    """
    if total_budget <= 0 or not shares:
        return [0.0 for _ in shares]
    total_share = sum(max(0.0, s) for s in shares)
    if total_share <= 0:
        equal = round(total_budget / len(shares), 2)
        amounts = [equal for _ in shares]
        diff = round(total_budget - sum(amounts), 2)
        amounts[-1] = round(amounts[-1] + diff, 2)
        return amounts

    normalized = [max(0.0, s) / total_share for s in shares]
    amounts = [round(total_budget * ratio, 2) for ratio in normalized]
    diff = round(total_budget - sum(amounts), 2)
    if amounts:
        amounts[0] = round(amounts[0] + diff, 2)
    return amounts


def generate_date_sequence(start_date_str: str | None, days: int) -> List[str]:
    """Generate ISO YYYY-MM-DD dates for the content calendar."""
    if start_date_str:
        try:
            start = date.fromisoformat(start_date_str)
        except ValueError:
            start = date.today()
    else:
        start = date.today()
    return [(start + timedelta(days=i)).isoformat() for i in range(days)]


def deduplicate_calendar_items(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Ensure calendar topics and captions do not repeat verbatim."""
    seen_topics = set()
    seen_captions = set()
    cleaned: List[Dict[str, Any]] = []
    for idx, item in enumerate(items, start=1):
        topic = (item.get("content_topic") or "").strip()
        caption = (item.get("caption") or "").strip()
        topic_key = topic.lower()
        caption_key = caption.lower()

        if topic_key in seen_topics:
            topic = f"{topic} (Angle #{idx})"
            topic_key = topic.lower()
        if caption_key in seen_captions:
            caption = f"{caption} [Day {idx} focus]"
            caption_key = caption.lower()

        seen_topics.add(topic_key)
        seen_captions.add(caption_key)
        updated = dict(item)
        updated["content_topic"] = topic
        updated["caption"] = caption
        cleaned.append(updated)
    return cleaned


def compute_deterministic_completeness_signals(
    *,
    platform_count: int,
    has_organic_and_paid: bool,
    calendar_count: int,
    has_seo: bool,
    has_campaigns: bool,
    has_competitors: bool,
) -> Tuple[Dict[str, float], List[str]]:
    """
    Compute deterministic structural coverage checks to anchor AI evaluation scores
    and flag genuinely missing elements.
    """
    missing: List[str] = []
    if platform_count < 4:
        missing.append(
            f"Only {platform_count}/4 target platforms (Instagram, Facebook, LinkedIn, Google) are covered."
        )
    if not has_organic_and_paid:
        missing.append("One or more platform strategies lack separate organic and paid plans.")
    if calendar_count < 30:
        missing.append(
            f"Content calendar has {calendar_count} entries instead of a full 30-day schedule."
        )
    if not has_seo:
        missing.append("SEO intelligence analysis has not been generated for this business.")
    if not has_campaigns:
        missing.append("Marketing campaign & budget allocation plan has not been created yet.")
    if not has_competitors:
        missing.append("Competitor intelligence analysis has not been linked to benchmark differentiation.")

    anchors = {
        "platform_coverage_bonus": 10.0 if platform_count >= 4 else 5.0,
        "calendar_completeness": round(min(100.0, (calendar_count / 30.0) * 100.0), 1),
        "seo_ready": 100.0 if has_seo else 40.0,
        "campaign_ready": 100.0 if has_campaigns else 45.0,
        "competitor_ready": 100.0 if has_competitors else 50.0,
    }
    return anchors, missing
