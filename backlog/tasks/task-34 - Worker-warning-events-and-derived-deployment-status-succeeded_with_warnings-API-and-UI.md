---
id: TASK-34
title: >-
  Worker warning events and derived deployment status succeeded_with_warnings
  (API and UI)
status: To Do
assignee: []
created_date: '2026-12-14T12:01:17Z'
labels:
  - module:automation
dependencies: []
ordinal: 29000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From ADR-001 (layer 2): turn evidence warnings into structured DeploymentEvent(level="warning") records (host, step, status) and keep the persisted terminal status succeeded. The API and UI derive a display state succeeded_with_warnings; no new persisted enum value (FR-202 filters, SSE and tests stay stable). A real deployment failure is never downgraded to a warning. PRD refs: FR-202, NFR-3. Module: automation.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The worker records a DeploymentEvent(level="warning") with host, step and status for each evidence warning.
- [ ] #2 The API exposes warnings in the deployment payload (events or a warnings field) and the UI shows a succeeded_with_warnings badge and the warning list on the deployment detail.
- [ ] #3 The persisted status stays succeeded for a successful run, and a failed run is never displayed as succeeded_with_warnings (tests cover both).
<!-- AC:END -->
