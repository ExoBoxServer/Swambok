# Local Deployment and Operations

Swambok is prepared for local evaluation only. These instructions do not promote it to production or expose it publicly.

## PowerShell Path

```powershell
.\scripts\setup.ps1 -ResetDemo
.\scripts\run-demo.ps1
```

Open `http://127.0.0.1:8092` or use `http://127.0.0.1:8092/presentation` for the guided deterministic reset. Press `Ctrl+C` to shut down cleanly.

Use a non-conflicting port when needed:

```powershell
.\scripts\run-demo.ps1 -Port 8093
```

## Docker Path

```powershell
Copy-Item .env.example .env
docker compose up --build -d
docker compose ps
docker compose down
```

The image runs as a non-root user. Compose stores SQLite state in the `swambok-data` volume and publishes only `127.0.0.1:8092`.

This is production-style local packaging, not production authorization. Before any shared deployment, replace the development secret, enable secure cookies behind TLS, move rate limiting/session persistence to shared infrastructure, select a production database, and complete an independent security review.

## Database and Seeds

```powershell
.\.venv\Scripts\python.exe -m swambok migrate
.\.venv\Scripts\python.exe -m swambok seed-demo
.\.venv\Scripts\python.exe -m swambok seed-demo --reset
```

`--reset` deletes and recreates only the local Swambok demo-domain rows. It does not access the production source scanner.

## Source Ingestion

Fixture mode:

```powershell
.\.venv\Scripts\python.exe -m swambok ingest --source fixtures
```

Live mode requires `SWAMBOK_DEMO_MODE=false` plus source-specific keys in the local `.env`. The command reports partial source failures and returns exit code 2 for degraded coverage.

## Health

```powershell
.\.venv\Scripts\python.exe -m swambok health
Invoke-RestMethod http://127.0.0.1:8092/healthz
```

The health response includes database state, schema version, mode, and application version.

## Complete Local Removal

The following command removes only containers, networks, and the named demo volume created by this repository's Compose project:

```powershell
docker compose down --volumes --remove-orphans
```

No public website is required for judging. All URLs above are loopback addresses created on the judge's machine after startup.
