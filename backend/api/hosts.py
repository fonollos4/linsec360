"""Host inventory endpoints."""

from __future__ import annotations

from datetime import UTC, datetime
from urllib.parse import SplitResult, urlsplit

from fastapi import APIRouter, BackgroundTasks, Depends, Query, Request
from sqlalchemy.orm import Session

from .. import models
from ..db import get_db
from ..errors import ConflictError, ForbiddenError, IntegrationUnavailable
from ..schemas import (
    AgentOut,
    AnsibleCredentialsRequest,
    HardeningCheckOut,
    HostConnectionTestRequest,
    HostCreate,
    HostImportFailure,
    HostImportOut,
    HostImportRequest,
    HostOut,
    HostPosture,
    HostUpdate,
    Message,
    PatchFindingOut,
    SSHFingerprintApproval,
    SSHFingerprintScanOut,
    SSHFingerprintScanRequest,
    SSHHostEnrollment,
    SSHKeyEnrollmentRequest,
    SSHPublicKeyOut,
    SSHTestOut,
)
from ..security import get_current_user, require_roles
from ..services import (
    credential_service,
    hardening_service,
    host_service,
    livepatch_service,
    oscap_service,
    patch_service,
    runtime_configuration_service,
    ssh_enrollment_service,
    ssh_service,
    wazuh_service,
)

router = APIRouter(prefix="/hosts", tags=["hosts"])


def _request_origin(request: Request) -> SplitResult | None:
    origin = request.headers.get("origin")
    if not origin:
        return None
    try:
        return urlsplit(origin)
    except ValueError:
        return None


def _is_loopback_request(request: Request) -> bool:
    if request.url.hostname not in {"localhost", "127.0.0.1", "::1"}:
        return False
    origin = _request_origin(request)
    if origin is None:
        return False
    return origin.scheme == "http" and origin.hostname in {
        "localhost",
        "127.0.0.1",
        "::1",
    }


def _require_secure_enrollment_transport(request: Request) -> None:
    if request.url.scheme != "https" and not _is_loopback_request(request):
        raise ForbiddenError(
            "SSH password enrollment requires HTTPS; HTTP is allowed only on localhost"
        )


@router.get("/ssh/public-key", response_model=SSHPublicKeyOut)
def get_ansible_public_key(
    user: models.User = Depends(get_current_user),
) -> SSHPublicKeyOut:
    key = ssh_service.public_key()
    return SSHPublicKeyOut(
        public_key=key,
        private_key_path=str(ssh_service.private_key_path()),
    )


@router.post(
    "/ssh/fingerprint",
    response_model=SSHFingerprintScanOut,
)
def scan_host_ssh_fingerprint(
    payload: SSHFingerprintScanRequest,
    user: models.User = Depends(require_roles("admin", "operator")),
) -> SSHFingerprintScanOut:
    fingerprint = ssh_service.scan_fingerprint(payload.ip, payload.ansible_port)
    if fingerprint is None:
        raise IntegrationUnavailable("unable to scan the SSH host fingerprint")
    return SSHFingerprintScanOut(fingerprint=fingerprint)


@router.post("/enroll", response_model=HostOut, status_code=201)
def enroll_host(
    payload: SSHHostEnrollment,
    background_tasks: BackgroundTasks,
    request: Request,
    db: Session = Depends(get_db),
    user: models.User = Depends(require_roles("admin", "operator")),
) -> HostOut:
    _require_secure_enrollment_transport(request)
    host_payload = HostCreate.model_validate(
        payload.model_dump(exclude={"password", "verified_fingerprint"})
    )
    host_payload.ssh_fingerprint = payload.verified_fingerprint
    host_service.ensure_host_available(
        db, name=host_payload.name, environment=host_payload.environment
    )

    scanned = ssh_service.scan_host_key(
        host_payload.ip,
        host_payload.ansible_port,
        expected_fingerprint=payload.verified_fingerprint,
    )
    if scanned is None:
        raise IntegrationUnavailable("unable to verify the current SSH fingerprint")
    known_hosts_entry, fingerprint = scanned
    if fingerprint != payload.verified_fingerprint:
        raise ConflictError(
            "SSH fingerprint changed; verify it again before entering credentials"
        )

    password = payload.password.get_secret_value()
    if not ssh_service.test_password_connection(
        ip=host_payload.ip,
        port=host_payload.ansible_port,
        user=host_payload.ansible_user,
        password=password,
        known_hosts_entry=known_hosts_entry,
    ):
        if host_payload.ansible_user == "root":
            raise ConflictError(
                "Root SSH password enrollment was refused. Root password login is "
                "commonly disabled; use a non-root account with sudo privileges."
            )
        raise ConflictError(
            "SSH authentication failed; host was not added. Check the user and password."
        )

    host = host_service.create_host(
        db, payload=host_payload, actor=user, request=request
    )
    host.ssh_status = "enrolling"
    db.commit()
    db.refresh(host)
    background_tasks.add_task(
        ssh_enrollment_service.install_key_in_background,
        host.id,
        user.id,
        password,
    )
    return host_service.serialize(host)


