---
id: TASK-1
title: Project baseline docs and tracking setup
status: To Do
assignee: []
created_date: '2026-12-13T08:40:09Z'
updated_date: '2026-12-13T08:46:33Z'
labels:
  - sprint-1
  - module:platform
dependencies: []
priority: high
ordinal: 1000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Baseline artifacts mostly exist (docs/PRD.md, docs/RELEASE_PLAN.md, SPRINT.md, backlog/tasks). Remaining gap: README.md and docs/INDEX.md do not reference PRD/RELEASE_PLAN/SPRINT; confirm no secrets are tracked. Confirms dev-branch workflow and no secrets tracked. (Refs: NFR-5, D-006)
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 docs/PRD.md exists and reflects current scope/decisions (D-001 KernelCare excluded, native livepatch; D-002 Uyuni retired; D-003 Wazuh SIEM)
- [ ] #2 docs/RELEASE_PLAN.md and SPRINT.md exist with Sprint 1 goal/scope defined
- [ ] #3 backlog/ initialized and TASK-1..TASK-5 exist with acceptance criteria and sprint-1 labels
- [ ] #4 README.md and docs/INDEX.md link to docs/PRD.md, docs/RELEASE_PLAN.md, and SPRINT.md
- [ ] #5 No real secrets tracked in git (.env/.env.* ignored, only .env.example tracked); git ls-files shows no secret material
<!-- AC:END -->
