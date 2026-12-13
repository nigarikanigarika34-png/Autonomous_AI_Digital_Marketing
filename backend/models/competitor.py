"""Competitor, CompetitorAnalysis, and CompetitorComparison ORM models."""

from typing import Any, Dict, List, Optional

from sqlalchemy import JSON, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database.base import Base, TimestampMixin


class Competitor(TimestampMixin, Base):
    __tablename__ = "competitors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    business_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("businesses.id", ondelete="CASCADE"), index=True, nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    website_url: Mapped[str] = mapped_column(String(2048), nullable=False)
    industry: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    discovery_source: Mapped[str] = mapped_column(String(50), default="ai_discovery")
    discovery_confidence: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    rationale: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    business = relationship("Business", back_populates="competitors")
    analyses = relationship(
        "CompetitorAnalysis", back_populates="competitor", cascade="all, delete-orphan"
    )


class CompetitorAnalysis(TimestampMixin, Base):
    __tablename__ = "competitor_analyses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    competitor_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("competitors.id", ondelete="CASCADE"), index=True, nullable=False
    )
    business_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("businesses.id", ondelete="CASCADE"), index=True, nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )

    products_services: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list)
    brand_positioning: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    messaging_usps: Mapped[List[str]] = mapped_column(JSON, default=list)
    marketing_strategies: Mapped[List[str]] = mapped_column(JSON, default=list)
    content_seo_gaps: Mapped[List[str]] = mapped_column(JSON, default=list)
    competitive_advantages: Mapped[List[str]] = mapped_column(JSON, default=list)
    extracted_facts: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    ai_assumptions: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)

    competitor = relationship("Competitor", back_populates="analyses")


class CompetitorComparison(TimestampMixin, Base):
    """Module 10: Deep two-business competitive intelligence comparison."""

    __tablename__ = "competitor_comparisons"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    business_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("businesses.id", ondelete="CASCADE"), index=True, nullable=False
    )
    competitor_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("competitors.id", ondelete="CASCADE"), index=True, nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )

    positioning_differences: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    product_service_differences: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    content_strategy_differences: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    seo_keyword_gaps: Mapped[List[str]] = mapped_column(JSON, default=list)
    audience_overlap: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    persona_differences: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    competitive_advantages: Mapped[List[str]] = mapped_column(JSON, default=list)
    weaknesses: Mapped[List[str]] = mapped_column(JSON, default=list)
    untapped_opportunities: Mapped[List[str]] = mapped_column(JSON, default=list)
    differentiated_strategy: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
