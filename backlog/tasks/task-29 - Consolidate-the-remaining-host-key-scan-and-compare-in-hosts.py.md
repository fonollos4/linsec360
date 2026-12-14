---
id: TASK-29
title: Consolidate the remaining host-key scan and compare in hosts.py
status: To Do
assignee: []
created_date: '2026-12-14T11:27:02Z'
labels:
  - module:platform
dependencies: []
ordinal: 24000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the TASK-16 review: backend/api/hosts.py:501-512 still contains a host-key scan and compare that duplicates ssh_service.verify_host_key(). Replace it with the shared helper.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 hosts.py:501-512 calls ssh_service.verify_host_key() instead of a local scan/compare.
- [ ] #2 No other local host-key scan/compare remains in backend/api/hosts.py.
- [ ] #3 Host tests pass.
<!-- AC:END -->
