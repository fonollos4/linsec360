import threading
import time

from fastapi.testclient import TestClient


def _wait_until(predicate, timeout: float = 5.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(0.01)
    raise AssertionError("condition not met before timeout")


def test_health_and_readiness(client: TestClient):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"]
    assert body["version"]

    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ready", "checks": {"database": "ok"}}


def test_readiness_returns_not_ready_when_database_unavailable(
    client: TestClient, monkeypatch
):
    import backend.api.health as health_api

    monkeypatch.setattr(health_api, "database_is_ready", lambda: False)

    response = client.get("/ready")

    assert response.status_code == 503
    assert response.json() == {
        "error": {
            "code": "not_ready",
            "message": "database is not ready",
            "details": {"checks": {"database": "fail"}},
        }
    }


def test_readiness_checks_redis_when_rq_backend_configured(
    client: TestClient, monkeypatch
):
    import backend.api.health as health_api

    monkeypatch.setattr(
        health_api,
        "get_settings",
        lambda: type("S", (), {"redis_url": "redis://redis:6379/0"})(),
    )
    monkeypatch.setattr(health_api, "database_is_ready", lambda: True)
    monkeypatch.setattr(health_api, "_redis_is_ready", lambda url: False)

    response = client.get("/ready")

    assert response.status_code == 503
    body = response.json()
    assert body["error"]["code"] == "not_ready"
    assert body["error"]["details"]["checks"] == {
        "database": "ok",
        "redis": "fail",
    }


def test_readiness_skips_redis_when_not_configured(
    client: TestClient, monkeypatch
):
    """Deliberate decision: Redis is checked only when RQ is configured."""
    import backend.api.health as health_api

    monkeypatch.setattr(
        health_api, "get_settings", lambda: type("S", (), {"redis_url": ""})()
    )
    monkeypatch.setattr(health_api, "database_is_ready", lambda: True)

    def unexpected_redis_check(url: str) -> bool:
        raise AssertionError("Redis must not be checked when not configured")

    monkeypatch.setattr(health_api, "_redis_is_ready", unexpected_redis_check)

    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready", "checks": {"database": "ok"}}


def test_metrics_endpoint_exposes_prometheus_text(client: TestClient):
    response = client.get("/metrics")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/plain")
    body = response.text
    assert "# HELP linsec_hosts_total Inventory host count." in body
    assert "# TYPE linsec_hosts_total gauge" in body
    assert "linsec_hosts_total " in body
    assert "linsec_deployments_total " in body
    assert "linsec_alerts_total " in body


def test_root_reports_api_version(client: TestClient):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["api"] == "/api/v1"


def test_metrics_counts_http_requests_by_route_template(client: TestClient):
    import backend.metrics as metrics

    metrics.reset_http_request_counts()

    assert client.get("/health").status_code == 200
    assert client.get("/definitely-not-a-route").status_code == 404

    response = client.get("/metrics")

    assert response.headers["content-type"] == (
        "text/plain; version=0.0.4; charset=utf-8"
    )
    body = response.text
    assert (
        'linsec_http_requests_total{method="GET",route="/health",status="200"} 1'
        in body
    )
    assert (
        'linsec_http_requests_total'
        '{method="GET",route="<unmatched>",status="404"} 1'
        in body
    )
    # Raw paths are never used as labels (bounded cardinality).
    assert "definitely-not-a-route" not in body


def test_metrics_aggregates_path_parameters_by_route_template(client: TestClient):
    import backend.metrics as metrics

    metrics.reset_http_request_counts()

    for host_id in (1, 2):
        assert client.get(f"/api/v1/hosts/{host_id}").status_code == 401

    body = client.get("/metrics").text

    assert (
        'linsec_http_requests_total{method="GET",'
        'route="/hosts/{host_id}",status="401"} 2'
    ) in body


def test_metrics_exposes_queue_gauges(client: TestClient):
    from backend.queue import set_queue

    class FakeQueue:
        def enqueue_deployment(self, deployment_id: str) -> None:
            raise AssertionError("not used by the metrics endpoint")

        def job_counts(self) -> dict[str, int]:
            return {"queued": 2, "started": 1, "failed": 3}

    set_queue(FakeQueue())

    body = client.get("/metrics").text

    assert "linsec_queue_up 1" in body
    assert "# TYPE linsec_queue_jobs gauge" in body
    assert 'linsec_queue_jobs{state="failed"} 3' in body
    assert 'linsec_queue_jobs{state="queued"} 2' in body
    assert 'linsec_queue_jobs{state="started"} 1' in body


def test_metrics_reports_queue_down_when_backend_unreachable(client: TestClient):
    from backend.queue import set_queue

    class UnreachableQueue:
        def enqueue_deployment(self, deployment_id: str) -> None:
            raise AssertionError("not used by the metrics endpoint")

        def job_counts(self) -> dict[str, int]:
            raise ConnectionError("redis is down")

    set_queue(UnreachableQueue())

    body = client.get("/metrics").text

    assert "linsec_queue_up 0" in body
    assert "linsec_queue_jobs{" not in body


def test_thread_queue_reports_queued_started_and_failed_jobs(monkeypatch):
    import backend.workers.deployment_worker as worker
    from backend.queue import ThreadJobQueue

    started = threading.Event()
    release = threading.Event()

    def fake_run(deployment_id: str) -> None:
        started.set()
        release.wait(5)
        if deployment_id == "fail":
            raise RuntimeError("boom")

    monkeypatch.setattr(worker, "run_deployment", fake_run)
    thread_queue = ThreadJobQueue(workers=1)

    thread_queue.enqueue_deployment("fail")
    assert started.wait(5)
    thread_queue.enqueue_deployment("next")

    counts = thread_queue.job_counts()
    assert counts["started"] == 1
    assert counts["queued"] == 1

    release.set()
    _wait_until(
        lambda: thread_queue.job_counts()
        == {"queued": 0, "started": 0, "failed": 1}
    )

