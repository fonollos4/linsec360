---
id: TASK-27
title: Replace the deprecated Ansible hash_behaviour=merge
status: To Do
assignee: []
created_date: '2026-12-14T11:27:00Z'
labels:
  - module:platform
dependencies: []
ordinal: 22000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the TASK-16 review: taskengine/playbooks/ansible.cfg:2 sets hash_behaviour=merge, which is deprecated. Replace it with explicit variable composition (merged defaults or vars files) so playbook behavior is unchanged.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 hash_behaviour is no longer set in any ansible.cfg.
- [ ] #2 Affected playbooks pass ansible-playbook --syntax-check and keep the same effective variables.
- [ ] #3 The merge behavior that was relied on is covered by explicit vars or a test.
<!-- AC:END -->
