# Weekly Schedule v1.1.2

## Scanner Task

Task name:

```text
Computer_TG Opportunity Intelligence Weekly Scan
```

Install or repair:

```powershell
P:\docker\ctg_scanner\scripts\ctg-runtime.ps1 install-scanner-task
```

Status:

```powershell
P:\docker\ctg_scanner\scripts\ctg-runtime.ps1 schedule-status
```

## Schedule

- Day: Sunday
- Time: 12:00 AM local time
- `StartWhenAvailable`: true
- `MultipleInstances`: IgnoreNew
- Execution timeout: 4 hours
- Working directory: `P:\docker\ctg_scanner`

The task action calls the runtime controller:

```text
powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "P:\docker\ctg_scanner\scripts\ctg-runtime.ps1" scan-run -ProjectRoot "P:\docker\ctg_scanner"
```

The controller then launches the production interpreter explicitly:

```text
P:\docker\ctg_scanner\venv\Scripts\python.exe -m app scan
```

Email behavior is not overridden by the scheduled task. Production email remains controlled by `.env`.

## Scanner Logs

Scheduled and manual `scan-run` executions write to:

```text
P:\docker\ctg_scanner\logs\scanner.out.log
P:\docker\ctg_scanner\logs\scanner.err.log
P:\docker\ctg_scanner\logs\runtime-controller.log
```

## Validation

v1.1.2 validation installed the scanner task with:

- task state: `Ready`
- trigger: weekly
- start boundary: `2026-07-17T00:00:00-05:00`
- days of week: Sunday
- execution time limit: `PT4H`
- working directory: `P:\docker\ctg_scanner`

A no-email bounded scan through `scan-run` completed successfully:

- scan run: `5`
- days back: `2`
- total queries: `13`
- request count: `13`
- total records: `13`
- unique opportunities: `13`
- failed queries: `0`
- email status: `not_sent`
- report directory: `P:\docker\ctg_scanner\reports\2026\07\2026-07-17_161519`
