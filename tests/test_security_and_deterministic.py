"""Unit tests for SSRF protection, password hashing, JWT, deterministic math, and PDF generation."""

import os

import pytest

from backend.core.security import create_access_token, decode_access_token, hash_password, verify_password
from backend.core.url_security import SSRFValidationError, validate_public_url
from backend.services.pdf_report import PDFReportService
from backend.utils.deterministic import (
    compute_budget_allocations,
    compute_deterministic_completeness_signals,
    deduplicate_calendar_items,
    generate_date_sequence,
)


def test_ssrf_blocks_private_and_metadata_targets():
    blocked = [
        "http://localhost:8000",
        "http://127.0.0.1/admin",
        "http://169.254.169.254/latest/meta-data/",
        "http://10.0.0.1",
        "http://192.168.1.10",
        "http://172.16.0.5",
        "file:///etc/passwd",
        "http://internal.local/secret",
    ]
    for url in blocked:
        with pytest.raises(SSRFValidationError):
            validate_public_url(url, resolve_dns=False)


def test_ssrf_allows_public_domain_syntax():
    normalized, host = validate_public_url("example.com", resolve_dns=False)
    assert normalized == "https://example.com/"
    assert host == "example.com"


def test_password_hashing_and_jwt():
    hashed = hash_password("StrongPass123!")
    assert hashed != "StrongPass123!"
    assert verify_password("StrongPass123!", hashed) is True
    assert verify_password("WrongPass", hashed) is False

    token = create_access_token("42", {"email": "user@example.com"})
    payload = decode_access_token(token)
    assert payload["sub"] == "42"
    assert payload["email"] == "user@example.com"


def test_deterministic_budget_allocation_exact_sum():
    amounts = compute_budget_allocations(10000.0, [40, 25, 20, 15])
    assert round(sum(amounts), 2) == 10000.0
    assert amounts == [4000.0, 2500.0, 2000.0, 1500.0]

    odd_amounts = compute_budget_allocations(100.0, [33.3, 33.3, 33.4])
    assert round(sum(odd_amounts), 2) == 100.0


def test_calendar_deduplication_and_dates():
    dates = generate_date_sequence("2026-01-01", 3)
    assert dates == ["2026-01-01", "2026-01-02", "2026-01-03"]

    items = [
        {"content_topic": "Product Demo", "caption": "Check out our tool"},
        {"content_topic": "Product Demo", "caption": "Check out our tool"},
    ]
    deduped = deduplicate_calendar_items(items)
    assert deduped[0]["content_topic"] != deduped[1]["content_topic"]
    assert deduped[0]["caption"] != deduped[1]["caption"]


def test_completeness_signals_and_pdf_generation():
    anchors, missing = compute_deterministic_completeness_signals(
        platform_count=3,
        has_organic_and_paid=True,
        calendar_count=15,
        has_seo=False,
        has_campaigns=True,
        has_competitors=False,
    )
    assert anchors["calendar_completeness"] == 50.0
    assert len(missing) == 4

    pdf_service = PDFReportService()
    path = pdf_service.generate_pdf(
        file_name="unit_test_report.pdf",
        title="Unit Test Strategy Report",
        dossier={
            "business": {"name": "Acme SaaS", "website_url": "https://acme.example.com", "industry": "SaaS"},
            "website_analysis": {"page_title": "Acme", "value_propositions": ["Fast automation"]},
            "competitors": [{"name": "RivalCo", "website_url": "https://rival.example.com", "discovery_source": "manual_input", "rationale": "Direct rival"}],
            "brand_positioning": {"positioning_statement": "Built for modern teams.", "strengths": ["UX"], "growth_opportunities": ["SEO"]},
            "personas": [{"name": "Ops Lead", "occupation": "VP Ops", "age_range": "30-45", "location": "US", "pain_points": ["Manual work"], "preferred_social_platforms": ["LinkedIn"]}],
            "strategy": {"title": "Growth Plan", "executive_summary": "Multi-channel plan."},
            "platform_strategies": [{"platform": "LinkedIn", "posting_frequency": "3x/week", "organic_strategy": {"focus": "Thought leadership"}, "paid_strategy": {"focus": "Sponsored content"}, "kpis": ["CPL"]}],
            "content_calendar": [{"day_number": 1, "scheduled_date": "2026-01-01", "platform": "LinkedIn", "content_format": "LinkedIn post", "content_topic": "Launch", "call_to_action": "Book demo"}],
            "seo": {"primary_keywords": [{"keyword": "workflow automation"}], "blog_titles": ["Guide"], "metrics_disclaimer": "Estimated"},
            "campaigns": [{"campaign_name": "Search Push", "platform": "Google Search and Google Ads", "currency": "USD", "recommended_budget": 2500.0, "budget_disclaimer": "Advisory only"}],
            "evaluation": {"overall_score": 82.5, "category_scores": {"audience_relevance": 85.0, "brand_alignment": 80.0}, "advisory_disclaimer": "Advisory assessment only"},
        },
        executive_brief={"executive_summary": "Summary", "final_actionable_recommendations": ["Launch LinkedIn series"]},
    )
    assert os.path.exists(path)
    assert os.path.getsize(path) > 1000


def test_settings_includes_root_env_file():
    from backend.core.config import ROOT_DIR, Settings

    env_files = Settings.model_config.get("env_file")
    assert str(ROOT_DIR / ".env") in env_files


def test_gemini_call_uses_response_json_schema_for_dict_fields(monkeypatch):
    from unittest.mock import MagicMock

    import google.genai as genai_pkg

    from backend.schemas.business import WebsiteAnalysisOutput
    from backend.services.llm_provider import LLMProviderService

    captured = {}

    class _FakeModels:
        def generate_content(self, *, model, contents, config):
            captured["model"] = model
            captured["config"] = config
            return MagicMock(
                text='{"business_name":"Acme","industry_detected":"SaaS"}'
            )

    class _FakeClient:
        def __init__(self, api_key):
            captured["api_key"] = api_key
            self.models = _FakeModels()

    monkeypatch.setattr(genai_pkg, "Client", _FakeClient)

    svc = LLMProviderService()
    raw = svc._call_gemini(
        "AQ.test-key",
        "gemini-3.7-flash",
        "system",
        "user",
        WebsiteAnalysisOutput,
    )
    assert '"Acme"' in raw
    assert captured["config"].response_schema is None
    assert captured["config"].response_json_schema == WebsiteAnalysisOutput.model_json_schema()
