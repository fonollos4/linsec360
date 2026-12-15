# Backup, restore, and restore drill

Source of truth: `config/scripts/backup.sh` and `config/scripts/restore.sh`. Run commands from the repository root.

## What the backup contains
`config/scripts/backup.sh` creates a timestamped archive under `LINSEC_BACKUP_DIR` (default `/var/backups/linsec360`) named `linsec360-<UTC>.tar.gz` (mode `0600`, dir `0700`). It includes:
- application database: SQLite file or PostgreSQL custom dump (`pg_dump -Fc`), depending on `LINSEC_DATABASE_URL`
- `config/` (versioned configuration)
- `taskengine/` (inventories, playbooks, roles)
- optionally `/var/ossec` from the running `wazuh.manager` container (`--with-wazuh` / auto when running)

`.env` is **not** included by default (contains secrets). To include it explicitly: `LINSEC_BACKUP_INCLUDE_ENV=1` (store the archive on encrypted media/off-host).

## Run a backup
```bash
# auto (includes Wazuh only when wazuh.manager is running)
config/scripts/backup.sh

# explicit
config/scripts/backup.sh --with-wazuh
config/scripts/backup.sh --no-wazuh
```

Key env vars: `LINSEC_BACKUP_DIR`, `LINSEC_BACKUP_RETENTION_DAYS` (default 14, deletes older archives), `LINSEC_DATABASE_URL`, `LINSEC_BACKUP_INCLUDE_ENV`, `LINSEC_COMPOSE_FILE`.

The script verifies the archive (checksum manifest) and prunes archives older than retention.

## Restore
```bash
# destructive restore requires --yes; verifies archive before changes
config/scripts/restore.sh /var/backups/linsec360/linsec360-<TS>.tar.gz --yes

# options
config/scripts/restore.sh <archive> --yes --no-files        # DB only
config/scripts/restore.sh <archive> --yes --no-database    # config/taskengine only
config/scripts/restore.sh <archive> --yes --with-wazuh      # also restore Wazuh manager data (stops manager)
```

Safety behavior (per script): existing data is moved aside to timestamped `.pre-restore-*` paths before overwrite; archive is verified first. PostgreSQL restore requires `pg_restore` and credentials (`PGPASSWORD`/`.pgpass`). Wazuh restore requires the manager image available.

Key env vars: `LINSEC_RESTORE_DB_PATH`, `LINSEC_DATABASE_URL`, `LINSEC_RESTORE_NO_SAFETY_BACKUP=1` (skip automatic pre-restore backup — not recommended), `LINSEC_COMPOSE_FILE`.

## Executed restore drill (2026-12-15)

The database restore was actually executed and timed on a fresh scratch PostgreSQL instance. This is the drill record; RTO below is the observed wall-clock time, not an estimate.

**Context**
- Source: the running production project (`linsec360`), `linsec360-postgres-1` (`postgres:16-alpine`, PostgreSQL 16.15), database `linsec` owned by role `linsec` (see `docker-compose.v2.yml`). Local socket auth inside the container, so no password was read or used.
- Target: a throwaway `postgres:16-alpine` container (`linsec-drill-scratch`) started with a throwaway password (`drill-throwaway`, not a real secret). No `linsec360-*` container or volume was stopped, recreated or removed.
- Scope: application database only. Wazuh manager data (`/var/ossec`) and `config/`/`taskengine/` files were not part of this drill.

**Exact commands**
```bash
# 1. Dump the application database from the running container (no .env read)
docker exec -u postgres linsec360-postgres-1 \
  pg_dump -U linsec -d linsec -Fc -f /tmp/linsec-drill.dump
docker cp linsec360-postgres-1:/tmp/linsec-drill.dump ./linsec-drill.dump

# 2. Start a fresh scratch instance
docker run -d --name linsec-drill-scratch \
  -e POSTGRES_PASSWORD=drill-throwaway -e POSTGRES_USER=linsec -e POSTGRES_DB=linsec \
  postgres:16-alpine
until docker exec linsec-drill-scratch pg_isready -U linsec -d linsec; do sleep 0.5; done

# 3. Restore and time it
docker cp linsec-drill.dump linsec-drill-scratch:/tmp/linsec-drill.dump
time docker exec -u postgres linsec-drill-scratch \
  pg_restore -U linsec -d linsec --no-owner --exit-on-error /tmp/linsec-drill.dump

# 4. Verify (same query on source and target)
COUNT_QUERY="select 'users',count(*) from users
  union all select 'hosts',count(*) from hosts
  union all select 'playbooks',count(*) from playbooks
  union all select 'deployments',count(*) from deployments
  union all select 'deployment_events',count(*) from deployment_events
  union all select 'alerts',count(*) from alerts
  union all select 'audit_log',count(*) from audit_log
  union all select 'alembic_version',count(*) from alembic_version;"
docker exec -u postgres linsec360-postgres-1 psql -U linsec -d linsec -Atc "$COUNT_QUERY"
docker exec -u postgres linsec-drill-scratch psql -U linsec -d linsec -Atc "$COUNT_QUERY"

# 5. Clean up
docker rm -f linsec-drill-scratch
```

**Expected output**
- `pg_dump`/`pg_restore` print nothing on success; with `--exit-on-error` any SQL error makes `pg_restore` exit non-zero.
- The verification query must return the same rows on source and target, and the target must have the same 25 public tables.

**Observed result**

| Table | Source | Restored |
|---|---|---|
| users | 2 | 2 |
| hosts | 5 | 5 |
| playbooks | 11 | 11 |
| deployments | 99 | 99 |
| deployment_events | 306 | 306 |
| alerts | 3164 | 3164 |
| audit_log | 360 | 360 |
| alembic_version | 1 (`c3d4e5f6a7b8`) | 1 (`c3d4e5f6a7b8`) |

- Public tables: 25 on both sides. Dump size: 648 KB.
- Timings: dump ~1 s; `pg_restore` alone 0.53 s; end-to-end drill (fresh container start + restore + verification) **1.97 s**.
- **Observed RTO: ~2 s** for the current database size. This is a floor: RTO grows with database size, and a full recovery also includes re-deploying the stack and restoring `config/`/`taskengine/` (and Wazuh data if in scope). Re-measure the drill as data grows.
- RPO is not defined by this repo: `backup.sh` is not scheduled by any shipped unit/timer, so RPO equals the backup interval the operator configures (retention: 14 days by default). See PRD OQ-005.

## Restore drill (recommended before production changes)
1. Take a fresh backup: `config/scripts/backup.sh --with-wazuh` and note the archive path + checksum.
2. Copy the archive to a safe off-host location (encrypted).
3. On a non-production/staging host (or an isolated compose project), deploy the same version.
4. Restore: `config/scripts/restore.sh <archive> --yes [--with-wazuh]`.
5. Verify: API `/health` and `/ready` return 200; login works; hosts/playbooks/deployments/history are present; Wazuh dashboard reachable if restored.
6. Record drill date, archive name, checksum, and result in the ops log.
7. Roll back by restoring the `.pre-restore-*` copy or the previous known-good archive if verification fails.

## Notes
- Backups contain credentials/private keys when Wazuh/config are included; protect them.
- Never commit backup archives or `.env` files to git.
