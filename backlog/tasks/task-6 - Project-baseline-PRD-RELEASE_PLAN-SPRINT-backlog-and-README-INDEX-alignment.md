---
id: TASK-6
title: 'Project baseline: PRD/RELEASE_PLAN/SPRINT/backlog and README/INDEX alignment'
status: Done
assignee: []
created_date: '2026-12-14T09:50:35Z'
updated_date: '2026-12-14T10:17:27Z'
labels:
  - sprint-1
  - module:platform
milestone: m-0
dependencies: []
priority: high
ordinal: 1000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
As a platform admin I want the project documentation baseline aligned so that contributors and operators find a consistent, current set of docs for v1. Align README and docs/INDEX with the actual docs tree, make SPRINT.md reflect Sprint 1, and record branch/workflow notes (work on dev only, main protected, per D-006). PRD refs: FR-705, NFR-5, D-006. Module: platform.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 README and docs/INDEX list exactly the documents present under docs/ (no missing or stale entries).
- [x] #2 SPRINT.md reflects the current Sprint 1 goal and links to docs/RELEASE_PLAN.md.
- [x] #3 Branch/workflow notes state that work happens on dev and that main is protected (D-006).
- [x] #4 Every row of the Sprint 1 table in docs/RELEASE_PLAN.md has a matching backlog task.
- [x] #5 CI (.github/workflows/ci.yml) runs the automated test suite on push to dev (FR-705).
- [x] #6 Maintainability baseline check: no behavior is implemented twice (single source of truth), routes stay thin, and module boundaries match the documented layout (NFR-5).
- [x] #7 Active Sprint 1 backlog lists each story exactly once (no duplicate active tasks); the completed originals stay in backlog/archive/tasks/.
<!-- AC:END -->
