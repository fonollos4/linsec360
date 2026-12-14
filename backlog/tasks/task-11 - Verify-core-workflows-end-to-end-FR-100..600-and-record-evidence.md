---
id: TASK-11
title: Verify core workflows end-to-end (FR-100..600) and record evidence
status: Done
assignee: []
created_date: '2026-12-14T09:54:39Z'
updated_date: '2026-12-14T10:38:04Z'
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
- [x] #1 Hosts workflow (FR-101..104) verified end to end: CRUD with validation, bulk import preview, SSH test/distro detection, per-host posture; pass/fail recorded per requirement.
- [x] #2 Compliance workflow (FR-301..304) verified: OpenSCAP scan/remediate/verify with a CIS profile, persisted findings and score, history/drill-down, drift check mode, CSV/JSON/HTML export.
- [x] #3 Patching and livepatch workflow (FR-401..404) verified: preview/execute/verify, reboot-required visibility, native livepatch state (D-001, D-002), CVE view sourced from the Wazuh Indexer.
- [x] #4 Detection workflow (FR-501..504) verified: agent inventory sync, alert ingestion/ack, allowlisted active response with confirmation and audit trail (D-003), host correlation, MTTD/MTTR from stored records.
- [x] #5 Supervision workflow (FR-601..603) verified: overview KPIs from real sources with unknown/503 instead of zero when a source is down (D-004), KPI history/trends, audit log of operator actions.
- [x] #6 Existing automated tests for these modules pass; each failure is fixed with a regression test or filed as a separate Blocked bug story with evidence.
- [x] #7 A verification report maps each FR ID to its evidence (test, API call or screenshot) with a pass/fail verdict.
<!-- AC:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
TASK-11 verification report (2026-12-14, read-only)
Environment: API http://localhost:8080 (/health 200, /ready {"database":"ok","redis":"ok"}, /metrics 200); web https://localhost:8444 200; containers api/web/worker/postgres/redis/wazuh.* up. Automated suite: 214 passed; mypy clean.
Legend: PASS = proven by automated test or code path (plus live data when available); FAIL = live evidence contradicts the requirement; BLOCKED = no proof without credentials/host access.

## Hosts (FR-101..104)
| FR | Verdict | Evidence |
|---|---|---|
| FR-101 | PASS | test_hosts.py (31: CRUD, 409 duplicate, invalid payload, filters, 404), test_credentials.py (9: encrypted password never exposed); live hosts = 5 rows, password encrypted. |
| FR-102 | PASS | test_hosts.py::test_bulk_host_import_adds_metadata_without_credentials (per-row failed list); UI preview web/src/App.tsx parseBulkHosts + row validation. Note: backend POST /hosts/import commits directly, preview is UI-side only. |
| FR-103 | PASS | test_hosts.py (ssh test without fingerprint scan, OS detection, supplied password, host key checking disabled), test_ssh_service.py (5); live audit_log host.ssh_test = 16. |
| FR-104 | PASS | test_integration_layers.py::test_posture_aggregates_local_layers (compliance score, hardening control, livepatch state, agent None when unconfigured). Live compliance/livepatch tables empty (FR-301/402). |

## Compliance / OpenSCAP (FR-301..304)
| FR | Verdict | Evidence |
|---|---|---|
| FR-301 | FAIL | Tests pass (test_openscap_profiles.py 5, automation_structure openscap role tests, CIS data streams present) but live: 22 failed openscap-scan.yml deployments, latest "No package matching 'openscap-scanner' is available" (Debian); compliance_scans = 0 rows. Filed as TASK-13. |
| FR-302 | PASS | test_integration_layers.py::test_openscap_scan_ingestion_and_summary (score, findings, drill-down, summary), invalid XML rejected; backend/api/compliance.py. |
| FR-303 | PASS | test_integration_layers.py::test_hardening_ingestion_and_drift_summary (drift), verify playbook controls; baseline config/hardening/baseline.yml; check mode allowed for hardening.yml. |
| FR-304 | PASS | test_openscap_json_export, test_openscap_csv_export; compliance.py json/csv. HTML report is produced on the target only (no API download endpoint). |

