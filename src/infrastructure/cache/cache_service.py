"""Capa de caché con soporte opcional para Redis."""

from __future__ import annotations

import pickle
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


@dataclass(slots=True)
class _CacheEntry:
    value: object
    expires_at: datetime | None


class RedisCacheService:
    """Cache con fallback en memoria si Redis no está disponible."""

    def __init__(self, redis_url: str | None = None) -> None:
        self.redis_url = redis_url
        self._memory_cache: dict[str, _CacheEntry] = {}
        self._redis_client = None
        if redis_url:
            try:
                import redis
                self._redis_client = redis.from_url(redis_url)
            except Exception:
                self._redis_client = None

    def get(self, key: str) -> object | None:
        """Obtiene un valor de caché."""
        if self._redis_client is not None:
            raw = self._redis_client.get(key)
            return None if raw is None else pickle.loads(raw)
        entry = self._memory_cache.get(key)
        if entry is None:
            return None
        if entry.expires_at and entry.expires_at < datetime.now(timezone.utc):
            self._memory_cache.pop(key, None)
            return None
        return entry.value

    def set(self, key: str, value: object, ttl_seconds: int = 300) -> None:
        """Guarda un valor en caché con TTL."""
        if self._redis_client is not None:
            payload = pickle.dumps(value)
            self._redis_client.setex(key, ttl_seconds, payload)
            return
        expires_at = datetime.now(timezone.utc) + timedelta(seconds=ttl_seconds) if ttl_seconds else None
        self._memory_cache[key] = _CacheEntry(value=value, expires_at=expires_at)

    def delete(self, key: str) -> None:
        """Elimina una clave de caché."""
        if self._redis_client is not None:
            self._redis_client.delete(key)
            return
        self._memory_cache.pop(key, None)

    def clear(self) -> None:
        """Vacía toda la caché."""
        if self._redis_client is not None:
            self._redis_client.flushdb()
            return
        self._memory_cache.clear()
