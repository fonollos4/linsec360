---
id: TASK-3
title: Security hardening pass
status: To Do
assignee: []
created_date: '2026-12-13T08:40:20Z'
updated_date: '2026-12-13T08:49:41Z'
labels:
  - sprint-1
  - module:security
dependencies: []
priority: high
ordinal: 3000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Perform a bounded security hardening pass on v1-critical paths (auth sessions/tokens, RBAC, CSRF, login rate limiting, host/playbook/deployment input validation, secret handling). Fix any confirmed finding and add regression tests. Do not add new security features beyond closing gaps. (Refs: FR-701, FR-702, NFR-1, NFR-5)
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Mutating /api/v1 endpoints enforce authentication + role checks; state-changing cookie-auth flows enforce CSRF; unauthenticated/unauthorized requests return 401/403 (covered by tests for at least one representative endpoint per resource area touched)
- [ ] #2 Login rate limiting is active and returns a clear 429/blocked response after threshold (existing behavior confirmed by test)
- [ ] #3 Host/playbook/deployment inputs reject invalid payloads with 4xx (no 500) including at least: invalid host field, disallowed/unknown playbook, invalid deployment target/extra-vars shape
- [ ] #4 No secrets/tokens/passwords are returned in API responses or logged in plaintext by touched code paths; .env/secrets not tracked (spot-check logs/responses in tests or code review notes)
- [ ] #5 Any security finding fixed by this story has a regression test; full backend test suite passes
<!-- AC:END -->
