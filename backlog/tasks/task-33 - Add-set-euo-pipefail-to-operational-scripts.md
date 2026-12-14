---
id: TASK-33
title: Add set -euo pipefail to operational scripts
status: To Do
assignee: []
created_date: '2026-12-14T11:27:24Z'
labels:
  - module:platform
dependencies: []
ordinal: 28000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the TASK-16 review: backup.sh, restore.sh, deploy.sh, deploy-stack.sh and setup_ssh_inventory.sh lack set -euo pipefail. Add it, fix the unquoted or unchecked commands it reveals, and test the failure behavior.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each listed script starts with set -euo pipefail.
- [ ] #2 Each script runs successfully in the normal path (backup, restore, deploy check, inventory setup dry run).
- [ ] #3 Failure behavior is verified (a failing command stops the script) and documented in the script or its docs.
<!-- AC:END -->
