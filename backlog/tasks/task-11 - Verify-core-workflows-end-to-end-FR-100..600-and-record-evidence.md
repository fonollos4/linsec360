---
id: TASK-11
title: Verify core workflows end-to-end (FR-100..600) and record evidence
status: In Progress
assignee: []
created_date: '2026-12-14T09:54:39Z'
updated_date: '2026-12-14T10:24:10Z'
labels:
  - sprint-1
  - module:platform
milestone: m-0
dependencies: []
priority: high
ordinal: 6000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
As a product owner I want every core v1 workflow verified end to end so that Sprint 1 can confirm the project is releasable. Exercise hosts, compliance, patching/livepatch, detection and supervision against their PRD requirements using the existing test suites and a running stack, and record evidence per requirement. FR-200 verification stays in TASK-9. PRD refs: FR-101..104, FR-301..304, FR-401..404, FR-501..504, FR-601..603, D-001..D-004. Module: platform (cross-cutting verification).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Hosts workflow (FR-101..104) verified end to end: CRUD with validation, bulk import preview, SSH test/distro detection, per-host posture; pass/fail recorded per requirement.
- [ ] #2 Compliance workflow (FR-301..304) verified: OpenSCAP scan/remediate/verify with a CIS profile, persisted findings and score, history/drill-down, drift check mode, CSV/JSON/HTML export.
- [ ] #3 Patching and livepatch workflow (FR-401..404) verified: preview/execute/verify, reboot-required visibility, native livepatch state (D-001, D-002), CVE view sourced from the Wazuh Indexer.
- [ ] #4 Detection workflow (FR-501..504) verified: agent inventory sync, alert ingestion/ack, allowlisted active response with confirmation and audit trail (D-003), host correlation, MTTD/MTTR from stored records.
- [ ] #5 Supervision workflow (FR-601..603) verified: overview KPIs from real sources with unknown/503 instead of zero when a source is down (D-004), KPI history/trends, audit log of operator actions.
- [ ] #6 Existing automated tests for these modules pass; each failure is fixed with a regression test or filed as a separate Blocked bug story with evidence.
- [ ] #7 A verification report maps each FR ID to its evidence (test, API call or screenshot) with a pass/fail verdict.
<!-- AC:END -->
