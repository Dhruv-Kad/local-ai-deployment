"""API-key authentication and a simple in-memory rate limiter."""
import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request

from . import config


def authenticate(request: Request) -> str:
    """Validate the Authorization header and return the caller's label.

    Accepts either "Authorization: Bearer <key>" or a raw "Authorization: <key>".
    """
    header = request.headers.get("authorization", "")
    key = header[7:].strip() if header.lower().startswith("bearer ") else header.strip()

    if not config.API_KEYS:
        raise HTTPException(status_code=503, detail="No API keys configured on the gateway.")
    if key not in config.API_KEYS:
        raise HTTPException(status_code=401, detail="Invalid or missing API key.")
    return config.API_KEYS[key]


# Sliding-window request timestamps per API label.
_hits: dict[str, deque[float]] = defaultdict(deque)


def enforce_rate_limit(label: str) -> None:
    """Raise 429 if `label` has exceeded RATE_LIMIT_PER_MIN in the last 60s."""
    limit = config.RATE_LIMIT_PER_MIN
    if limit <= 0:
        return
    now = time.monotonic()
    window = _hits[label]
    while window and now - window[0] >= 60:
        window.popleft()
    if len(window) >= limit:
        raise HTTPException(status_code=429, detail="Rate limit exceeded. Slow down.")
    window.append(now)
