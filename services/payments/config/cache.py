"""Couche config : cache Redis pour l'idempotence (None si indisponible)."""
import os

try:
    import redis
    _r = redis.Redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379/0"))
    _r.ping()
except Exception:
    _r = None


def client():
    return _r
