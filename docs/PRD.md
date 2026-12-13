# LinSec360 — Product Requirements Document (PRD)

## 1. Context
LinSec360 is a Linux security orchestration platform for operating a fleet of Linux servers from a single console. It combines:
- a FastAPI backend (`backend/`) exposing `/api/v1/*`
- a React web UI (`web/`) served behind nginx
- PostgreSQL (state) and Redis/RQ (jobs)
- an Ansible task engine (`taskengine/`) for hardening, patching, OpenSCAP, Wazuh agent deployment and verification
- the Wazuh control plane (manager/indexer/dashboard) for detection, alerts and vulnerability state

Deployment is defined by `docker-compose.v2.yml` and orchestrated by `config/scripts/deploy-stack.sh`.

## 2. Problem statement
Linux fleet security operations (hardening, patching, compliance, detection/response) are fragmented across tools. Operators need one auditable workflow to onboard hosts, run allowlisted automation, review posture, and react to detections without relying on synthetic data or unsafe actions.

## 3. Goals (v1 "finished" product)
- G1. Provide a complete, trustworthy operator workflow: onboard hosts -> deploy/harden/scan/patch -> verify -> review posture and alerts.
- G2. Keep security guarantees: no hardcoded secrets, no synthetic KPIs, allowlisted actions only, human approval for critical actions, audited operations.
- G3. Be deployable and operable in production with documented, repeatable procedures (deploy, backup/restore, upgrade, TLS/secrets).
- G4. Reach maintainable quality: one source of truth per behavior, tests for critical paths, clear docs.

## 4. Non-goals (v1)
- KernelCare (paid) — explicitly excluded. Native live patching only (`klp` / `kpatch` / `canonical-livepatch`).
- Uyuni/Salt — retired, not deployed.
- OpenUBA — not deployed; behavioral analytics come from Wazuh.
- Multi-tenant SaaS, billing, or public internet exposure.
- Arbitrary command execution on hosts (only allowlisted playbooks/actions).

## 5. Personas
- **Security Operator**: onboards hosts, runs scans/remediation/patching, reviews compliance and alerts, acknowledges incidents.
- **Platform Admin**: configures integrations/secrets, manages users/roles, runs deploy/backup/restore/upgrade.
- **Auditor (read-only)**: reviews posture, history, evidence and audit log.

## 6. Functional requirements

### FR-100 Host management (module:hosts)
- FR-101: Create/list/update/delete hosts with validation (name, IPv4, environment, groups, ssh user/port, key ref). No secrets stored in clear text.
- FR-102: Bulk import (CSV/JSON/paste) with per-row validation preview before commit.
- FR-103: Test SSH connectivity and detect distribution via the service account.
- FR-104: Show unified per-host posture: last deployment, compliance score, patch/livepatch state, Wazuh agent/alerts summary.

### FR-200 Deployments & automation (module:automation)
- FR-201: Run only allowlisted playbooks from `taskengine/playbooks` with validated filenames; inventories generated from DB; `--limit` always applied.
- FR-202: Queue jobs (Redis/RQ) with status tracking (queued/running/success/failed/cancelled), logs, SSE streaming, cancel/retry.
- FR-203: Per-environment concurrency locks and orphan cleanup.
- FR-204: Deployment history paginated; UI refreshes dependent views on terminal status.
- FR-205: Check mode / preview available for remediation-capable playbooks; critical actions require explicit confirmation.

### FR-300 Compliance & hardening (module:compliance)
- FR-301: OpenSCAP scan/remediate/verify workflow with selectable CIS profile (Ubuntu/RHEL tailoring under `config/openscap/profiles/`).
- FR-302: Persist per-rule findings and aggregate score; expose history and host drill-down.
- FR-303: Hardening baseline and drift reporting (SSH/sysctl/auditd/PAM/SELinux/AppArmor) with check mode.
- FR-304: Export compliance results (CSV/JSON) and HTML reports.

