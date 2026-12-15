---
id: TASK-8
title: 'Security hardening pass: auth, RBAC, CSRF, validation, secret hygiene'
status: Done
assignee: []
created_date: '2026-12-14T09:50:49Z'
updated_date: '2026-12-15T13:06:26Z'
labels:
  - sprint-1
  - module:security
milestone: m-0
dependencies: []
priority: high
ordinal: 3000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
As a security operator I want the API hardened so that only authenticated and authorized users can act and no secrets leak. Audit and fix authentication (session cookie + bearer token), RBAC (admin/operator/auditor), CSRF, login rate limiting, hashed API tokens, input validation and secret hygiene, with tests. PRD refs: FR-701, FR-703, NFR-1. Module: security.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Every /api/v1 route enforces authentication; anonymous access is denied except explicitly public endpoints.
- [x] #2 RBAC is enforced: auditor cannot write and operator cannot perform admin-only actions, covered by per-role tests.
- [x] #3 CSRF protection is enforced on state-changing session-cookie requests and verified by a test.
- [x] #4 Login rate limiting blocks repeated failed attempts after the configured threshold (test).
- [x] #5 API tokens are stored hashed only; no plaintext token is persisted or logged.
- [x] #6 Invalid payloads (host fields, playbook names) are rejected with 4xx and machine-readable errors.
- [x] #7 A secret scan of the repository finds no hardcoded credentials and .env is not tracked.
<!-- AC:END -->
