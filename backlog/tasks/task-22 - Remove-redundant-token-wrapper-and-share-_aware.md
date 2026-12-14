---
id: TASK-22
title: Remove redundant token wrapper and share _aware
status: To Do
assignee: []
created_date: '2026-12-14T11:26:41Z'
labels:
  - module:platform
dependencies: []
ordinal: 17000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the TASK-16 review: backend/security.py:163-164 token_from_request is a redundant wrapper of _token_from_request, and backend/services/operations_service.py:21-22 duplicates _aware from security.py:36-41. Remove the wrapper and import the shared helper.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 token_from_request no longer duplicates _token_from_request (one implementation).
- [ ] #2 operations_service uses the shared _aware helper from security.py instead of a local copy.
- [ ] #3 Auth and operations tests pass.
<!-- AC:END -->
