---
id: TASK-13
title: >-
  Fix OpenSCAP scan failure (openscap-scan.yml and ingest endpoint), validated
  on Debian
status: To Do
assignee: []
created_date: '2026-12-14T10:00:08Z'
labels:
  - sprint-1
  - module:security
milestone: m-0
dependencies: []
priority: high
ordinal: 8000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the 14 Dec user request: the OpenSCAP scan keeps failing and needs review. Diagnose the failure in openscap-scan.yml and in the ingest endpoint, fix it, and validate a real scan on the Debian host. PRD refs: FR-301, FR-302, NFR-1, NFR-2. Module: security. DEPENDENCY: real validation requires the Debian host, which is not reachable from the dev machine; blocked on host access.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The root cause of the OpenSCAP scan failure is documented (failing task, error message, affected file or endpoint).
- [ ] #2 openscap-scan.yml runs on Debian with a selected CIS profile from config/openscap/profiles/ and produces a result report without failing.
- [ ] #3 Scan results are ingested and persisted: per-rule findings and aggregate score are visible in history and host drill-down (FR-302).
- [ ] #4 The ingest endpoint accepts the expected report formats and rejects malformed input with a clear 4xx error, never a silent 500.
- [ ] #5 Regression tests reproduce the fixed failure path and pass.
- [ ] #6 Evidence of a successful real scan on the Debian host (job ID, log excerpt, findings count) is attached to the task.
<!-- AC:END -->
