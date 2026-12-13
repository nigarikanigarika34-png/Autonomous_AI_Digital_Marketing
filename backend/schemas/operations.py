"""Pydantic schemas for Reports, Background Jobs, and Dashboard Overview."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class ReportGenerateRequest(BaseModel):
    business_id: int
    strategy_id: Optional[int] = None
    title: Optional[str] = Field(default=None, max_length=255)


class FinalReportExecutiveOutput(BaseModel):
    executive_summary: str
    top_priorities_30_days: List[str] = Field(default_factory=list)
    final_actionable_recommendations: List[str] = Field(default_factory=list)


class GeneratedReportResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    business_id: int
    strategy_id: Optional[int] = None
    title: str
    file_name: str
    report_summary: Dict[str, Any]
    created_at: datetime


class AnalysisJobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    business_id: Optional[int] = None
    job_type: str
    status: str
    current_stage: str
    progress_percent: int
    logs: List[Dict[str, Any]]
    result_summary: Dict[str, Any]
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class DashboardSummaryResponse(BaseModel):
    total_analyzed_businesses: int
    competitors_identified: int
    generated_strategies: int
    content_calendar_items_count: int
    content_calendar_progress_pct: float
    seo_opportunities_count: int
    average_evaluation_score: Optional[float] = None
    recent_analyses: List[Dict[str, Any]] = Field(default_factory=list)
    businesses_by_industry: List[Dict[str, Any]] = Field(default_factory=list)
    evaluation_score_history: List[Dict[str, Any]] = Field(default_factory=list)
