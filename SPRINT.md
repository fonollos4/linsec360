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
