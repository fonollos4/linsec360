---
id: TASK-7
title: Health/readiness/metrics consistency and tests
status: Done
assignee: []
created_date: '2026-12-14T09:50:42Z'
updated_date: '2026-12-15T12:32:15Z'
labels:
  - sprint-1
  - module:platform
milestone: m-0
dependencies: []
priority: high
ordinal: 2000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
As an operator I want consistent health, readiness and metrics endpoints so that deployments can be monitored and orchestrated safely. Verify and fix the health, readiness and Prometheus metrics endpoints and cover them with tests. PRD refs: FR-702, NFR-3. Module: platform.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Health endpoint reports process liveness with 200 when the API is up, independent of external dependencies.
- [x] #2 Readiness endpoint checks PostgreSQL and Redis and returns a non-200 status when a dependency is unreachable.
- [x] #3 Metrics endpoint serves Prometheus text format and exposes at least HTTP request counters and job/queue gauges.
- [x] #4 Tests cover the health 200 path, the readiness 200 and non-200 paths, and the metrics content type.
- [x] #5 Any inconsistency found between endpoints and the PRD is fixed and covered by a regression test.
<!-- AC:END -->