@router.post("/{host_id}/ssh/enroll-key", response_model=HostOut, status_code=202)
def enroll_existing_host_ssh_key(
    host_id: int,
    payload: SSHKeyEnrollmentRequest,
    background_tasks: BackgroundTasks,
    request: Request,
    db: Session = Depends(get_db),
    user: models.User = Depends(require_roles("admin", "operator")),
) -> HostOut:
    _require_secure_enrollment_transport(request)
    host = host_service.get_host(db, host_id)
    if host.ansible_user == "root":
        raise ConflictError(
            "Root SSH password enrollment was refused. Use a non-root account "
            "with sudo privileges."
        )
    if not host.ssh_fingerprint:
        raise ConflictError(
            "Approve the host's SSH fingerprint before installing the Ansible key"
        )

    scanned = ssh_service.scan_host_key(
        host.ip,
        host.ansible_port,
        expected_fingerprint=host.ssh_fingerprint,
    )
    if scanned is None:
        raise IntegrationUnavailable("unable to verify the current SSH fingerprint")
    known_hosts_entry, fingerprint = scanned
    if fingerprint != host.ssh_fingerprint:
        raise ConflictError(
            "SSH fingerprint changed; verify it again before entering credentials"
        )

    ssh_service.public_key()
    password = payload.password.get_secret_value()
    if not ssh_service.test_password_connection(
        ip=host.ip,
        port=host.ansible_port,
        user=host.ansible_user,
        password=password,
        known_hosts_entry=known_hosts_entry,
    ):
        raise ConflictError(
            "SSH authentication failed; check the user and temporary password."
        )

    host.ssh_status = "enrolling"
    host.ssh_error = None
    db.commit()
    db.refresh(host)
    background_tasks.add_task(
        ssh_enrollment_service.install_key_in_background,
        host.id,
        user.id,
        password,
    )
    return host_service.serialize(host)


@router.put("/{host_id}/ansible-credentials", response_model=HostOut)
def set_host_ansible_credentials(
    host_id: int,
    payload: AnsibleCredentialsRequest,
    request: Request,
    db: Session = Depends(get_db),
    user: models.User = Depends(require_roles("admin", "operator")),
) -> HostOut:
    _require_secure_enrollment_transport(request)
    host = host_service.get_host(db, host_id)
    if host.ansible_user == "root":
        raise ConflictError(
            "Root password authentication is not supported; use a non-root "
            "account with sudo privileges."
        )
    if not host.ssh_fingerprint:
        raise ConflictError(
            "Approve the host's SSH fingerprint before saving credentials"
        )

    scanned = ssh_service.scan_host_key(
        host.ip,
        host.ansible_port,
        expected_fingerprint=host.ssh_fingerprint,
    )
    if scanned is None:
        raise IntegrationUnavailable("unable to verify the current SSH fingerprint")
    known_hosts_entry, fingerprint = scanned
    if fingerprint != host.ssh_fingerprint:
        raise ConflictError(
            "SSH fingerprint changed; verify it again before saving credentials"
        )

    password = payload.password.get_secret_value()
    encrypted_password = credential_service.encrypt_password(password)
    if not ssh_service.test_password_connection(
        ip=host.ip,
        port=host.ansible_port,
        user=host.ansible_user,
        password=password,
        known_hosts_entry=known_hosts_entry,
    ):
        raise ConflictError(
            "SSH password authentication failed; credentials were not saved."
        )

    host.ansible_password_encrypted = encrypted_password
    host.ssh_status = "reachable"
    host.ssh_error = None
    host.last_ssh_test_at = datetime.now(UTC)
    db.commit()
    db.refresh(host)

    from ..services import audit_service

    audit_service.record(
        db,
        actor=user,
        action="host.ansible_credentials_set",
        target_type="host",
        target_id=host.id,
        data={"authentication": "password", "sudo_password": "same"},
        request=request,
    )
    db.commit()
    return host_service.serialize(host)


@router.delete("/{host_id}/ansible-credentials", response_model=HostOut)
def clear_host_ansible_credentials(
    host_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: models.User = Depends(require_roles("admin", "operator")),
) -> HostOut:
    host = host_service.get_host(db, host_id)
    if host.ansible_password_encrypted is not None:
        host.ansible_password_encrypted = None
        db.commit()
        db.refresh(host)

        from ..services import audit_service

        audit_service.record(
            db,
            actor=user,
            action="host.ansible_credentials_cleared",
            target_type="host",
            target_id=host.id,
            data={},
            request=request,
        )
        db.commit()
    return host_service.serialize(host)


