# Computer_TG Opportunity Intelligence Production Architecture Summary

Version: 1.0

## Purpose

Computer_TG Opportunity Intelligence scans SAM.gov Contract Opportunities, evaluates them against Computer_TG capability lanes, persists historical intelligence, generates reports, and notifies operations by email.

## Components

```text
SAM.gov API
  -> app/sources/sam_gov.py
  -> normalizer
  -> SQLite database
  -> scoring engine
  -> HTML/JSON/CSV reports
  -> email digest
  -> internal dashboard
```

## Runtime

```text
Host: Windows
Root: P:\docker\ctg_scanner
Python: P:\docker\ctg_scanner\venv
Database: SQLite
Dashboard: FastAPI/Uvicorn on 127.0.0.1:8088
Scheduler: Windows Task Scheduler
```

## SAM Transport

Endpoint:

```text
https://api.sam.gov/prod/opportunities/v2/search
```

Normal request parameters:

```text
api_key
limit
offset
postedFrom
postedTo
naicsCode
active=true
```

Normal scans do not use endpoint auto-discovery or alternate-route fallback. `diagnose-sam` remains available as a separate troubleshooting command.

## Operational Model

The weekly scheduled task runs every Monday at 07:00 local. The scanner lock file and Task Scheduler `IgnoreNew` setting prevent concurrent scan overlap.

The dashboard task starts at user logon and binds only to `127.0.0.1`.

## Data Retention

Reports and historical opportunities are retained under the production tree and production SQLite database. Operational backups are stored under:

```text
P:\docker\backups\ctg_scanner
```
