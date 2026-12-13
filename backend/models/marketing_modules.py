"""ContentCalendarItem, SEORecommendation, MarketingCampaign, StrategyEvaluation ORM models."""

from typing import Any, Dict, List, Optional

from sqlalchemy import JSON, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database.base import Base, TimestampMixin


class ContentCalendarItem(TimestampMixin, Base):
    __tablename__ = "content_calendar_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    strategy_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("marketing_strategies.id", ondelete="CASCADE"), index=True, nullable=False
    )
    business_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("businesses.id", ondelete="CASCADE"), index=True, nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )

    day_number: Mapped[int] = mapped_column(Integer, nullable=False)
    scheduled_date: Mapped[str] = mapped_column(String(32), nullable=False)
    platform: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    content_theme: Mapped[str] = mapped_column(String(255), nullable=False)
    content_topic: Mapped[str] = mapped_column(String(512), nullable=False)
    content_format: Mapped[str] = mapped_column(String(100), nullable=False)
    caption: Mapped[str] = mapped_column(Text, nullable=False)
    hashtags: Mapped[List[str]] = mapped_column(JSON, default=list)
    call_to_action: Mapped[str] = mapped_column(String(512), nullable=False)
    marketing_objective: Mapped[str] = mapped_column(String(255), nullable=False)
    target_audience: Mapped[str] = mapped_column(String(255), nullable=False)

    strategy = relationship("MarketingStrategy", back_populates="content_calendar_items")


class SEORecommendation(TimestampMixin, Base):
    __tablename__ = "seo_recommendations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    business_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("businesses.id", ondelete="CASCADE"), index=True, nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )

    primary_keywords: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list)
    secondary_keywords: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list)
    long_tail_keywords: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list)
    content_topics: Mapped[List[str]] = mapped_column(JSON, default=list)
    blog_titles: Mapped[List[str]] = mapped_column(JSON, default=list)
    on_page_recommendations: Mapped[List[str]] = mapped_column(JSON, default=list)
    meta_suggestions: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list)
    competitor_keyword_gaps: Mapped[List[str]] = mapped_column(JSON, default=list)
    data_source: Mapped[str] = mapped_column(String(100), default="ai_semantic_analysis")
    metrics_disclaimer: Mapped[str] = mapped_column(Text, nullable=False)

    business = relationship("Business", back_populates="seo_recommendations")


class MarketingCampaign(TimestampMixin, Base):
    __tablename__ = "marketing_campaigns"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    strategy_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("marketing_strategies.id", ondelete="CASCADE"), index=True, nullable=False
    )
    business_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("businesses.id", ondelete="CASCADE"), index=True, nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )

    campaign_name: Mapped[str] = mapped_column(String(255), nullable=False)
    campaign_objective: Mapped[str] = mapped_column(String(255), nullable=False)
    target_audience: Mapped[str] = mapped_column(Text, nullable=False)
    platform: Mapped[str] = mapped_column(String(100), nullable=False)
    duration: Mapped[str] = mapped_column(String(100), nullable=False)
    total_budget: Mapped[float] = mapped_column(Float, nullable=False)
    currency: Mapped[str] = mapped_column(String(10), default="USD", nullable=False)
    recommended_budget: Mapped[float] = mapped_column(Float, nullable=False)
    budget_allocation: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    campaign_messaging: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    creative_recommendations: Mapped[List[str]] = mapped_column(JSON, default=list)
    kpis: Mapped[List[str]] = mapped_column(JSON, default=list)
    measurement_plan: Mapped[List[str]] = mapped_column(JSON, default=list)
    budget_disclaimer: Mapped[str] = mapped_column(Text, nullable=False)

    strategy = relationship("MarketingStrategy", back_populates="campaigns")


class StrategyEvaluation(TimestampMixin, Base):
    __tablename__ = "strategy_evaluations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    strategy_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("marketing_strategies.id", ondelete="CASCADE"), index=True, nullable=False
    )
    business_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("businesses.id", ondelete="CASCADE"), index=True, nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )

    overall_score: Mapped[float] = mapped_column(Float, nullable=False)
    category_scores: Mapped[Dict[str, float]] = mapped_column(JSON, default=dict)
    strengths: Mapped[List[str]] = mapped_column(JSON, default=list)
    weaknesses: Mapped[List[str]] = mapped_column(JSON, default=list)
    missing_elements: Mapped[List[str]] = mapped_column(JSON, default=list)
    improvement_suggestions: Mapped[List[str]] = mapped_column(JSON, default=list)
    advisory_disclaimer: Mapped[str] = mapped_column(Text, nullable=False)

    strategy = relationship("MarketingStrategy", back_populates="evaluations")
