"""Database-backed analysis cache to avoid redundant LLM calls."""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

from sqlalchemy.orm import Session

from backend.models.operations import AnalysisCache


class AnalysisCacheService:
    """Read/write JSON payload cache entries keyed by operation + content hash."""

    @staticmethod
    def get_cached(db: Session, cache_key: str, content_hash: str) -> Optional[Dict[str, Any]]:
        now = datetime.now(timezone.utc)
        entry = (
            db.query(AnalysisCache)
            .filter(
                AnalysisCache.cache_key == cache_key,
                AnalysisCache.content_hash == content_hash,
            )
            .first()
        )
        if not entry:
            return None
        expires = entry.expires_at
        if expires.tzinfo is None:
            expires = expires.replace(tzinfo=timezone.utc)
        if expires < now:
            db.delete(entry)
            db.commit()
            return None
        return entry.payload

    @staticmethod
    def set_cached(
        db: Session,
        cache_key: str,
        content_hash: str,
        payload: Dict[str, Any],
        ttl_hours: int = 24,
    ) -> None:
        now = datetime.now(timezone.utc)
        expires = now + timedelta(hours=ttl_hours)
        existing = (
            db.query(AnalysisCache)
            .filter(AnalysisCache.cache_key == cache_key)
            .first()
        )
        if existing:
            existing.content_hash = content_hash
            existing.payload = payload
            existing.created_at = now
            existing.expires_at = expires
        else:
            db.add(
                AnalysisCache(
                    cache_key=cache_key,
                    content_hash=content_hash,
                    payload=payload,
                    created_at=now,
                    expires_at=expires,
                )
            )
        db.commit()
