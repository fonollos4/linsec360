---
id: TASK-25
title: Remove the dormant Uyuni integration
status: To Do
assignee: []
created_date: '2026-12-14T11:26:44Z'
labels:
  - module:platform
dependencies: []
ordinal: 20000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the TASK-16 review: a dormant Uyuni integration is still wired in backend/config.py:111-120 and backend/api/patching.py:130-169. Uyuni is retired per D-002; remove the config, routes and client code, and update tests/docs.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 No Uyuni configuration, route or client remains in backend/ (grep is clean).
- [ ] #2 Patching endpoints and tests still pass without the Uyuni code.
- [ ] #3 Docs or references that mention Uyuni as active are updated (D-002).
<!-- AC:END -->
