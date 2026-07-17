# Swambok

**Find the work. Find the team. Make the pursuit.**

Swambok is an explainable opportunity and collaboration platform for small businesses. It normalizes government contracts and grants, separates fit from confidence, preserves blockers and unknowns, identifies capability gaps, recommends opportunity-specific collaborators, and moves a human-approved decision into an auditable pursuit workspace.

Swambok does not write or submit bids automatically. Humans retain team membership and go/no-go authority.

## Quick Start on Windows

```powershell
cd Q:\Swambok
.\scripts\setup.ps1
.\scripts\run-demo.ps1
```

Open `http://127.0.0.1:8092`, choose **Enter as business owner**, and begin in the **Opportunity Field**. The deterministic demonstration requires no API keys or network access.

## Direct Commands

```powershell
.\.venv\Scripts\python.exe -m swambok migrate
.\.venv\Scripts\python.exe -m swambok seed-demo --reset
.\.venv\Scripts\python.exe -m swambok ingest --source fixtures
.\.venv\Scripts\python.exe -m swambok serve
.\.venv\Scripts\python.exe -m pytest -q
```

## Docker

```powershell
Copy-Item .env.example .env
docker compose up --build
docker compose down
```

Compose binds only to `127.0.0.1:8092`.

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Deployment and operations](docs/DEPLOYMENT.md)
- [Testing](docs/TESTING.md)
- [Security](docs/SECURITY.md)
- [API integrations](docs/API_INTEGRATIONS.md)
- [Judge demo accounts](docs/DEMO_ACCOUNTS.md)
- [Build Week provenance](docs/build-week/PRE_EXISTING_BASELINE.md)
- [Experience vision](docs/design/EXPERIENCE_VISION.md)
- [Opportunity Field model](docs/design/OPPORTUNITY_FIELD_MODEL.md)

## Legal Boundary

Swambok is not affiliated with SAM.gov, Grants.gov, GSA, or any government agency. Source information must be confirmed against the official notice. Recommendations are decision support, not legal advice, and do not guarantee eligibility, award, funding, or success. Users remain responsible for solicitation compliance.
