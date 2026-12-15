"""Liveness, readiness, and metrics endpoints.

Single source of truth for /health, /ready, and /metrics (mounted at app root).

Readiness scope:
- Database: always checked (SELECT 1). A DB failure returns 503 not_ready.
- Redis: checked only when ``LINSEC_REDIS_URL`` is configured, which selects the
  RQ deployment queue (``backend.queue.RqJobQueue``). When Redis is not
  configured the in-process thread queue is used and no Redis check is performed.
  This keeps readiness aligned with the active queue backend without requiring
  Redis in development/test deployments.

Metrics scope (Prometheus text exposition format):
- domain gauges from the database (hosts, deployments, alerts);
- HTTP request counters labelled by method, route template and status code;
- deployment queue gauges (reachability and jobs per state).
"""

from __future__ import annotations

from fastapi import APIRouter, status
from fastapi.responses import JSONResponse, PlainTextResponse
from sqlalchemy import func

from .. import __version__, models
from ..config import get_settings
from ..db import database_is_ready, session_scope
from ..metrics import http_request_counts
from ..queue import queue_snapshot

router = APIRouter(tags=["health"])


def _error_payload(code: str, message: str, details: object | None = None) -> dict:
    body: dict = {"error": {"code": code, "message": message}}
    if details is not None:
        body["error"]["details"] = details
    return body


def _redis_is_ready(url: str) -> bool:
    """Best-effort Redis ping used only when RQ is configured."""
    try:
        from redis import Redis

        client = Redis.from_url(url, socket_connect_timeout=1, socket_timeout=1)
        try:
            return bool(client.ping())
        finally:
            client.close()
    except Exception:
        return False


def _readiness_checks() -> dict[str, str]:
    settings = get_settings()
    checks = {"database": "ok" if database_is_ready() else "fail"}
    if settings.redis_url:
        checks["redis"] = "ok" if _redis_is_ready(settings.redis_url) else "fail"
    return checks


@router.get("/health")
def health() -> dict:
    settings = get_settings()
    return {
        "status": "ok",
        "service": settings.app_name,
        "version": __version__,
    }


@router.get("/ready")
def ready():
    checks = _readiness_checks()
    if all(value == "ok" for value in checks.values()):
        return {"status": "ready", "checks": checks}

    failed = [name for name, value in checks.items() if value != "ok"]
    if failed == ["database"]:
        message = "database is not ready"
    else:
        message = f"dependencies not ready: {', '.join(failed)}"
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content=_error_payload("not_ready", message, {"checks": checks}),
    )


def _escape_label_value(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def _labels(values: dict[str, str]) -> str:
    if not values:
        return ""
    rendered = ",".join(
        f'{name}="{_escape_label_value(value)}"'
        for name, value in sorted(values.items())
    )
    return f"{{{rendered}}}"


def _http_request_metric_lines() -> list[str]:
    lines = [
        "# HELP linsec_http_requests_total HTTP requests handled by the API.",
        "# TYPE linsec_http_requests_total counter",
    ]
    for (method, route, status_code), count in sorted(
        http_request_counts().items()
    ):
        labels = _labels(
            {"method": method, "route": route, "status": str(status_code)}
        )
        lines.append(f"linsec_http_requests_total{labels} {count}")
    return lines


def _queue_metric_lines() -> list[str]:
    snapshot = queue_snapshot()
    lines = [
        "# HELP linsec_queue_up Whether the deployment queue backend is reachable.",
        "# TYPE linsec_queue_up gauge",
        f"linsec_queue_up {1 if snapshot.up else 0}",
        "# HELP linsec_queue_jobs Deployment jobs by queue state.",
        "# TYPE linsec_queue_jobs gauge",
    ]
    for state, count in sorted(snapshot.jobs.items()):
        lines.append(f'linsec_queue_jobs{{state="{state}"}} {count}')
    return lines


@router.get("/metrics", include_in_schema=False)
def metrics() -> PlainTextResponse:
    with session_scope() as db:
        host_total = db.query(func.count(models.Host.id)).scalar() or 0
        deployment_total = db.query(func.count(models.Deployment.id)).scalar() or 0
        alert_total = db.query(func.count(models.Alert.id)).scalar() or 0
    lines = [
        "# HELP linsec_hosts_total Inventory host count.",
        "# TYPE linsec_hosts_total gauge",
        f"linsec_hosts_total {host_total}",
        "# HELP linsec_deployments_total Deployment count.",
        "# TYPE linsec_deployments_total gauge",
        f"linsec_deployments_total {deployment_total}",
        "# HELP linsec_alerts_total Stored alert count.",
        "# TYPE linsec_alerts_total gauge",
        f"linsec_alerts_total {alert_total}",
    ]
    lines.extend(_http_request_metric_lines())
    lines.extend(_queue_metric_lines())
    return PlainTextResponse(
        "\n".join(lines) + "\n",
        media_type="text/plain; version=0.0.4; charset=utf-8",
    )
