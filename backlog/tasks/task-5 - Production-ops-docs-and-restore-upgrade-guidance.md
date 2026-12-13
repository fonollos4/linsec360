---
id: TASK-5
title: Production ops docs and restore/upgrade guidance
status: To Do
assignee: []
created_date: '2026-12-13T08:40:29Z'
labels:
  - sprint-1
  - module:ops
dependencies: []
priority: medium
ordinal: 5000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Document production operations: TLS/secrets model, backup/restore procedure and restore drill steps, upgrade path, and kernel livepatch decision (no KernelCare; native klp/canonical-livepatch/kpatch). Ensure docs match actual scripts/compose.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 docs include a clear backup/restore and restore-drill procedure matching config/scripts
- [ ] #2 docs include upgrade path and rollback notes for the compose stack
- [ ] #3 TLS/secrets handling is documented (env-generated secrets, cert generation/rotation) with no secrets in git
- [ ] #4 KernelCare exclusion and native livepatch alternatives are documented (D-001)
<!-- AC:END -->
