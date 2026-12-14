---
id: TASK-24
title: Derive the SSH directory from settings
status: To Do
assignee: []
created_date: '2026-12-14T11:26:43Z'
labels:
  - module:platform
dependencies: []
ordinal: 19000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the TASK-16 review: backend/services/ssh_service.py:22-23 _ssh_dir() duplicates the configured default key directory, and test_connection (:273-285) accepts and ignores known_hosts_entry. Derive the directory from settings and remove the dead parameter or use it.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 _ssh_dir() reads the configured key directory from settings instead of hardcoding a duplicate default.
- [ ] #2 No behavior change for existing SSH flows; SSH tests pass.
- [ ] #3 The unused known_hosts_entry parameter is either used or removed.
<!-- AC:END -->
