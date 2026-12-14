---
id: TASK-2
title: Health readiness and metrics consistency
status: Done
assignee: []
created_date: '2026-12-13T08:40:20Z'
updated_date: '2026-12-13T09:25:00Z'
labels:
  - sprint-1
  - module:platform
dependencies: []
priority: high
ordinal: 2000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Remove /health,/ready endpoint duplication (backend/api/health.py vs backend/main.py) and make health/readiness/metrics behavior consistent and documented. /ready currently checks DB only; confirm whether Redis readiness must be reported when queue backend is redis (RQ). Add tests for not-ready path. (Refs: FR-704, NFR-4)
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Single source of truth for /health and /ready (remove or wire unused backend/api/health.py; no divergent implementations)
- [ ] #2 /health returns 200 with status/service/version payload; /ready returns 200 when DB is reachable and 503 with a structured error/not_ready payload when DB is unavailable
- [ ] #3 /ready readiness scope is explicit: documents/checks DB dependency; if Redis/RQ is configured as queue backend, readiness behavior is documented (and checked or explicitly deferred with rationale in code/docs)
- [ ] #4 /metrics endpoint (Prometheus text) is documented in README or docs/INDEX/ops and covered by an automated test
- [ ] #5 Automated tests cover /health, /ready success, and /ready failure (DB unavailable) without breaking existing clients
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Single source of truth: backend/api/health.py router (health/ready/metrics) included by main.py; removed duplicate inline handlers. Readiness checks DB always; checks Redis (ping) only when LINSEC_REDIS_URL is set (RQ backend), with explicit rationale in code/doc. Added not-ready + metrics tests; documented in README and docs/operations/platform-health.md.
<!-- SECTION:NOTES:END -->
