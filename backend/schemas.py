"""Pydantic v2 request/response contracts for the v1 API."""

from __future__ import annotations

import ipaddress
import re
from datetime import datetime
from typing import Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, SecretStr, field_validator

IDENTIFIER = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,62}$")
PLAYBOOK_FILENAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*\.ya?ml$")
SECURITY_LEVELS = {"low", "medium", "high", "critical"}


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class Message(BaseModel):
    message: str


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=256)


class PasswordChangeRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=256)
    new_password: str = Field(min_length=12, max_length=256)

    @field_validator("new_password")
    @classmethod
    def _new_password(cls, value: str) -> str:
        if "\0" in value or "\r" in value or "\n" in value:
            raise ValueError("password contains an unsupported character")
        return value


class UserOut(ORMModel):
    id: int
    username: str
    email: str | None = None
    role: str
    is_active: bool
    last_login_at: datetime | None = None


class HostCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    ip: str
    environment: str
    security_level: Literal["low", "medium", "high", "critical"] = "medium"
    groups: list[str] = Field(default_factory=list)
    status: Literal["pending", "deploying", "secured", "error", "unknown"] = "pending"
    ansible_user: str = Field(default="linsec-ansible", min_length=1, max_length=64)
    ansible_port: int = Field(default=22, ge=1, le=65535)
    ssh_key_reference: str = Field(default="linsec-ansible", max_length=128)
    # Optional direct entry from the "Ajout unitaire" form. The value is
    # encrypted before persistence and never returned by any API.
    ansible_password: SecretStr | None = Field(default=None, max_length=256)
    ssh_fingerprint: str | None = Field(default=None, max_length=64)

    @field_validator("name", "environment")
    @classmethod
    def _identifier(cls, value: str) -> str:
        if not IDENTIFIER.fullmatch(value):
            raise ValueError("invalid identifier")
        return value

    @field_validator("ip")
    @classmethod
    def _ipv4(cls, value: str) -> str:
        try:
            address = ipaddress.ip_address(value)
        except ValueError as exc:
            raise ValueError("invalid IPv4 address") from exc
        if not isinstance(address, ipaddress.IPv4Address):
            raise ValueError("invalid IPv4 address")
        return value

    @field_validator("ansible_user")
    @classmethod
    def _ansible_user(cls, value: str) -> str:
        if not IDENTIFIER.fullmatch(value):
            raise ValueError("invalid SSH username")
        return value

    @field_validator("ssh_key_reference")
    @classmethod
    def _ssh_key_reference(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned or any(character in cleaned for character in "\r\n\t\0"):
            raise ValueError("invalid SSH key reference")
        return cleaned

    @field_validator("ansible_password")
    @classmethod
    def _ansible_password(cls, value: SecretStr | None) -> SecretStr | None:
        if value is None:
            return None
        secret = value.get_secret_value()
        if not secret.strip():
            return None
        if any(character in secret for character in ("\x00", "\r", "\n")):
            raise ValueError("password must be a single line")
        return value

    @field_validator("ssh_fingerprint")
    @classmethod
    def _ssh_fingerprint(cls, value: str | None) -> str | None:
        if value is not None and not re.fullmatch(r"SHA256:[A-Za-z0-9+/]{43}", value):
            raise ValueError("invalid SHA256 SSH fingerprint")
        return value

    @field_validator("groups")
    @classmethod
    def _groups(cls, values: list[str]) -> list[str]:
        cleaned = []
        for value in values:
            if not IDENTIFIER.fullmatch(value):
                raise ValueError(f"invalid group name: {value}")
            if value not in cleaned:
                cleaned.append(value)
        return cleaned


class HostUpdate(BaseModel):
    ip: str | None = None
    security_level: Literal["low", "medium", "high", "critical"] | None = None
    groups: list[str] | None = None
    status: Literal["pending", "deploying", "secured", "error", "unknown"] | None = None
    ansible_user: str | None = Field(default=None, min_length=1, max_length=64)
    ansible_port: int | None = Field(default=None, ge=1, le=65535)
    ssh_key_reference: str | None = Field(default=None, max_length=128)

    @field_validator("ansible_user")
    @classmethod
    def _ansible_user(cls, value: str | None) -> str | None:
        if value is not None and not IDENTIFIER.fullmatch(value):
            raise ValueError("invalid SSH username")
        return value

    @field_validator("ssh_key_reference")
    @classmethod
    def _ssh_key_reference(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned or any(character in cleaned for character in "\r\n\t\0"):
            raise ValueError("invalid SSH key reference")
        return cleaned

    @field_validator("ip")
    @classmethod
    def _ipv4(cls, value: str | None) -> str | None:
        if value is None:
            return value
        try:
            address = ipaddress.ip_address(value)
        except ValueError as exc:
            raise ValueError("invalid IPv4 address") from exc
        if not isinstance(address, ipaddress.IPv4Address):
            raise ValueError("invalid IPv4 address")
        return value

    @field_validator("groups")
    @classmethod
    def _groups(cls, values: list[str] | None) -> list[str] | None:
        if values is None:
            return values
        cleaned = []
        for value in values:
            if not IDENTIFIER.fullmatch(value):
                raise ValueError(f"invalid group name: {value}")
            if value not in cleaned:
                cleaned.append(value)
        return cleaned


class HostOut(ORMModel):
    id: int
    name: str
    ip: str
    environment: str
    security_level: str
    groups: list[str]
    status: str
    agent_id: str | None = None
    os: str | None = None
    last_seen: datetime | None = None
    added_date: datetime
    ansible_user: str = "linsec-ansible"
    ansible_port: int = 22
    ssh_key_reference: str = "linsec-ansible"
    ansible_password_configured: bool = False
    credential_status: str = "not_configured"
    ssh_status: str = "pending"
    ssh_fingerprint: str | None = None
    ssh_error: str | None = None
    last_ssh_test_at: datetime | None = None


class HostImportRequest(BaseModel):
    hosts: list[HostCreate] = Field(min_length=1, max_length=200)


class HostImportFailure(BaseModel):
    row: int
    name: str
    detail: str


class HostImportOut(BaseModel):
    imported: list[HostOut]
    failed: list[HostImportFailure]


class SSHPublicKeyOut(BaseModel):
    public_key: str
    private_key_path: str


class SSHTestOut(BaseModel):
    reachable: bool
    ssh_status: str
    fingerprint: str | None = None
    fingerprint_changed: bool = False
    detected_os: str | None = None
    message: str
    # Bounded, redacted SSH diagnostics returned only when the test fails.
    output: str | None = None


class HostConnectionTestRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=64)
    ip: str
    ansible_user: str = Field(default="linsec-ansible", max_length=64)
    ansible_port: int = Field(default=22, ge=1, le=65535)
    # Optional direct password from the add form; used for the test only and
    # never stored, returned, or audited by this endpoint.
    password: SecretStr | None = Field(default=None, max_length=256)

    @field_validator("password")
    @classmethod
    def _test_password_single_line(
        cls, value: SecretStr | None
    ) -> SecretStr | None:
        if value is None:
            return None
        secret = value.get_secret_value()
        if not secret:
            return None
        if any(character in secret for character in ("\x00", "\r", "\n")):
            raise ValueError("password must be a single line")
        return value

    @field_validator("name", "ansible_user")
    @classmethod
    def _identifier(cls, value: str) -> str:
        if not IDENTIFIER.fullmatch(value):
            raise ValueError("invalid identifier")
        return value

    @field_validator("ip")
    @classmethod
    def _ipv4(cls, value: str) -> str:
        try:
            address = ipaddress.ip_address(value)
        except ValueError as exc:
            raise ValueError("invalid IPv4 address") from exc
        if not isinstance(address, ipaddress.IPv4Address):
            raise ValueError("invalid IPv4 address")
        return value


class SSHFingerprintApproval(BaseModel):
    fingerprint: str = Field(pattern=r"^SHA256:[A-Za-z0-9+/]{43}$")


class SSHFingerprintScanRequest(BaseModel):
    ip: str
    ansible_port: int = Field(default=22, ge=1, le=65535)

    @field_validator("ip")
    @classmethod
    def _ipv4(cls, value: str) -> str:
        try:
            address = ipaddress.ip_address(value)
        except ValueError as exc:
            raise ValueError("invalid IPv4 address") from exc
        if not isinstance(address, ipaddress.IPv4Address):
            raise ValueError("invalid IPv4 address")
        return value


class SSHHostEnrollment(HostCreate):
    status: Literal["pending"] = "pending"
    ssh_fingerprint: None = None
    password: SecretStr = Field(min_length=1, max_length=256)
    verified_fingerprint: str = Field(pattern=r"^SHA256:[A-Za-z0-9+/]{43}$")

    @field_validator("password")
    @classmethod
    def _password_single_line(cls, value: SecretStr) -> SecretStr:
        if any(
            character in value.get_secret_value() for character in ("\x00", "\r", "\n")
        ):
            raise ValueError("password must be a single line")
        return value


class HostPasswordRequest(BaseModel):
    password: SecretStr = Field(min_length=1, max_length=256)

    @field_validator("password")
    @classmethod
    def _password_single_line(cls, value: SecretStr) -> SecretStr:
        if any(
            character in value.get_secret_value() for character in ("\x00", "\r", "\n")
        ):
            raise ValueError("password must be a single line")
        return value


class SSHKeyEnrollmentRequest(HostPasswordRequest):
    pass


class AnsibleCredentialsRequest(HostPasswordRequest):
    pass


class SSHFingerprintScanOut(BaseModel):
    fingerprint: str


class PlaybookCreate(BaseModel):
    filename: str
    content: str = ""
    description: str | None = None

    @field_validator("filename")
    @classmethod
    def _filename(cls, value: str) -> str:
        if not PLAYBOOK_FILENAME.fullmatch(value):
            raise ValueError("playbook filename must end in .yml or .yaml")
        return value


class PlaybookUpdate(BaseModel):
    content: str
    description: str | None = None


class PlaybookValidationRequest(BaseModel):
    content: str = Field(max_length=1_000_000)


class PlaybookValidationOut(BaseModel):
    valid: bool
    detail: str


class PlaybookOut(ORMModel):
    id: int
    filename: str
    description: str | None = None
    checksum: str | None = None
    is_allowlisted: bool
    updated_at: datetime


class PlaybookDetail(PlaybookOut):
    content: str


EXTRA_VAR_KEY = re.compile(r"^[A-Za-z_][A-Za-z0-9_.-]{0,63}$")


class DeploymentCreate(BaseModel):
    environment: str
    playbook: str
    hosts: list[str] = Field(default_factory=list)
    group: str | None = None
    check_mode: bool = False
    extra_vars: dict[str, str] = Field(default_factory=dict)

    @field_validator("environment")
    @classmethod
    def _environment(cls, value: str) -> str:
        if not IDENTIFIER.fullmatch(value):
            raise ValueError("invalid environment identifier")
        return value

    @field_validator("playbook")
    @classmethod
    def _playbook(cls, value: str) -> str:
        if not PLAYBOOK_FILENAME.fullmatch(value):
            raise ValueError("playbook filename must end in .yml or .yaml")
        return value

    @field_validator("hosts")
    @classmethod
    def _host_names(cls, values: list[str]) -> list[str]:
        cleaned = []
        for value in values:
            if not IDENTIFIER.fullmatch(value):
                raise ValueError(f"invalid host name: {value}")
            if value not in cleaned:
                cleaned.append(value)
        return cleaned

    @field_validator("group")
    @classmethod
    def _group(cls, value: str | None) -> str | None:
        if value is None:
            return value
        if not IDENTIFIER.fullmatch(value):
            raise ValueError("invalid group name")
        return value

    @field_validator("extra_vars")
    @classmethod
    def _extra_vars(cls, values: dict[str, str]) -> dict[str, str]:
        cleaned: dict[str, str] = {}
        for key, value in values.items():
            if not EXTRA_VAR_KEY.fullmatch(key):
                raise ValueError(f"invalid extra_vars key: {key!r}")
            if "\0" in value or "\r" in value or "\n" in value:
                raise ValueError(f"invalid extra_vars value for {key!r}")
            if len(value) > 4096:
                raise ValueError(f"extra_vars value too long for {key!r}")
            cleaned[key] = value
        return cleaned


class DeploymentOut(BaseModel):
    id: str
    environment: str
    playbook: str
    target_hosts: list[str]
    status: str
    created_at: datetime
    started_at: datetime | None = None
    finished_at: datetime | None = None
    error_message: str | None = None
    log_url: str


class DeploymentEventOut(ORMModel):
    id: int
    level: str
    event: str
    message: str | None = None
    data: dict
    created_at: datetime


class KpiItem(BaseModel):
    value: float | None
    status: Literal["ok", "unknown", "stale"]
    source: str


class KpiOverview(BaseModel):
    generated_at: datetime
    hosts_total: KpiItem
    hosts_secured: KpiItem
    hosts_deploying: KpiItem
    active_deployments: KpiItem
    deployment_success_rate: KpiItem
    open_vulnerabilities: KpiItem
    compliance_score: KpiItem
    agent_coverage: KpiItem
    disconnected_agents: KpiItem
    open_critical_vulnerabilities: KpiItem
    open_high_vulnerabilities: KpiItem
    patch_coverage: KpiItem
    reboot_required: KpiItem
    kernel_exposure_days: KpiItem
    hardening_drift: KpiItem
    selinux_non_compliant: KpiItem
    alerts_by_severity: dict[str, int] | None = None


class KpiSnapshotOut(ORMModel):
    id: int
    metric: str
    scope_type: str
    scope_id: str | None = None
    value: float | None = None
    status: str
    source: str
    captured_at: datetime


class ApiTokenCreate(BaseModel):
    name: str = Field(min_length=1, max_length=64)
    expires_in_days: int | None = Field(default=None, ge=1, le=3650)


class ApiTokenOut(ORMModel):
    id: int
    name: str
    role: str
    expires_at: datetime | None = None
    revoked_at: datetime | None = None
    last_used_at: datetime | None = None
    created_at: datetime


class ApiTokenCreated(ApiTokenOut):
    token: str


class AgentOut(BaseModel):
    id: str
    name: str
    ip: str | None = None
    status: str
    os: str | None = None
    version: str | None = None
    last_keep_alive: datetime | None = None
    host_id: int | None = None


class AgentSummary(BaseModel):
    total: int
    active: int
    disconnected: int
    pending: int
    never_connected: int
    coverage: KpiItem


class AlertOut(ORMModel):
    id: int
    alert_id: str
    timestamp: datetime
    rule_id: str | None = None
    rule_level: int | None = None
    severity: str
    agent_id: str | None = None
    agent_name: str | None = None
    description: str | None = None
    location: str | None = None
    mitre: list = Field(default_factory=list)
    acknowledged: bool
    acknowledged_by: str | None = None
    acknowledged_at: datetime | None = None


class ComplianceScanCreate(BaseModel):
    host_name: str = Field(min_length=1, max_length=64)
    profile: str | None = Field(default=None, max_length=255)
    content: str | None = None
    artifact_path: str | None = None


class ComplianceFindingOut(ORMModel):
    id: int
    rule_id: str
    title: str | None = None
    result: str
    severity: str | None = None
    description: str | None = None
    remediation: str | None = None


class ComplianceScanOut(ORMModel):
    id: str
    host_id: int | None = None
    host_name: str
    profile: str
    status: str
    score: float | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None
    artifact_path: str | None = None
    error_message: str | None = None
    created_at: datetime


class ComplianceScanDetail(ComplianceScanOut):
    findings: list[ComplianceFindingOut] = Field(default_factory=list)


class PatchFindingOut(ORMModel):
    id: int
    host_id: int | None = None
    host_name: str
    package: str
    current_version: str | None = None
    fixed_version: str | None = None
    cve: str
    errata: str
    severity: str
    source: str
    status: str
    reboot_required: bool
    detected_at: datetime
    updated_at: datetime


class LivepatchOut(ORMModel):
    id: int
    host_id: int | None = None
    host_name: str
    kernel: str
    livepatch_state: str
    patch_available: bool
    exposure_days: int | None = None
    last_checked: datetime


class LivepatchIn(BaseModel):
    host_name: str = Field(min_length=1, max_length=64)
    kernel: str = Field(min_length=1, max_length=128)
    livepatch_state: Literal["applied", "pending", "unavailable", "unknown"] = "unknown"
    patch_available: bool = False
    exposure_days: int | None = Field(default=None, ge=0)

    @field_validator("exposure_days", mode="before")
    @classmethod
    def _coerce_exposure_days(cls, value: object) -> int | None:
        """Treat unknown or invalid exposure evidence as null, not a 422.

        Playbooks used to render an unknown value as an empty string, which
        rejected the whole live-patch report. Unknown evidence is a normal
        state for this KPI, so only a non-negative integer is kept.
        """
        if isinstance(value, bool) or value is None:
            return None
        if isinstance(value, int):
            return value if value >= 0 else None
        if isinstance(value, str):
            text = value.strip()
            if text.isdigit():
                return int(text)
        return None


class PatchResultCheckIn(BaseModel):
    package: str = Field(min_length=1, max_length=255)
    cve: str = Field(default="", max_length=64)
    installed_version: str | None = Field(default=None, max_length=128)
    fixed_version: str | None = Field(default=None, max_length=128)
    applied: bool = False
    verified: bool = False
    reboot_required: bool = False


class PatchResultsIn(BaseModel):
    host_name: str = Field(min_length=1, max_length=64)
    checks: list[PatchResultCheckIn] = Field(min_length=1, max_length=500)


class HardeningCheckIn(BaseModel):
    category: str = Field(min_length=1, max_length=64)
    control: str = Field(min_length=1, max_length=128)
    expected: str | None = None
    actual: str | None = None
    status: Literal["pass", "fail", "unknown", "not_applicable"] = "unknown"


class HardeningResultIn(BaseModel):
    host_name: str = Field(min_length=1, max_length=64)
    checks: list[HardeningCheckIn] = Field(min_length=1)


class HardeningCheckOut(ORMModel):
    id: int
    host_id: int | None = None
    host_name: str
    category: str
    control: str
    expected: str | None = None
    actual: str | None = None
    status: str
    checked_at: datetime


class OperationScheduleCreate(BaseModel):
    name: str = Field(min_length=1, max_length=128)
    operation: Literal["openscap", "patch", "uyuni_sync", "wazuh_sync"]
    environment: str = Field(min_length=1, max_length=64)
    playbook: str | None = Field(default=None, max_length=255)
    profile: str | None = Field(default=None, max_length=255)
    interval_minutes: int = Field(default=1440, ge=5, le=525600)
    enabled: bool = True
    hosts: list[str] = Field(default_factory=list)
    config: dict = Field(default_factory=dict)


class OperationScheduleOut(ORMModel):
    id: int
    name: str
    operation: str
    environment_name: str
    playbook_name: str | None = None
    profile: str | None = None
    interval_minutes: int
    enabled: bool
    next_run_at: datetime | None = None
    last_run_at: datetime | None = None
    last_status: str | None = None
    target_hosts: list = Field(default_factory=list)
    config: dict = Field(default_factory=dict)


class MaintenanceWindowCreate(BaseModel):
    name: str = Field(min_length=1, max_length=128)
    environment: str = Field(min_length=1, max_length=64)
    starts_at: datetime
    ends_at: datetime
    enabled: bool = True
    config: dict = Field(default_factory=dict)

    @field_validator("ends_at")
    @classmethod
    def _end_after_start(cls, value: datetime) -> datetime:
        return value


class MaintenanceWindowOut(ORMModel):
    id: int
    name: str
    environment_name: str
    starts_at: datetime
    ends_at: datetime
    enabled: bool
    config: dict = Field(default_factory=dict)


class ActiveResponseRequest(BaseModel):
    action: Literal["firewall-drop", "disable-account"]
    confirm: Literal[True]


class HostPosture(BaseModel):
    host_id: int
    host_name: str
    compliance: ComplianceScanOut | None = None
    hardening: list[HardeningCheckOut] = Field(default_factory=list)
    patch_findings: list[PatchFindingOut] = Field(default_factory=list)
    livepatch: LivepatchOut | None = None
    agent: AgentOut | None = None


class IntegrationState(BaseModel):
    configured: bool
    available: bool | None = None
    reachable: bool | None = None
    detail: str | None = None


class StackComponentState(BaseModel):
    key: str
    name: str
    configured: bool
    reachable: bool | None = None
    endpoint: str | None = None
    addresses: list[str] = Field(default_factory=list)
    detail: str | None = None


class IntegrationStatus(BaseModel):
    wazuh: IntegrationState
    uyuni: IntegrationState
    ansible: IntegrationState
    stack: list[StackComponentState] = Field(default_factory=list)


class StackConfiguration(BaseModel):
    wazuh_manager_address: str = Field(max_length=253)
    wazuh_manager_agent_port: int = Field(ge=1, le=65535)
    wazuh_manager_enrollment_port: int = Field(ge=1, le=65535)
    wazuh_api_url: str = Field(max_length=1024)
    wazuh_indexer_url: str = Field(max_length=1024)
    wazuh_dashboard_url: str = Field(max_length=1024)


class StackConfigurationUpdate(StackConfiguration):
    @field_validator(
        "wazuh_manager_address",
        "wazuh_api_url",
        "wazuh_indexer_url",
        "wazuh_dashboard_url",
    )
    @classmethod
    def _trim_config_values(cls, value: str) -> str:
        return value.strip()

    @field_validator(
        "wazuh_api_url",
        "wazuh_indexer_url",
        "wazuh_dashboard_url",
    )
    @classmethod
    def _validate_endpoint(cls, value: str) -> str:
        if not value:
            return value
        try:
            parsed = urlsplit(value)
            _ = parsed.port
        except ValueError as exc:
            raise ValueError("invalid endpoint URL") from exc
        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError(
                "endpoint URL must use HTTP(S) and contain no credentials, "
                "query, or fragment"
            )
        return value.rstrip("/")

    @field_validator("wazuh_manager_address")
    @classmethod
    def _validate_manager_address(cls, value: str) -> str:
        if not value:
            return value
        if any(character.isspace() for character in value) or any(
            character in value for character in "/@?#"
        ):
            raise ValueError("manager address must be a hostname or IP address")
        try:
            ipaddress.ip_address(value.strip("[]"))
        except ValueError:
            if not re.fullmatch(
                r"(?=.{1,253}$)(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)(?:\.(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?))*",
                value,
            ):
                raise ValueError(
                    "manager address must be a hostname or IP address"
                ) from None
        return value


class AuditOut(ORMModel):
    id: int
    actor_username: str | None = None
    action: str
    target_type: str
    target_id: str | None = None
    data: dict
    ip_address: str | None = None
    created_at: datetime


class SessionOut(BaseModel):
    authenticated: bool
    user: UserOut
    csrf_token: str | None = None


class Paginated(BaseModel):
    items: list
    total: int
    limit: int
    offset: int


class OpenSCAPProfileOut(BaseModel):
    name: str
    archive: str
    source_url: str
    sha256: str
    profile_id: str
    size_bytes: int
    updated_at: datetime | None = None


class OpenSCAPProfileRefreshIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    profiles: list[
        Literal["cis_ubuntu.xml", "cis_rhel.xml"]
    ] = Field(default_factory=list, min_length=1, max_length=2)


class NativeToolSecretOut(BaseModel):
    key: str
    configured: bool
    updated_at: datetime | None = None


class NativeToolSecretState(BaseModel):
    secrets: list[NativeToolSecretOut]


class NativeToolSecretUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    secrets: dict[
        Literal["ubuntu_pro_token", "canonical_livepatch_token"], str | None
    ] = Field(min_length=1)
