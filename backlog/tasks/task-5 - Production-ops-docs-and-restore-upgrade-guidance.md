---
id: TASK-5
title: Production ops docs and restore/upgrade guidance
status: To Do
assignee: []
created_date: '2026-12-13T08:40:29Z'
updated_date: '2026-12-13T08:50:01Z'
labels:
  - sprint-1
  - module:ops
dependencies: []
priority: medium
ordinal: 5000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Document production operations to match actual scripts/compose: backup/restore + restore-drill procedure, upgrade/rollback path for docker-compose.v2.yml stack, TLS/secrets model, and native livepatch decision (D-001, no KernelCare). Focus on docs accuracy against config/scripts; no new infra. (Refs: FR-501, FR-705, NFR-4, NFR-5, D-001)
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 docs/operations includes a backup/restore doc with restore-drill steps that match config/scripts/backup.sh and config/scripts/restore.sh (inputs, outputs, checksums/retention, safety notes)
- [ ] #2 docs/operations includes upgrade/rollback guidance for the docker-compose.v2.yml stack (image/tag bump, migrate, restart, rollback/restore triggers) consistent with deploy-stack.sh
- [ ] #3 TLS/secrets handling is documented: .env/.env.example model, generated secrets/certs (generate-linsec-tls.sh/init-wazuh-env.py), rotation notes, and explicit 'no secrets in git' rule
- [ ] #4 KernelCare exclusion and supported native livepatch alternatives (klp, canonical-livepatch, kpatch) are documented with D-001 reference; no KernelCare recommendation
- [ ] #5 docs/INDEX.md links the new ops docs
<!-- AC:END -->
