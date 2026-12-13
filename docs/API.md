# REST API Documentation

Interactive Swagger/OpenAPI documentation is served automatically at:
- **Swagger UI**: `GET /docs`
- **ReDoc**: `GET /redoc`
- **OpenAPI JSON**: `GET /openapi.json`

All endpoints except `/health`, `/api/auth/register`, and `/api/auth/login` require `Authorization: Bearer <jwt_token>`.

## Endpoints Reference

### Authentication
- `POST /api/auth/register` — Register user and receive JWT token.
- `POST /api/auth/login` — Authenticate and receive JWT token.
- `GET /api/auth/me` — Fetch authenticated user profile.

### Business & Website Analysis
- `POST /api/business/analyze` — Crawl public URL (SSRF-guarded) & run `WebsiteResearchAgent` + `BusinessIntelligenceAgent`. Supports `run_async: true`.
- `GET /api/business` — List businesses owned by user.
- `GET /api/business/{id}` — Retrieve business details + latest website analysis.
- `DELETE /api/business/{id}` — Delete a business and cascade child records.

### Competitors
- `POST /api/competitors/discover` — Discover competitors via AI and/or add `manual_urls`.
- `POST /api/competitors/analyze` — Crawl and analyze a competitor website.
- `GET /api/competitors/{business_id}` — List competitors and latest analyses.
- `POST /api/competitors/compare` — Module 10 side-by-side two-business comparison and differentiated strategy.
- `GET /api/competitors/{business_id}/comparisons` — List saved comparisons.

### Strategy, Brand Positioning & Personas
- `POST /api/strategy/generate` — Run `BrandPositioningAgent`, `CustomerPersonaAgent`, and `SocialMediaStrategyAgent`. Supports `run_async: true`.
- `GET /api/strategy/{id}` — Fetch strategy + platform strategies + brand positioning + personas.
- `GET /api/strategy/business/{business_id}` — List strategies for a business.
- `GET /api/strategy/business/{business_id}/brand-positioning` — Brand positioning history.
- `GET /api/strategy/business/{business_id}/personas` — Customer personas list.

### Content Calendar
- `POST /api/content-calendar/generate` — Generate up to 30 unique calendar entries.
- `GET /api/content-calendar/{strategy_id}` — List calendar entries ordered by day.
- `PUT /api/content-calendar/{id}` — Edit an entry.
- `POST /api/content-calendar/{id}/regenerate` — Regenerate a single day entry.

### SEO Intelligence
- `POST /api/seo/analyze` — Generate keywords, intent, meta tags, blog ideas, and gaps.
- `GET /api/seo/{business_id}` — List SEO reports for a business.

### Campaign Planner
- `POST /api/campaign/generate` — Plan campaigns and deterministic budget allocations for `total_budget` and `currency`.
- `GET /api/campaign/{strategy_id}` — List campaigns for a strategy.

### Strategy Evaluation
- `POST /api/strategy/evaluate` — Evaluate strategy across 8 advisory dimensions.
- `GET /api/strategy/{strategy_id}/evaluation` — Evaluation history.

### Reports, Jobs, Dashboard & Settings
- `POST /api/reports/generate` — Compile multi-page PDF report with embedded charts.
- `GET /api/reports` — List generated reports.
- `GET /api/reports/{id}/download` — Download PDF binary.
- `GET /api/jobs` / `GET /api/jobs/{job_id}` — Background job progress & stage logs.
- `GET /api/dashboard/summary` — Live database metrics for dashboard charts.
- `GET /api/settings` / `PUT /api/settings` — Profile, AI provider/model, theme, and encrypted API keys.
