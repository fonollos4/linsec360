from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from backend import models
from backend.config import get_settings
from backend.db import session_scope
from backend.main import app
from backend.ratelimit import login_rate_limiter
from backend.security import hash_password

from .conftest import create_host, create_playbook

OPERATOR_PASSWORD = "operator-test-password-123"
AUDITOR_PASSWORD = "auditor-test-password-123"


@pytest.fixture
def role_users(client: TestClient):
    """Add operator and auditor users on top of the admin/viewer seeded by client."""
    with session_scope() as db:
        db.add(
            models.User(
                username="operator",
                password_hash=hash_password(OPERATOR_PASSWORD),
                role="operator",
                is_active=True,
            )
        )
        db.add(
            models.User(
                username="auditor",
                password_hash=hash_password(AUDITOR_PASSWORD),
                role="auditor",
                is_active=True,
            )
        )


def test_login_rate_limit_returns_429(client: TestClient):
    login_rate_limiter.reset()
    settings = get_settings()
    original_attempts = settings.login_max_attempts
    settings.login_max_attempts = 2
    try:
        for _ in range(2):
            response = client.post(
                "/api/v1/auth/login",
                json={"username": "admin", "password": "wrong-password"},
            )
            assert response.status_code == 401

        blocked = client.post(
            "/api/v1/auth/login",
            json={"username": "admin", "password": "wrong-password"},
        )
        assert blocked.status_code == 429
        assert blocked.json()["error"]["code"] == "rate_limited"
        assert "retry" in blocked.json()["error"]["message"].lower()
    finally:
        settings.login_max_attempts = original_attempts
        login_rate_limiter.reset()


def test_logout_requires_csrf_for_cookie_session(client: TestClient, login):
    login()
    response = client.post("/api/v1/auth/logout")
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "csrf_failed"


def test_mutating_hosts_requires_authentication(client: TestClient):
    response = client.post(
        "/api/v1/hosts",
        json={
            "name": "web01",
            "ip": "10.0.0.10",
            "environment": "production",
        },
    )
    assert response.status_code == 401


def test_mutating_playbooks_requires_auth_and_role(client: TestClient, csrf_headers):
    # unauthenticated
    response = client.post(
        "/api/v1/playbooks",
        json={"filename": "x.yml", "content": "- hosts: all\n  tasks: []\n"},
    )
    assert response.status_code == 401

    # viewer authenticated but forbidden
    headers = csrf_headers("viewer", "viewer-test-password-123")
    response = client.post(
        "/api/v1/playbooks",
        headers=headers,
        json={"filename": "x.yml", "content": "- hosts: all\n  tasks: []\n"},
    )
    assert response.status_code == 403


def test_mutating_deployments_requires_auth_and_role(client: TestClient, csrf_headers):
    response = client.post(
        "/api/v1/deployments",
        json={"environment": "production", "playbook": "site.yml"},
    )
    assert response.status_code == 401

    headers = csrf_headers("viewer", "viewer-test-password-123")
    response = client.post(
        "/api/v1/deployments",
        headers=headers,
        json={"environment": "production", "playbook": "site.yml"},
    )
    assert response.status_code == 403


def test_mutating_tokens_requires_auth_and_role(client: TestClient, csrf_headers):
    response = client.post("/api/v1/auth/tokens", json={"name": "x"})
    assert response.status_code == 401

    headers = csrf_headers("viewer", "viewer-test-password-123")
    response = client.post("/api/v1/auth/tokens", headers=headers, json={"name": "x"})
    assert response.status_code == 403


def test_invalid_deployment_target_and_extra_vars_shape_rejected(
    client: TestClient, csrf_headers
):
    headers = csrf_headers()
    create_host(client, headers)
    create_playbook(client, headers)

    bad_target = client.post(
        "/api/v1/deployments",
        headers=headers,
        json={
            "environment": "production",
            "playbook": "custom.yml",
            "hosts": ["../bad"],
        },
    )
    assert bad_target.status_code == 422
    assert bad_target.json()["error"]["code"] == "validation_error"

    bad_shape = client.post(
        "/api/v1/deployments",
        headers=headers,
        json={
            "environment": "production",
            "playbook": "custom.yml",
            "hosts": ["web01"],
            "extra_vars": ["not", "a", "dict"],
        },
    )
    assert bad_shape.status_code == 422
    assert bad_shape.json()["error"]["code"] == "validation_error"

    bad_value_type = client.post(
        "/api/v1/deployments",
        headers=headers,
        json={
            "environment": "production",
            "playbook": "custom.yml",
            "hosts": ["web01"],
            "extra_vars": {"ok": {"nested": "nope"}},
        },
    )
    assert bad_value_type.status_code == 422

    bad_key = client.post(
        "/api/v1/deployments",
        headers=headers,
        json={
            "environment": "production",
            "playbook": "custom.yml",
            "hosts": ["web01"],
            "extra_vars": {"bad key": "x"},
        },
    )
    assert bad_key.status_code == 422


