"""Business and WebsiteAnalysis ORM models."""

from typing import Any, Dict, List, Optional

from sqlalchemy import JSON, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database.base import Base, TimestampMixin


class Business(TimestampMixin, Base):
    __tablename__ = "businesses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    website_url: Mapped[str] = mapped_column(String(2048), nullable=False)
    industry: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    owner = relationship("User", back_populates="businesses")
    website_analyses = relationship(
        "WebsiteAnalysis", back_populates="business", cascade="all, delete-orphan"
    )
    competitors = relationship(
        "Competitor", back_populates="business", cascade="all, delete-orphan"
    )
    brand_positionings = relationship(
        "BrandPositioning", back_populates="business", cascade="all, delete-orphan"
    )
    customer_personas = relationship(
        "CustomerPersona", back_populates="business", cascade="all, delete-orphan"
    )
    marketing_strategies = relationship(
        "MarketingStrategy", back_populates="business", cascade="all, delete-orphan"
    )
    seo_recommendations = relationship(
        "SEORecommendation", back_populates="business", cascade="all, delete-orphan"
    )
    reports = relationship(
        "GeneratedReport", back_populates="business", cascade="all, delete-orphan"
    )


class WebsiteAnalysis(TimestampMixin, Base):
    __tablename__ = "website_analyses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    business_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("businesses.id", ondelete="CASCADE"), index=True, nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    normalized_url: Mapped[str] = mapped_column(String(2048), nullable=False)
    page_title: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    meta_description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    industry_detected: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    products_services: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list)
    pricing_info: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    brand_messaging: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    value_propositions: Mapped[List[str]] = mapped_column(JSON, default=list)
    target_customers: Mapped[List[str]] = mapped_column(JSON, default=list)
    site_structure: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    contact_info: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)

    # Clear separation of crawled verifiable facts vs AI-generated assumptions
    extracted_facts: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    ai_assumptions: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    crawled_pages: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list)
    content_hash: Mapped[Optional[str]] = mapped_column(String(64), index=True, nullable=True)

    business = relationship("Business", back_populates="website_analyses")
