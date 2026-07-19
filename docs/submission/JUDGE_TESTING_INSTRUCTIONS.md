# Judge Testing Instructions

Public source: `https://github.com/ExoBoxServer/Swambok`

Judge test build: `https://github.com/ExoBoxServer/Swambok/releases/tag/v0.2.0-build-week`

## Recommended Entry

1. Follow [Public Repository Judge Quick Start](PUBLIC_REPOSITORY_JUDGE_QUICK_START.md) using Docker Desktop and PowerShell.
2. After local health reports `status: ok`, open `http://127.0.0.1:8092/presentation` in a current desktop browser.
3. Select **Enter as business owner**. This deterministic entrance requires no external credentials.
4. Begin in **Opportunity Field** with the **Contracts** lane active.

Alternative local credentials are documented in `../DEMO_ACCOUNTS.md`. No publicly hosted Swambok instance is required.

## What Works Without External Credentials

- Twelve deterministic opportunities across Contracts, Grants, SBA Programs, and Collaboration.
- Organization and professional profiles.
- Opportunity Field, accessible list fallback, Discover, and Decision Deck.
- Eligibility, fit, confidence, readiness, blockers, risks, unknowns, evidence, and capability gaps.
- Opportunity-specific collaborator matching and combined-team evaluation.
- Contextual connection request, deterministic acceptance, team formation, and Pursuit Space.
- Requirements, risks, tasks, amendments, capture brief, audit history, and human go/no-go.
- Notifications, operational analytics, settings, and administrative diagnostics for authorized demo roles.

## Five-Minute Judge Path

1. **Field Entry:** use the business-owner deterministic entrance.
2. **Opportunity Field:** note the organization-centered geometry and four lane controls.
3. **Decision:** pass the weak fleet-parts opportunity, then open **Zero Trust Cloud Services Modernization**.
4. **Decision Structure:** inspect fit, confidence, readiness, eligibility, evidence, and the zero-trust/FedRAMP capability fracture.
5. **Team Up:** open **Sentinel Ridge Security** and review its incremental contribution and combined-team result.
6. **Connection:** send the opportunity-specific request and use the deterministic acceptance control.
7. **Team:** form the team only after acceptance; confirm the combined evaluation and remaining gaps.
8. **Pursuit Space:** open the created pursuit, inspect requirements and audit activity, then record explicit human `GO`.
9. **Lanes:** briefly switch to Grants and SBA Programs to see the same organization through different analytical lenses.

## Reset and Recovery

For the recommended Docker route:

```powershell
docker compose down --volumes
docker compose up --build -d
```

For the local Python route:

```powershell
.\.venv\Scripts\python.exe -m swambok migrate
.\.venv\Scripts\python.exe -m swambok seed-demo --reset
```

The authenticated `/presentation` route resets fixture state for the guided local demo. If a browser session becomes confusing, sign out, reset the deterministic dataset, and re-enter as business owner.

## Browser and Accessibility Notes

- Desktop is recommended for the spatial demonstration; mobile and tablet use ordered rails and disclosures.
- Every spatial state has text, links, and native controls; no gesture is required.
- Decision actions have keyboard alternatives and visible focus contracts.
- Reduced-motion CSS is implemented.
- The final in-app browser controller did not successfully perform manual Tab traversal, so that specific manual check is not claimed. Automated semantic and keyboard contracts passed.

## Disclosures and Known Limits

- Opportunity/profile data in the judge path is fixture-backed and labeled deterministic internally.
- SAM.gov and Simpler.Grants.gov request/normalization behavior is mocked in tests; live acceptance was not performed for the selected build.
- Optional GPT-5.6 Sol enrichment is implemented but was not called live or paid during validation.
- Profile credentials are self-declared or demo-confirmed unless explicitly source-derived.
- No automatic bid, proposal, grant, SBA, or external-message submission exists.
- SQLite and in-process rate limits support local evaluation, not a production-scale claim.
- The 20-case integration catalog verifies expected deterministic behavior and is not statistical market validation.

## Official-Source Reminder

Swambok is not affiliated with SAM.gov, Grants.gov, GSA, SBA, or any government agency. Confirm every source fact, deadline, eligibility condition, and submission requirement against the official notice.
