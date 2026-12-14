---
id: TASK-15
title: >-
  Patch workflow end-to-end on Debian (patch-security, patch-verify, patching
  UI)
status: To Do
assignee: []
created_date: '2026-12-14T10:00:10Z'
labels:
  - sprint-1
  - module:automation
milestone: m-0
dependencies: []
priority: high
ordinal: 10000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the 14 Dec user request: patching must work too. Validate and fix the full patch workflow on the Debian host: patch-security, patch-verify and the patching UI (preview, execution, history, reboot-required). PRD refs: FR-401, FR-403, FR-404, D-002, NFR-2. Module: automation. DEPENDENCY: requires the Debian host, which is not reachable from the dev machine; blocked on host access.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 patch-security runs on Debian, applies pending security updates and does not force a reboot (FR-401).
- [ ] #2 patch-verify confirms the post-patch state, reports pending updates and exposes reboot-required (FR-403).
- [ ] #3 The patching UI shows preview, execution status, result and reboot-required for the host, and refreshes when the job reaches a terminal status.
- [ ] #4 Patch history is recorded and visible per host.
- [ ] #5 Before/after package evidence (job ID, logs, package list) is attached to the task.
- [ ] #6 Defects found in the workflow are fixed with tests.
<!-- AC:END -->
