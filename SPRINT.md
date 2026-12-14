# SPRINT

## Current sprint
- Sprint: 1 — Finish v1: harden, verify, document
- Goal: Close remaining security/ops/quality gaps and confirm core workflows end-to-end so the project is releasable ([release plan](docs/RELEASE_PLAN.md)).
- Status: In progress
- Branch: dev

## Progress
| Sprint | Goal | Status | Done/Total | Notes |
|---|---|---|---:|---|
| 1 | Finish v1: harden, verify, document | In progress | 1/6 | Refined story set TASK-6..11; originals TASK-1..5 archived Done |

## Stories (Sprint 1)
| ID | Title | Status | Owner | Notes |
|---|---|---|---|---|
| TASK-6 | Project baseline: docs alignment, CI, maintainability | Done | @dev | INDEX/README aligned; RELEASE_PLAN TASK-6..11; CI on push; mypy fix; 214 tests |
| TASK-7 | Health/readiness/metrics consistency and tests | To Do | @dev | Gaps: metrics counters, queue gauges, regression test |
| TASK-8 | Security hardening pass | To Do | @dev | Gaps: secret scan, role matrix tests |
| TASK-9 | Deployment and workflow verification | To Do | @dev | Gap: worker-restart state survival test |
| TASK-10 | Production ops docs + executed drill | To Do | @dev | Gaps: executed restore drill/RTO, OQ-005 |
| TASK-11 | Verify core workflows end-to-end (FR-100..600) | To Do | @qa | Evidence report per FR ID |

## Key decisions
- D-001: KernelCare excluded; native livepatch only (klp/canonical-livepatch/kpatch).
- D-002: Uyuni/Salt retired; native patching path.
- D-003: Wazuh is SIEM/analytics; no OpenUBA.
- D-004: No synthetic KPIs.
- D-006: Work on `dev`, never push to `main`.

## History
- 2026-12-13: Project scanned. PRD/RELEASE_PLAN/SPRINT created. Backlog initialized. Sprint 1 planned.
- 2026-12-13 Sprint 1 review (Finish v1: harden, verify, document): 5/5 stories Done (TASK-1..5). Blocked: none.
  - TASK-1: README/INDEX linked to PRD/RELEASE_PLAN/SPRINT; no secrets tracked.
  - TASK-2: single health router (/health,/ready,/metrics), /ready checks DB + Redis when RQ configured; 5 health tests, suite 178 passed.
  - TASK-3: logout CSRF enforced; deployment/extra_vars validation hardened; user extra_vars cannot override system/injected vars (regression test added after QA reject); 11 security tests, suite 200 passed.
  - TASK-4: deployment workflow verified (allowlist/--limit/cancel-retry/SSE/pagination/concurrency); orphan cleanup + enqueue-fail reset fixed; 22 deployment tests, suite 200 passed.
  - TASK-5: ops docs added (backup/restore drill, upgrade/rollback, TLS/secrets, D-001 livepatch no-KernelCare).
  Notable decisions: D-001 KernelCare excluded (native klp/canonical-livepatch/kpatch); Redis readiness is explicit (checked when RQ configured). Open: OQ-001..OQ-005 (product/ops).
