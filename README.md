# Autonomous AI Digital Marketing Strategist (StratAI)

A production-ready, full-stack **multi-agent AI digital marketing intelligence platform** built with **FastAPI**, **React + TypeScript**, **Tailwind CSS**, **SQLAlchemy / Alembic**, **LangChain Core**, and **Google Gemini** (with configurable **Anthropic Claude** and **OpenAI** support).

Enter any public business URL and StratAI autonomously crawls public pages, separates observed facts from AI assumptions, benchmarks competitors, builds brand positioning and customer personas, creates platform-specific strategies and 30-day content calendars, plans deterministic campaign budgets, evaluates strategy rigor across 8 dimensions, and exports boardroom-ready PDF dossiers.

---

## Table of Contents

- [Core Capabilities & Guardrails](#core-capabilities--guardrails)
- [Output Screenshots & Sample Report](#output-screenshots--sample-report)
- [How the Project Works](#how-the-project-works)
- [Project Structure (Annotated)](#project-structure-annotated)
- [Quick Start (Local Development)](#quick-start-local-development)
- [Docker Deployment](#docker-deployment)
- [Environment Configuration](#environment-configuration)
- [Testing & Verification](#testing--verification)
- [Documentation](#documentation)
- [Author](#author)

---

## Core Capabilities & Guardrails

1. **SSRF-Protected Website Analysis Engine** — Crawls public pages (`BeautifulSoup` + optional `Playwright`) while respecting `robots.txt`, byte/timeout limits, and blocking localhost/private/cloud-metadata IPs.
2. **Fact vs. Assumption Separation** — Directly extracted website facts (`extracted_facts`) are stored separately from AI-inferred interpretations (`ai_assumptions`).
3. **Competitor Intelligence & Two-Business Comparison (Modules 2 & 10)** — AI-assisted competitor discovery plus manual competitor URL benchmarking, side-by-side comparison, and differentiated positioning without copying competitor copy.
4. **Brand Positioning & Customer Personas** — SWOT strengths/weaknesses, USPs, market gaps, and customer personas labeled with explicit `is_estimated` transparency notices.
5. **Channel-Specific Marketing Strategies** — Dedicated playbooks for **Instagram**, **Facebook**, **LinkedIn**, and **Google Search and Google Ads** with **Organic** and **Paid** tracks strictly separated.
6. **30-Day Content Calendar** — Multi-format content calendar (Reels, Carousels, Stories, LinkedIn, Facebook, Blogs) with deduplication, inline editing, single-day regeneration, and CSV export.
7. **SEO Intelligence Engine** — Keyword clusters, search intent, meta tag suggestions, blog topics, and competitor keyword gaps without fabricated live volume/difficulty numbers.
8. **Campaign & Deterministic Budget Planner** — Exact mathematical budget allocation across channels with currency selection, creative briefs, and KPI measurement plans.
9. **8-Dimension Advisory Strategy Evaluation** — Scores strategies across 8 dimensions with radar visualizations and missing-element diagnostics.
10. **Executive PDF Report Generation** — Multi-page PDF dossiers generated via **ReportLab** and **Matplotlib** charts (`SPARK_DIGITAI_REPORT.pdf` sample included).

---

## Output Screenshots & Sample Report

> Live outputs captured from an end-to-end analysis run of `https://www.sparkdigitalai.com/` (**Spark DigitAI**).  
> Download or view the generated PDF dossier directly: [`SPARK_DIGITAI_REPORT.pdf`](SPARK_DIGITAI_REPORT.pdf)

### 1. Landing Page & Author Footer
![Landing Page](docs/screenshots/01-landing-page.png)

### 2. Executive Marketing Intelligence Dashboard
![Executive Dashboard](docs/screenshots/02-dashboard.png)

### 3. Website Analysis (Observed Facts vs. AI Assumptions)
![Website Analysis Results](docs/screenshots/03-website-analysis.png)

### 4. Competitor Intelligence & Benchmarking
![Competitor Intelligence](docs/screenshots/04-competitor-intelligence.png)

### 5. AI Brand Positioning & SWOT Analysis
![Brand Positioning](docs/screenshots/05-brand-positioning.png)

### 6. AI-Estimated Customer Personas
![Customer Personas](docs/screenshots/06-customer-personas.png)

### 7. Platform-Specific Strategies (Organic vs. Paid)
![Social Media Strategy](docs/screenshots/07-social-strategy.png)

### 8. SEO Intelligence Engine
![SEO Intelligence](docs/screenshots/08-seo-intelligence.png)

### 9. Marketing Campaign & Deterministic Budget Planner
![Campaign Planner](docs/screenshots/09-campaign-planner.png)

---

## How the Project Works

### End-to-End Request & Agent Pipeline

```mermaid
flowchart LR
    UI["React + Vite UI<br/>(JWT Auth, Global Loading Dialog)"] -->|REST JSON + Bearer JWT| API["FastAPI Gateway<br/>(Rate Limiter, Pydantic Schemas)"]
    API -->|Sync or Background Job| ORCH["StrategyOrchestrator<br/>(12 Specialized Agents)"]
    ORCH --> CRAWL["SafeWebsiteCrawler<br/>(SSRF Check + robots.txt + BS4)"]
    ORCH --> LLM["LLMProviderService<br/>(LangChain Core + Gemini/Claude/OpenAI)"]
    ORCH --> DET["Deterministic Utils<br/>(Budget Math, Calendar Dedup, Scoring)"]
    ORCH --> DB["SQLAlchemy + SQLite/PostgreSQL<br/>(16 Tables + Content-Hash Cache)"]
    ORCH --> PDF["PDFReportService<br/>(ReportLab + Matplotlib Charts)"]
```

### Step-by-Step Working

1. **Authentication & Security (`backend/core/security.py`, `backend/core/crypto.py`)**
   - Users register/sign in with `bcrypt`-hashed passwords and receive stateless `PyJWT` Bearer tokens.
   - Optional user-supplied AI provider keys (Gemini, Anthropic, OpenAI) are encrypted at rest with Fernet symmetric encryption and never returned to the frontend.
   - Every endpoint enforces `user_id` ownership so users only access their own businesses, strategies, jobs, and reports.

2. **Safe Website Crawling & Caching (`backend/services/crawler.py`, `backend/services/cache_service.py`)**
   - `validate_public_url()` blocks private/loopback/metadata IP ranges and verifies resolved DNS IPs before connecting and across redirects.
   - `SafeWebsiteCrawler` checks `robots.txt`, fetches up to `CRAWL_MAX_PAGES` public pages within `CRAWL_TIMEOUT_SECONDS` / `CRAWL_MAX_BYTES`, computes a `content_hash`, and extracts titles, meta tags, headings, pricing snippets, and contact info.
   - `AnalysisCacheService` caches AI outputs keyed by `(provider, url, content_hash)` to avoid redundant LLM calls on unchanged sites.

3. **Multi-Agent Orchestration (`backend/agents/orchestrator.py` & `backend/services/llm_provider.py`)**
   - `LLMProviderService` formats prompts via `langchain-core` (`ChatPromptTemplate`), injects the target Pydantic JSON schema, invokes Google Gemini (`google-genai` using `response_json_schema`), Anthropic Claude, or OpenAI, and validates responses into strict Pydantic models (with automatic schema-repair retry).
   - Long-running workflows (e.g., full website analysis or strategy generation with `run_async: true`) run through `backend/services/job_manager.py`, updating stage logs and progress percentages in SQL (`analysis_jobs`) while the UI polls `/api/jobs/{job_id}`.

4. **The 12 Specialized Agents (`backend/agents/`)**

| # | Agent | File | Responsibility |
|---|---|---|---|
| 1 | `WebsiteResearchAgent` | `backend/agents/website_research.py` | SSRF-safe public crawling & deterministic HTML fact extraction |
| 2 | `BusinessIntelligenceAgent` | `backend/agents/business_intelligence.py` | Structures products, pricing, messaging, `extracted_facts`, and `ai_assumptions` |
| 3 | `CompetitorDiscoveryAgent` | `backend/agents/competitor_discovery.py` | Discovers industry rivals and integrates user-supplied competitor URLs |
| 4 | `CompetitorAnalysisAgent` | `backend/agents/competitor_analysis.py` | Crawls & audits competitors while preventing verbatim copywriting theft |
| 5 | `BrandPositioningAgent` | `backend/agents/brand_positioning.py` | Generates positioning statement, USPs, SWOT strengths/weaknesses, and growth gaps |
| 6 | `CustomerPersonaAgent` | `backend/agents/customer_persona.py` | Creates target buyer personas with explicit `is_estimated` transparency flags |
| 7 | `SocialMediaStrategyAgent` | `backend/agents/social_strategy.py` | Builds Instagram, Facebook, LinkedIn, and Google Search/Ads organic & paid plans |
| 8 | `SEOResearchAgent` | `backend/agents/seo_research.py` | Produces keyword intent clusters, meta tags, blog topics, and competitor gaps |
| 9 | `ContentCalendarAgent` | `backend/agents/content_calendar.py` | Generates 30-day multi-format calendars and deduplicates topics/captions |
| 10 | `CampaignPlanningAgent` | `backend/agents/campaign_planning.py` | Combines AI creative/KPI plans with exact deterministic budget math |
| 11 | `StrategyEvaluationAgent` | `backend/agents/strategy_evaluation.py` | Scores strategies across 8 advisory dimensions and detects missing elements |
| 12 | `FinalReportGenerationAgent` | `backend/agents/report_generation.py` | Compiles executive summary, charts, and roadmap for PDF export |

5. **Frontend Workspace & UX (`frontend/src/`)**
   - `AppShell.tsx` provides persistent navigation with a **Home** button at the top of every page, active business/strategy switchers, dark/light theme toggle, and a native `<dialog>` **Sign Out Warning** confirmation modal.
   - `LoginPage.tsx` shows a native `<dialog>` **Login Warning** modal on invalid credentials or missing fields.
   - `api.ts` + `GlobalLoadingPopup` (`App.tsx`) automatically track active in-app mutation/download actions and present a blocking **"Please wait a few minutes..."** modal `<dialog>` until completion.

---

## Project Structure (Annotated)

```text
AI_Marketing/
├── .env                              # Local environment variables (ignored by Git; contains API keys)
├── .gitignore                        # Root Git ignore rules (.env, *.db, venv, node_modules, dist)
├── alembic.ini                       # Alembic migration configuration
├── Dockerfile                        # Root production backend Docker image
├── docker-compose.yml                # Multi-container stack: PostgreSQL + FastAPI + Nginx React
├── requirements.txt                  # Full pinned Python environment lockfile (pip freeze)
├── SPARK_DIGITAI_REPORT.pdf          # Sample generated executive PDF report (Spark DigitAI)
├── README.md                         # Project documentation & output screenshots
│
├── backend/                          # FastAPI + Multi-Agent AI Backend
│   ├── .gitignore                    # Backend-specific ignores (.venv, __pycache__, *.db, reports)
│   ├── Dockerfile                    # Backend container build definition
│   ├── main.py                       # FastAPI app initialization, CORS middleware, /health route
│   ├── requirements.txt              # Direct backend Python dependencies
│   │
│   ├── agents/                       # 12 Specialized AI Agents + Central Orchestrator
│   │   ├── base.py                   # BaseAgent shared LLM invocation & JSON compaction helpers
│   │   ├── orchestrator.py           # StrategyOrchestrator coordinating all workflows & caching
│   │   ├── website_research.py       # Agent 1: Deterministic SSRF-safe website crawler wrapper
│   │   ├── business_intelligence.py  # Agent 2: Structured business profile extraction
│   │   ├── competitor_discovery.py   # Agent 3: AI & manual competitor URL discovery
│   │   ├── competitor_analysis.py    # Agent 4: Competitor crawling & strategic gap analysis
│   │   ├── brand_positioning.py      # Agent 5: Brand identity, USPs, SWOT & positioning
│   │   ├── customer_persona.py       # Agent 6: Estimated buyer personas with transparency notes
│   │   ├── social_strategy.py        # Agent 7: Organic vs. Paid channel playbooks
│   │   ├── seo_research.py           # Agent 8: Keyword intent clusters, meta tags & SEO gaps
│   │   ├── content_calendar.py       # Agent 9: 30-day deduplicated multi-format calendar
│   │   ├── campaign_planning.py      # Agent 10: Campaign briefs + deterministic budget splits
│   │   ├── strategy_evaluation.py    # Agent 11: 8-dimension advisory scorecard & audit
│   │   └── report_generation.py      # Agent 12: Executive brief & PDF report synthesis
│   │
│   ├── api/                          # FastAPI REST Route Modules (/api/*)
│   │   ├── __init__.py               # Aggregates all module routers under API_V1_PREFIX
│   │   ├── auth.py                   # /auth/register, /auth/login, /auth/me
│   │   ├── business.py               # /business/analyze, CRUD for analyzed businesses
│   │   ├── competitors.py            # /competitors/discover, /analyze, /compare (Module 10)
│   │   ├── strategy.py               # /strategy/generate, brand positioning & personas endpoints
│   │   ├── content_calendar.py       # /content-calendar/generate, edit & single-day regenerate
│   │   ├── seo.py                    # /seo/analyze & SEO history endpoints
│   │   ├── campaign.py               # /campaign/generate & budget allocation endpoints
│   │   ├── evaluation.py             # /strategy/evaluate & evaluation history
│   │   ├── reports.py                # /reports/generate & PDF binary download endpoints
│   │   ├── dashboard_settings.py     # /dashboard/summary, /jobs/{id}, /settings
│   │   └── helpers.py                # Ownership checks & HTTP exception mapping
│   │
│   ├── core/                         # Configuration, Security, Rate Limiting & SSRF Guards
│   │   ├── config.py                 # Pydantic Settings (loads root .env and backend/.env)
│   │   ├── crypto.py                 # Fernet encryption/decryption for user AI API keys
│   │   ├── logging_config.py         # Structured application logging setup
│   │   ├── rate_limit.py             # In-memory sliding-window API & AI rate limiters
│   │   ├── security.py               # bcrypt password hashing & PyJWT bearer authentication
│   │   └── url_security.py           # SSRF protection (blocks localhost, RFC1918, metadata IPs)
│   │
│   ├── database/                     # SQLAlchemy Engine & Alembic Migrations
│   │   ├── base.py                   # Declarative SQLAlchemy Base
│   │   ├── session.py                # Engine builder (PostgreSQL/SQLite) & get_db dependency
│   │   └── migrations/               # Alembic env.py & versioned schema migrations
│   │
│   ├── models/                       # SQLAlchemy ORM Models (16 Relational Tables)
│   │   ├── user.py                   # User accounts, preferences, encrypted API keys
│   │   ├── business.py               # Business & WebsiteAnalysis tables
│   │   ├── competitor.py             # Competitor, CompetitorAnalysis & CompetitorComparison
│   │   ├── strategy.py               # MarketingStrategy, PlatformStrategy, BrandPositioning, Persona
│   │   ├── marketing_modules.py      # ContentCalendarItem, SEORecommendation, Campaign, Evaluation
│   │   └── operations.py             # GeneratedReport, AnalysisJob & AnalysisCache
│   │
│   ├── schemas/                      # Pydantic Contracts (API I/O & Structured LLM Schemas)
│   │   ├── auth.py                   # Auth & UserSettings schemas
│   │   ├── business.py               # WebsiteAnalysisOutput & Business schemas
│   │   ├── competitor.py             # Competitor discovery, analysis & comparison schemas
│   │   ├── strategy.py               # Positioning, Persona, Platform & Strategy schemas
│   │   ├── marketing_modules.py      # Calendar, SEO, Campaign & Evaluation schemas
│   │   └── operations.py             # Report, AnalysisJob & DashboardSummary schemas
│   │
│   ├── services/                     # Shared Core Services
│   │   ├── crawler.py                # SafeWebsiteCrawler (robots.txt, BeautifulSoup, Playwright)
│   │   ├── llm_provider.py           # Unified Gemini / Claude / OpenAI structured JSON client
│   │   ├── job_manager.py            # Async background task runner & progress log persistence
│   │   ├── cache_service.py          # Content-hash analysis cache lookup/storage
│   │   └── pdf_report.py             # ReportLab + Matplotlib PDF & chart generator
│   │
│   └── utils/
│       └── deterministic.py          # Exact budget split math, date sequence, dedup & scoring
│
├── frontend/                         # React 18 + TypeScript + Tailwind CSS + Vite SPA
│   ├── .gitignore                    # Frontend-specific ignores (node_modules, dist, .vite)
│   ├── Dockerfile                    # Multi-stage Vite build + Nginx static server
│   ├── nginx.conf                    # Nginx SPA routing & /api reverse proxy config
│   ├── index.html                    # HTML entry shell
│   ├── package.json                  # Frontend scripts & dependencies (Recharts, Lucide, Router)
│   ├── tailwind.config.js            # Tailwind CSS theme & brand color palette
│   ├── postcss.config.js             # PostCSS pipeline configuration
│   ├── tsconfig.json                 # TypeScript compiler configuration
│   ├── vite.config.ts                # Vite dev server & /api proxy to http://localhost:8000
│   └── src/
│       ├── main.tsx                  # React DOM root mount
│       ├── App.tsx                   # Routes, ProtectedRoute & GlobalLoadingPopup (<dialog>)
│       ├── index.css                 # Tailwind directives, utility classes & <dialog> styles
│       ├── types/index.ts            # Shared TypeScript interfaces matching backend schemas
│       ├── services/api.ts           # Typed Fetch API client + active action loading tracker
│       ├── context/                  # Global React Context Providers
│       │   ├── AuthContext.tsx       # JWT token persistence & current user session
│       │   ├── ThemeContext.tsx      # Dark / Light theme state
│       │   └── WorkspaceContext.tsx  # Active business & strategy selector state
│       ├── components/               # Reusable UI Components
│       │   ├── AppShell.tsx          # Sidebar nav, top Home/switcher bar & Sign Out warning modal
│       │   ├── EmptyState.tsx        # Consistent empty-module call-to-action component
│       │   └── ErrorAlert.tsx        # Friendly error banner (with missing API key shortcut)
│       └── pages/                    # Route Views for All 12+ Modules
│           ├── LandingPage.tsx       # Public front page with capabilities & author footer
│           ├── LoginPage.tsx         # Sign-in form + Home link + Login Warning modal (<dialog>)
│           ├── RegisterPage.tsx      # Account registration form + Home link
│           ├── DashboardPage.tsx     # Portfolio KPI cards & Recharts overview charts
│           ├── NewAnalysisPage.tsx   # URL submission & live background job progress tracker
│           ├── WebsiteAnalysisPage.tsx       # Facts vs. assumptions website audit view
│           ├── CompetitorIntelligencePage.tsx# AI discovery, manual URLs, crawl & Module 10 compare
│           ├── BrandPositioningPage.tsx      # Positioning statement, SWOT & differentiation
│           ├── CustomerPersonasPage.tsx      # AI-estimated customer persona cards
│           ├── SocialStrategyPage.tsx        # Channel tabs with Organic vs. Paid tracks
│           ├── ContentCalendarPage.tsx       # 30-day calendar table, edit, regenerate & CSV export
│           ├── SEOIntelligencePage.tsx       # Keyword tables, meta tags, blog ideas & gaps
│           ├── CampaignPlannerPage.tsx       # Budget pie chart, creative briefs & KPIs
│           ├── StrategyEvaluationPage.tsx    # 8-dimension Recharts radar & missing-element audit
│           ├── ReportsExportsPage.tsx        # PDF dossier generation & download manager
│           └── UserSettingsPage.tsx          # Provider/model selector & encrypted API key settings
│
├── docs/                             # Project Documentation & Output Screenshots
│   ├── API.md                        # REST endpoint reference
│   ├── ARCHITECTURE.md               # Architecture diagram, pipeline & security notes
│   ├── DEPLOYMENT.md                 # Production checklist & Docker deployment guide
│   └── screenshots/                  # Captured UI output screenshots embedded in README
│
└── tests/                            # Automated Pytest Suite
    ├── conftest.py                   # Isolated temp SQLite DB & FastAPI TestClient fixtures
    ├── test_api_workflows.py         # Authenticated E2E workflow & user isolation tests
    └── test_security_and_deterministic.py # SSRF, JWT, budget math, dedup, config & PDF tests
```

---

## Quick Start (Local Development)

### 1. Create `.env` Configuration

Create `.env` in the repository root and configure your keys:

```env
DEFAULT_AI_PROVIDER=gemini
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.7-flash
JWT_SECRET_KEY=replace-with-at-least-32-random-characters
DATABASE_URL=sqlite:///./backend/marketing_strategist.db
REPORTS_DIR=./backend/generated_reports
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
VITE_API_BASE_URL=http://localhost:8000
```

> You can also configure or override API keys per user inside **User Settings** in the UI (stored encrypted at rest).

### 2. Backend Setup (FastAPI)

```powershell
# Create and activate virtual environment inside backend/
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1        # Windows PowerShell
# source .venv/bin/activate         # Linux/macOS

# Install dependencies (or use root requirements.txt for pinned versions)
pip install -r requirements.txt
cd ..

# Run database migrations
backend\.venv\Scripts\python.exe -m alembic upgrade head

# Start FastAPI server (excluding backend\.venv so WatchFiles does not reload-loop on Windows)
backend\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --reload-dir backend --reload-exclude "$PWD\backend\.venv" --port 8000
```

- **Swagger UI**: `http://localhost:8000/docs`
- **Health Check**: `http://localhost:8000/health`

### 3. Frontend Setup (React + Vite)

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## Docker Deployment

```bash
# Ensure .env exists in the root directory with GEMINI_API_KEY and JWT_SECRET_KEY
docker compose up --build -d
```

- **Web App (Nginx)**: `http://localhost:3000`
- **Backend API & Docs**: `http://localhost:8000/docs`

---

## Environment Configuration

| Variable | Description | Default / Example |
|---|---|---|
| `DEFAULT_AI_PROVIDER` | Primary LLM provider (`gemini`, `anthropic`, `openai`) | `gemini` |
| `GEMINI_API_KEY` | Google AI Studio API key | *(required for Gemini)* |
| `GEMINI_MODEL` | Gemini model ID | `gemini-3.7-flash` |
| `ANTHROPIC_API_KEY` / `OPENAI_API_KEY` | Optional fallback/alternate providers | *(optional)* |
| `JWT_SECRET_KEY` | Secret used for JWT signing & Fernet key encryption | *(32+ random chars)* |
| `DATABASE_URL` | SQLAlchemy connection string (PostgreSQL or SQLite) | `sqlite:///./backend/marketing_strategist.db` |
| `REPORTS_DIR` | Output folder for generated PDF dossiers | `./backend/generated_reports` |
| `ENABLE_PLAYWRIGHT` | Enable Playwright fallback for JS-rendered pages | `false` |
| `CORS_ORIGINS` | Allowed frontend origins (comma-separated) | `http://localhost:5173,http://localhost:3000` |

---

## Testing & Verification

### Backend Tests (`pytest`)
```powershell
backend\.venv\Scripts\python.exe -m pytest tests -v
```

### Frontend Typecheck & Build
```powershell
cd frontend
npm run lint     # tsc --noEmit
npm run build    # tsc && vite build
```

---

## Documentation

- [System Architecture](docs/ARCHITECTURE.md)
- [REST API Reference](docs/API.md)
- [Production Deployment Guide](docs/DEPLOYMENT.md)

---

## Author

- **Name**: **NIGARIKA T S**
- **Email**: [nigarikats@gmail.com](mailto:nigarikats@gmail.com)
- **LinkedIn**: [https://www.linkedin.com/in/nigarika-t-s](https://www.linkedin.com/in/nigarika-t-s)
