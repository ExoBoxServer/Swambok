# Computer_TG Opportunity Intelligence Rollback Guide

Version: 1.0

## Release Package

Primary release backup:

```text
P:\docker\backups\ctg_scanner\20260716_195812
```

This package contains:

```text
source_backup
deployment_manifest.json
rollback_manifest.md
checksum_list.json
backup_validation.json
```

## App-Level Backups

Create a current operational backup with:

```powershell
P:\docker\ctg_scanner\backup.ps1
```

The app backup includes source, database, reports, logs, and `.env`.

## Rollback Steps

1. Stop the dashboard task:

```powershell
Stop-ScheduledTask -TaskName "Computer_TG Opportunity Intelligence Dashboard"
```

2. Disable the weekly scan task:

```powershell
Disable-ScheduledTask -TaskName "Computer_TG Opportunity Intelligence Weekly Scan"
```

3. Move the current production tree aside for investigation.

4. Restore from the desired backup package.

5. Rebuild the virtual environment:

```powershell
cd P:\docker\ctg_scanner
py -3.12 -m venv venv
.\venv\Scripts\python.exe -m pip install --upgrade pip
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

6. Initialize or restore the database:

```powershell
.\venv\Scripts\python.exe -m app init-db
```

7. Re-run validation:

```powershell
.\venv\Scripts\python.exe -m pytest -q
.\venv\Scripts\python.exe -m app validate-api
.\venv\Scripts\python.exe -m app health
```

8. Re-enable tasks only after validation passes.

## Notes

The production `.env` contains secrets and should not be copied into shared locations. Keep restored `.env` ACLs restricted to the operating user, Administrators, and SYSTEM.
