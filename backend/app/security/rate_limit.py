"""
In-memory rate limiter (no Redis needed for SQLite/dev).
Limits: login → 5 attempts / minute per IP
        register → 3 attempts / minute per IP
        predict  → 30 requests / minute per user
"""
import time
from collections import defaultdict
from fastapi import HTTPException, Request

# { key: [(timestamp, ...), ...] }
_buckets: dict[str, list[float]] = defaultdict(list)


def _clean(bucket: list[float], window: int) -> list[float]:
    now = time.time()
    return [t for t in bucket if now - t < window]


def check_rate_limit(key: str, max_requests: int, window_seconds: int, action: str = "request"):
    """
    Raises HTTP 429 if key has exceeded max_requests in the last window_seconds.
    key should be something like  "login:192.168.1.1"  or  "predict:user_id:7"
    """
    _buckets[key] = _clean(_buckets[key], window_seconds)
    if len(_buckets[key]) >= max_requests:
        raise HTTPException(
            status_code=429,
            detail=f"Too many {action} attempts. Please wait {window_seconds} seconds and try again."
        )
    _buckets[key].append(time.time())


def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"
