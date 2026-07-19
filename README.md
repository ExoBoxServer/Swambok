# Swambok

**Find the work, explain the fit, build the team, and run the pursuit.**

Small businesses do not lack opportunities. They lack the time, evidence, and team needed to know which opportunities are worth pursuing.

Swambok is a Small Business Opportunity Operating System for small organizations and independent professionals. One organization profile can activate Contracts, Grants, SBA Programs, and Collaboration lanes. Swambok normalizes opportunities, extracts source-backed requirements, separates eligibility, fit, confidence, and readiness, identifies capability gaps, explains incremental collaborator value, and governs a human-led pursuit.

Swambok does not write or submit bids automatically. Humans retain team membership and go/no-go authority.

## Judge Quick Start

Swambok is submitted as a local, deterministic judge build. It includes the complete Python/FastAPI application, browser interface, migrations, safe fixtures, tests, Docker packaging, documentation, and screenshot evidence. No paid API key or public Swambok server is required.

**Prerequisites:** Git, Docker Desktop with Docker Compose, and PowerShell. Allow roughly 1–5 minutes for the first image build, depending on network and hardware.

```powershell
git clone [[REPOSITORY_URL_REQUIRED]] Swambok
cd Swambok
Copy-Item .env.example .env
docker compose up --build -d
docker compose ps
Invoke-RestMethod http://127.0.0.1:8092/healthz
```

When the health response reports `"status":"ok"`, open the local address `http://127.0.0.1:8092/presentation` and choose **Enter as business owner**. The primary fixture credentials are `owner@swambok.demo` / `Demo!Owner2026`; every demo account is listed in [Judge Demo Accounts](docs/DEMO_ACCOUNTS.md).

Reset all local demo data:

```powershell
docker compose down --volumes
docker compose up --build -d
```

Stop while retaining the local demo volume with `docker compose down`. Remove containers and local demo data with `docker compose down --volumes --remove-orphans`.

To run the full tests on Windows, install Python 3.12 and use:

```powershell
.\scripts\setup.ps1 -ResetDemo
.\scripts\validate.ps1
```

The validated suite contains 76 tests. On some Windows systems, pytest prints a `pytest-current` cleanup `PermissionError` after all tests pass with exit code 0; this known temporary-directory warning does not change the test result. See [Public Repository Judge Quick Start](docs/submission/PUBLIC_REPOSITORY_JUDGE_QUICK_START.md) for troubleshooting and the exact demonstration path.

All opportunities, identities, and credentials in the default demo are controlled fixtures. SAM.gov and Simpler.Grants.gov transports were tested with mocked responses; live acceptance was not performed. The optional paid GPT-5.6 integration was not called during validation.

## The Swambok Experience

The organization is the signal source. Opportunity distance orders fit and certainty; fractures expose blockers or missing capability; bridge segments show what a collaborator adds; deadline pressure remains visible; and every consequential decision is a persisted state transition. The geometry supplements semantic HTML, native controls, and a complete list fallback.

The primary journey is:

1. Enter a deterministic organization environment.
2. Discover and decide across four Opportunity Lanes.
3. Inspect eligibility, fit, confidence, readiness, blockers, risks, unknowns, and evidence.
4. Turn a documented capability gap into a collaborator search.
5. Request and accept a contextual connection before forming a team.
6. Re-evaluate the combined team and preserve remaining gaps.
7. Govern requirements, risks, tasks, amendments, evidence, audit history, and human go/no-go in Pursuit Space.

> **The AI evaluates continuously. The human decides selectively.**

## Deterministic Judge Path

The complete demonstration requires no API keys or third-party uptime. Open the login screen, choose **Enter as business owner**, and follow Opportunity Field → Decision Structure → Capability Bridge → Relationship Channel → Pursuit Space → human `GO`.

See [Judge Testing Instructions](docs/submission/JUDGE_TESTING_INSTRUCTIONS.md), [Three-Minute Narration](docs/submission/DEMO_NARRATION_3_MINUTES.md), and [Submission Package](docs/submission/SUBMISSION_MASTER_INDEX.md).

