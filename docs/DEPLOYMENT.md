# Deployment & Operations Guide

## Production Checklist
1. **Secrets**: Set a strong 32+ character `JWT_SECRET_KEY` in `.env`.
2. **Database**: Use PostgreSQL (`postgresql+psycopg://...`) and run `alembic upgrade head`.
3. **CORS**: Restrict `CORS_ORIGINS` to your production domain(s).
4. **AI Keys**: Configure `GEMINI_API_KEY` (primary) and optionally `ANTHROPIC_API_KEY` / `OPENAI_API_KEY`.
5. **Playwright (Optional)**: To enable JS-rendered SPA crawling, set `ENABLE_PLAYWRIGHT=true` and run `playwright install chromium` inside the backend container.
6. **Reverse Proxy**: Terminate TLS (HTTPS) via Nginx, Caddy, or a cloud load balancer in front of the `frontend` and `backend` services.