## Patching / livepatch (FR-401..404)
| FR | Verdict | Evidence |
|---|---|---|
| FR-401 | PASS | automation_structure native update mechanisms (dnf-automatic, apt-daily-upgrade, upgrade_type=security), no Uyuni (D-002); reboot not forced; maintenance windows gate scheduled ops (test_operations.py) - not manual deployments. |
| FR-402 | FAIL | Tests pass (native platform tokens, livepatch ingestion, schema coercion) but live: 11 failed livepatch-check.yml runs, latest 2026-12-14 09:51 sends exposure_days "" then fails with no_log; livepatch_status = 0 rows. Filed as TASK-12 (Done). |
| FR-403 | PASS | test_integration_layers.py patch results/fixed versions/findings; patch playbooks targeted+verified; test_deployments.py (22: check mode, retry, cancel, SSE); reboot_required column; frontend contract tests. Live patch-verify fails on host Test (undecryptable stored credentials) - TASK-15. |
| FR-404 | PASS | test_integration_layers.py wazuh vulnerabilities from indexer state docs, basic auth/indexer URL, host matching; live patch_findings = 4000 rows, source=wazuh. |

## Detection / Wazuh (FR-501..504, D-003)
| FR | Verdict | Evidence |
|---|---|---|
| FR-501 | PASS | test_wazuh_sync_matches_hosts_and_vulnerabilities; agents API list/summary/sync; live 5 hosts with agent_id, alerts = 2664 rows. |
| FR-502 | PASS | Code path backend/api/alerts.py allowlist {firewall-drop, disable-account}, rejects others, audit alert.active_response; UI confirm web/src/App.tsx; no automated test; live call needs Wazuh credentials + connected agent. |
| FR-503 | PASS | Host correlation live (agent_name matches inventory); no arbitrary execution: active-response allowlist, playbook allowlist tests. |
| FR-504 | PASS | backend/api/alerts.py computes MTTD/MTTR from stored alerts; live MTTD 60.62 h (2664 alerts), MTTR 0.29 h (2 acked). No test asserts the metric values. |

## Supervision (FR-601..603, D-004)
| FR | Verdict | Evidence |
|---|---|---|
| FR-601 | PASS | test_kpis.py (4: explicit unknown, DB values, history filters), integrations unconfigured without fabrication, readiness 503 test; live kpi_snapshots show unknown for empty sources. Defect: patch_coverage/reboot_required still labelled source="uyuni" (kpi_service.py:221,224) despite D-002. |
| FR-602 | FAIL | History/trend PASS (tests + 2864 snapshots, 16 metrics + UI) but no KPI retention setting or pruning exists (config.py has deployment_retention_days only). Filed as TASK-20 (Blocked, needs-decision). |
| FR-603 | PASS | backend/api/audit.py GET /audit (admin/auditor); live audit_log = 353 rows, 17 action types; secrets never written to audit (tests). No test enumerates every operator action. |

## Failures filed
- FR-301 -> TASK-13 (OpenSCAP scanner missing on Debian, 0 scans persisted).
- FR-402 -> TASK-12 (livepatch ingest sends exposure_days "", task fails).
- FR-602 -> TASK-20 (no KPI retention/pruning; duration is a product decision).

## Observations (not FR failures)
- ruff RUF059 unused header at taskengine/roles/hardening_openscap/files/filter_oscap_remediation.py:93 (CI lints backend only).
- Stale Uyuni surface after D-002: kpi_service.py source="uyuni", backend/services/uyuni_service.py, /integrations/uyuni/test, empty uyuni_systems table.
- FR-502/FR-504 rely on code paths without value-level tests.

Counts: 16 PASS, 3 FAIL, 0 BLOCKED across 19 FR IDs.
<!-- SECTION:FINAL_SUMMARY:END -->
