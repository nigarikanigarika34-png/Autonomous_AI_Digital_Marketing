"""Pydantic schemas for Business & Website Analysis Engine (Module 1)."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class BusinessAnalyzeRequest(BaseModel):
    website_url: str = Field(min_length=3, max_length=2048)
    business_name: Optional[str] = Field(default=None, max_length=255)
    industry_hint: Optional[str] = Field(default=None, max_length=255)
    location_hint: Optional[str] = Field(default=None, max_length=255)
    use_playwright: bool = False
    run_async: bool = False


class WebsiteAnalysisOutput(BaseModel):
    """Structured output contract produced by WebsiteResearchAgent + BusinessIntelligenceAgent."""

    business_name: str
    industry_detected: str
    products_services: List[Dict[str, Any]] = Field(default_factory=list)
    pricing_info: Dict[str, Any] = Field(default_factory=dict)
    brand_messaging: Dict[str, Any] = Field(default_factory=dict)
    value_propositions: List[str] = Field(default_factory=list)
    target_customers: List[str] = Field(default_factory=list)
    site_structure: Dict[str, Any] = Field(default_factory=dict)
    contact_info: Dict[str, Any] = Field(default_factory=dict)
    extracted_facts: Dict[str, Any] = Field(default_factory=dict)
    ai_assumptions: Dict[str, Any] = Field(default_factory=dict)


class WebsiteAnalysisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    business_id: int
    normalized_url: str
    page_title: Optional[str] = None
    meta_description: Optional[str] = None
    industry_detected: Optional[str] = None
    products_services: List[Dict[str, Any]]
    pricing_info: Dict[str, Any]
    brand_messaging: Dict[str, Any]
    value_propositions: List[str]
    target_customers: List[str]
    site_structure: Dict[str, Any]
    contact_info: Dict[str, Any]
    extracted_facts: Dict[str, Any]
    ai_assumptions: Dict[str, Any]
    crawled_pages: List[Dict[str, Any]]
    created_at: datetime


class BusinessResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    name: str
    website_url: str
    industry: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class BusinessDetailResponse(BusinessResponse):
    latest_analysis: Optional[WebsiteAnalysisResponse] = None
    competitors_count: int = 0
    strategies_count: int = 0