### FR-400 Patching & livepatch (module:patching)
- FR-401: Native security updates via `dnf-automatic` (RHEL family) / `unattended-upgrades` (Debian family); no forced reboot during working hours.
- FR-402: Livepatch status via native `klp` with `canonical-livepatch`/`kpatch` fallbacks; expose state per host.
- FR-403: Patch preview, execution, post-patch verification and reboot-required visibility.
- FR-404: CVE/vulnerability view sourced from Wazuh Indexer (not the removed Manager vulnerability endpoint).

### FR-500 Detection & response (module:detection)
- FR-501: Wazuh agent inventory sync, alert ingestion/storage, acknowledgement.
- FR-502: Active response limited to allowlisted actions (e.g. firewall-drop, disable-account) with operator confirmation and audit trail.
- FR-503: Incident/alert detail correlated to host; no arbitrary command execution.
- FR-504: Mean time to detect/respond metrics derived from stored alert/response records.

### FR-600 Supervision & KPIs (module:supervision)
- FR-601: Overview KPIs (coverage, compliance, vulns, patch/livepatch, drift, deployments, alerts) computed from real sources; unknown when a source is unavailable (never synthetic zeros).
- FR-602: KPI history/snapshots stored with retention settings; trend charts over time.
- FR-603: Audit log for every operator action; immutable evidence of detection -> action -> verification.

### FR-700 Platform & operations (module:platform)
- FR-701: AuthN (session cookie + bearer token), RBAC (admin/operator/auditor), CSRF, login rate limiting, hashed API tokens.
- FR-702: Health/readiness endpoints; Prometheus metrics endpoint.
- FR-703: Secrets/config via environment (no secrets in code/git); TLS for production; least-privilege containers.
- FR-704: Backup/restore scripts with checksums and retention; documented restore drill and upgrade path.
- FR-705: CI runs tests; deployment scripts are idempotent.

## 7. Non-functional requirements
- NFR-1 Security: no hardcoded secrets, validated inputs, allowlisted file/playbook names, least privilege, no arbitrary remote exec.
- NFR-2 Reliability: idempotent deploy scripts, job state survives restarts, per-env locks, orphan cleanup.
- NFR-3 Observability: structured logs, health/ready/metrics, deployment logs and audit trail.
- NFR-4 Performance: paginated histories, SSE/polling only while jobs active.
- NFR-5 Maintainability: one source of truth per behavior, thin routes, tested critical logic, clear module boundaries.

## 8. Decisions (log)
- D-001 (2026-12-13): KernelCare is excluded (paid). Native live patching only: `klp` (`/sys/kernel/livepatch`) with `canonical-livepatch`/`kpatch` fallbacks. Reboots manual. (confirms roadmap)
- D-002 (2026-12-13): Uyuni/Salt retired; native distro patching is the supported path. (confirms roadmap)
- D-003 (2026-12-13): Wazuh is the detection/SIEM/analytics layer; no OpenUBA. (confirms roadmap)
- D-004 (2026-12-13): No synthetic KPIs; unknown sources reported as unknown/503, never as zero.
- D-005 (2026-12-13): All automation is allowlisted Ansible playbooks under `taskengine/`; inventories generated from DB; `--limit` mandatory.
- D-006 (2026-12-13): Work happens on `dev` branch; `main` is protected (no direct push).

## 9. Open questions
- OQ-001: Ubuntu Livepatch in production — rely on free tier (<=5 machines) or require an Ubuntu Pro token per environment? (impacts ops cost and provisioning)
- OQ-002: Target environments for v1 (how many hosts, which distros/versions mix) — needed to size concurrency, scan windows and support matrix.
- OQ-003: Production TLS termination model — nginx self-signed (current) vs corporate/ACME certificates? Who manages cert rotation?
- OQ-004: Secrets manager choice for production (env files only vs Vault/SOPS/external)? Current scripts generate .env secrets.
- OQ-005: Is a formal HA/DR target (RPO/RTO) required for v1, or is single-node + documented restore drill sufficient?

## 10. Acceptance (v1 done)
- All sprint stories Done with acceptance criteria verified by @qa.
- CI green (tests pass).
- Deploy script brings up production stack; health/ready green; no secrets in git.
- Core workflows (host onboard -> deploy -> scan -> patch -> alert review) demonstrable end-to-end on a test inventory.
