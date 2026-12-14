---
id: TASK-18
title: 'Wazuh regression check: agent sync, alert ingestion and alert views still work'
status: To Do
assignee: []
created_date: '2026-12-14T10:00:37Z'
labels:
  - sprint-1
  - module:security
milestone: m-0
dependencies: []
priority: medium
ordinal: 13000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the 14 Dec user request: Wazuh works today, confirm nothing breaks. Run a regression check of the Wazuh integration (agent inventory sync, alert ingestion, acknowledgement, host-correlated detail) and record evidence. PRD refs: FR-501, FR-503, D-003. Module: security.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Wazuh agent inventory sync returns the expected agents for the configured environment.
- [ ] #2 Alert ingestion, storage and acknowledgement work end to end (API and UI).
- [ ] #3 Alert detail is still correlated to its host and no arbitrary command execution is exposed (FR-503).
- [ ] #4 No Wazuh-related error appears in backend logs during the check.
- [ ] #5 Evidence (API responses, screenshots, log excerpts) is recorded in the task.
<!-- AC:END -->
