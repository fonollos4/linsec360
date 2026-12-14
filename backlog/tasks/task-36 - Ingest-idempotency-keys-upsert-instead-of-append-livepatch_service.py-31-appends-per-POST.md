---
id: TASK-36
title: >-
  Ingest idempotency keys: upsert instead of append (livepatch_service.py:31
  appends per POST)
status: To Do
assignee: []
created_date: '2026-12-14T12:01:19Z'
labels:
  - module:platform
dependencies: []
ordinal: 31000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From ADR-001 (data integrity): livepatch ingest appends a row per POST, so a timeout-then-retry duplicates evidence. Make ingest idempotent with a natural key or idempotency key (deployment id + host + step + payload hash) and an upsert. Retry of 5xx/timeouts is allowed only once this is in place. Module: platform.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Posting the same evidence twice with the same idempotency key results in one stored row (test).
- [ ] #2 livepatch_service no longer appends a duplicate row per POST; the natural key or idempotency key is enforced (unique constraint or upsert).
- [ ] #3 A different payload or host still creates a separate evidence record.
<!-- AC:END -->
