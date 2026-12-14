---
id: TASK-18
title: 'Wazuh regression check: agent sync, alert ingestion and alert views still work'
status: Blocked
assignee: []
created_date: '2026-12-14T10:00:37Z'
updated_date: '2026-12-14T12:07:00Z'
labels:
  - sprint-1
  - module:security
milestone: m-0
dependencies: []
priority: medium
ordinal: 13000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the 14 Dec user request: Wazuh works today, confirm nothing breaks. Run a regression check of the Wazuh integration (agent inventory sync, alert ingestion, acknowledgement, host-correlated detail) and record evidence. PRD refs: FR-501, FR-503, D-003. Module: security.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Wazuh agent inventory sync returns the expected agents for the configured environment.
- [ ] #2 Alert ingestion, storage and acknowledgement work end to end (API and UI).
- [ ] #3 Alert detail is still correlated to its host and no arbitrary command execution is exposed (FR-503).
- [ ] #4 No Wazuh-related error appears in backend logs during the check.
- [ ] #5 Evidence (API responses, screenshots, log excerpts) is recorded in the task.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
### Regression check evidence (2026-12-14)

**No regression found; no code change made.**

Commands run and results:
- `python3 -m pytest -q` -> **240 passed**, 11 warnings, 85.66s (full suite).
- `python3 -m pytest backend/tests -k "wazuh or alert" -q` -> **13 passed**, 227 deselected.
- `python3 -m pytest backend/tests/test_integration_layers.py -q` -> **46 passed**.
- `python3 -m pytest backend/tests/test_deployment_scripts.py -q` -> **7 passed**.
- `ruff check backend config/scripts` -> All checks passed.
- `mypy backend` -> Success, no issues in 54 source files.

Static verification (no live Wazuh cluster available):
- 28/28 Wazuh-related YAML files parse (docker-compose.v2.yml, taskengine/roles/wazuh/**, taskengine/playbooks/wazuh-agent.yml, config/wazuh/**): OK.
- config/scripts/{init-wazuh-env,render-wazuh-config,sync-wazuh-users,update-env,livepatch_report}.py all compile (py_compile).
- Compose literal bind-mount sources exist (config/wazuh/api.yaml, cluster/wazuh_manager.conf, indexer/wazuh.indexer.yml, indexer_ssl_certs); generated/internal_users.yml present (gitignored, generated).
- Playbook role `ansible-wazuh-agent` resolves via roles_path `roles:roles/wazuh` (taskengine/playbooks/ansible.cfg); role dir taskengine/roles/wazuh/ansible-wazuh-agent exists.
- Agent sync path: /api/v1/agents, /api/v1/agents/sync, /api/v1/integrations/wazuh/sync -> wazuh_service.sync_agents/list_agents (host match by agent_id or name).
- Alert ingestion: /api/v1/alerts/sync -> wazuh_service.sync_alerts (Indexer search, idempotent upsert by alert_id); views: GET /alerts, /alerts/summary, POST /alerts/{id}/ack, POST /alerts/{id}/active-response.
- FR-503: active-response only allows `firewall-drop` / `disable-account` (backend allowlist + fixed arguments; frontend union type matches). Alert fields agent_id/agent_name keep host correlation; UI Detection page (/detection) uses api.alerts/alertSummary/acknowledgeAlert/activeResponse which all exist.
- Recent commits TASK-12/13/16/17 did not touch Wazuh code: `git log -- taskengine/roles/wazuh config/wazuh docker-compose.v2.yml backend/services/wazuh_service.py backend/api/{alerts,agents,integrations}.py` shows no entry after c389310. TASK-16 only refactored config/scripts (contextlib.suppress / import order, behaviour-equivalent) and backend/schemas.py validators.

Not verified (no live cluster/manager/indexer in this environment): real agent enrollment/keep-alive, live Indexer alert fetch, dashboard login, Wazuh manager/dashboard config runtime, and the compose stack actually starting. AC1-AC4 are therefore verified by code/tests/static checks only; AC5 (screenshots/API responses from a live stack) remains open.

Local regression check passed (240 tests, Wazuh subset 13 passed, no code change). AC5 (live cluster screenshots/API responses) cannot be verified here: no live Wazuh access.
<!-- SECTION:NOTES:END -->
