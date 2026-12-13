# System Architecture — Autonomous AI Digital Marketing Strategist

## 1. High-Level Architecture

The platform is organized as a modular full-stack SaaS architecture separating presentation, REST orchestration, multi-agent AI execution, secure web crawling, and relational persistence.

```
+-------------------------------------------------------------------------+
|                        React + TypeScript Frontend                      |
|  Tailwind CSS | Recharts | Lucide Icons | Light/Dark Theme | JWT Auth   |
+------------------------------------+------------------------------------+
                                     | HTTPS / REST JSON + PDF Blob
                                     v
+-------------------------------------------------------------------------+
|                         FastAPI Backend Gateway                         |
|  JWT Auth | Rate Limiter | Pydantic Validation | OpenAPI/Swagger (/docs)|
+------------------+---------------------------------+--------------------+
                   |                                 |
                   v                                 v
+----------------------------------+  +-----------------------------------+
|      Background Job Manager      |  |     Deterministic Services        |
|  Async task tracking & progress  |  |  SSRF-safe Crawler | robots.txt   |
|  Central Strategy Orchestrator   |  |  Budget Math | Scoring | Cache    |
+------------------+---------------+  |  ReportLab + Matplotlib PDF Gen   |
                   |                  +-----------------------------------+
                   v
+-------------------------------------------------------------------------+
|                     Multi-Agent AI Layer (12 Agents)                    |
|  LangChain Core Orchestration + Structured JSON Outputs                 |
|  Primary: Google Gemini (`google-genai`) | Optional: Claude & OpenAI    |
+------------------------------------+------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                    PostgreSQL + SQLAlchemy + Alembic                    |
|  16 Relational Tables with User-Level Isolation & Analysis Caching      |
+-------------------------------------------------------------------------+
```

## 2. Multi-Agent Pipeline & Data Flow

1. **Website Research Agent (`WebsiteResearchAgent`)**: Deterministic SSRF-guarded crawler (`BeautifulSoup` + optional `Playwright` for JS-rendered pages) respecting `robots.txt`, timeouts, byte limits, and private/metadata IP blocklists. Extracts raw verifiable website facts.
2. **Business Intelligence Agent (`BusinessIntelligenceAgent`)**: Transforms crawled facts into structured business profile, separating `extracted_facts` from `ai_assumptions`.
3. **Competitor Discovery Agent (`CompetitorDiscoveryAgent`)**: Identifies relevant industry competitors based on industry, products/services, and geography, plus user-supplied competitor URLs.
4. **Competitor Analysis Agent (`CompetitorAnalysisAgent`)**: Crawls and analyzes competitor websites using the same SSRF-safe pipeline without copying competitor marketing copy.
5. **Brand Positioning Agent (`BrandPositioningAgent`)**: Evaluates brand identity, USPs, strengths, weaknesses, differentiation, and growth opportunities.
6. **Customer Persona Agent (`CustomerPersonaAgent`)**: Builds customer personas with explicit `is_estimated` metadata and estimation basis.
7. **Social Media Strategy Agent (`SocialMediaStrategyAgent`)**: Produces channel strategies for Instagram, Facebook, LinkedIn, and Google Search/Ads with strict separation of **Organic** vs **Paid** recommendations.
8. **SEO Research Agent (`SEOResearchAgent`)**: Generates keyword clusters, search intent, meta tags, blog ideas, and competitor keyword gaps. Explicitly marks search volume/difficulty as unavailable or AI-estimated unless an external SEO API is configured.
9. **Content Calendar Agent (`ContentCalendarAgent`)**: Produces a 30-day multi-format calendar with deduplication checks so topics and captions do not repeat.
10. **Campaign Planning Agent (`CampaignPlanningAgent`)**: Uses deterministic budget allocation math combined with AI campaign messaging, creatives, and KPI measurement plans.
11. **Strategy Evaluation Agent (`StrategyEvaluationAgent`)**: Scores strategies across 8 dimensions (audience relevance, brand alignment, competitor differentiation, content quality, SEO opportunities, campaign feasibility, budget suitability, platform relevance) with explicit advisory disclaimer.
12. **Final Report Generation Agent (`FinalReportGenerationAgent`)**: Synthesizes executive summary and actionable roadmap for PDF export.

## 3. Security & Guardrails

- **SSRF Protection**: Blocks `localhost`, loopback (`127.0.0.0/8`, `::1`), RFC1918 private networks (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`), link-local / cloud metadata (`169.254.0.0/16`, `169.254.169.254`), and resolves DNS before connecting to prevent DNS rebinding. Redirects are validated hop-by-hop.
- **Fact vs. Assumption Separation**: Extracted website facts are explicitly stored separately from AI-inferred assumptions. Missing SEO volume/difficulty metrics are never fabricated.
- **Authentication & Isolation**: Passwords hashed via `bcrypt`, stateless JWT auth via `PyJWT`, strict `user_id` ownership verification on all endpoints.
- **No Frontend Secrets**: API keys are stored only on the server (`.env` or encrypted/server-side user config) and never returned in API responses.
