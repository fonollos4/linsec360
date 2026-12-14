---
id: TASK-31
title: >-
  Decide the secrets model for setup_ssh_inventory.sh (no plaintext root
  passwords)
status: To Do
assignee: []
created_date: '2026-12-14T11:27:22Z'
labels:
  - module:platform
  - needs-decision
dependencies: []
ordinal: 26000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the TASK-16 review: config/scripts/setup_ssh_inventory.sh:417-419,626-629 writes root passwords in plaintext to /tmp and $HOME files. Decide the secrets model (vault, secret manager, env files with restricted permissions) before changing the script. Needs a user/architecture decision.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Current plaintext writes are documented (paths, permissions, lifetime).
- [ ] #2 A secrets model is chosen and recorded (e.g. SOPS/Vault/env file with 0600).
- [ ] #3 The script no longer writes plaintext root passwords once the model is agreed.
<!-- AC:END -->
