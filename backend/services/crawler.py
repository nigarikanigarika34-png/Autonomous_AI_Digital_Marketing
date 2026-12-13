"""SSRF-safe website crawler respecting robots.txt, size limits, and timeouts."""

import hashlib
import json
import logging
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import httpx
from bs4 import BeautifulSoup

from backend.core.config import get_settings
from backend.core.url_security import SSRFValidationError, validate_public_url

logger = logging.getLogger(__name__)


@dataclass
class CrawledWebsiteData:
    normalized_url: str
    domain: str
    page_title: str = ""
    meta_description: str = ""
    headings: List[str] = field(default_factory=list)
    navigation_links: List[Dict[str, str]] = field(default_factory=list)
    pricing_snippets: List[str] = field(default_factory=list)
    contact_info: Dict[str, Any] = field(default_factory=dict)
    structured_data: List[Dict[str, Any]] = field(default_factory=list)
    crawled_pages: List[Dict[str, Any]] = field(default_factory=list)
    combined_text: str = ""
    content_hash: str = ""
    crawl_notes: List[str] = field(default_factory=list)


class SafeWebsiteCrawler:
    """Crawls publicly accessible web pages with strict SSRF and robots.txt controls."""

    PRIORITY_PATH_KEYWORDS = (
        "about",
        "product",
        "service",
        "solution",
        "pricing",
        "plan",
        "feature",
        "contact",
    )

    def __init__(self) -> None:
        self.settings = get_settings()

    def _check_robots_txt(self, base_url: str, target_url: str) -> bool:
        parsed = urlparse(base_url)
        robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
        try:
            validate_public_url(robots_url, resolve_dns=False)
            with httpx.Client(
                timeout=min(5, self.settings.CRAWL_TIMEOUT_SECONDS),
                follow_redirects=False,
                headers={"User-Agent": self.settings.CRAWL_USER_AGENT},
            ) as client:
                resp = client.get(robots_url)
                if resp.status_code >= 400:
                    return True
                rp = RobotFileParser()
                rp.parse(resp.text.splitlines())
                return rp.can_fetch(self.settings.CRAWL_USER_AGENT, target_url)
        except Exception as exc:
            logger.debug("robots.txt check skipped/allowed for %s: %s", robots_url, exc)
            return True

    def _safe_fetch(self, url: str) -> Optional[httpx.Response]:
        """Fetch URL while validating every redirect hop against SSRF rules."""
        current_url = url
        with httpx.Client(
            timeout=self.settings.CRAWL_TIMEOUT_SECONDS,
            follow_redirects=False,
            headers={
                "User-Agent": self.settings.CRAWL_USER_AGENT,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            },
        ) as client:
            for _hop in range(5):
                validate_public_url(current_url, resolve_dns=True)
                resp = client.get(current_url)
                if resp.status_code in (301, 302, 303, 307, 308):
                    location = resp.headers.get("location")
                    if not location:
                        return None
                    current_url = urljoin(current_url, location)
                    continue
                if resp.status_code >= 400:
                    return None
                content_type = resp.headers.get("content-type", "").lower()
                if "text/html" not in content_type and "application/xhtml" not in content_type:
                    return None
                if len(resp.content) > self.settings.CRAWL_MAX_BYTES:
                    logger.warning("Skipping %s: exceeds max bytes", current_url)
                    return None
                return resp
        return None

    def _fetch_with_playwright(self, url: str) -> Optional[str]:
        """Optional Playwright JS-rendering fallback when enabled and available."""
        if not self.settings.ENABLE_PLAYWRIGHT:
            return None
        try:
            from playwright.sync_api import sync_playwright

            validate_public_url(url, resolve_dns=True)
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                context = browser.new_context(user_agent=self.settings.CRAWL_USER_AGENT)
                page = context.new_page()
                page.set_default_timeout(self.settings.CRAWL_TIMEOUT_SECONDS * 1000)

                def _route_guard(route):
                    try:
                        validate_public_url(route.request.url, resolve_dns=False)
                        route.continue_()
                    except SSRFValidationError:
                        route.abort()

                page.route("**/*", _route_guard)
                page.goto(url, wait_until="networkidle")
                html = page.content()
                browser.close()
                return html
        except Exception as exc:
            logger.info("Playwright rendering unavailable/failed for %s: %s", url, exc)
            return None

    def _extract_page_signals(self, url: str, html: str) -> Dict[str, Any]:
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "noscript", "svg"]):
            if tag.name == "script" and tag.get("type") == "application/ld+json":
                continue
            tag.decompose()

        title = soup.title.string.strip() if soup.title and soup.title.string else ""
        meta_desc_tag = soup.find("meta", attrs={"name": re.compile(r"^description$", re.I)})
        if not meta_desc_tag:
            meta_desc_tag = soup.find("meta", attrs={"property": "og:description"})
        meta_desc = (
            meta_desc_tag.get("content", "").strip() if meta_desc_tag else ""
        )

        headings: List[str] = []
        for h_tag in soup.find_all(["h1", "h2", "h3"]):
            txt = " ".join(h_tag.get_text(" ", strip=True).split())
            if txt and len(txt) <= 220 and txt not in headings:
                headings.append(txt)

        nav_links: List[Dict[str, str]] = []
        internal_urls: List[str] = []
        base_host = urlparse(url).netloc.lower()
        for a_tag in soup.find_all("a", href=True):
            href = a_tag["href"].strip()
            if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
                continue
            abs_url = urljoin(url, href)
            parsed = urlparse(abs_url)
            if parsed.scheme not in ("http", "https"):
                continue
            label = " ".join(a_tag.get_text(" ", strip=True).split())[:100]
            if parsed.netloc.lower() == base_host:
                clean_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path or '/'}"
                if clean_url not in internal_urls:
                    internal_urls.append(clean_url)
                if label:
                    nav_links.append({"label": label, "url": clean_url})

        # Extract JSON-LD structured data
        ld_json: List[Dict[str, Any]] = []
        for sc in soup.find_all("script", attrs={"type": "application/ld+json"}):
            try:
                raw = sc.string or sc.get_text()
                if raw:
                    parsed_ld = json.loads(raw)
                    if isinstance(parsed_ld, dict):
                        ld_json.append(parsed_ld)
                    elif isinstance(parsed_ld, list):
                        ld_json.extend([x for x in parsed_ld if isinstance(x, dict)])
            except Exception:
                continue

        # Remove remaining script tags before text extraction
        for sc in soup.find_all("script"):
            sc.decompose()

        raw_text = " ".join(soup.get_text(" ", strip=True).split())
        emails = sorted(set(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", raw_text)))
        phones = sorted(
            set(re.findall(r"(?:\+\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}", raw_text))
        )
        social_links = [
            a["href"]
            for a in soup.find_all("a", href=True)
            if any(
                s in a["href"].lower()
                for s in ("instagram.com", "facebook.com", "linkedin.com", "twitter.com", "x.com", "youtube.com")
            )
        ]

        pricing_matches = re.findall(
            r"(?:[^.]{0,60}(?:\$|USD|EUR|GBP|₹|€|£)\s?\d+(?:[.,]\d+)?(?:/mo|/month|/yr|/year|\s*per\s*\w+)?[^.]{0,60})",
            raw_text,
            flags=re.IGNORECASE,
        )

        return {
            "url": url,
            "title": title,
            "meta_description": meta_desc,
            "headings": headings[:30],
            "nav_links": nav_links[:25],
            "internal_urls": internal_urls,
            "structured_data": ld_json[:5],
            "emails": emails[:5],
            "phones": phones[:5],
            "social_links": sorted(set(social_links))[:10],
            "pricing_snippets": [p.strip() for p in pricing_matches[:10]],
            "text_excerpt": raw_text[:6000],
        }

    def crawl(self, raw_url: str, use_playwright: bool = False) -> CrawledWebsiteData:
        """Crawl root page and up to CRAWL_MAX_PAGES priority subpages safely."""
        normalized_url, domain = validate_public_url(raw_url, resolve_dns=True)
        result = CrawledWebsiteData(normalized_url=normalized_url, domain=domain)

        if not self._check_robots_txt(normalized_url, normalized_url):
            result.crawl_notes.append(
                "Root URL disallowed by robots.txt; respected robots policy and skipped crawling."
            )
            result.content_hash = hashlib.sha256(normalized_url.encode("utf-8")).hexdigest()
            return result

        html_root: Optional[str] = None
        if use_playwright:
            html_root = self._fetch_with_playwright(normalized_url)
            if html_root is None:
                result.crawl_notes.append(
                    "Playwright rendering unavailable or disabled; used standard HTTP HTML parser."
                )

        if html_root is None:
            resp = self._safe_fetch(normalized_url)
            if resp is None:
                raise ValueError(
                    f"Unable to fetch publicly accessible HTML from '{normalized_url}'."
                )
            html_root = resp.text

        root_signals = self._extract_page_signals(normalized_url, html_root)
        result.page_title = root_signals["title"]
        result.meta_description = root_signals["meta_description"]
        result.headings.extend(root_signals["headings"])
        result.navigation_links.extend(root_signals["nav_links"])
        result.structured_data.extend(root_signals["structured_data"])
        result.pricing_snippets.extend(root_signals["pricing_snippets"])
        result.contact_info = {
            "emails": root_signals["emails"],
            "phones": root_signals["phones"],
            "social_links": root_signals["social_links"],
        }
        result.crawled_pages.append(
            {
                "url": normalized_url,
                "title": root_signals["title"],
                "meta_description": root_signals["meta_description"],
                "headings_count": len(root_signals["headings"]),
            }
        )

        text_chunks = [f"[HOME: {normalized_url}]\n{root_signals['text_excerpt']}"]

        # Prioritized secondary pages (about, products, pricing, contact)
        visited: Set[str] = {normalized_url}
        candidate_urls = sorted(
            [u for u in root_signals["internal_urls"] if u not in visited],
            key=lambda u: (
                0
                if any(k in u.lower() for k in self.PRIORITY_PATH_KEYWORDS)
                else 1,
                len(u),
            ),
        )

        for sub_url in candidate_urls:
            if len(result.crawled_pages) >= self.settings.CRAWL_MAX_PAGES:
                break
            if not self._check_robots_txt(normalized_url, sub_url):
                continue
            try:
                sub_resp = self._safe_fetch(sub_url)
                if sub_resp is None:
                    continue
                sub_signals = self._extract_page_signals(sub_url, sub_resp.text)
                visited.add(sub_url)
                result.crawled_pages.append(
                    {
                        "url": sub_url,
                        "title": sub_signals["title"],
                        "meta_description": sub_signals["meta_description"],
                        "headings_count": len(sub_signals["headings"]),
                    }
                )
                for h in sub_signals["headings"]:
                    if h not in result.headings and len(result.headings) < 60:
                        result.headings.append(h)
                for p in sub_signals["pricing_snippets"]:
                    if p not in result.pricing_snippets and len(result.pricing_snippets) < 15:
                        result.pricing_snippets.append(p)
                for em in sub_signals["emails"]:
                    if em not in result.contact_info["emails"]:
                        result.contact_info["emails"].append(em)
                for ph in sub_signals["phones"]:
                    if ph not in result.contact_info["phones"]:
                        result.contact_info["phones"].append(ph)
                text_chunks.append(f"[PAGE: {sub_url}]\n{sub_signals['text_excerpt'][:3000]}")
            except Exception as exc:
                logger.debug("Skipping subpage %s: %s", sub_url, exc)

        result.combined_text = "\n\n".join(text_chunks)[:24000]
        result.content_hash = hashlib.sha256(result.combined_text.encode("utf-8")).hexdigest()
        return result
