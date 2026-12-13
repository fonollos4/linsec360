from fastapi.testclient import TestClient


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