@router.get("", response_model=list[HostOut])
def list_hosts(
    environment: str | None = None,
    status: str | None = None,
    q: str | None = None,
    limit: int = Query(default=200, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
) -> list[HostOut]:
    hosts = host_service.list_hosts(
        db,
        environment=environment,
        status=status,
        query=q,
        limit=limit,
        offset=offset,
    )
    return [host_service.serialize(host) for host in hosts]


@router.post("", response_model=HostOut, status_code=201)
def create_host(
    payload: HostCreate,
    request: Request,
    db: Session = Depends(get_db),
    user: models.User = Depends(require_roles("admin", "operator")),
) -> HostOut:
    host = host_service.create_host(db, payload=payload, actor=user, request=request)
    return host_service.serialize(host)


@router.post("/import", response_model=HostImportOut)
def import_hosts(
    payload: HostImportRequest,
    request: Request,
    db: Session = Depends(get_db),
    user: models.User = Depends(require_roles("admin", "operator")),
) -> HostImportOut:
    imported: list[HostOut] = []
    failed = []
    for row, host_payload in enumerate(payload.hosts, start=2):
        try:
            host = host_service.create_host(
                db, payload=host_payload, actor=user, request=request
            )
        except ConflictError as exc:
            failed.append(
                HostImportFailure(
                    row=row, name=host_payload.name, detail=exc.message
                )
            )
        else:
            imported.append(host_service.serialize(host))
    return HostImportOut(imported=imported, failed=failed)


@router.post("/test-connection", response_model=SSHTestOut)
def test_connection_before_create(
    payload: HostConnectionTestRequest,
    request: Request,
    db: Session = Depends(get_db),
    user: models.User = Depends(require_roles("admin", "operator")),
) -> SSHTestOut:
    """Check a target with the pre-provisioned service account before adding it.

    No SSH fingerprint is scanned, pinned, or compared.
    """
    password = (
        payload.password.get_secret_value() if payload.password is not None else None
    )
    if password is not None:
        reachable, output = ssh_service.test_password_connection_output(
            ip=payload.ip,
            port=payload.ansible_port,
            user=payload.ansible_user,
            password=password,
            known_hosts_entry="",
        )
        output = output.replace(password, "***") if password else output
        if reachable:
            output = ""
        message = "Reachable" if reachable else "SSH password authentication failed"
    else:
        reachable, output, message = ssh_service.test_connection(
            host_name=payload.name,
            ip=payload.ip,
            ansible_user=payload.ansible_user,
            ansible_port=payload.ansible_port,
        )
    detected_os = None
    if reachable:
        detected_os = ssh_service.detect_distribution(
            host_name=payload.name,
            ip=payload.ip,
            ansible_user=payload.ansible_user,
            ansible_port=payload.ansible_port,
            password=password,
        )
    from ..services import audit_service

    audit_service.record(
        db,
        actor=user,
        action="host.ssh_test",
        target_type="host",
        target_id=payload.name,
        data={
            "ip": payload.ip,
            "reachable": reachable,
            "detected_os": detected_os,
            "phase": "pre_create",
        },
        request=request,
    )
    db.commit()
    return SSHTestOut(
        reachable=reachable,
        ssh_status="reachable" if reachable else "failed",
        detected_os=detected_os,
        message=message if reachable else output[:2000],
    )


@router.get("/{host_id}", response_model=HostOut)
def get_host(
    host_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
) -> HostOut:
    return host_service.serialize(host_service.get_host(db, host_id))


@router.get("/{host_id}/posture", response_model=HostPosture)
def get_host_posture(
    host_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
) -> HostPosture:
    host = host_service.get_host(db, host_id)
    scan = oscap_service.latest_for_host(db, host.id)
    checks = hardening_service.host_checks(db, host.id)
    findings = patch_service.list_findings(db, host_name=host.name, limit=200)
    livepatch = livepatch_service.latest_for_host(db, host.id)

    agent: AgentOut | None = None
    settings = runtime_configuration_service.effective_settings(db)
    if settings.wazuh_configured:
        try:
            for item in wazuh_service.get_client(settings=settings).list_agents():
                if item["id"] == host.agent_id or item["name"] == host.name:
                    agent = AgentOut(**item, host_id=host.id)
                    break
        except Exception:
            agent = None

    return HostPosture(
        host_id=host.id,
        host_name=host.name,
        compliance=oscap_service.serialize(scan) if scan else None,
        hardening=[HardeningCheckOut.model_validate(check) for check in checks],
        patch_findings=[
            PatchFindingOut.model_validate(finding) for finding in findings
        ],
        livepatch=(livepatch_service.serialize(livepatch) if livepatch else None),
        agent=agent,
    )


@router.patch("/{host_id}", response_model=HostOut)
def update_host(
    host_id: int,
    payload: HostUpdate,
    request: Request,
    db: Session = Depends(get_db),
    user: models.User = Depends(require_roles("admin", "operator")),
) -> HostOut:
    host = host_service.get_host(db, host_id)
    host = host_service.update_host(
        db, host=host, payload=payload, actor=user, request=request
    )
    return host_service.serialize(host)


@router.post("/{host_id}/ssh/accept-fingerprint", response_model=SSHTestOut)
def accept_host_ssh_fingerprint(
    host_id: int,
    payload: SSHFingerprintApproval,
    request: Request,
    db: Session = Depends(get_db),
    user: models.User = Depends(require_roles("admin")),
) -> SSHTestOut:
    host = host_service.get_host(db, host_id)
    scanned = ssh_service.scan_host_key(
        host.ip,
        host.ansible_port,
        expected_fingerprint=payload.fingerprint,
    )
    if scanned is None:
        raise ConflictError("unable to determine the SSH host fingerprint")
    _, current_fingerprint = scanned
    if current_fingerprint != payload.fingerprint:
        raise ConflictError(
            "live SSH fingerprint differs from the out-of-band verified fingerprint"
        )
    previous = host.ssh_fingerprint
    host.ssh_fingerprint = payload.fingerprint
    host.ssh_status = "pending"
    host.ssh_error = None
    db.commit()

    from ..services import audit_service

    audit_service.record(
        db,
        actor=user,
        action="host.ssh_fingerprint_accept",
        target_type="host",
        target_id=host.id,
        data={"previous": previous, "accepted": payload.fingerprint},
        request=request,
    )
    db.commit()
    return SSHTestOut(
        reachable=False,
        ssh_status="pending",
        fingerprint=payload.fingerprint,
        fingerprint_changed=False,
        message="Verified SSH fingerprint saved; run the SSH connection test again",
    )


@router.post("/{host_id}/ssh/test", response_model=SSHTestOut)
def test_host_ssh(
    host_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: models.User = Depends(require_roles("admin", "operator")),
) -> SSHTestOut:
    host = host_service.get_host(db, host_id)
    password = None
    if host.ansible_password_encrypted is not None:
        try:
            password = credential_service.decrypt_password(
                host.ansible_password_encrypted
            )
        except IntegrationUnavailable:
            password = None
    if password is not None:
        reachable, output = ssh_service.test_password_connection_output(
            ip=host.ip,
            port=host.ansible_port,
            user=host.ansible_user,
            password=password,
            known_hosts_entry="",
        )
        output = output.replace(password, "***") if password else output
        if reachable:
            output = ""
        message = "SSH password authentication successful"
    else:
        reachable, output, message = ssh_service.test_connection(
            host_name=host.name,
            ip=host.ip,
            ansible_user=host.ansible_user,
            ansible_port=host.ansible_port,
        )
        if host.ansible_password_encrypted is not None:
            message = (
                "Stored password is unreadable; tested with the SSH key only. "
                "Restore the encryption key or re-enter the credential."
            )
    detected_os = None
    if reachable:
        detected_os = ssh_service.detect_distribution(
            host_name=host.name,
            ip=host.ip,
            ansible_user=host.ansible_user,
            ansible_port=host.ansible_port,
            password=password,
        )
        if detected_os:
            host.os = detected_os
    host.last_ssh_test_at = datetime.now(UTC)
    host.ssh_status = "reachable" if reachable else "failed"
    host.ssh_error = None if reachable else output[:512]
    db.commit()
    db.refresh(host)

    from ..services import audit_service

    audit_service.record(
        db,
        actor=user,
        action="host.ssh_test",
        target_type="host",
        target_id=host.id,
        data={"reachable": reachable, "detected_os": detected_os},
        request=request,
    )
    db.commit()
    return SSHTestOut(
        reachable=reachable,
        ssh_status=host.ssh_status,
        detected_os=detected_os,
        message=message if reachable else output[:2000],
    )


@router.delete("/{host_id}", response_model=Message)
def delete_host(
    host_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: models.User = Depends(require_roles("admin")),
) -> Message:
    host = host_service.get_host(db, host_id)
    name = host.name
    host_service.delete_host(db, host=host, actor=user, request=request)
    return Message(message=f"host {name} deleted")
