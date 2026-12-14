---
id: TASK-10
title: 'Production ops: backup/restore drill, upgrade path, TLS/secrets model docs'
status: To Do
assignee: []
created_date: '2026-12-14T09:51:08Z'
labels:
  - sprint-1
  - module:ops
milestone: m-0
dependencies: []
priority: medium
ordinal: 5000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
As a platform admin I want documented and rehearsed production operations so that LinSec360 v1 can be backed up, restored, upgraded and secured with confidence. Run a backup/restore drill, document the upgrade path and the TLS/secrets model, and verify deploy script idempotency. PRD refs: FR-704, FR-703, FR-705, NFR-2. Module: ops. Open questions OQ-003, OQ-004 and OQ-005 remain open: document the current model and the decisions needed, do not decide them in this story.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Backup script produces an archive with checksums; retention policy is documented and enforced.
- [ ] #2 A restore drill is executed on a fresh environment and documented with exact commands, expected output and observed restore time (RTO).
- [ ] #3 Upgrade path from the current version to v1 is documented with pre-checks, steps and rollback.
- [ ] #4 TLS and secrets model is documented: current nginx self-signed certificates, env-file secrets, and the open decisions OQ-003, OQ-004 and OQ-005.
- [ ] #5 Re-running the deployment script on the same environment is idempotent (no duplicate resources or failures).
<!-- AC:END -->
