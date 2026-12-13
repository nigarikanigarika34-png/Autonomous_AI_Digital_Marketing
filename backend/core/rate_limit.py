"""In-memory sliding window rate limiter for FastAPI endpoints."""

import threading
import time
from collections import defaultdict, deque
from typing import Deque, Dict

from fastapi import HTTPException, Request, status

from backend.core.config import get_settings


class SlidingWindowRateLimiter:
    """Thread-safe sliding-window rate limiter keyed by client/user identifier."""

    def __init__(self) -> None:
        self._buckets: Dict[str, Deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def check(self, key: str, max_requests: int, window_seconds: int = 60) -> None:
        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            bucket = self._buckets[key]
            while bucket and bucket[0] < cutoff:
                bucket.popleft()
            if len(bucket) >= max_requests:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Rate limit exceeded. Please wait before sending more requests.",
                )
            bucket.append(now)


rate_limiter = SlidingWindowRateLimiter()


def enforce_api_rate_limit(request: Request) -> None:
    """General API rate limiter dependency."""
    settings = get_settings()
    client_ip = request.client.host if request.client else "unknown"
    rate_limiter.check(
        f"api:{client_ip}", max_requests=settings.RATE_LIMIT_REQUESTS_PER_MINUTE
    )


def enforce_ai_rate_limit(request: Request) -> None:
    """Stricter rate limiter dependency for AI-intensive endpoints."""
    settings = get_settings()
    client_ip = request.client.host if request.client else "unknown"
    rate_limiter.check(
        f"ai:{client_ip}", max_requests=settings.RATE_LIMIT_AI_PER_MINUTE
    )
