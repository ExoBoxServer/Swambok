# Swambok

**Swambok finds the work, explains the fit, builds the team, and runs the pursuit.**

Small businesses face thousands of contracts and grants but often lack the time, evidence, or team needed to decide what is actually worth pursuing. Swambok is an explainable **Opportunity Operating System** that carries one opportunity through discovery, requirement analysis, team formation, pursuit governance, and an explicit human decision.

![Swambok Opportunity Field](screenshots/opportunity-os-field-desktop.png)

## What Makes It Different

- **Opportunity Field:** a keyboard-accessible spatial view of contracts, grants, fit, uncertainty, urgency, and capability relationships, with a conventional list fallback.
- **Decision Engine 2.0:** separately reports eligibility, fit, confidence, readiness, blockers, risks, unknowns, evidence, and sensitivity. It does not hide judgment in one percentage.
- **Capability Bridge:** shows the exact missing capability and which collaborator can close it.
- **Team Assembly Engine:** compares bounded team configurations, proposed roles, incremental coverage, remaining gaps, and combined readiness. Collaborators must accept before joining a team.
- **Pursuit Space:** turns the selected opportunity into a requirements matrix, risk register, task plan, amendment record, capture brief, audit trail, and human-controlled go/no-go decision.

Swambok does not automatically write, send, or submit bids or grant applications.

## Three-Minute Demo

Prerequisites: Windows PowerShell, Python 3.12, and network access for the first dependency installation.

```powershell
cd <path-to-your-Swambok-checkout>
.\scripts\setup.ps1 -ResetDemo
.\scripts\run-demo.ps1
```

Open [http://127.0.0.1:8092/presentation](http://127.0.0.1:8092/presentation) and select **Enter as business owner**.

Demo owner credentials: `owner@swambok.demo` / `Demo!Owner2026`

Presentation mode uses deterministic local fixtures, starts with eight opportunities and zero pursuits, needs no API key, and can be reset repeatedly.

## Validation Status

| Area | Evidence |
| --- | --- |
| Deterministic fixture journey | Locally executed end to end |
| Automated suite | 50 tests passed on the submission branch; 49 passed at the frozen Opportunity OS tag |
| SAM.gov adapter | Mocked transport and normalization tests; not live-called in this phase |
| Simpler.Grants.gov adapter | Mocked transport and normalization tests; not live-called in this phase |
| Optional GPT-5.6 Sol integration | Implemented with schema validation and fallback; no paid model call was made |
| Docker | Healthy, loopback-only, non-root runtime |
| Production deployment | Deferred and not performed |

See the [feature evidence matrix](docs/build-week/FEATURE_MATRIX.md) and [known limitations](docs/build-week/KNOWN_LIMITATIONS.md) for the complete boundary.

## Build Week Provenance

Before Build Week, the source was an organization-specific SAM.gov opportunity scanner with SQLite persistence, scoring, change detection, reports, and an internal dashboard. It did not contain Swambok's identity, multi-user product model, grants, Opportunity Field, explainable four-dimension decision layer, collaborator marketplace, Team Assembly Engine, Pursuit Space, or deterministic three-minute journey.

Build Week work is isolated in `Q:\Swambok`, with the production source at `P:\docker\ctg_scanner` treated as read-only. The copied baseline is preserved in Git and documented in [PRE_EXISTING_BASELINE.md](docs/build-week/PRE_EXISTING_BASELINE.md) and [BUILD_WEEK_SCOPE.md](docs/build-week/BUILD_WEEK_SCOPE.md).

## Codex and GPT-5.6

Codex accelerated source inspection, safe migration, domain modeling, implementation, fixture design, test generation, browser validation, defect repair, documentation, and reproducibility checks. Human direction established the product thesis, scope, safety boundary, experience priorities, and final go/no-go authority.

The application includes an optional GPT-5.6 Sol structured-enrichment boundary for untrusted opportunity text. It uses schema validation, bounded retries, timeouts, provenance, prompt-injection resistance, and deterministic fallback. Validation did **not** make or claim a paid model request.

Primary Codex `/feedback` session ID: **`[ADD ACTUAL PRIMARY /feedback SESSION ID BEFORE SUBMISSION]`**

Do not replace this placeholder with an invented identifier. See [CODEX_COLLABORATION.md](docs/build-week/CODEX_COLLABORATION.md).

## Test and Docker Commands

```powershell
.\.venv\Scripts\python.exe -m pytest -q
Copy-Item .env.example .env
docker compose up --build
```

Docker publishes only `127.0.0.1:8092`. Detailed instructions are in [JUDGE_TESTING_INSTRUCTIONS.md](docs/submission/JUDGE_TESTING_INSTRUCTIONS.md) and [DEPLOYMENT.md](docs/DEPLOYMENT.md).

## Documentation

- [Architecture](docs/ARCHITECTURE.md), [domain model](docs/DOMAIN_MODEL.md), and [security](docs/SECURITY.md)
- [Decision Engine](docs/DECISION_ENGINE.md), [ontology](docs/CAPABILITY_ONTOLOGY.md), and [ingestion](docs/OPPORTUNITY_INGESTION.md)
- [Team assembly](docs/TEAM_ASSEMBLY.md), [Pursuit Space](docs/PURSUIT_SPACE.md), and [AI governance](docs/AI_GOVERNANCE.md)
- [Final narration](docs/submission/FINAL_THREE_MINUTE_NARRATION.md) and [video shot list](docs/submission/VIDEO_SHOT_LIST.md)
- [Validation results](docs/build-week/VALIDATION_RESULTS.md) and [submission changelog](docs/build-week/SUBMISSION_CHANGELOG.md)

## Legal and Source Boundary

Swambok is not affiliated with SAM.gov, Grants.gov, GSA, or any government agency. Confirm all source information against the official notice. Recommendations are decision support, not legal advice, and do not guarantee eligibility, award, funding, or success. Users remain responsible for solicitation compliance.

Repository licensing and direct dependency attribution are recorded in [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
