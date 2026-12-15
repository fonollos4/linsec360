---
id: TASK-14
title: Validate all playbooks on Debian and record an evidence matrix
status: Blocked
assignee: []
created_date: '2026-12-14T10:00:09Z'
updated_date: '2026-12-15T13:42:48Z'
labels:
  - sprint-1
  - module:automation
milestone: m-0
dependencies: []
priority: high
ordinal: 9000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the 14 Dec user request: each playbook must be validated on the Debian host. Run a syntax check and a real run for connectivity, hardening, compliance-verify, openscap-scan, openscap-remediate, patch-security, patch-verify, wazuh-agent, verify, site and livepatch-check, and record the outcome per playbook. PRD refs: FR-201, NFR-2, D-005. Module: automation. DEPENDENCY: requires the Debian host, which is not reachable from the dev machine; blocked on host access.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Every listed playbook passes ansible-playbook --syntax-check.
- [ ] #2 Every listed playbook is run for real against the Debian host and the outcome (success/failure, duration, key output) is recorded.
- [ ] #3 An evidence matrix (playbook, environment, job ID, log link, result) is committed under docs/ and linked from the task.
- [ ] #4 Each failure is linked to its fix story or to a newly filed story, with the failing task and error.
- [ ] #5 Runs always use a generated inventory and a mandatory --limit (D-005).
<!-- AC:END -->

## Comments

<!-- COMMENTS:BEGIN -->
author: scrum
created: 2026-12-15T13:42:48Z

---

Blocked: real-host validation needs SSH access to the Debian host 192.168.10.116; port 22 is open but the SSH key is not authorized (Permission denied publickey,password) as of 2026-12-15.

---
<!-- COMMENTS:END -->
