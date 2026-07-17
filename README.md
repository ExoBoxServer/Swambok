# Computer_TG Opportunity Intelligence

Internal Computer_TG government-opportunity intelligence service.

The platform scans SAM.gov Contract Opportunities, normalizes opportunities into SQLite, detects changes, scores fit against Computer_TG capability lanes, archives HTML/JSON/CSV reports, can email an internal digest, and provides a local/LAN-only dashboard.

## Production Paths

- Application: `P:\docker\ctg_scanner`
- Database: `P:\docker\ctg_scanner\data\ctg_opportunity_intelligence.db`
- Reports: `P:\docker\ctg_scanner\reports`
- Logs: `P:\docker\ctg_scanner\logs`
- Backups: `P:\docker\backups\ctg_scanner`

## Setup

```powershell
cd P:\docker\ctg_scanner
py -3.12 -m venv venv
.\venv\Scripts\python.exe -m pip install --upgrade pip
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m app init-db
```

Configure `.env` from `.env.example`. Secrets belong only in `.env`.

## Operations

```powershell
P:\docker\ctg_scanner\venv\Scripts\python.exe -m app validate-api
P:\docker\ctg_scanner\venv\Scripts\python.exe -m app diagnose-sam
P:\docker\ctg_scanner\venv\Scripts\python.exe -m app scan
P:\docker\ctg_scanner\venv\Scripts\python.exe -m app scan --no-email
P:\docker\ctg_scanner\venv\Scripts\python.exe -m app test-email
P:\docker\ctg_scanner\venv\Scripts\python.exe -m app dashboard
P:\docker\ctg_scanner\venv\Scripts\python.exe -m app health
```

Dashboard default: `http://127.0.0.1:8088`

## Scheduling

```powershell
P:\docker\ctg_scanner\install-task.ps1
P:\docker\ctg_scanner\install-dashboard-task.ps1
schtasks /Run /TN "Computer_TG Opportunity Intelligence Weekly Scan"
P:\docker\ctg_scanner\uninstall-task.ps1
P:\docker\ctg_scanner\uninstall-dashboard-task.ps1
```

The default task runs every Monday at 07:00 local time and refuses overlapping scan instances through both Task Scheduler settings and the scanner lock file.
The dashboard task starts the internal dashboard at user logon and keeps the dashboard bound according to `.env`.

## Exit Codes

- `0`: successful
- `1`: fatal configuration or runtime failure
- `2`: completed with degraded or partial SAM query coverage
- `3`: reports/database updated but email delivery failed

SAM diagnostic exit codes:

- `0`: API validated
- `1`: configuration failure
- `2`: authentication or account access failure
- `3`: endpoint or routing failure
- `4`: query validation failure
- `5`: SAM service failure
- `6`: network or TLS failure

## SAM.gov Status

The staging repair pass rebased the normal SAM scanner on the known-working Dahlerhouse `/prod` request shape. CTG live validation now succeeds from `Q:\ctg_scanner` with the configured CTG `.env` key: `validate-api` passes, bounded live probes return HTTP 200 JSON, the complete bounded CTG NAICS profile scan succeeds, duplicate scanning preserves existing opportunities, reports render, and the internal dashboard returns HTTP 200.

No production promotion, email configuration, or scheduled task installation occurred during this repair pass.

## Source References

- SAM.gov Get Opportunities Public API: https://open.gsa.gov/api/get-opportunities-public-api/
- SAM.gov Contract Opportunities: https://sam.gov/opportunities
- U.S. Census NAICS reference: https://www.census.gov/naics/
