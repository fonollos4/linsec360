---
id: TASK-12
title: >-
  livepatch-check ingest: send null exposure_days, best-effort report with retry
  and visible warning
status: Done
assignee: []
created_date: '2026-12-14T10:00:07Z'
updated_date: '2026-12-14T10:29:56Z'
labels:
  - sprint-1
  - module:automation
milestone: m-0
dependencies: []
priority: high
ordinal: 7000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the 14 Dec user request: a livepatch-check.yml run on host Debian (environment production, job d2cf93af) failed at task "Send the live-patch state to LinSec360"; the uri POST uses no_log so the error is hidden, and the debug task showed exposure_days: "" while the API schema expects int|null. Fix the payload, make the report step best-effort with retry and a visible warning, coerce invalid values on the API side, and cover it with tests. PRD refs: FR-402, FR-202, NFR-1, NFR-2, NFR-3. Module: automation. DEPENDENCY: real-run validation requires the Debian host, which is not reachable from the dev machine; do not start the live validation until host access is provided.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 livepatch-check.yml sends exposure_days as null (or omits the field) when the kernel exposes no livepatch date; an empty string is never sent.
- [ ] #2 The uri POST is diagnosable: no_log is removed from the failing task or the error is surfaced in the job log.
- [ ] #3 The report step is best-effort: it retries with backoff (at least 3 attempts) and never fails the job; the job ends success with a visible warning in its result and logs.
- [ ] #4 The API ingest endpoint coerces "" and other invalid exposure_days values to null instead of returning 422; tests cover "", "12", 12 and null.
- [ ] #5 A regression test reproduces job d2cf93af (empty exposure_days) and passes after the fix.
- [ ] #6 The operator sees the warning in the UI (job detail) and can tell that livepatch evidence was not recorded.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Root cause: Jinja rendered the null exposure_days as "" in the uri JSON body, so LivepatchIn (int | None) returned 422. Fix: livepatch-check.yml builds a typed payload dict (set_fact) where exposure_days is null unless a number; the uri task keeps no_log: true (bearer token must not leak), registers livepatch_ingest, retries 3 times (delay 5, until 200/201), failed_when: false, and a warning debug task reports status/msg when evidence was not recorded. LivepatchIn coerces ""/invalid exposure_days to null ("12" -> 12, 12 -> 12). Tests: playbook structure + payload rendering regression in test_automation_structure.py, schema and API regression in test_integration_layers.py; full backend suite 214 passed.
<!-- SECTION:NOTES:END -->
