"""Agent 2: Business Intelligence Agent — converts raw website facts into structured business intelligence."""

from typing import Any, Dict, Optional

from backend.agents.base import BaseAgent
from backend.schemas.business import WebsiteAnalysisOutput


class BusinessIntelligenceAgent(BaseAgent):
    name = "BusinessIntelligenceAgent"
    responsibility = (
        "Synthesize crawled website facts into structured business profile, separating observed facts from AI assumptions."
    )

    def execute(
        self,
        crawled_data: Dict[str, Any],
        *,
        business_name_hint: Optional[str] = None,
        industry_hint: Optional[str] = None,
        location_hint: Optional[str] = None,
        user: Any = None,
    ) -> WebsiteAnalysisOutput:
        system_prompt = (
            "You are a Senior Business Intelligence Analyst. Analyze the provided website crawl data.\n"
            "STRICT INTEGRITY RULES:\n"
            "- Only list products, services, prices, and contact info explicitly observed in the crawl data.\n"
            "- If pricing is not publicly shown, set pricing_info={'public_pricing_available': False, 'tiers': [], 'notes': 'No public pricing found on crawled pages.'}.\n"
            "- Put directly observed details inside `extracted_facts` and any inferred interpretations (like inferred audience or market tier) inside `ai_assumptions`.\n"
            "- Never invent fake emails, phone numbers, addresses, or client logos."
        )

        user_prompt = (
            f"User Hints: business_name={business_name_hint}, industry={industry_hint}, location={location_hint}\n\n"
            f"Crawled Website Facts:\n"
            f"URL: {crawled_data.get('normalized_url')}\n"
            f"Title: {crawled_data.get('page_title')}\n"
            f"Meta Description: {crawled_data.get('meta_description')}\n"
            f"Headings: {self.compact_json(crawled_data.get('headings', []), 2500)}\n"
            f"Navigation Links: {self.compact_json(crawled_data.get('navigation_links', []), 1500)}\n"
            f"Pricing Snippets: {self.compact_json(crawled_data.get('pricing_snippets', []), 1200)}\n"
            f"Contact Info Found: {self.compact_json(crawled_data.get('contact_info', {}), 1000)}\n"
            f"Crawled Pages: {self.compact_json(crawled_data.get('crawled_pages', []), 1500)}\n"
            f"Text Excerpt:\n{crawled_data.get('combined_text', '')[:11000]}"
        )

        output = self.run_llm(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            schema_cls=WebsiteAnalysisOutput,
            user=user,
        )
        # Enforce deterministic preservation of directly crawled contact & structure facts
        output.extracted_facts = {
            **output.extracted_facts,
            "crawled_page_title": crawled_data.get("page_title", ""),
            "crawled_meta_description": crawled_data.get("meta_description", ""),
            "crawled_contact_info": crawled_data.get("contact_info", {}),
            "crawled_pages_count": len(crawled_data.get("crawled_pages", [])),
            "crawl_notes": crawled_data.get("crawl_notes", []),
        }
        return output
