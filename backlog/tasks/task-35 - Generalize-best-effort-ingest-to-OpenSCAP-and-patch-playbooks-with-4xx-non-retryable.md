---
id: TASK-35
title: >-
  Generalize best-effort ingest to OpenSCAP and patch playbooks with 4xx
  non-retryable
status: To Do
assignee: []
created_date: '2026-12-14T12:01:18Z'
labels:
  - module:automation
dependencies: []
ordinal: 30000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From ADR-001 (layer 1): apply the TASK-12 pattern to the OpenSCAP scan/verify/remediate and patch result ingest tasks: typed payload, bounded retry (3 attempts, backoff) only for retryable errors (timeout, 429, 502/503/504), no retry for permanent 4xx (400/401/403/404/409/422), failed_when: false plus a visible warning, skip ingest in check mode, sanitized diagnostic instead of a hidden no_log error. PRD refs: FR-202, FR-301, FR-403, NFR-2, NFR-3. Module: automation.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Every listed ingest task is best-effort, emits a sanitized WARNING line (host, step, HTTP status, short reason) and never fails the job.
- [ ] #2 Retries happen only for retryable errors; a 4xx response is not retried (verified by a test or a mocked run).
- [ ] #3 No ingest runs in check mode and the payload never contains an empty string or 0 for unknown numbers (D-004).
<!-- AC:END -->
