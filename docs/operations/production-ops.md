# Production operations: upgrade, rollback, TLS, secrets

Source of truth: `docker-compose.v2.yml`, `config/scripts/deploy-stack.sh`, `config/scripts/generate-linsec-tls.sh`, `config/scripts/init-wazuh-env.py`, `config/scripts/render-wazuh-config.py`, `config/scripts/sync-wazuh-users.py`, `.env.example`.

## Deploy / redeploy
```bash
./config/scripts/deploy-stack.sh production          # HTTPS UI :8444, API :8080
./config/scripts/deploy-stack.sh development         # HTTP UI :8081, API :8082
./config/scripts/deploy-stack.sh production --force-recreate
./config/scripts/deploy-stack.sh production --no-build --server-ip <IP>
```
The script is idempotent: creates env file from `.env.example` if missing, generates missing secrets/certs, renders private Wazuh config, starts the compose project, syncs Wazuh users, and waits for IP-based health endpoints. It binds published ports to `0.0.0.0` and sets `LINSEC_WAZUH_MANAGER_ADDRESS` to the detected server IP.

Production vs development use distinct compose projects, env files, ports, networks, volumes, and generated cert/config (`.env`/`linsec360`/172.30.0.0/16 vs `.env.development`/`linsec360-dev`/172.31.0.0/16) so they can run in parallel.

## Upgrade path (compose stack)
1. **Back up first** (see [backup-restore.md](backup-restore.md)) and confirm archive checksum.
2. Pull the desired revision/image tags: `git pull` (or checkout a release tag) on the deployment host.
3. Review `.env.example` for new variables; add them to your `.env`/`.env.development` (never commit secrets). Keep `LINSEC_BOOTSTRAP_ADMIN_PASSWORD` only for first bootstrap.
4. Redeploy: `./config/scripts/deploy-stack.sh production` (rebuilds) or `--no-build` only when images are already built for the target revision. Use `--force-recreate` when config changed.
5. Migrations run on API start (Alembic). Confirm: `curl -sf http://<IP>:8080/health` and `.../ready`, login, and a read-only smoke (hosts list, KPI overview).
6. For Wazuh cert/config changes, follow the script output; do not rerun the indexer cert generator when `config/wazuh/indexer_ssl_certs/root-ca.pem` already exists.

## Rollback
- **App/config rollback:** redeploy the previous known-good git revision/tag and run `./config/scripts/deploy-stack.sh production --force-recreate`.
- **Data rollback:** restore the pre-upgrade backup with `config/scripts/restore.sh <archive> --yes` (see restore drill). Use this when a migration/data change is incompatible.
- **Trigger rollback** on: health/ready failing, migration errors, login/RBAC broken, or data corruption. Always keep the pre-upgrade backup until verification passes.

## TLS and certificates
- LinSec UI TLS cert/key are generated for the server IP/hostname by the deploy flow (`config/scripts/generate-linsec-tls.sh`) when missing; old certs are rotated aside with a timestamp suffix when SANs change.
- Wazuh indexer certificates are generated once (when `config/wazuh/indexer_ssl_certs/root-ca.pem` is absent) via `generate-indexer-certs.yml`; **do not rerun after certs exist**.
- Production TLS termination is currently nginx with generated/self-signed certs unless replaced by corporate/ACME certs (see PRD OQ-003). If replacing, mount/provide the cert+key and update nginx config; document rotation owner.

## Secrets model
- Secrets live in `.env` / `.env.development` (gitignored, mode 600). Never commit real secrets; only `.env.example` is tracked.
- `init-wazuh-env.py` generates missing secrets; deploy script preserves existing secrets. `LINSEC_INGEST_API_TOKEN` plaintext is needed by Ansible ingestion (only hash stored in DB) — back it up securely.
- `LINSEC_BOOTSTRAP_ADMIN_PASSWORD` is used only when DB has no users; changing it later does not reset an existing admin.
- Rotation: generate/replace the secret in the env file, redeploy/recreate affected services, and re-sync Wazuh users when Wazuh credentials change (`config/scripts/sync-wazuh-users.py`). For the ingest token, reprovision the new value to Ansible/runtime env.
- Production secret-manager integration (Vault/SOPS/external) is an open decision (PRD OQ-004); current supported model is env files with restricted permissions.

## Kernel livepatch (D-001)
- **KernelCare is excluded** (paid). Supported native path: `klp` (`/sys/kernel/livepatch`) with `canonical-livepatch`/`kpatch` fallbacks (see `taskengine/playbooks/livepatch-check.yml`, `taskengine/roles/patching_option2`).
- Ubuntu: `canonical-livepatch` (Ubuntu Pro / free tier <=5 machines per PRD OQ-001). RHEL/Rocky/Alma: `kpatch`. Debian: no official livepatch equivalent — kernel updates + planned reboot. Reboots remain manual.
- Never recommend KernelCare in docs or automation.