def test_unknown_or_disallowed_playbook_rejected(client: TestClient, csrf_headers):
    headers = csrf_headers()
    create_host(client, headers)

    unknown = client.post(
        "/api/v1/deployments",
        headers=headers,
        json={
            "environment": "production",
            "playbook": "missing.yml",
            "hosts": ["web01"],
        },
    )
    assert unknown.status_code == 404

    invalid_name = client.post(
        "/api/v1/deployments",
        headers=headers,
        json={
            "environment": "production",
            "playbook": "../../etc/passwd",
            "hosts": ["web01"],
        },
    )
    assert invalid_name.status_code == 422

    # Disallowed playbook: present but not allowlisted.
    create_playbook(client, headers, filename="blocked.yml")
    with session_scope() as db:
        playbook = (
            db.query(models.Playbook)
            .filter(models.Playbook.filename == "blocked.yml")
            .one()
        )
        playbook.is_allowlisted = False
        db.commit()

    disallowed = client.post(
        "/api/v1/deployments",
        headers=headers,
        json={
            "environment": "production",
            "playbook": "blocked.yml",
            "hosts": ["web01"],
        },
    )
    assert disallowed.status_code == 400
    assert disallowed.json()["error"]["code"] == "domain_error"


def test_host_response_does_not_expose_password_secret(client: TestClient, csrf_headers):
    headers = csrf_headers()
    response = client.post(
        "/api/v1/hosts",
        headers=headers,
        json={
            "name": "secret-host",
            "ip": "10.0.0.55",
            "environment": "production",
            "ansible_password": "super-secret-password",
        },
    )
    assert response.status_code == 201, response.text
    body = response.json()
    assert "ansible_password" not in body
    assert "password" not in body
    assert body["ansible_password_configured"] is True
    assert "super-secret-password" not in str(body)


def test_token_list_does_not_expose_token_hash_or_secret(
    client: TestClient, csrf_headers
):
    headers = csrf_headers()
    created = client.post(
        "/api/v1/auth/tokens",
        headers=headers,
        json={"name": "ci-token"},
    )
    assert created.status_code == 201, created.text
    created_body = created.json()
    assert "token" in created_body  # shown once
    assert "token_hash" not in created_body

    listed = client.get("/api/v1/auth/tokens", headers=headers)
    assert listed.status_code == 200
    item = listed.json()[0]
    assert item["name"] == "ci-token"
    assert "token" not in item
    assert "token_hash" not in item


def test_run_deployment_user_extra_vars_cannot_override_system_vars(
    client, monkeypatch, tmp_path
):
    """AC5 regression: user extra_vars must not override system/injected values."""
    import uuid

    from backend.db import session_scope
    from backend.workers import deployment_worker

    # Seed minimal records: environment, host, playbook, queued deployment.
    with session_scope() as db:
        env = models.Environment(name="production")
        db.add(env)
        db.flush()
        host = models.Host(
            name="web01",
            ip="10.0.0.10",
            environment_id=env.id,
            ansible_user="root",
            status="pending",
        )
        db.add(host)
        playbook = models.Playbook(
            filename="custom.yml",
            content="- hosts: all\n  tasks: []\n",
            is_allowlisted=True,
        )
        db.add(playbook)
        db.flush()
        deployment = models.Deployment(
            id=str(uuid.uuid4()),
            environment_id=env.id,
            environment_name="production",
            playbook_id=playbook.id,
            playbook_name="custom.yml",
            status="queued",
            log_path=str(tmp_path / "deploy.log"),
            extra_vars={
                # User attempts to override system-controlled / injected keys.
                "linsec_env": "evil-env",
                "openscap_api_token": "evil-token",
                "openscap_ingest_url": "https://evil.example",
                "ubuntu_pro_token": "evil-pro",
                # Non-conflicting user key should be preserved.
                "user_custom": "keep-me",
            },
        )
        db.add(deployment)
        db.flush()
        db.add(
            models.DeploymentTarget(
                deployment_id=deployment.id,
                host_id=host.id,
                host_name=host.name,
                status="queued",
            )
        )
        deployment_id = deployment.id
        db.commit()

    captured: list[dict] = []

    def fake_write(values, directory):
        captured.append(dict(values))
        path = tmp_path / f"vars-{len(captured)}.yml"
        path.write_text("{}", encoding="utf-8")
        return path

    monkeypatch.setattr(deployment_worker, "_write_extra_vars", fake_write)
    monkeypatch.setattr(deployment_worker.ssh_service, "ensure_keypair", lambda: None)
    monkeypatch.setattr(
        deployment_worker.playbook_service,
        "materialize",
        lambda playbook, playbooks_dir: tmp_path / "custom.yml",
    )
    monkeypatch.setattr(
        deployment_worker.inventory_service,
        "write_deployment_inventory",
        lambda db, env_name, passwords, directory: tmp_path / "inventory.yml",
    )
    monkeypatch.setattr(
        deployment_worker,
        "_deployment_passwords",
        lambda db, env_name, target_names: ({}, []),
    )
    monkeypatch.setattr(
        deployment_worker,
        "_ingest_extra_vars",
        lambda settings: {
            "openscap_ingest_url": "https://real-ingest/api/ingest",
            "openscap_api_token": "real-ingest-token",
        },
    )
    monkeypatch.setattr(
        deployment_worker,
        "_native_tool_vars",
        lambda db: {"ubuntu_pro_token": "real-pro-token"},
    )

    class _Completed:
        returncode = 0

    monkeypatch.setattr(
        deployment_worker.subprocess, "run", lambda *a, **k: _Completed()
    )

    deployment_worker.run_deployment(deployment_id)

    # First _write_extra_vars call is the env/extra-vars file.
    assert captured, "expected _write_extra_vars to be called"
    env_vars = captured[0]
    assert env_vars["linsec_env"] == "production"
    assert env_vars["openscap_api_token"] == "real-ingest-token"
    assert env_vars["openscap_ingest_url"] == "https://real-ingest/api/ingest"
    assert env_vars["ubuntu_pro_token"] == "real-pro-token"
    # User-controlled non-conflicting key is preserved.
    assert env_vars["user_custom"] == "keep-me"


