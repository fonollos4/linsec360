---
id: TASK-23
title: Log swallowed integration errors
status: To Do
assignee: []
created_date: '2026-12-14T11:26:42Z'
labels:
  - module:platform
dependencies: []
ordinal: 18000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the TASK-16 review: errors are silently swallowed in backend/api/hosts.py:479-480 (Wazuh errors in host posture), backend/api/playbooks.py:46-50 (OSError, warning only) and backend/db.py:120-127 (database_is_ready catches every exception without logging). Log each swallowed exception with context, keep the fallback behavior, and add tests.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each listed except block logs the exception with logger.warning or logger.exception and enough context (operation, host or path).
- [ ] #2 Fallback behavior is unchanged for callers (e.g. database_is_ready still returns False).
- [ ] #3 Tests cover the failure paths and assert the log record.
<!-- AC:END -->
