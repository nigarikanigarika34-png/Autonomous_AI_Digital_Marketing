"""Shared API helpers for ownership checks and clean error translation."""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from backend.core.url_security import SSRFValidationError
from backend.models.business import Business
from backend.models.competitor import Competitor
from backend.models.strategy import MarketingStrategy
from backend.services.llm_provider import AIExecutionError, MissingAIKeyError


def get_owned_business(db: Session, business_id: int, user_id: int) -> Business:
    biz = (
        db.query(Business)
        .filter(Business.id == business_id, Business.user_id == user_id)
        .first()
    )
    if not biz:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Business not found or access denied.",
        )
    return biz


def get_owned_competitor(db: Session, competitor_id: int, user_id: int) -> Competitor:
    comp = (
        db.query(Competitor)
        .filter(Competitor.id == competitor_id, Competitor.user_id == user_id)
        .first()
    )
    if not comp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Competitor not found or access denied.",
        )
    return comp


def get_owned_strategy(db: Session, strategy_id: int, user_id: int) -> MarketingStrategy:
    strat = (
        db.query(MarketingStrategy)
        .filter(MarketingStrategy.id == strategy_id, MarketingStrategy.user_id == user_id)
        .first()
    )
    if not strat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Marketing strategy not found or access denied.",
        )
    return strat


def raise_mapped_error(exc: Exception) -> None:
    if isinstance(exc, SSRFValidationError):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    if isinstance(exc, MissingAIKeyError):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "error": "API_KEY_MISSING",
                "provider": exc.provider,
                "message": str(exc),
            },
        ) from exc
    if isinstance(exc, AIExecutionError):
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
    if isinstance(exc, ValueError):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail=f"Unexpected processing error: {exc}",
    ) from exc
