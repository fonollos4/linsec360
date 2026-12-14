---
id: TASK-17
title: UI review and targeted polish of web/ (no rewrite, keep existing workflows)
status: Done
assignee: []
created_date: '2026-12-14T10:00:36Z'
updated_date: '2026-12-14T11:54:38Z'
labels:
  - sprint-1
  - module:ui
milestone: m-0
dependencies: []
priority: medium
ordinal: 12000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the 14 Dec user request: UI review and targeted polish. Review every screen and flow of web/ (states, errors, responsiveness, accessibility basics) and apply targeted fixes only: no rewrite and no removed workflow. PRD refs: FR-204, NFR-4, NFR-5. Module: ui.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Every existing screen and flow is reviewed and findings are recorded (layout, loading/empty/error states, responsiveness, accessibility basics).
- [ ] #2 Only targeted fixes are applied: no rewrite and no existing workflow is removed.
- [ ] #3 Deployment and patching views refresh dependent data on terminal job status (FR-204).
- [ ] #4 SSE/polling stops when no job is active (NFR-4).
- [ ] #5 Lint and build pass and the existing frontend contract tests stay green.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
UI review findings: undefined --border token; sidebar stayed expanded on narrow viewports; mobile search trigger hidden; no focus-visible styles; modal focus not trapped and initially on the close button; terminal drawer had no dialog semantics and Escape closed it from xterm; host filter selects unlabeled; segmented controls missing aria-pressed; no prefers-reduced-motion; copy typos (prerequisites, redémarrement); dependent views not refreshed on terminal deployment status. Fixes: web/src/App.tsx (modal and terminal drawer accessibility, Escape guard ignoring .terminal-surface focus, aria labels/pressed, responsive sidebar, skip link, terminal-status query invalidation, profile loading, French copy) and web/src/index.css (token fix, focus-visible, tabular-nums, mobile rules, reduced motion, wrapping). Verified at 390px with a mocked API: Overview, Hôtes, fiche hôte, Déploiements, détail déploiement, Playbooks, Conformité, Correctifs, Détection, Audit, Profil, Paramètres render with no horizontal overflow and no error alerts; Overview and Paramètres inspected visually. Checks: npm run lint, npm run build, pytest backend/tests/test_frontend_contract.py (16 passed). Remains unverified: dark theme (not implemented), real backend/DB data with loading and error states, terminal drawer over WebSocket, SSE, command palette and modals at 390px, form submissions, bulk host actions and authentication flows.
<!-- SECTION:NOTES:END -->
