---
id: TASK-2
title: Health readiness and metrics consistency
status: To Do
assignee: []
created_date: '2026-12-13T08:40:20Z'
labels:
  - sprint-1
  - module:platform
dependencies: []
priority: high
ordinal: 2000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Ensure health/readiness/metrics endpoints are consistent and tested. /health returns service health, /ready checks DB/Redis readiness as appropriate, /metrics exposes Prometheus metrics. Resolve any duplication between main.py health and api/health router without breaking existing clients.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 /health endpoint returns 200 with expected payload
- [ ] #2 /ready endpoint reflects dependency readiness (db/redis) and returns non-200 when not ready
- [ ] #3 /metrics endpoint is exposed and documented
- [ ] #4 Automated tests cover health and readiness behavior
<!-- AC:END -->
