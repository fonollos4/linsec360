# LinSec360 — Release Plan

## Release goal (v1)
Deliver a production-operable LinSec360 v1: secure, auditable Linux fleet orchestration with real KPIs, allowlisted Ansible automation, Wazuh detection, OpenSCAP compliance, and native patching/livepatch — deployable via the provided compose stack.

## Sprint 1 — "Finish v1: harden, verify, document"
**Goal:** Close remaining security/ops/quality gaps and confirm core workflows end-to-end so the project is releasable.

**Scope (PRD refs):** FR-701/702/703/704/705, NFR-1..5, D-001..D-006, plus verification of FR-100..FR-600.

| Story | Module | Summary |
|---|---|---|
| TASK-6 | platform | Project baseline: PRD/RELEASE_PLAN/SPRINT/backlog and README/INDEX alignment |
| TASK-7 | platform | Health/readiness/metrics consistency and tests |
| TASK-8 | security | Security hardening pass: auth, RBAC, CSRF, validation, secret hygiene |
| TASK-9 | automation | Deployment and workflow verification: queue, cancel, retry, SSE, logs, limits |
| TASK-10 | ops | Production ops: backup/restore drill, upgrade path, TLS/secrets model docs |
| TASK-11 | platform | Verify core workflows end-to-end (FR-100..600) and record evidence |

## Out of scope (defer)
- New feature surfaces beyond existing workflows (HA cluster, new integrations).
- KernelCare/Uyuni/OpenUBA (excluded by decisions).
- Large frontend rewrite (only targeted fixes if required by a story).
