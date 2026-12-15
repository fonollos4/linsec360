---
id: TASK-9
title: 'Deployment and workflow verification: queue, cancel, retry, SSE, logs, limits'
status: Done
assignee: []
created_date: '2026-12-14T09:50:56Z'
updated_date: '2026-12-15T13:30:43Z'
labels:
  - sprint-1
  - module:automation
milestone: m-0
dependencies: []
priority: high
ordinal: 4000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
As a security operator I want the deployment workflow verified end to end so that jobs are reliable, cancellable and observable. Exercise queueing, cancel, retry, SSE streaming, logs, per-environment locks, orphan cleanup, pagination and allowlisted playbooks with mandatory --limit, fixing defects with regression tests. PRD refs: FR-201, FR-202, FR-203, FR-204, FR-205, NFR-2, NFR-4, D-005. Module: automation.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A job goes through queued, running and a terminal status (success/failed/cancelled) with transitions covered by tests.
- [x] #2 Cancel and retry work from the API and are covered by tests.
- [x] #3 SSE streaming delivers deployment logs and stops after the terminal status.
- [x] #4 Two concurrent deployments on the same environment are serialized by the per-environment lock (test).
- [x] #5 Orphaned jobs are cleaned up and job state survives a worker restart.
- [x] #6 A playbook name outside the allowlist is rejected and generated Ansible commands always include --limit (D-005).
- [x] #7 Deployment history is paginated (limit/offset) and every defect found is fixed with a regression test.
<!-- AC:END -->
