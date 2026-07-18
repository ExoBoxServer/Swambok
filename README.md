# Swambok

**Find the work. Find the team. Make the pursuit.**

Swambok is a small-business Opportunity Operating System. One shared organization profile can activate Contracts, Grants, SBA Programs, and Partner Marketplace lanes. Swambok normalizes each opportunity, extracts source-backed requirements, separates eligibility, fit, confidence, and readiness, identifies capability gaps, explains incremental collaborator value, and governs a human-led pursuit.

Swambok does not write or submit bids automatically. Humans retain team membership and go/no-go authority.

## Quick Start on Windows

```powershell
cd Q:\Swambok
.\scripts\setup.ps1
.\scripts\run-demo.ps1
```

Open `http://127.0.0.1:8092`, choose **Enter as business owner**, and begin in the **Opportunity Field**. The deterministic demonstration requires no API keys or network access.

For the guided story, open `http://127.0.0.1:8092/presentation`. It resets to deterministic fixture data and labels that state honestly.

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
- [Integrated portal architecture](docs/PORTAL_ARCHITECTURE.md)
- [Opportunity taxonomy](docs/OPPORTUNITY_TAXONOMY.md)
- [Shared profile model](docs/PROFILE_MODEL.md)
- [Matching Engine 3.0](docs/MATCHING_ENGINE.md)
- [Workflow state machines](docs/WORKFLOW_STATE_MACHINES.md)
- [Visual identity and design system](docs/VISUAL_IDENTITY.md)
- [Accessibility](docs/ACCESSIBILITY.md)
- [End-to-end journeys](docs/END_TO_END_JOURNEYS.md)
- [Domain model](docs/DOMAIN_MODEL.md)
- [Decision Engine 2.0](docs/DECISION_ENGINE.md)
- [Capability ontology](docs/CAPABILITY_ONTOLOGY.md)
- [Opportunity ingestion](docs/OPPORTUNITY_INGESTION.md)
- [Team assembly](docs/TEAM_ASSEMBLY.md)
- [Pursuit Space](docs/PURSUIT_SPACE.md)
- [AI governance](docs/AI_GOVERNANCE.md)
- [Deployment and operations](docs/DEPLOYMENT.md)
- [Testing](docs/TESTING.md)
- [Security](docs/SECURITY.md)
- [API integrations](docs/API_INTEGRATIONS.md)
- [Judge demo accounts](docs/DEMO_ACCOUNTS.md)
- [Third-party notices](THIRD_PARTY_NOTICES.md)
- [Build Week provenance](docs/build-week/PRE_EXISTING_BASELINE.md)
- [Feature evidence matrix](docs/build-week/FEATURE_MATRIX.md)
- [Known limitations](docs/build-week/KNOWN_LIMITATIONS.md)
- [Experience vision](docs/design/EXPERIENCE_VISION.md)
- [Opportunity Field model](docs/design/OPPORTUNITY_FIELD_MODEL.md)

## Legal Boundary

Swambok is not affiliated with SAM.gov, Grants.gov, GSA, or any government agency. Source information must be confirmed against the official notice. Recommendations are decision support, not legal advice, and do not guarantee eligibility, award, funding, or success. Users remain responsible for solicitation compliance.

## Licensing Status

Dependency attribution is recorded in `THIRD_PARTY_NOTICES.md`. A repository-wide Swambok license has not yet been selected and must be added by the project owner before public publication.
