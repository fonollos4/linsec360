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
