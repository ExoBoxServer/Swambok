# Public Repository Judge Quick Start

Swambok runs locally with controlled demo data and no API credentials.

## Recommended Route

Prerequisites: Git, Docker Desktop with Docker Compose, and PowerShell. A first build usually takes 1–5 minutes depending on the machine and network.

```powershell
git clone https://github.com/ExoBoxServer/Swambok.git Swambok
cd Swambok
Copy-Item .env.example .env
docker compose up --build -d
docker compose ps
Invoke-RestMethod http://127.0.0.1:8092/healthz
```

Wait until health reports `status: ok`, schema `5`, and mode `demo`. Open the local page `http://127.0.0.1:8092/presentation`, then choose **Enter as business owner**.

## Demo Identity

- Email: `owner@swambok.demo`
- Password: `Demo!Owner2026`

The one-click deterministic entry uses the same fixture identity. Additional roles are listed in [Judge Demo Accounts](../DEMO_ACCOUNTS.md).

## Five-Minute Path

1. Enter as business owner.
2. Open the Contracts Opportunity Field.
3. Inspect **Zero Trust Architecture Modernization**.
4. Review eligibility, fit, confidence, readiness, evidence, risks, unknowns, and the capability gap.
5. Choose **Team Up** and inspect Sentinel Ridge Security's incremental contribution.
6. Send the deterministic connection request and accept it through the demo control.
7. Form the opportunity-specific team and create Pursuit Space.
8. Inspect requirements, risks, tasks, evidence, audit history, and the human `GO` control.

## Reset, Stop, and Remove

Reset all controlled data:

```powershell
docker compose down --volumes
docker compose up --build -d
```

Stop while retaining demo data:

```powershell
docker compose down
```

Remove containers and the local demo volume:

```powershell
docker compose down --volumes --remove-orphans
```

## Tests

Python 3.12 is required for the host test route:

```powershell
.\scripts\setup.ps1 -ResetDemo
.\scripts\validate.ps1
```

The validated candidate contains 76 tests. On some Windows systems, pytest emits a `pytest-current` cleanup `PermissionError` after reporting all tests passed and returning exit code 0. This is a known temporary-directory cleanup warning.

## Troubleshooting

- If port 8092 is occupied, stop the conflicting local service before using Compose. The PowerShell route accepts another port: `.\scripts\run-demo.ps1 -Port 8093`.
- If script execution is restricted, run `Set-ExecutionPolicy -Scope Process Bypass`, then retry in the same PowerShell window.
- If Docker Desktop is still starting, wait until `docker info` succeeds.
- If health is not ready, inspect `docker compose ps` and `docker compose logs swambok`.
- If fixture state was changed during an earlier run, use the volume-reset commands above.

## Validation Boundaries

All default opportunities, organizations, professionals, credentials, and decisions are controlled fixtures. Live SAM.gov and Simpler.Grants.gov acceptance was not performed. The optional paid GPT-5.6 path was not called. Swambok is decision support, not legal advice, eligibility certification, award prediction, or automatic bid submission.
