# app/core/cache.py
import redis
import hashlib
import json
from functools import lru_cache
from typing import Optional
from app.config import get_settings


class SemanticCache:
    def __init__(self, host: str, port: int, ttl_seconds: int):
        self.client = redis.Redis(host=host, port=port, decode_responses=True)
        self.ttl = ttl_seconds

    @staticmethod
    def _build_key(query: str, top_k: int, doc_type: str | None) -> str:
        """
        Cache key must capture EVERY parameter that affects the result,
        not just the query text — otherwise we'd serve stale/wrong results
        for the same query with a different top_k or filter.
        """
        raw_key = f"{query.strip().lower()}|{top_k}|{doc_type or 'none'}"
        return "search_cache:" + hashlib.sha256(raw_key.encode()).hexdigest()

    def get(self, query: str, top_k: int, doc_type: str | None) -> Optional[dict]:
        key = self._build_key(query, top_k, doc_type)
        cached = self.client.get(key)
        return json.loads(cached) if cached else None

    def set(self, query: str, top_k: int, doc_type: str | None, value: dict):
        key = self._build_key(query, top_k, doc_type)
        self.client.setex(key, self.ttl, json.dumps(value))


@lru_cache
def get_cache() -> SemanticCache:
    settings = get_settings()
    return SemanticCache(
        host=settings.REDIS_HOST,
        port=settings.REDIS_PORT,
        ttl_seconds=settings.REDIS_CACHE_TTL_SECONDS,
    )