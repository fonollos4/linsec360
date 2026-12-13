# LinSec360 — Release Plan

## Release goal (v1)
Deliver a production-operable LinSec360 v1: secure, auditable Linux fleet orchestration with real KPIs, allowlisted Ansible automation, Wazuh detection, OpenSCAP compliance, and native patching/livepatch — deployable via the provided compose stack.

## Sprint 1 — "Finish v1: harden, verify, document"
**Goal:** Close remaining security/ops/quality gaps and confirm core workflows end-to-end so the project is releasable.

**Scope (PRD refs):** FR-701/702/703/704/705, NFR-1..5, D-001..D-006, plus verification of FR-100..FR-600.

| Story | Module | Summary |
|---|---|---|
| TASK-1 | platform | Project baseline: PRD/RELEASE_PLAN/SPRINT/backlog, README/INDEX alignment, branch/workflow notes |
| TASK-2 | platform | Health/readiness/metrics consistency and tests |
| TASK-3 | security | Security hardening pass (auth/RBAC/CSRF/validation/secret hygiene) with fixes + tests |
| TASK-4 | automation | Deployment & workflow verification (queue/cancel/retry/SSE/logs/limits) with fixes + tests |
| TASK-5 | ops | Production ops: backup/restore drill, upgrade path, TLS/secrets model docs |

## Out of scope (defer)
- New feature surfaces beyond existing workflows (HA cluster, new integrations).
- KernelCare/Uyuni/OpenUBA (excluded by decisions).
- Large frontend rewrite (only targeted fixes if required by a story).
