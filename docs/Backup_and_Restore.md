# Backup and Restore

Create backup:

```powershell
P:\docker\ctg_scanner\backup.ps1
```

Restore:

```powershell
P:\docker\ctg_scanner\restore.ps1 -BackupRoot "P:\docker\backups\ctg_scanner\<timestamp>"
```

Backups include source, configuration, database, reports, logs, and a rollback manifest. The manifest includes file hashes for validation.
