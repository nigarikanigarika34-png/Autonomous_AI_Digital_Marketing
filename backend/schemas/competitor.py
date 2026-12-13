"""Pydantic schemas for Competitor Intelligence & Comparison (Modules 2 & 10)."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class CompetitorDiscoverRequest(BaseModel):
    business_id: int
    manual_urls: List[str] = Field(default_factory=list)
    max_discover: int = Field(default=4, ge=0, le=8)


class CompetitorAnalyzeRequest(BaseModel):
    business_id: int
    competitor_id: Optional[int] = None
    competitor_url: Optional[str] = None
    competitor_name: Optional[str] = None
    use_playwright: bool = False


class CompetitorCompareRequest(BaseModel):
    business_id: int
    competitor_id: int


class DiscoveredCompetitorItem(BaseModel):
    name: str
    website_url: str
    industry: Optional[str] = None
    discovery_confidence: float = Field(default=0.7, ge=0.0, le=1.0)
    rationale: str


class CompetitorDiscoveryOutput(BaseModel):
    competitors: List[DiscoveredCompetitorItem] = Field(default_factory=list)


class CompetitorAnalysisOutput(BaseModel):
    products_services: List[Dict[str, Any]] = Field(default_factory=list)
    brand_positioning: Dict[str, Any] = Field(default_factory=dict)
    messaging_usps: List[str] = Field(default_factory=list)
    marketing_strategies: List[str] = Field(default_factory=list)
    content_seo_gaps: List[str] = Field(default_factory=list)
    competitive_advantages: List[str] = Field(default_factory=list)
    ai_assumptions: Dict[str, Any] = Field(default_factory=dict)


class CompetitorComparisonOutput(BaseModel):
    positioning_differences: Dict[str, Any] = Field(default_factory=dict)
    product_service_differences: Dict[str, Any] = Field(default_factory=dict)
    content_strategy_differences: Dict[str, Any] = Field(default_factory=dict)
    seo_keyword_gaps: List[str] = Field(default_factory=list)
    audience_overlap: Dict[str, Any] = Field(default_factory=dict)
    persona_differences: Dict[str, Any] = Field(default_factory=dict)
    competitive_advantages: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    untapped_opportunities: List[str] = Field(default_factory=list)
    differentiated_strategy: Dict[str, Any] = Field(default_factory=dict)


class CompetitorAnalysisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    competitor_id: int
    business_id: int
    products_services: List[Dict[str, Any]]
    brand_positioning: Dict[str, Any]
    messaging_usps: List[str]
    marketing_strategies: List[str]
    content_seo_gaps: List[str]
    competitive_advantages: List[str]
    extracted_facts: Dict[str, Any]
    ai_assumptions: Dict[str, Any]
    created_at: datetime


class CompetitorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    business_id: int
    name: str
    website_url: str
    industry: Optional[str] = None
    discovery_source: str
    discovery_confidence: Optional[float] = None
    rationale: Optional[str] = None
    created_at: datetime
    latest_analysis: Optional[CompetitorAnalysisResponse] = None


class CompetitorComparisonResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    business_id: int
    competitor_id: int
    positioning_differences: Dict[str, Any]
    product_service_differences: Dict[str, Any]
    content_strategy_differences: Dict[str, Any]
    seo_keyword_gaps: List[str]
    audience_overlap: Dict[str, Any]
    persona_differences: Dict[str, Any]
    competitive_advantages: List[str]
    weaknesses: List[str]
    untapped_opportunities: List[str]
    differentiated_strategy: Dict[str, Any]
    created_at: datetime
