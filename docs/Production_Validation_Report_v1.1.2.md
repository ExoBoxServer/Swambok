# Production Validation Report v1.1.2

Date: 2026-07-17 local

## Scope

v1.1.2 was a runtime operations, weekly scheduling, and LAN-hardening pass. It did not redesign SAM transport, scoring, reporting, dashboard pages, email delivery, or the v1.1.1 interactive report model.

## Pre-Change Backup

Rollback package created before code edits:

```text
P:\docker\backups\ctg_scanner\20260717_155102-v1.1.2-pre
```

The package includes source/runtime snapshots, masked configuration, task exports, firewall state, manifest, and rollback instructions.

## Code Validation

Compile command:

```powershell
P:\docker\ctg_scanner\venv\Scripts\python.exe -m compileall app tests
```

Result:

```text
compileall completed successfully
```

Test command:

```powershell
P:\docker\ctg_scanner\venv\Scripts\python.exe -m pytest -q
```

Result:

```text
64 passed in 5.98s
```

Pytest emitted a post-success temp cleanup `PermissionError` for `pytest-current`; this occurred after the suite completed and did not mark tests failed.

## Runtime Validation

Dashboard task:

- name: `Computer_TG Opportunity Intelligence Dashboard`
- state: `Running`
- action: `ctg-runtime.ps1 run`
- working directory: `P:\docker\ctg_scanner`
- health: `ok`
- bind: `127.0.0.1:8088`

Runtime status reports:

- task launcher PID
- production venv launcher PID
- TCP listener PID
- production Python path: `P:\docker\ctg_scanner\venv\Scripts\python.exe`

`test-background` result:

```text
ok=true
```

## Weekly Scanner Validation

Scanner task:

- name: `Computer_TG Opportunity Intelligence Weekly Scan`
- state: `Ready`
- schedule: Sunday 12:00 AM local
- `StartWhenAvailable`: true
- `MultipleInstances`: IgnoreNew
- execution time limit: `PT4H`
- working directory: `P:\docker\ctg_scanner`
- scanner logs: `scanner.out.log`, `scanner.err.log`

No production email was sent during this repair pass.

## No-Email Scan Validation

Command path:

```powershell
P:\docker\ctg_scanner\scripts\ctg-runtime.ps1 scan-run --no-email --days-back 2 --max-results 1
```

Result:

- scan run: `5`
- status: `success`
- exit code: `0`
- days back: `2`
- total queries: `13`
- request count: `13`
- total records: `13`
- unique opportunities: `13`
- failed queries: `0`
- new count: `2`
- changed count: `0`
- email status: `not_sent`
- duration: `836.64` seconds

Reports:

```text
P:\docker\ctg_scanner\reports\2026\07\2026-07-17_161519\ctg_opportunity_report.html
P:\docker\ctg_scanner\reports\2026\07\2026-07-17_161519\ctg_opportunity_report.json
P:\docker\ctg_scanner\reports\2026\07\2026-07-17_161519\ctg_opportunity_report.csv
```

## Database Validation

Database:

```text
P:\docker\ctg_scanner\data\ctg_opportunity_intelligence.db
```

Scan run `5` persisted:

- scan row: present
- query rows: `13`
- score rows: `13`
- report rows: `3`
- score range: `29` to `39`
- recommendations: `DISQUALIFIED=4`, `IGNORE=8`, `NON-CORE=1`

## Dashboard Validation

Dashboard routes:

- `/healthz`: HTTP 200, status `ok`
- `/`: HTTP 200
- `/reports`: HTTP 200

The dashboard report list includes the latest run directory:

```text
2026-07-17_161519
```

## LAN Validation

`lan-enable` was attempted. Windows denied firewall-rule creation:

```text
New-NetFirewallRule : Access is denied.
```

The controller restored local-only config after the failed firewall operation. `lan-disable` was then executed and verified:

- mode: local-only
- config host: `127.0.0.1`
- listener: `127.0.0.1:8088`
- firewall rule: not present
- dashboard health: `ok`

## Non-Goals Honored

- No production email sent.
- No scheduled email test configured.
- No promotion to another drive.
- No `Q:` removal or recreation.
- No public dashboard exposure.
