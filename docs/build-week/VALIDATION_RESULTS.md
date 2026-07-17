# Validation Results

This record contains commands that actually ran and their observed results. Planned checks are not reported as passed.

## Baseline Security and Copy Validation

- Production source path: readable.
- Destination before copy: absent.
- Production Git repository: not present.
- Reusable source fingerprint: 120 files; SHA-256 aggregate `8DEFBE470574313BDA38341844E213CA48D94954EB3059B2EB398398A38A0DC7`.
- Copy: successful with no failed files (`robocopy` exit code 1).
- Credential/runtime review: production `.env`, databases, logs, reports, PID/runtime files, caches, and virtual environment excluded.
- Copied-tree credential pattern scan: no live credential identified; matches were placeholders or code variable names.

Application, test, evaluation, security, Docker, and browser results will be appended only after execution.

## Automated Tests

Command:

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests_swambok
```

Result: **31 passed in 19.99 seconds** in the final validation run. Python compilation and `git diff --check` also completed successfully. Pytest emitted a post-success Windows temp-directory cleanup `PermissionError` for `pytest-current`; it did not change the process result or any test outcome.

Coverage includes source normalization and request construction, fixture mode, bounded/partial source failures, structured AI fallback, hard gates, fit and confidence separation, missing data, capability gaps, matching, combined-team evaluation, authentication, CSRF, administration, cross-tenant denial, decisions, connections, teams, pursuits, audit events, profile editing, page rendering, keyboard controls, and the full deterministic journey.

## Labeled Evaluation Set

All **7 of 7** expected recommendations matched:

| Case | Expected | Observed |
| --- | --- | --- |
| obvious pursue | PURSUE | PURSUE |
| obvious pass | PASS | PASS |
| strong fit requiring a teammate | TEAM | TEAM |
| grant eligibility failure | PASS | PASS |
| missing-data review | REVIEW | REVIEW |
| expired opportunity | PASS | PASS |
| capability mismatch | PASS | PASS |

## Fresh Database and Ingestion

- Migration applied schema version 1 to a new database.
- Seed created 4 users, 4 organizations, 5 profiles, and 8 opportunities.
- Fixture ingestion returned 8 records on 1 page with `partial=false` and no errors.
- CLI and HTTP health checks both returned `status=ok`, `database=ok`, schema 1, demo mode.

## Docker

- `docker compose config --quiet`: passed with the local safe `.env`.
- `docker compose build`: passed on Docker 29.6.1 / Compose 5.3.0.
- Container health: `healthy`.
- Runtime user: `swambok` (non-root).
- HTTP health: `{"status":"ok","database":"ok","schema":1,"mode":"demo","version":"0.1.0"}`.
- Port binding remains `127.0.0.1:8092`; no public deployment was performed.

## Browser Validation

The actual local interface completed this sequence:

1. Enter owner demo.
2. Record PASS for the fleet notice.
3. Record SAVE for the responsible-AI grant.
4. Record TEAM UP for the zero-trust opportunity.
5. Inspect Sentinel Ridge Security and send a connection request.
6. Accept the deterministic recipient response and form a pursuit team.
7. Verify combined fit 100, confidence 95, and no remaining capability gaps.
8. Set the human pursuit decision to `GO` and verify `aria-pressed=true`.

Keyboard key `3` advanced the decision deck from one opportunity to the next. Desktop checks at 1440 CSS pixels and mobile checks at 390 CSS pixels had equal document client/scroll widths. Browser console errors and warnings: none. Final screenshots are in `screenshots/`.

## Security and Production Boundary

- Public-tree legacy-brand scan: clean outside private Build Week provenance.
- Private-key, AWS-key, and populated SAM-key pattern scan: clean.
- CSP uses local scripts only; no inline-script exception was added.
- Cross-tenant pursuit access and CSRF failure paths passed automated tests.
- A final baseline-path audit found 118 hash-identical paths and only the two documented baseline transformations: the stricter Swambok `.gitignore` and the Q-only source-manifest helper.
- No write, service, migration, container, or deployment command targeted `P:\docker\ctg_scanner`.

## Intentionally Not Validated Live

No live SAM.gov, Grants.gov, or paid OpenAI request was made because no non-production credentials were supplied and paid/external actions were prohibited. Adapters are covered with mocked request/response tests; the demo truthfully uses deterministic fixtures.

## Experience Breakthrough Validation

The validated P0 is preserved at tag `swambok-p0-validated-2026-07-17`. Redesign work remains isolated on branch `build-week-experience-breakthrough` and has not been merged into `main`.

Final redesign command:

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests_swambok
```

Result: **36 passed in 25.72 seconds**. Python compilation and `git diff --check` passed. Pytest again emitted only the known post-success Windows temporary-directory cleanup warning.

Focused experience coverage verifies deterministic field geometry, server-rendered semantic nodes, progressive fallback, opportunity anatomy, capability fractures, evidence, all five decision actions, keyboard/reduced-motion contracts, responsive rules, pursuit transformation, team data, and human status persistence. Existing backend, authorization, tenant isolation, adapter, evaluation, matching, and complete-journey tests remain green.

Browser validation used the actual loopback Docker application and completed:

1. Opportunity Field initial focus on the zero-trust contract.
2. Arrow-key traversal and keyboard `5` bridge activation.
3. Capability bridge reveal with Sentinel Ridge Security.
4. Exact coverage preview for all three missing capabilities and no false remaining-gap completion.
5. Connection request and deterministic recipient acceptance.
6. Pursuit-team formation and transition to Pursuit Space.
7. Combined fit 100, confidence 95, no remaining capability gap, and visible audit provenance.
8. Initial human state `undecided`, followed by explicit `GO` with `aria-pressed=true`.

At `1026x900` desktop and `390x844` mobile viewports, every field node remained inside its canvas, node-to-node and node-to-core collision counts were zero, Pursuit Space support nodes did not intersect the mission core, and document horizontal overflow was zero. The browser console contained no errors or warnings. Inline style scanning was clean, so strict `style-src 'self'` CSP remains intact. Reduced-motion behavior is covered by stylesheet and JavaScript contract tests; the available browser control did not expose an operating-system reduced-motion media override, so no emulated media screenshot is claimed.

Validated evidence is stored in:

- `screenshots/opportunity-field-desktop.png`
- `screenshots/capability-bridge-desktop.png`
- `screenshots/pursuit-space-desktop.png`
- `screenshots/opportunity-field-mobile.png`
- `screenshots/pursuit-space-mobile.png`
