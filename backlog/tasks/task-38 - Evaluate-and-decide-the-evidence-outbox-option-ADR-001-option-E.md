---
id: TASK-38
title: Evaluate and decide the evidence outbox option (ADR-001 option E)
status: To Do
assignee: []
created_date: '2026-12-14T12:01:21Z'
labels:
  - module:platform
dependencies: []
ordinal: 33000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From ADR-001 (option E): evaluate a durable controller-side evidence outbox where the playbook writes evidence locally and a worker ingests it with retries independently of the deployment. Compare cost, complexity and robustness with the current two-layer policy, using observed failure rates, and record the decision (adopt, defer or reject). Module: platform.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The evaluation compares the outbox with the implemented two-layer policy on robustness, complexity, storage and failure modes.
- [ ] #2 Observed evidence-ingest failure data is used to justify the recommendation.
- [ ] #3 A decision (adopt/defer/reject) is recorded in ADR-001 or a new decision note, with follow-up stories if adopted.
<!-- AC:END -->
