# Computer_TG Opportunity Intelligence Administrator Guide

Version: 1.0

## Production Paths

```text
Application: P:\docker\ctg_scanner
Database:    P:\docker\ctg_scanner\data\ctg_opportunity_intelligence.db
Reports:     P:\docker\ctg_scanner\reports
Logs:        P:\docker\ctg_scanner\logs
Backups:     P:\docker\backups\ctg_scanner
Dashboard:   http://127.0.0.1:8088
```

## Common Commands

Health:

```powershell
P:\docker\ctg_scanner\venv\Scripts\python.exe -m app health
```

Validate SAM API:

```powershell
P:\docker\ctg_scanner\venv\Scripts\python.exe -m app validate-api
```

Run scan manually:

```powershell
P:\docker\ctg_scanner\venv\Scripts\python.exe -m app scan
```

Run dashboard manually:

```powershell
P:\docker\ctg_scanner\venv\Scripts\python.exe -m app dashboard
```

Create backup:

```powershell
P:\docker\ctg_scanner\backup.ps1
```

## Scheduled Tasks

Weekly scanner:

```text
Computer_TG Opportunity Intelligence Weekly Scan
```

Dashboard:

```text
Computer_TG Opportunity Intelligence Dashboard
```

Inspect:

```powershell
Get-ScheduledTask -TaskName "Computer_TG Opportunity Intelligence Weekly Scan"
Get-ScheduledTaskInfo -TaskName "Computer_TG Opportunity Intelligence Weekly Scan"
Get-ScheduledTask -TaskName "Computer_TG Opportunity Intelligence Dashboard"
Get-ScheduledTaskInfo -TaskName "Computer_TG Opportunity Intelligence Dashboard"
```

Run weekly scan immediately:

```powershell
Start-ScheduledTask -TaskName "Computer_TG Opportunity Intelligence Weekly Scan"
```

Start dashboard:

```powershell
Start-ScheduledTask -TaskName "Computer_TG Opportunity Intelligence Dashboard"
```

## Configuration

Secrets belong only in:

```text
P:\docker\ctg_scanner\.env
```

Do not paste keys or app passwords into command output, logs, reports, tickets, or documentation.

The dashboard is intentionally bound to `127.0.0.1` and has no public tunnel.