# Explicitly public /api/v1 endpoints, kept as small as possible:
# - login: no session exists yet (and it is exempt from the CSRF guard).
# - logout: idempotent and must clear cookies even for an expired or revoked
#   session; it exposes no data and state-changing cookie calls are CSRF-checked.
# Everything else must enforce authentication. /health, /ready and /metrics live
# outside /api/v1 and are public by design.
PUBLIC_API_ENDPOINTS = {
    ("/api/v1/auth/login", "post"),
    ("/api/v1/auth/logout", "post"),
}


def test_every_api_v1_endpoint_denies_anonymous_access(client: TestClient):
    """AC1: walk every documented route and require a 401/403 when anonymous."""
    schema = app.openapi()
    failures: list[tuple[str, str, int]] = []
    checked = 0
    for path, operations in schema["paths"].items():
        if not path.startswith("/api/v1"):
            continue
        for method in operations:
            if (path, method) in PUBLIC_API_ENDPOINTS:
                continue
            concrete = re.sub(r"\{[^}]+\}", "1", path)
            response = client.request(method.upper(), concrete)
            checked += 1
            if response.status_code not in (401, 403):
                failures.append((method.upper(), path, response.status_code))
    assert failures == []
    # Guard against a silently empty walk if the schema ever changes shape.
    assert checked >= 50


def test_terminal_websocket_denies_anonymous_access(client: TestClient):
    """AC1: the WebSocket terminal is not an HTTP route, check it explicitly."""
    with (
        pytest.raises(WebSocketDisconnect) as excinfo,
        client.websocket_connect("/api/v1/hosts/1/terminal/ws"),
    ):
        pass
    assert excinfo.value.code == 4401


def test_auditor_cannot_write(client: TestClient, role_users, csrf_headers):
    """AC2: auditor is read-only (reads allowed, writes and admin actions 403)."""
    headers = csrf_headers("auditor", AUDITOR_PASSWORD)

    assert client.get("/api/v1/hosts", headers=headers).status_code == 200
    assert client.get("/api/v1/audit", headers=headers).status_code == 200

    write = client.post(
        "/api/v1/hosts",
        headers=headers,
        json={"name": "web01", "ip": "10.0.0.10", "environment": "production"},
    )
    assert write.status_code == 403
    assert client.post(
        "/api/v1/auth/tokens", headers=headers, json={"name": "auditor-token"}
    ).status_code == 403
    assert client.post(
        "/api/v1/operations/cleanup-orphans", headers=headers
    ).status_code == 403


def test_operator_cannot_perform_admin_only_actions(
    client: TestClient, role_users, csrf_headers
):
    """AC2: operator can mutate, but admin-only routes return 403."""
    headers = csrf_headers("operator", OPERATOR_PASSWORD)

    created = client.post(
        "/api/v1/hosts",
        headers=headers,
        json={"name": "web01", "ip": "10.0.0.10", "environment": "production"},
    )
    assert created.status_code == 201, created.text
    host_id = created.json()["id"]

    # Admin-only: deleting a host and cleaning orphans.
    assert client.delete(f"/api/v1/hosts/{host_id}", headers=headers).status_code == 403
    assert client.post(
        "/api/v1/operations/cleanup-orphans", headers=headers
    ).status_code == 403


def test_dotenv_is_not_tracked():
    """AC7: only .env.example may be tracked, never .env or .env.<env>."""
    repo_root = Path(__file__).resolve().parents[2]
    if shutil.which("git") is None or not (repo_root / ".git").exists():
        pytest.skip("not a git checkout")

    tracked = subprocess.run(
        ["git", "ls-files"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    dotenv_files = [name for name in tracked if name.startswith(".env")]
    assert dotenv_files == [".env.example"]



