---
id: TASK-16
title: >-
  Full project review: architecture and code quality of backend, taskengine and
  config with prioritized fixes
status: Done
assignee: []
created_date: '2026-12-14T10:00:35Z'
updated_date: '2026-12-14T11:27:37Z'
labels:
  - sprint-1
  - module:platform
milestone: m-0
dependencies: []
priority: medium
ordinal: 11000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the 14 Dec user request: full project review. Review backend/, taskengine/ and config/ for architecture and code quality against the documented layering (api, services, repositories, models, validators), produce a prioritized findings list, and fix the P0/P1 items with tests. PRD refs: NFR-5, NFR-1, NFR-2. Module: platform.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each directory is reviewed and findings are recorded with severity and file/line references.
- [ ] #2 Duplicate implementations of the same behavior are listed and consolidated (single source of truth, NFR-5).
- [ ] #3 A prioritized list (P0/P1/P2) is produced and reviewed.
- [ ] #4 P0/P1 findings are fixed with tests; P2 findings become follow-up stories.
- [ ] #5 The test suite and linters stay green after the fixes.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
## Review findings (14 Dec 2026)

Scope reviewed: `backend/`, `taskengine/`, `config/` (`web/` excluded, TASK-17).
Method: manual review against AGENTS.md layering rules + pytest/ruff/mypy baseline
(226 tests green, mypy clean, 6 pre-existing ruff errors in `config/scripts`).

### P0
None.

### P1 - fixed
- `backend/api/hosts.py:125-136,191-202,250-261` - fingerprint scan/compare duplicated 3x.
  Extracted `ssh_service.verify_host_key()` (single source of truth for the security check).
- `backend/schemas.py` - IPv4 validator duplicated x4 (:78,:161,:274,:294), single-line
  password x2 (:312,:325), SSH key reference x2 (:96,:151), identifier x2 (:71,:267).
  Drift in one copy would silently weaken validation. Replaced by shared module helpers.
- `backend/services/inventory_service.py:64-138` - host query + atomic private write
  duplicated between `write_inventory` and `write_deployment_inventory`. Consolidated
  into `_environment_hosts()` / `_write_inventory_file()`.

### P1 - open (needs a design decision)
- No `repositories/` or `validators/` layer: routes query the DB directly
  (`backend/api/operations.py`, `tokens.py`) and `backend/api/hosts.py:108-323` carries
  domain logic (fingerprint, credential, enrollment flows) instead of delegating.
- Contradictory host-key policy: `taskengine/ansible.cfg:10` sets `host_key_checking=True`
  while runtime forces it off (`deployment_worker.py:315-320`, `ssh_service.py:166-172`,
  `terminal.py:44-48`). Enabling it requires an operational decision (known_hosts).
- `config/scripts/setup_ssh_inventory.sh:417-419,626-629` writes root passwords in
  plaintext to `/tmp` and `$HOME` files. A vault/secret-manager flow is a design choice.
- `backup.sh`, `restore.sh`, `deploy.sh`, `deploy-stack.sh`, `setup_ssh_inventory.sh`
  lack `set -euo pipefail`; adding it can change failure behaviour and needs testing.

### P2 (follow-up stories)
- `backend/services/wazuh_service.py:312-321` duplicates `_require_indexer()` (:184-193).
- `backend/security.py:163-164` `token_from_request` is a redundant wrapper of `_token_from_request`.
- `backend/services/operations_service.py:21-22` `_aware` duplicates `security.py:36-41`.
- `backend/api/hosts.py:479-480` swallows Wazuh errors in host posture without logging.
- `backend/api/playbooks.py:46-50` `_materialize` swallows OSError (warning only).
- `backend/db.py:120-127` `database_is_ready` swallows every exception without logging.
- `backend/services/ssh_service.py:22-23` `_ssh_dir()` duplicates the configured default key
  dir; `test_connection` (:273-285) accepts and ignores `known_hosts_entry`.
- `backend/api/hosts.py` repeats local `from ..services import audit_service` (:283,:311,:425,:537,:615).
- Dormant Uyuni integration still wired (`backend/config.py:111-120`, `backend/api/patching.py:130-169`).
- `backend/services/openscap_profile_service.py:53` downloads over plain HTTP (sha256-pinned).
- `config/scripts/render-wazuh-config.py:106` writes secret-bearing files with mode 0644
  (mitigated by the 0700 parent directory).
- `taskengine/playbooks/ansible.cfg:2` `hash_behaviour=merge` is deprecated.
- `backend/workers/deployment_worker.py:253` writes deployment inventory to the system temp dir.
- `backend/api/terminal.py:68` broad `except Exception` around auth.
- Global mutable singletons (`backend/queue.py`, Wazuh/Uyuni clients) with test hooks.
- Vendored Wazuh role uses `curl ... | apt-key add -` (`roles/wazuh/ansible-wazuh-agent/tasks/Debian.yml:31`).

### Checks after fixes
- `pytest backend/tests -q`: 226 passed (full suite).
- `ruff check backend config/scripts`: clean (pre-existing config/scripts errors fixed).
- `mypy backend`: clean.

### Checks (final, corrected)
- `pytest backend/tests -q`: 240 passed (14 new tests).
- `ruff check backend config/scripts`: clean.
- `mypy backend`: clean.
<!-- SECTION:NOTES:END -->
