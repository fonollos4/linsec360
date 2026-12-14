---
id: TASK-32
title: Decide whether to adopt the repositories/validators layer from AGENTS.md
status: To Do
assignee: []
created_date: '2026-12-14T11:27:23Z'
labels:
  - module:platform
  - needs-decision
dependencies: []
ordinal: 27000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the TASK-16 review: there is no repositories/ or validators/ layer; routes query the DB directly (backend/api/operations.py, tokens.py) and backend/api/hosts.py:108-323 carries domain logic. Decide whether to adopt the layering for v1 or defer it. Needs a user/architecture decision.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The current coupling is summarized with concrete examples (files and line ranges).
- [ ] #2 Adopt or defer is decided and recorded with rationale and scope.
- [ ] #3 If adopted, follow-up stories are created for the migration; if deferred, AGENTS.md or the decision log records why.
<!-- AC:END -->
