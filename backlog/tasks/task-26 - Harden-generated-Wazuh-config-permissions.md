---
id: TASK-26
title: Harden generated Wazuh config permissions
status: To Do
assignee: []
created_date: '2026-12-14T11:26:59Z'
labels:
  - module:security
dependencies: []
ordinal: 21000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the TASK-16 review: config/scripts/render-wazuh-config.py:106 writes secret-bearing files with mode 0644 (mitigated only by the 0700 parent directory). Write them with mode 0600 and keep the parent directory restrictive.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Secret-bearing generated files are created with mode 0600 (verified by a test or by inspecting the output).
- [ ] #2 The parent directory stays 0700 and non-secret files are unchanged.
- [ ] #3 The render script still produces identical content.
<!-- AC:END -->
