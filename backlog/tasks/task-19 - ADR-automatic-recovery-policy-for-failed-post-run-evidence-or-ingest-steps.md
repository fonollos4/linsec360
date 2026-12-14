---
id: TASK-19
title: 'ADR: automatic recovery policy for failed post-run evidence or ingest steps'
status: Done
assignee: []
created_date: '2026-12-14T10:00:38Z'
updated_date: '2026-12-14T12:01:54Z'
labels:
  - sprint-1
  - module:platform
milestone: m-0
dependencies: []
priority: medium
ordinal: 14000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the 14 Dec user request: can the system correct this kind of case automatically? Write an ADR on what the platform should do when a post-run evidence/ingest step fails: retry with backoff, classify retryable vs permanent errors, make the step non-fatal, surface a visible warning. Base it on the livepatch-check incident (job d2cf93af). PRD refs: FR-202, NFR-2, NFR-3. Module: platform. This is a design decision for the architecture team; implementation starts only after the ADR is accepted.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Current failure paths are inventoried (ingest POST, evidence upload, log shipping) with how each fails today.
- [ ] #2 Options are compared with trade-offs: retry/backoff, error classification, best-effort vs fatal, operator warning.
- [ ] #3 An ADR is written under backlog/decisions/ with the chosen policy, rationale and consequences.
- [ ] #4 The policy covers the livepatch-check incident: a best-effort step never fails the job and always leaves a visible warning.
- [ ] #5 Implementation follow-up stories are created from the ADR.
<!-- AC:END -->
