"""In-process Prometheus metrics registry.

Only the HTTP request counter is kept in memory here; DB-backed and queue
gauges are rendered on demand by :mod:`backend.api.health`.

Label cardinality is bounded on purpose:

- the ``route`` label is the FastAPI route template (``/hosts/{host_id}``),
  never the raw request path;
- unmatched paths are folded into ``<unmatched>``;
- unknown HTTP methods are folded into ``OTHER``.
"""

from __future__ import annotations

from collections import Counter
from threading import Lock

UNMATCHED_ROUTE = "<unmatched>"
_KNOWN_METHODS = frozenset(
    {"GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"}
)

_lock = Lock()
_http_requests: Counter[tuple[str, str, int]] = Counter()


def normalize_method(method: str) -> str:
    upper = method.upper()
    return upper if upper in _KNOWN_METHODS else "OTHER"


def record_http_request(method: str, route: str, status_code: int) -> None:
    with _lock:
        _http_requests[(normalize_method(method), route, status_code)] += 1


def http_request_counts() -> dict[tuple[str, str, int], int]:
    with _lock:
        return dict(_http_requests)


def reset_http_request_counts() -> None:
    """Test hook: clear counters so assertions are deterministic."""
    with _lock:
        _http_requests.clear()
