---
id: TASK-17
title: UI review and targeted polish of web/ (no rewrite, keep existing workflows)
status: To Do
assignee: []
created_date: '2026-12-14T10:00:36Z'
labels:
  - sprint-1
  - module:ui
milestone: m-0
dependencies: []
priority: medium
ordinal: 12000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the 14 Dec user request: UI review and targeted polish. Review every screen and flow of web/ (states, errors, responsiveness, accessibility basics) and apply targeted fixes only: no rewrite and no removed workflow. PRD refs: FR-204, NFR-4, NFR-5. Module: ui.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Every existing screen and flow is reviewed and findings are recorded (layout, loading/empty/error states, responsiveness, accessibility basics).
- [ ] #2 Only targeted fixes are applied: no rewrite and no existing workflow is removed.
- [ ] #3 Deployment and patching views refresh dependent data on terminal job status (FR-204).
- [ ] #4 SSE/polling stops when no job is active (NFR-4).
- [ ] #5 Lint and build pass and the existing frontend contract tests stay green.
<!-- AC:END -->
