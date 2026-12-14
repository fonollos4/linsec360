---
id: TASK-21
title: Deduplicate Wazuh indexer config checks
status: To Do
assignee: []
created_date: '2026-12-14T11:26:40Z'
labels:
  - module:platform
dependencies: []
ordinal: 16000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the TASK-16 review: backend/services/wazuh_service.py:312-321 duplicates _require_indexer() (:184-193). Keep a single helper for the indexer configuration check and call it from both places.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 wazuh_service.py has a single indexer configuration check helper used by both call sites.
- [ ] #2 Behavior is unchanged (same errors and messages) and existing Wazuh tests pass.
- [ ] #3 No duplicated indexer config validation remains in wazuh_service.py.
<!-- AC:END -->
