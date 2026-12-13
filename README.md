# Autonomous AI Digital Marketing Strategist

Production-ready, full-stack multi-agent AI marketing intelligence platform built with **FastAPI**, **React + TypeScript**, **Tailwind CSS**, **PostgreSQL / SQLAlchemy / Alembic**, **LangChain Core**, and **Google Gemini** (with configurable **Anthropic Claude** and **OpenAI** support).

## Core Capabilities

1. **Website Analysis Engine**: SSRF-protected crawler (`BeautifulSoup` + optional `Playwright`) respecting `robots.txt`, extracting business metadata, products, pricing, messaging, and contact details while separating verified facts from AI assumptions.
2. **Competitor Intelligence & Two-Business Comparison (Modules 2 & 10)**: AI-assisted competitor discovery, manual competitor URL benchmarking, side-by-side comparison across positioning, products, content, SEO gaps, and differentiated strategy—without copying competitor copy.
3. **Brand Positioning & Customer Personas**: SWOT strengths/weaknesses, USPs, market gaps, and customer personas with explicit `is_estimated` transparency.
4. **Platform-Specific Marketing Strategies**: Dedicated playbooks for **Instagram**, **Facebook**, **LinkedIn**, and **Google Search & Google Ads** with strictly separated Organic vs. Paid tracks.
5. **30-Day Content Calendar**: Multi-format calendar (Reels, Carousels, Static posts, Stories, LinkedIn, Facebook, Blogs) with deduplication, inline editing, single-day regeneration, and CSV export.
6. **SEO Intelligence Engine**: Keyword clusters, search intent, meta tags, blog topics, and competitor keyword gaps without fabricated live volume/difficulty numbers.
7. **Marketing Campaign & Budget Planner**: Deterministic budget allocation math across channels with currency support, creative briefs, and KPI measurement plans.
8. **AI Strategy Evaluation Engine**: 8-dimension advisory audit with Recharts radar visualizations and missing-element diagnostics.
9. **Executive PDF Reports**: Downloadable PDF dossiers rendered with ReportLab and embedded Matplotlib charts.

## Quick Start (Local Development)

### 1. Environment Configuration
Copy `.env.example` to `.env` and add your Gemini API key (or configure it later in **User Settings**):
```bash
cp .env.example .env
```

### 2. Backend Setup
```bash
cd backend
python -m venv .venv
pip install -r requirements.txt
cd ..
alembic upgrade head
uvicorn backend.main:app --reload --port 8000
```
Swagger UI is available at `http://localhost:8000/docs`.

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.

## Docker Deployment (PostgreSQL + FastAPI + Nginx React)
```bash
cp .env.example .env
docker compose up --build -d
```
Access the web application at `http://localhost:3000` and API docs at `http://localhost:8000/docs`.

## Running Tests
```bash
backend\.venv\Scripts\python.exe -m pytest tests -v
```
