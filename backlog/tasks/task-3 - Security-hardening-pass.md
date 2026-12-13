---
id: TASK-3
title: Security hardening pass
status: To Do
assignee: []
created_date: '2026-12-13T08:40:20Z'
labels:
  - sprint-1
  - module:security
dependencies: []
priority: high
ordinal: 3000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Review and fix security-critical paths: auth/RBAC/CSRF coverage on mutating endpoints, input validation (hosts/playbooks/deployments), no secret leakage in logs/responses, rate limiting present on login, allowlisted playbook/inventory handling. Fix findings and add tests.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Mutating API endpoints require auth + appropriate role and CSRF where applicable
- [ ] #2 Host/playbook/deployment inputs are validated; invalid input returns 4xx not 500
- [ ] #3 No secrets/tokens/passwords leaked in API responses or logs
- [ ] #4 Tests cover at least one authz denial and one invalid-input case for touched endpoints
<!-- AC:END -->