## Local PowerShell Alternative

```powershell
.\scripts\setup.ps1 -ResetDemo
.\scripts\run-demo.ps1
```

The application opens locally at `http://127.0.0.1:8092`. Additional direct commands are:

```powershell
.\.venv\Scripts\python.exe -m swambok migrate
.\.venv\Scripts\python.exe -m swambok seed-demo --reset
.\.venv\Scripts\python.exe -m swambok ingest --source fixtures
.\.venv\Scripts\python.exe -m swambok serve
.\.venv\Scripts\python.exe -m pytest -q
```

## Build Week Provenance and Collaboration

Swambok began from a documented, pre-existing government-opportunity scanner baseline. That production source remained read-only. Reusable source was copied into an isolated repository, classified in baseline commit `fc31ac5`, and then transformed through the documented Build Week commits. The inherited scanner supplied SAM transport patterns and selected stack choices; users, multi-lane profiles, structured decision/matching engines, teams, Pursuit Space, tenant controls, deterministic demo, product experience, and unified navigation were Build Week additions.

Human direction established the product, governance, production boundary, and feature priorities. Codex accelerated inspection, implementation, testing, repair, browser validation, and documentation. The project record identifies GPT-5.6 Sol as contributing to directive calibration; the repository also contains a separate optional GPT-5.6 Sol enrichment boundary. No paid or live model call was made during selected-build validation.

Read [Pre-Existing vs Build Week](docs/submission/PRE_EXISTING_VS_BUILD_WEEK.md) and [Codex and GPT-5.6 Collaboration](docs/submission/CODEX_AND_GPT56_COLLABORATION.md).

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
- [Submission master index](docs/submission/SUBMISSION_MASTER_INDEX.md)
- [Submission execution report](docs/submission/SUBMISSION_EXECUTION_REPORT.md)
- [Submission placeholder register](docs/submission/SUBMISSION_PLACEHOLDER_REGISTER.md)
- [Public repository judge quick start](docs/submission/PUBLIC_REPOSITORY_JUDGE_QUICK_START.md)
- [Public GitHub repository report](docs/submission/PUBLIC_GITHUB_REPOSITORY_REPORT.md)
- [Claims evidence matrix](docs/submission/CLAIMS_EVIDENCE_MATRIX.md)
- [Security, privacy, and limitations](docs/submission/SECURITY_PRIVACY_AND_LIMITATIONS.md)
- [Experience vision](docs/design/EXPERIENCE_VISION.md)
- [Opportunity Field model](docs/design/OPPORTUNITY_FIELD_MODEL.md)

## Legal Boundary

Swambok is not affiliated with SAM.gov, Grants.gov, GSA, or any government agency. Source information must be confirmed against the official notice. Recommendations are decision support, not legal advice, and do not guarantee eligibility, award, funding, or success. Users remain responsible for solicitation compliance.

## Validated Scope and Limitations

Selected product commit `8095b48` passed 75 automated tests, fresh schema-5 migrations and deterministic resets, browser checks at sampled desktop/tablet/mobile viewports, and a healthy non-root Docker restart. SAM.gov and Simpler.Grants.gov adapters were validated with mocked transports, not live acceptance. Optional GPT enrichment was not called live. SQLite, in-process rate limiting, deterministic fixtures, and loopback Docker packaging support local judging; they are not production certification or a scale claim. Successful manual Tab traversal through the final in-app browser controller is not claimed.

See [Validation Results](docs/build-week/VALIDATION_RESULTS.md), [Known Limitations](docs/build-week/KNOWN_LIMITATIONS.md), and [Testing](docs/TESTING.md).

## Licensing Status

Dependency attribution is recorded in `THIRD_PARTY_NOTICES.md`. Swambok does not currently have a project reuse license. The source may be publicly viewed for contest evaluation, but copying, modification, redistribution, or commercial reuse is not granted. See [License Status](LICENSE_STATUS.md).
