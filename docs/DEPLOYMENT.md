# Local Deployment and Operations

Swambok is prepared for local evaluation only. These instructions do not promote it to production or expose it publicly.

## PowerShell Path

```powershell
cd Q:\Swambok
.\scripts\setup.ps1 -ResetDemo
.\scripts\run-demo.ps1
```

Open `http://127.0.0.1:8092`. Press `Ctrl+C` to shut down cleanly.

Use a non-conflicting port when needed:

```powershell
.\scripts\run-demo.ps1 -Port 8093
```

## Docker Path

```powershell
cd Q:\Swambok
Copy-Item .env.example .env
docker compose up --build
docker compose ps
docker compose down
```

The image runs as a non-root user. Compose stores SQLite state in the `swambok-data` volume and publishes only `127.0.0.1:8092`.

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
