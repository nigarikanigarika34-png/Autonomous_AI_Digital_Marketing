"""Agent 1: Website Research Agent — deterministic SSRF-safe crawling & raw fact extraction."""

from dataclasses import asdict
from typing import Any, Dict

from backend.agents.base import BaseAgent
from backend.services.crawler import CrawledWebsiteData, SafeWebsiteCrawler


class WebsiteResearchAgent(BaseAgent):
    name = "WebsiteResearchAgent"
    responsibility = (
        "Validate public URLs, respect robots.txt, crawl accessible pages, and extract verifiable website facts."
    )

    def __init__(self) -> None:
        super().__init__()
        self.crawler = SafeWebsiteCrawler()

    def execute(self, website_url: str, use_playwright: bool = False) -> Dict[str, Any]:
        self.logger.info("Crawling website: %s (playwright=%s)", website_url, use_playwright)
        crawled: CrawledWebsiteData = self.crawler.crawl(
            website_url, use_playwright=use_playwright
        )
        return {
            "normalized_url": crawled.normalized_url,
            "domain": crawled.domain,
            "page_title": crawled.page_title,
            "meta_description": crawled.meta_description,
            "headings": crawled.headings,
            "navigation_links": crawled.navigation_links,
            "pricing_snippets": crawled.pricing_snippets,
            "contact_info": crawled.contact_info,
            "structured_data": crawled.structured_data,
            "crawled_pages": crawled.crawled_pages,
            "combined_text": crawled.combined_text,
            "content_hash": crawled.content_hash,
            "crawl_notes": crawled.crawl_notes,
        }
