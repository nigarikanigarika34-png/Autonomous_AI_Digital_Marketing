"""Pydantic schemas for Content Calendar, SEO Intelligence, Campaigns, and Evaluation (Modules 6, 7, 8, 9)."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


# --- Module 6: Content Calendar ---
class ContentCalendarGenerateRequest(BaseModel):
    strategy_id: int
    start_date: Optional[str] = None
    days: int = Field(default=30, ge=7, le=30)


class ContentCalendarUpdateRequest(BaseModel):
    scheduled_date: Optional[str] = None
    platform: Optional[str] = None
    content_theme: Optional[str] = None
    content_topic: Optional[str] = None
    content_format: Optional[str] = None
    caption: Optional[str] = None
    hashtags: Optional[List[str]] = None
    call_to_action: Optional[str] = None
    marketing_objective: Optional[str] = None
    target_audience: Optional[str] = None


class ContentCalendarOutputItem(BaseModel):
    day_number: int
    scheduled_date: str
    platform: str
    content_theme: str
    content_topic: str
    content_format: str
    caption: str
    hashtags: List[str] = Field(default_factory=list)
    call_to_action: str
    marketing_objective: str
    target_audience: str


class ContentCalendarOutput(BaseModel):
    items: List[ContentCalendarOutputItem] = Field(default_factory=list)


class ContentCalendarItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    strategy_id: int
    business_id: int
    day_number: int
    scheduled_date: str
    platform: str
    content_theme: str
    content_topic: str
    content_format: str
    caption: str
    hashtags: List[str]
    call_to_action: str
    marketing_objective: str
    target_audience: str
    created_at: datetime


# --- Module 7: SEO Intelligence ---
class SEOAnalyzeRequest(BaseModel):
    business_id: int
    focus_topics: List[str] = Field(default_factory=list)


class KeywordItem(BaseModel):
    keyword: str
    search_intent: str
    difficulty_label: str = "Estimated (no external SEO API configured)"
    search_volume_label: str = "Unavailable (requires external SEO provider)"
    rationale: str = ""


class MetaSuggestionItem(BaseModel):
    page_type: str
    meta_title: str
    meta_description: str


class SEOOutput(BaseModel):
    primary_keywords: List[KeywordItem] = Field(default_factory=list)
    secondary_keywords: List[KeywordItem] = Field(default_factory=list)
    long_tail_keywords: List[KeywordItem] = Field(default_factory=list)
    content_topics: List[str] = Field(default_factory=list)
    blog_titles: List[str] = Field(default_factory=list)
    on_page_recommendations: List[str] = Field(default_factory=list)
    meta_suggestions: List[MetaSuggestionItem] = Field(default_factory=list)
    competitor_keyword_gaps: List[str] = Field(default_factory=list)
    metrics_disclaimer: str = (
        "Keyword volume and difficulty are NOT measured live unless an external SEO data provider is configured; labels reflect AI-estimated competitive complexity or unavailability."
    )


class SEORecommendationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    business_id: int
    primary_keywords: List[Dict[str, Any]]
    secondary_keywords: List[Dict[str, Any]]
    long_tail_keywords: List[Dict[str, Any]]
    content_topics: List[str]
    blog_titles: List[str]
    on_page_recommendations: List[str]
    meta_suggestions: List[Dict[str, Any]]
    competitor_keyword_gaps: List[str]
    data_source: str
    metrics_disclaimer: str
    created_at: datetime


# --- Module 8: Campaign Planner ---
class CampaignGenerateRequest(BaseModel):
    strategy_id: int
    total_budget: float = Field(gt=0, le=100000000)
    currency: str = Field(default="USD", min_length=3, max_length=10)
    duration: str = Field(default="30 days", max_length=100)
    primary_goal: Optional[str] = Field(default=None, max_length=255)


class CampaignOutputItem(BaseModel):
    campaign_name: str
    campaign_objective: str
    target_audience: str
    platform: str
    duration: str
    recommended_budget_share_pct: float = Field(ge=0, le=100)
    campaign_messaging: Dict[str, Any] = Field(default_factory=dict)
    creative_recommendations: List[str] = Field(default_factory=list)
    kpis: List[str] = Field(default_factory=list)
    measurement_plan: List[str] = Field(default_factory=list)


class CampaignsOutput(BaseModel):
    campaigns: List[CampaignOutputItem] = Field(default_factory=list)


class MarketingCampaignResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    strategy_id: int
    business_id: int
    campaign_name: str
    campaign_objective: str
    target_audience: str
    platform: str
    duration: str
    total_budget: float
    currency: str
    recommended_budget: float
    budget_allocation: Dict[str, Any]
    campaign_messaging: Dict[str, Any]
    creative_recommendations: List[str]
    kpis: List[str]
    measurement_plan: List[str]
    budget_disclaimer: str
    created_at: datetime


# --- Module 9: Strategy Evaluation ---
class StrategyEvaluateRequest(BaseModel):
    strategy_id: int


class StrategyEvaluationOutput(BaseModel):
    category_scores: Dict[str, float]
    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    missing_elements: List[str] = Field(default_factory=list)
    improvement_suggestions: List[str] = Field(default_factory=list)


class StrategyEvaluationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    strategy_id: int
    business_id: int
    overall_score: float
    category_scores: Dict[str, float]
    strengths: List[str]
    weaknesses: List[str]
    missing_elements: List[str]
    improvement_suggestions: List[str]
    advisory_disclaimer: str
    created_at: datetime
