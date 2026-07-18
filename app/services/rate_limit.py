"""In-memory sliding-window rate limiter for lead-form submissions.

Single-process, in-memory state is intentional: this app runs as a single
FastAPI/uvicorn process (see AGENTS.md — keep FastAPI + Jinja architecture).
If the app is ever scaled to multiple processes/instances, this must move to
a shared store (e.g. Redis) since each process would otherwise track its own
counters.
"""

import time
from collections import defaultdict
from threading import Lock


class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: float):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._hits: dict[str, list[float]] = defaultdict(list)
        self._lock = Lock()

    def allow(self, key: str) -> bool:
        """Return True if `key` may proceed, recording the attempt either way."""
        now = time.monotonic()
        cutoff = now - self.window_seconds
        with self._lock:
            hits = [t for t in self._hits[key] if t > cutoff]
            if len(hits) >= self.max_requests:
                self._hits[key] = hits
                return False
            hits.append(now)
            self._hits[key] = hits
            return True

    def reset(self) -> None:
        """Test-only helper to clear all state between test cases."""
        with self._lock:
            self._hits.clear()


# Shared across all lead forms: 5 submissions per 10 minutes per client IP.
# Deliberately generous (a genuine buyer/seller filling out two forms, or
# retrying after a typo, must never be blocked) while still stopping a script
# hammering the endpoint.
lead_form_limiter = RateLimiter(max_requests=5, window_seconds=600)


def client_ip(request) -> str:
    """Best-effort client IP, honoring X-Forwarded-For set by the
    ProxyHeadersMiddleware/load balancer in front of this app."""
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"
