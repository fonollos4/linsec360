# SPRINT

## Current sprint
- Sprint: 1 — Finish v1: harden, verify, document
- Goal: Close remaining security/ops/quality gaps and confirm core workflows end-to-end so the project is releasable.
- Status: In progress
- Branch: dev

## Progress
| Sprint | Goal | Status | Done/Total | Notes |
|---|---|---|---:|---|
| 1 | Finish v1: harden, verify, document | Done | 5/5 | All stories done |

## Stories (Sprint 1)
| ID | Title | Status | Owner | Notes |
|---|---|---|---|---|
| TASK-1 | Project baseline docs and tracking setup | Done | @scrum | README/INDEX linked; secrets not tracked |
| TASK-2 | Health/readiness/metrics consistency and tests | Done | @dev | Single health router; /ready checks DB+Redis(RQ); tests 178 pass |
| TASK-3 | Security hardening pass | Done | @dev | CSRF/logout hardened; input validation; extra_vars override blocked; 11 tests |
| TASK-4 | Deployment and workflow verification | Done | @dev | allowlist/--limit/cancel-retry/SSE/pagination/concurrency verified; orphan/enqueue fixes; 200 tests |
| TASK-5 | Production ops docs (backup/restore/upgrade/TLS/secrets) | Done | @scrum | ops docs added (backup/restore/upgrade/TLS/secrets/D-001) |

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
