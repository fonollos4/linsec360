---
id: TASK-4
title: Deployment and workflow verification
status: To Do
assignee: []
created_date: '2026-12-13T08:40:29Z'
labels:
  - sprint-1
  - module:automation
dependencies: []
priority: high
ordinal: 4000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Verify and harden the core deployment workflow: allowlisted playbooks, DB-generated inventories with --limit, queue status transitions, cancel/retry, SSE logs, pagination, per-environment concurrency/orphan handling. Fix any broken path found; keep tests green.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Deployment creation enforces allowlisted playbook and applies --limit to selected targets
- [ ] #2 Cancel/retry/status transitions behave correctly for queued/running/terminal jobs
- [ ] #3 Deployment logs/history endpoints are paginated and do not break empty/terminal cases
- [ ] #4 Existing and any added tests for deployments pass
<!-- AC:END -->
