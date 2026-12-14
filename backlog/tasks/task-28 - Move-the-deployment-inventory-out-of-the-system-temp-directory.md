---
id: TASK-28
title: Move the deployment inventory out of the system temp directory
status: To Do
assignee: []
created_date: '2026-12-14T11:27:01Z'
labels:
  - module:platform
dependencies: []
ordinal: 23000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the TASK-16 review: backend/workers/deployment_worker.py:253 writes the deployment inventory to the system temp directory. Write it to a configured private directory (settings) with restrictive permissions and clean it up after the job.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The deployment inventory is written under a configured directory, not the system temp dir.
- [ ] #2 The file is created with restrictive permissions (0600) and removed after the job.
- [ ] #3 Deployment tests pass and cover the new path.
<!-- AC:END -->
