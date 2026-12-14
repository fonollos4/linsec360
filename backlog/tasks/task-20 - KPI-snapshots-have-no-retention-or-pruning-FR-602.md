---
id: TASK-20
title: KPI snapshots have no retention or pruning (FR-602)
status: Blocked
assignee: []
created_date: '2026-12-14T10:37:07Z'
labels:
  - module:platform
  - needs-decision
dependencies: []
priority: high
ordinal: 15000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Verification TASK-11 found that kpi_snapshots grows unbounded (2864 rows, 16 metrics, 2026-11-09 to 2026-11-25): backend/config.py only defines deployment_retention_days, and no KPI retention setting or pruning job exists, while FR-602 requires KPI history stored with retention settings. The retention duration is a product decision (needs-decision). Evidence: backend/api/kpis.py, backend/services/kpi_service.py, grep -rn 'retention|prune' backend/ (deployment only).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A configurable KPI snapshot retention (setting in backend/config.py, documented default) exists and old snapshots are pruned.
- [ ] #2 A test covers pruning: snapshots older than the retention window are deleted, newer ones kept.
- [ ] #3 The retention setting is documented (docs/operations or PRD decisions log) once the duration is decided.
<!-- AC:END -->
