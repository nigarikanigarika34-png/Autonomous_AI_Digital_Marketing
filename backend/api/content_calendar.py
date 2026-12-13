"""30-Day Content Calendar API endpoints (Module 6)."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.agents.orchestrator import StrategyOrchestrator
from backend.api.helpers import (
    get_owned_business,
    get_owned_strategy,
    raise_mapped_error,
)
from backend.core.rate_limit import enforce_ai_rate_limit, enforce_api_rate_limit
from backend.core.security import get_current_user
from backend.database.session import get_db
from backend.models.marketing_modules import ContentCalendarItem
from backend.models.strategy import CustomerPersona, PlatformStrategy
from backend.models.user import User
from backend.schemas.marketing_modules import (
    ContentCalendarGenerateRequest,
    ContentCalendarItemResponse,
    ContentCalendarUpdateRequest,
)

router = APIRouter(
    prefix="/content-calendar",
    tags=["Content Calendar"],
    dependencies=[Depends(enforce_api_rate_limit)],
)
orchestrator = StrategyOrchestrator()


@router.post("/generate", response_model=List[ContentCalendarItemResponse])
def generate_content_calendar(
    payload: ContentCalendarGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    _: None = Depends(enforce_ai_rate_limit),
):
    """Generate a non-repetitive 30-day multi-platform content calendar for a strategy."""
    strat = get_owned_strategy(db, payload.strategy_id, current_user.id)
    biz = get_owned_business(db, strat.business_id, current_user.id)
    biz_ctx = orchestrator.build_business_context(db, biz)

    platforms = (
        db.query(PlatformStrategy)
        .filter(PlatformStrategy.strategy_id == strat.id)
        .all()
    )
    personas = (
        db.query(CustomerPersona)
        .filter(CustomerPersona.business_id == biz.id)
        .all()
    )
    strat_summary = {
        "title": strat.title,
        "objectives": strat.overall_objectives,
        "platforms": [
            {
                "platform": p.platform,
                "formats": p.recommended_formats,
                "content_strategy": p.content_strategy,
            }
            for p in platforms
        ],
    }
    persona_dicts = [
        {"name": p.name, "pain_points": p.pain_points, "platforms": p.preferred_social_platforms}
        for p in personas
    ]

    try:
        items_data = orchestrator.content_calendar.execute(
            business_profile=biz_ctx,
            strategy_summary=strat_summary,
            personas=persona_dicts,
            start_date=payload.start_date,
            days=payload.days,
            user=current_user,
        )
        # Replace previous calendar for this strategy so regeneration stays clean
        db.query(ContentCalendarItem).filter(
            ContentCalendarItem.strategy_id == strat.id,
            ContentCalendarItem.user_id == current_user.id,
        ).delete()

        created: List[ContentCalendarItem] = []
        for entry in items_data:
            row = ContentCalendarItem(
                strategy_id=strat.id,
                business_id=biz.id,
                user_id=current_user.id,
                day_number=entry["day_number"],
                scheduled_date=entry["scheduled_date"],
                platform=entry["platform"],
                content_theme=entry["content_theme"],
                content_topic=entry["content_topic"],
                content_format=entry["content_format"],
                caption=entry["caption"],
                hashtags=entry.get("hashtags", []),
                call_to_action=entry["call_to_action"],
                marketing_objective=entry["marketing_objective"],
                target_audience=entry["target_audience"],
            )
            db.add(row)
            created.append(row)
        db.commit()
        for row in created:
            db.refresh(row)
        return [ContentCalendarItemResponse.model_validate(r) for r in created]
    except Exception as exc:
        raise_mapped_error(exc)


@router.get("/{strategy_id}", response_model=List[ContentCalendarItemResponse])
def get_content_calendar(
    strategy_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Fetch all content calendar entries for a strategy ordered by day_number."""
    get_owned_strategy(db, strategy_id, current_user.id)
    items = (
        db.query(ContentCalendarItem)
        .filter(
            ContentCalendarItem.strategy_id == strategy_id,
            ContentCalendarItem.user_id == current_user.id,
        )
        .order_by(ContentCalendarItem.day_number.asc())
        .all()
    )
    return [ContentCalendarItemResponse.model_validate(i) for i in items]


@router.put("/{id}", response_model=ContentCalendarItemResponse)
def update_content_calendar_item(
    id: int,
    payload: ContentCalendarUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Edit a specific content calendar entry."""
    item = (
        db.query(ContentCalendarItem)
        .filter(
            ContentCalendarItem.id == id,
            ContentCalendarItem.user_id == current_user.id,
        )
        .first()
    )
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Content calendar item not found.",
        )

    updates = payload.model_dump(exclude_unset=True)
    for key, value in updates.items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return ContentCalendarItemResponse.model_validate(item)


@router.post("/{id}/regenerate", response_model=ContentCalendarItemResponse)
def regenerate_content_calendar_item(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    _: None = Depends(enforce_ai_rate_limit),
):
    """Regenerate a single calendar entry using AI while avoiding existing topics."""
    item = (
        db.query(ContentCalendarItem)
        .filter(
            ContentCalendarItem.id == id,
            ContentCalendarItem.user_id == current_user.id,
        )
        .first()
    )
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Content calendar item not found.",
        )
    biz = get_owned_business(db, item.business_id, current_user.id)
    biz_ctx = orchestrator.build_business_context(db, biz)

    sibling_topics = [
        x.content_topic
        for x in db.query(ContentCalendarItem)
        .filter(ContentCalendarItem.strategy_id == item.strategy_id)
        .all()
    ]
    try:
        regenerated = orchestrator.content_calendar.regenerate_single(
            business_profile=biz_ctx,
            existing_item={
                "day_number": item.day_number,
                "scheduled_date": item.scheduled_date,
                "platform": item.platform,
                "content_format": item.content_format,
            },
            avoid_topics=sibling_topics,
            user=current_user,
        )
        item.platform = regenerated.platform
        item.content_theme = regenerated.content_theme
        item.content_topic = regenerated.content_topic
        item.content_format = regenerated.content_format
        item.caption = regenerated.caption
        item.hashtags = regenerated.hashtags
        item.call_to_action = regenerated.call_to_action
        item.marketing_objective = regenerated.marketing_objective
        item.target_audience = regenerated.target_audience
        db.commit()
        db.refresh(item)
        return ContentCalendarItemResponse.model_validate(item)
    except Exception as exc:
        raise_mapped_error(exc)
