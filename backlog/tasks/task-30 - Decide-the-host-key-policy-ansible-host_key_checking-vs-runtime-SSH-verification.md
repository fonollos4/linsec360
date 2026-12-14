---
id: TASK-30
title: >-
  Decide the host-key policy: ansible host_key_checking vs runtime SSH
  verification
status: To Do
assignee: []
created_date: '2026-12-14T11:27:21Z'
labels:
  - module:platform
  - needs-decision
dependencies: []
ordinal: 25000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the TASK-16 review: taskengine/ansible.cfg:10 sets host_key_checking=True while runtime forces it off (deployment_worker.py:315-320, ssh_service.py:166-172, terminal.py:44-48). Choose one policy (managed known_hosts, first-use, or always verify) and document it. Needs a user/architecture decision.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The contradiction is documented with the three runtime call sites.
- [ ] #2 A single policy is chosen and recorded (ADR or decision note) with its operational impact.
- [ ] #3 Config and runtime behavior are aligned with the chosen policy.
<!-- AC:END -->
