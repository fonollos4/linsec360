---
id: TASK-13
title: >-
  Fix OpenSCAP scan failure (openscap-scan.yml and ingest endpoint), validated
  on Debian
status: Blocked
assignee: []
created_date: '2026-12-14T10:00:08Z'
updated_date: '2026-12-14T11:07:43Z'
labels:
  - sprint-1
  - module:security
milestone: m-0
dependencies: []
priority: high
ordinal: 8000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the 14 Dec user request: the OpenSCAP scan keeps failing and needs review. Diagnose the failure in openscap-scan.yml and in the ingest endpoint, fix it, and validate a real scan on the Debian host. PRD refs: FR-301, FR-302, NFR-1, NFR-2. Module: security. DEPENDENCY: real validation requires the Debian host, which is not reachable from the dev machine; blocked on host access.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The root cause of the OpenSCAP scan failure is documented (failing task, error message, affected file or endpoint).
- [ ] #2 openscap-scan.yml runs on Debian with a selected CIS profile from config/openscap/profiles/ and produces a result report without failing.
- [ ] #3 Scan results are ingested and persisted: per-rule findings and aggregate score are visible in history and host drill-down (FR-302).
- [ ] #4 The ingest endpoint accepts the expected report formats and rejects malformed input with a clear 4xx error, never a silent 500.
- [ ] #5 Regression tests reproduce the fixed failure path and pass.
- [ ] #6 Evidence of a successful real scan on the Debian host (job ID, log excerpt, findings count) is attached to the task.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Diagnosis (no live run: SSH to 192.168.10.116 is not authorized with the project key yet).
Confirmed by running a real oscap 1.3.9 evaluation of the bundled cis_ubuntu.xml (XCCDF and ARF output):
- oscap reports `notselected` for every rule outside the profile; the parser mapped it to `unknown` (241/639 findings on a real scan).
- The parser took the profile from TestResult@id instead of the `<profile idref>` child. The UI feeds that value back as `openscap_profile` to the scan playbook, which treated it as a data stream filename ("Profile ... was not found on the controller").
- Nested SSG `<description>` text was truncated to its first word ("The").
- When nothing is scored oscap writes `<score>0.0</score>`; it was stored as 0% compliance instead of an unknown score.
- Well-formed but non-SCAP XML was accepted with 201, and the 25 MB ARF cap was below the bundled RHEL data stream (~29 MB).
- `openscap_profile` meant a filename in openscap-scan.yml but an XCCDF id in openscap-remediate.yml / compliance-verify.yml; the UI passes the stored value to all three, so remediation ran `--profile cis_ubuntu.xml` (oscap rc=1).

Fixes:
- backend/services/oscap_service.py: profile from `<profile idref>`, `notselected` -> `not_selected`, full itertext for descriptions, str encoded before parsing (no ValueError 500), non-SCAP XML rejected with 400, metadata clipped to column sizes, unknown score when nothing is scored, ARF limit raised to 64 MB.
- taskengine/playbooks/openscap-scan.yml: `openscap_profile` accepts a file or an id, the id is checked against the data stream with a clear message, and the profile id is ingested.
- taskengine/playbooks/openscap-remediate.yml, compliance-verify.yml and roles/hardening_openscap: oscap uses the resolved `openscap_profile_id`.

Tests: backend/tests/test_openscap_ingest.py (regression tests for the parser and ingest) plus updated structure tests. `pytest backend/tests -q` green; `ansible-playbook --syntax-check` green for the three playbooks.

Live run on Debian 192.168.10.116 (after authorizing the project key and registering the host):
cd taskengine && ansible-playbook -i inventories/production/hosts.yml playbooks/openscap-scan.yml --limit 192.168.10.116 -e openscap_profile=cis_ubuntu.xml -e openscap_ingest_url=http://<api-host>:8000 -e openscap_api_token=$LINSEC_INGEST_API_TOKEN -vv
Then inspect /var/tmp/linsec-openscap/192.168.10.116-arf.xml and GET /api/v1/compliance/scans?host_name=<host>.

AC6 (real scan evidence) remains open until SSH access is granted.

Code accepted by QA (226 tests). AC2/AC6 pending real-host validation: SSH access to Debian 192.168.10.116 is not authorized with the project key.
<!-- SECTION:NOTES:END -->
