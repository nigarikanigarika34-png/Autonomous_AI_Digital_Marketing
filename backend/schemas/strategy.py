"""Pydantic schemas for Brand Positioning, Personas, and Marketing Strategy (Modules 3, 4, 5)."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class StrategyGenerateRequest(BaseModel):
    business_id: int
    include_brand_positioning: bool = True
    include_personas: bool = True
    include_platform_strategies: bool = True
    persona_count: int = Field(default=3, ge=1, le=5)
    run_async: bool = False


class BrandPositioningOutput(BaseModel):
    brand_identity: Dict[str, Any] = Field(default_factory=dict)
    positioning_statement: str
    unique_selling_propositions: List[str] = Field(default_factory=list)
    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    market_differentiation: List[str] = Field(default_factory=list)
    marketing_gaps: List[str] = Field(default_factory=list)
    growth_opportunities: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)


class BrandPositioningResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    business_id: int
    brand_identity: Dict[str, Any]
    positioning_statement: Optional[str] = None
    unique_selling_propositions: List[str]
    strengths: List[str]
    weaknesses: List[str]
    market_differentiation: List[str]
    marketing_gaps: List[str]
    growth_opportunities: List[str]
    recommendations: List[str]
    created_at: datetime


class CustomerPersonaOutputItem(BaseModel):
    name: str
    age_range: str
    occupation: str
    location: str
    interests: List[str] = Field(default_factory=list)
    pain_points: List[str] = Field(default_factory=list)
    buying_motivations: List[str] = Field(default_factory=list)
    online_behavior: List[str] = Field(default_factory=list)
    preferred_social_platforms: List[str] = Field(default_factory=list)
    purchase_decision_factors: List[str] = Field(default_factory=list)
    communication_preferences: List[str] = Field(default_factory=list)
    is_estimated: bool = True
    estimation_basis: str = (
        "Estimated from publicly observed website positioning, offerings, and industry patterns — not verified primary customer survey data."
    )


class CustomerPersonasOutput(BaseModel):
    personas: List[CustomerPersonaOutputItem] = Field(default_factory=list)


class CustomerPersonaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    business_id: int
    name: str
    age_range: str
    occupation: str
    location: str
    interests: List[str]
    pain_points: List[str]
    buying_motivations: List[str]
    online_behavior: List[str]
    preferred_social_platforms: List[str]
    purchase_decision_factors: List[str]
    communication_preferences: List[str]
    is_estimated: bool
    estimation_basis: Optional[str] = None
    created_at: datetime


class PlatformStrategyOutputItem(BaseModel):
    platform: str
    marketing_objectives: List[str] = Field(default_factory=list)
    target_audience: str
    organic_strategy: Dict[str, Any] = Field(default_factory=dict)
    paid_strategy: Dict[str, Any] = Field(default_factory=dict)
    content_strategy: str
    recommended_formats: List[str] = Field(default_factory=list)
    posting_frequency: str
    engagement_strategy: List[str] = Field(default_factory=list)
    campaign_recommendations: List[str] = Field(default_factory=list)
    kpis: List[str] = Field(default_factory=list)
    expected_outcomes_assumptions: List[str] = Field(default_factory=list)


class MarketingStrategyOrchestrationOutput(BaseModel):
    title: str
    executive_summary: str
    overall_objectives: List[str] = Field(default_factory=list)
    target_segments: List[str] = Field(default_factory=list)
    key_recommendations: List[str] = Field(default_factory=list)
    platform_strategies: List[PlatformStrategyOutputItem] = Field(default_factory=list)


class PlatformStrategyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    strategy_id: int
    business_id: int
    platform: str
    marketing_objectives: List[str]
    target_audience: str
    organic_strategy: Dict[str, Any]
    paid_strategy: Dict[str, Any]
    content_strategy: str
    recommended_formats: List[str]
    posting_frequency: str
    engagement_strategy: List[str]
    campaign_recommendations: List[str]
    kpis: List[str]
    expected_outcomes_assumptions: List[str]
    created_at: datetime


class MarketingStrategyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    business_id: int
    title: str
    executive_summary: Optional[str] = None
    overall_objectives: List[str]
    target_segments: List[str]
    key_recommendations: List[str]
    status: str
    created_at: datetime
    platform_strategies: List[PlatformStrategyResponse] = Field(default_factory=list)
    brand_positioning: Optional[BrandPositioningResponse] = None
    personas: List[CustomerPersonaResponse] = Field(default_factory=list)
