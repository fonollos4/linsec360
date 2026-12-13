# SPRINT

## Current sprint
- Sprint: 1 — Finish v1: harden, verify, document
- Goal: Close remaining security/ops/quality gaps and confirm core workflows end-to-end so the project is releasable.
- Status: In progress
- Branch: dev

## Progress
| Sprint | Goal | Status | Done/Total | Notes |
|---|---|---|---:|---|
| 1 | Finish v1: harden, verify, document | In progress | 1/5 | TASK-1 done |

## Stories (Sprint 1)
| ID | Title | Status | Owner | Notes |
|---|---|---|---|---|
| TASK-1 | Project baseline docs and tracking setup | Done | @scrum | README/INDEX linked; secrets not tracked |
| TASK-2 | Health/readiness/metrics consistency and tests | To Do | @dev |  |
| TASK-3 | Security hardening pass | To Do | @dev |  |
| TASK-4 | Deployment and workflow verification | To Do | @dev |  |
| TASK-5 | Production ops docs (backup/restore/upgrade/TLS/secrets) | To Do | @dev |  |

## Key decisions
- D-001: KernelCare excluded; native livepatch only (klp/canonical-livepatch/kpatch).
- D-002: Uyuni/Salt retired; native patching path.
- D-003: Wazuh is SIEM/analytics; no OpenUBA.
- D-004: No synthetic KPIs.
- D-006: Work on `dev`, never push to `main`.

## History
- 2026-12-13: Project scanned. PRD/RELEASE_PLAN/SPRINT created. Backlog initialized. Sprint 1 planned.
