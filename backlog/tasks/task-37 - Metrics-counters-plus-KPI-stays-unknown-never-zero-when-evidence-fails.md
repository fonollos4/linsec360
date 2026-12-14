---
id: TASK-37
title: Metrics counters plus KPI stays unknown (never zero) when evidence fails
status: To Do
assignee: []
created_date: '2026-12-14T12:01:20Z'
labels:
  - module:platform
dependencies: []
ordinal: 32000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From ADR-001 (surfacing): add the counter linsec_evidence_ingest_failures_total{step,reason} and a count of deployments with warnings, and make sure a failed evidence step leaves the KPI unknown/stale, never zero (D-004). Each warning is audited. PRD refs: NFR-3, D-004, FR-601, FR-603. Module: platform.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The metrics endpoint exposes linsec_evidence_ingest_failures_total with step and reason labels and a gauge or counter of deployments with warnings.
- [ ] #2 When evidence ingest fails, the affected KPI is reported as unknown (or 503), never 0 (test, D-004).
- [ ] #3 Each evidence warning produces an audit log entry (NFR-3).
<!-- AC:END -->
