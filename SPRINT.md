# SPRINT

## Current sprint
- Sprint: 1 — Finish v1: harden, verify, document
- Goal: Close remaining security/ops/quality gaps, confirm core workflows end-to-end on the Debian host, and keep the project reviewed and maintainable.
- Status: In progress
- Branch: dev

## Progress
| Sprint | Goal | Status | Done/Total | Blocked | Notes |
|---|---|---|---:|---:|---|
| 1 | Finish v1: harden, verify, document | Done | 9/14 | 5 | TASK-6..19 closed: 5 blocked on real-host/live proof (TASK-10 AC5, 13, 14, 15, 18); Debian 192.168.10.116 reachable but SSH key not authorized |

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
- 2026-12-14: Backlog rebuilt on request (rebuild): TASK-1..5 archived (history kept in backlog/archive), Sprint 1 regenerated as TASK-6..11, milestone "Sprint 1" created. Coverage review added TASK-11 (FR-100..600 verification) and extra ACs on TASK-6.
- 2026-12-14: New user request (full project review, best UI/Ansible, validate every playbook on the Debian host, OpenSCAP failing, patching must work, Wazuh working). Added TASK-12..19 to Sprint 1.
- 2026-12-14: TASK-12 Done: livepatch-check ingest no longer fails the job (typed null exposure_days, no_log kept, 3 retries, warning task, API coercion of "" -> null); 214 tests passed. QA rejected once (token leak without no_log), fixed.
  Remaining: TASK-13..19 (real-host validation depends on SSH access to 192.168.10.116).
- 2026-12-14: TASK-13 code Done (OpenSCAP parsing/ingest hardening, 226 tests) but Blocked: AC2/AC6 need a real scan on Debian.
- 2026-12-14: TASK-16 Done: project review (P0 0, P1 7, P2 16). 3 P1 fixed (host-key helper, schema validators, inventory write); 240 tests. Follow-ups TASK-21..33 created (P2 + 4 needs-decision P1 items).
- 2026-12-14: TASK-17 Done (UI a11y/responsive/refresh polish; QA rejected once on terminal Escape + search label, fixed). TASK-19 Done (ADR-001 auto-recovery policy; follow-ups TASK-34..38). TASK-18 Blocked: local Wazuh regression check green (240 tests) but live cluster proof unavailable.
- 2026-12-14/15: TASK-6 Done (README/INDEX alignment, RELEASE_PLAN TASK-6..11, CI verified, host-lookup mypy fix). TASK-11 Done (E2E 19 FR IDs: 16 PASS, 3 FAIL, 0 BLOCKED; FR-602 filed as TASK-20). TASK-7 Done (HTTP request counters by route template + queue gauges, /metrics survives Redis down, 11 health tests, suite 246).
- 2026-12-15: TASK-8 Done (anonymous-access walk over all 86 /api/v1 ops + WS terminal, auditor/operator role matrix, detect-secrets baseline in CI, .env untracked; suite 251).
- 2026-12-15: TASK-9 Done (restart survival: startup recovery requeues queued deployments, orphan cleanup uses started_at and never reaps queued, thread/RQ dedupe; 27 deployment tests, suite 257). Follow-up noted: enqueue is check-then-act - use unique=True + DuplicateJobError if the API ever runs multi-replica.
- 2026-12-15: TASK-10 Blocked on AC5 (deployment-script idempotency needs a staging host/operator window: a full deploy-stack.sh re-run rewrites .env/certs and mutates live Wazuh users). AC1-4 done: executed restore drill (25 tables, identical row counts, restore 0.50 s, RTO ~2 s, reproduced by QA), OQ-003/004/005 documented, upgrade/rollback path confirmed.
- 2026-12-15 Sprint 1 review (Finish v1: harden, verify, document): 9 Done, 5 Blocked / 14 stories (TASK-6..19).
  - Done: TASK-6 baseline docs/CI; TASK-7 metrics counters + queue gauges; TASK-8 route-auth walk, role matrix, secret scan; TASK-9 restart recovery + orphan cleanup; TASK-11 E2E verification (16 PASS / 3 FAIL / 0 BLOCKED); TASK-12 livepatch ingest; TASK-16 project review; TASK-17 UI polish; TASK-19 recovery-policy ADR.
  - Blocked: TASK-10 AC5 (deployment idempotency needs a staging host or operator window), TASK-13 (OpenSCAP proof on Debian), TASK-14/TASK-15 (SSH key not authorized on 192.168.10.116), TASK-18 (live Wazuh cluster proof).
  - Notable decisions: Redis readiness checked only when configured; detect-secrets baseline in CI; deterministic RQ job id + has_deployment dedupe (atomic unique enqueue deferred if API goes multi-replica).
  - Quality gates: 257 tests passed, ruff and mypy clean. Live verification still finds FR-301 (OpenSCAP on Debian), FR-402 (livepatch ingest, code fixed) and FR-602 (KPI retention) failing.
  - Follow-ups in backlog: TASK-20 (KPI retention, needs-decision) and TASK-21..38 from the project review and ADR-001 (P2 + 4 needs-decision items).
