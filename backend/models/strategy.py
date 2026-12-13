"""BrandPositioning, CustomerPersona, MarketingStrategy, and PlatformStrategy ORM models."""

from typing import Any, Dict, List, Optional

from sqlalchemy import JSON, Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database.base import Base, TimestampMixin


class BrandPositioning(TimestampMixin, Base):
    __tablename__ = "brand_positionings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    business_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("businesses.id", ondelete="CASCADE"), index=True, nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )

    brand_identity: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    positioning_statement: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    unique_selling_propositions: Mapped[List[str]] = mapped_column(JSON, default=list)
    strengths: Mapped[List[str]] = mapped_column(JSON, default=list)
    weaknesses: Mapped[List[str]] = mapped_column(JSON, default=list)
    market_differentiation: Mapped[List[str]] = mapped_column(JSON, default=list)
    marketing_gaps: Mapped[List[str]] = mapped_column(JSON, default=list)
    growth_opportunities: Mapped[List[str]] = mapped_column(JSON, default=list)
    recommendations: Mapped[List[str]] = mapped_column(JSON, default=list)

    business = relationship("Business", back_populates="brand_positionings")


class CustomerPersona(TimestampMixin, Base):
    __tablename__ = "customer_personas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    business_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("businesses.id", ondelete="CASCADE"), index=True, nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    age_range: Mapped[str] = mapped_column(String(100), nullable=False)
    occupation: Mapped[str] = mapped_column(String(255), nullable=False)
    location: Mapped[str] = mapped_column(String(255), nullable=False)
    interests: Mapped[List[str]] = mapped_column(JSON, default=list)
    pain_points: Mapped[List[str]] = mapped_column(JSON, default=list)
    buying_motivations: Mapped[List[str]] = mapped_column(JSON, default=list)
    online_behavior: Mapped[List[str]] = mapped_column(JSON, default=list)
    preferred_social_platforms: Mapped[List[str]] = mapped_column(JSON, default=list)
    purchase_decision_factors: Mapped[List[str]] = mapped_column(JSON, default=list)
    communication_preferences: Mapped[List[str]] = mapped_column(JSON, default=list)

    # Explicitly distinguish estimated persona attributes from verified customer data
    is_estimated: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    estimation_basis: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    business = relationship("Business", back_populates="customer_personas")


class MarketingStrategy(TimestampMixin, Base):
    __tablename__ = "marketing_strategies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    business_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("businesses.id", ondelete="CASCADE"), index=True, nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    executive_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    overall_objectives: Mapped[List[str]] = mapped_column(JSON, default=list)
    target_segments: Mapped[List[str]] = mapped_column(JSON, default=list)
    key_recommendations: Mapped[List[str]] = mapped_column(JSON, default=list)
    status: Mapped[str] = mapped_column(String(50), default="generated", nullable=False)

    business = relationship("Business", back_populates="marketing_strategies")
    platform_strategies = relationship(
        "PlatformStrategy", back_populates="strategy", cascade="all, delete-orphan"
    )
    content_calendar_items = relationship(
        "ContentCalendarItem", back_populates="strategy", cascade="all, delete-orphan"
    )
    campaigns = relationship(
        "MarketingCampaign", back_populates="strategy", cascade="all, delete-orphan"
    )
    evaluations = relationship(
        "StrategyEvaluation", back_populates="strategy", cascade="all, delete-orphan"
    )


class PlatformStrategy(TimestampMixin, Base):
    __tablename__ = "platform_strategies"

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

    platform: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    marketing_objectives: Mapped[List[str]] = mapped_column(JSON, default=list)
    target_audience: Mapped[str] = mapped_column(Text, default="")
    organic_strategy: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    paid_strategy: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    content_strategy: Mapped[str] = mapped_column(Text, default="")
    recommended_formats: Mapped[List[str]] = mapped_column(JSON, default=list)
    posting_frequency: Mapped[str] = mapped_column(String(255), default="")
    engagement_strategy: Mapped[List[str]] = mapped_column(JSON, default=list)
    campaign_recommendations: Mapped[List[str]] = mapped_column(JSON, default=list)
    kpis: Mapped[List[str]] = mapped_column(JSON, default=list)
    expected_outcomes_assumptions: Mapped[List[str]] = mapped_column(JSON, default=list)

    strategy = relationship("MarketingStrategy", back_populates="platform_strategies")
