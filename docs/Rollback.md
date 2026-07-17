# Rollback

Rollback packages are created before production changes.

Procedure:

1. Stop dashboard and scheduled scan.
2. Identify the backup root under `P:\docker\backups\ctg_scanner`.
3. Run `restore.ps1 -BackupRoot <backup-root>`.
4. Run `python -m app health`.
5. Run a bounded scan or dashboard smoke test.

Never delete the rollback package until the restored system is validated.
