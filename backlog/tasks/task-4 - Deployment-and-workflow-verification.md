---
id: TASK-4
title: Deployment and workflow verification
status: To Do
assignee: []
created_date: '2026-12-13T08:40:29Z'
updated_date: '2026-12-13T08:49:50Z'
labels:
  - sprint-1
  - module:automation
dependencies: []
priority: high
ordinal: 4000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Verify and fix the core deployment workflow end-to-end: allowlisted playbooks, DB-generated inventory with --limit, queue status transitions, cancel/retry, SSE/log endpoints, pagination, and per-environment concurrency/orphan handling. Focus on confirming real behavior and closing any broken path found; do not redesign. (Refs: FR-301, FR-303, NFR-2, NFR-3)
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Deployment creation rejects unknown/disallowed playbooks and missing targets with 4xx; worker invokes Ansible with generated inventory and --limit for selected hosts/groups (covered by existing or added test)
- [ ] #2 Cancel and retry behave correctly: cancel is allowed only for cancellable states and yields terminal cancelled state; retry creates/queues a new run preserving targeting/check_mode/extra_vars; invalid transitions return 4xx
- [ ] #3 Deployment list/detail/logs endpoints handle empty results and terminal jobs safely; pagination/filter params return stable results (covered by tests)
- [ ] #4 SSE/log streaming endpoint returns expected stream/response for an existing deployment and a clear 404/empty behavior for missing/empty logs (verified by test or documented manual check)
- [ ] #5 Concurrency/orphan-handling path is exercised or code-reviewed with a documented outcome; backend test suite passes
<!-- AC:END -->
