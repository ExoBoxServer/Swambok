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

## Opportunity Operating System Validation

Preservation and branch controls:

- Branch: `build-week-hyper-engineered-platform`, created from Opportunity Field commit `a9ca68f`.
- Annotated preservation tag: `swambok-opportunity-field-validated-2026-07-17`.
- `main` remained unchanged. No write, migration, service, container, or deployment command targeted `P:\docker\ctg_scanner`.

Fresh-install validation applied migrations 1 through 4. Two consecutive `seed-demo --reset` commands each produced 4 users, 4 organizations, 5 profiles, and 8 opportunities. Fixture ingestion produced 8 records on 1 page with `partial=false` and no errors.

Final result: **49 passed in 101.43 seconds**. Python compilation and `git diff --check` passed. Pytest again emitted the known post-success Windows `pytest-current` cleanup warning after exit code 0.

Coverage includes ontology alias/no-overclaim behavior, profile extraction and confirmation, prompt-injection markers, safe URLs, raw source snapshots, requirements, amendments, stale evaluation, source metrics, Decision Engine 2.0, team optimization, compliance matrix, capture brief, tenant isolation, field modes and 40-record bounded rendering, comparison, command search, analytics, notifications, preferences, login throttling, audit chaining, presentation reset, visibility, full connection lifecycle, and accepted-connection enforcement before team formation.

Docker 29.6.1 / Compose 5.3.0 validation:

- Image rebuilt from the current tree and container reached `healthy`.
- Runtime identity: `uid=100(swambok) gid=101(swambok)`.
- Loopback binding: `127.0.0.1:8092`.
- Health before and after restart: `{"status":"ok","database":"ok","schema":4,"mode":"demo","version":"0.2.0"}`.

Browser rehearsal used the actual Docker application. The guided path requested an optimized Sentinel Ridge configuration, accepted the deterministic recipient response, formed the team, reached combined fit 100/confidence 95/readiness 82, displayed source-backed requirements, generated a capture brief, and recorded explicit human `GO`. The first rehearsal exposed a proposal button that could form a team before collaborator acceptance; API authorization and request-first UI were added, tested, rebuilt, and revalidated.

At 1440x1000 and 390x844, document `scrollWidth` equaled `clientWidth`. The field retained 8 semantic nodes and a conventional fallback, arrow-key traversal changed and restored the active opportunity, and the browser console returned no warnings or errors. Reduced-motion behavior is covered by CSS/JavaScript contract tests; no browser media emulation is claimed.

New screenshots:

- `screenshots/opportunity-os-field-desktop.png`
- `screenshots/opportunity-os-decision-anatomy-desktop.png`
- `screenshots/opportunity-os-pursuit-desktop.png`
- `screenshots/opportunity-os-field-mobile.png`
- `screenshots/opportunity-os-pursuit-mobile.png`

No live SAM.gov, Simpler.Grants.gov, or paid model call was made. No public deployment, external submission, or production modification occurred.

## Integrated Platform Validation

Branch and preservation:

- Integration branch: `build-week-integrated-platform`, created directly from protected commit `d7ddb7a`.
- Existing tag `swambok-opportunity-os-validated-2026-07-17` and prior branches were not moved or rewritten.
- No command targeted `P:\docker\ctg_scanner`.

Core commands:

```powershell
.\.venv\Scripts\python.exe -m compileall -q swambok
node --check swambok\static\swambok.js
.\.venv\Scripts\python.exe -m pytest -q
docker build -t swambok-integrated-validation:local .
docker run --name swambok-integrated-validation --security-opt no-new-privileges:true -p 127.0.0.1:8192:8092 swambok-integrated-validation:local
```

Final automated result: **60 passed in 153.47 seconds**. This includes the 49 prior tests plus 11 integrated-platform tests, including authenticated match-feedback route-to-persistence coverage. Python compilation, JavaScript syntax, `git diff --check`, and tracked-file secret scanning passed. Pytest again emitted only the known post-success Windows `pytest-current` cleanup warning after exit code 0.

The 20-case catalog in `fixtures/integration_evaluation_set.json` matched every stored expectation. Cases cover ready procurement, partner-dependent procurement, set-aside failure, uncertainty review, grant mission and applicant eligibility, required grant partner, SBA documentation and financing unknowns, exact/noisy/redundant/unavailable matches, multi-party team effects, persistent blockers, tenant isolation, private-field exclusion, expiration, amendment staleness, and low confidence.

Fresh and upgrade migration tests both reached schema 5. A fresh deterministic reset produced 4 users, 4 organizations, 5 profiles, 12 opportunities, 12 organization-lane records, and 11 lane extensions.

Docker 29.6.1 validation used a separately named image and container with no `.env` injection:

- Loopback binding: `127.0.0.1:8192` after confirming the port was free.
- Runtime identity: `uid=100(swambok) gid=101(swambok)`.
- Health before and after restart: `{"status":"ok","database":"ok","schema":5,"mode":"demo","version":"0.2.0"}`.
- `no-new-privileges` was enabled. No public exposure or production promotion occurred.

Browser validation used a fresh schema-5 deterministic database on `127.0.0.1:8093`. Verified behavior included owner sign-in, four real lane controls, lane switching to Grants and SBA Programs, 8 bounded field nodes and 40 decision controls, keyboard ArrowRight focus movement, lane-specific profile and anatomy rendering, Matching Engine 3.0 decomposition and correction controls, connection conversion, team and pursuit persistence, synchronized workflow/human `GO`, readable empty/error states, and public-profile private-field exclusion.

At 1440x1000 and 390x844, every sampled route had `scrollWidth == clientWidth`. The mobile match grid collapsed to one column. Console errors and warnings were empty. The browser reported `prefers-reduced-motion: reduce` false and did not provide media emulation, so reduced-motion support is claimed only from the passing CSS/JavaScript contract test.

Sixteen final viewport screenshots are stored in `screenshots/integrated-platform/`, covering sign-in, organization profile/onboarding, professional profile, Contracts/Grant/SBA fields, decision anatomy, Capability Bridge, collaborator, connections, pursuits, marketplace, error, mobile field, mobile matching, and empty state. Full-page sticky-header captures were rejected because the browser tool stitched repeated strips; the preserved images are clean viewport evidence.

No live SAM.gov, Simpler.Grants.gov, SBA, or paid GPT-5.6 request was made in this integration pass. Core evaluation and matching validation used deterministic rules and fixtures.

Licensing review found no existing repository-wide license. Installed dependency metadata was recorded in `THIRD_PARTY_NOTICES.md`; selecting Swambok's own public license remains an explicit human action before publication.

## Complete Experience Validation

Branch preservation:

- Created `build-week-complete-experience` directly from `e1627b6`.
- Existing validated branches, `main`, and tags were not moved or rewritten.
- No command targeted `P:\docker\ctg_scanner`.

Focused validation:

```powershell
.\.venv\Scripts\python.exe -m pytest tests_swambok\test_integrated_platform.py tests_swambok\test_field_experience.py -q
.\.venv\Scripts\python.exe -m pytest tests_swambok\test_complete_experience.py -q
```

Results: 16 existing integration/field tests passed and 8 new complete-experience tests passed. The first complete-suite run produced 63 passes and five failures, all established text-marker contracts. Those labels were restored in contextual or screen-reader text. The concluding suite passed **68 tests in 194.89 seconds**. Pytest again emitted only the known post-success Windows `pytest-current` cleanup warning after exit code 0.

The loopback development server at `127.0.0.1:8193` returned:

```json
{"status":"ok","database":"ok","schema":5,"mode":"demo","version":"0.2.0"}
```

The in-app browser runtime could not attach because its local Node kernel was denied access while resolving the desktop runtime path under the user's local application-data directory (`EPERM`). Browser screenshots, console inspection, collision inspection, and media emulation are therefore not claimed. Automated HTML route tests, CSP-preserving external script structure, semantic controls, mobile CSS contracts, keyboard logic, reduced-motion rules, and fallback presence passed.

Additional validation:

- Python compilation passed.
- JavaScript syntax validation passed.
- `git diff --check` passed with line-ending notices only.
- Tracked-file private-key, OpenAI-key, AWS-key, and populated SAM-key scan passed.
- Login returned HTTP 200 with the existing strict CSP and no inline script.
- A fresh database applied migrations 1 through 5.
- Two consecutive deterministic resets each produced 4 users, 4 organizations, 5 profiles, and 12 opportunities; final lane counts were 12 organization lanes and 11 profile lane extensions.
- Image `swambok-complete-experience-validation:local` built successfully.
- Container `swambok-complete-experience-validation` ran as `uid=100(swambok) gid=101(swambok)`, with `no-new-privileges`, loopback-only `127.0.0.1:8194`, and schema-5 healthy status before and after restart. The first post-restart request at four seconds hit startup; bounded health polling reached `healthy` and the endpoint returned valid JSON.

## Unified Navigation Validation

Preservation and scope:

- Branch `build-week-unified-navigation` was created directly from protected commit `b455abb`.
- No backend decision, matching, workflow, source, authorization, tenant, or fixture semantics changed.
- No command targeted `P:\docker\ctg_scanner`.

Automated results:

- **75 tests passed in 205.51 seconds**.
- The seven added tests cover public/authenticated headers, active route, role-gated destinations, organization and lane state, environment state, notifications, account/sign-out controls, professional authorization, representative routes, mobile contracts, focus contracts, and absence of the permanent sidebar.
- Python compilation, JavaScript syntax, `git diff --check`, and tracked-file secret scanning passed.
- Pytest emitted only the known post-success Windows `pytest-current` cleanup warning after exit code 0.

Fresh deterministic setup:

- Migrations 1 through 5 applied to an isolated database.
- Two consecutive resets each produced 4 users, 4 organizations, 5 profiles, and 12 opportunities.
- Final counts included 12 organization lanes and 11 profile lane extensions.

Browser validation:

- Desktop viewport: one 64px identity ribbon plus one 46px operating ribbon; `main` began exactly at the 110px header boundary.
- Mobile viewport: 58px identity ribbon and controlled operating rail; document width equaled client width.
- Tablet viewport: both ribbons remained visible with no document overflow.
- Every sampled route had one global header and zero `.sidebar` elements.
- Active primary and More-menu routes were correct.
- Mobile direct navigation to Collaborators centered the active route inside the scroll rail.
- The closed More menu exposed no child content; the open menu remained inside the viewport.
- Browser console warnings and errors were empty.
- Browser keyboard focus dispatch did not advance through the in-app controller; semantic native controls, focus CSS, and automated keyboard contracts passed, but successful manual Tab traversal is not claimed.

Docker validation:

- Image: `swambok-unified-navigation-validation:local`.
- Container: `swambok-unified-navigation-validation`.
- Runtime user: `uid=100(swambok) gid=101(swambok)`.
- Security: `no-new-privileges:true`.
- Binding: `127.0.0.1:8196`.
- Health before and after restart: schema 5, deterministic demo mode, version 0.2.0.
- Docker-rendered login had two ribbons, no sidebar, no inline scripts, no overflow, and no console errors.

Screenshots are stored under `screenshots/unified-navigation/` and listed in `docs/design/COMPLETE_EXPERIENCE_CONTACT_SHEET.md`.

## Submission Documentation Validation

- Created `build-week-submission-documentation` directly from selected product commit `8095b48`; no application, migration, fixture, script, Docker, or Compose file changed.
- Created all 18 required files under `docs/submission/` and aligned README plus four existing documentation records.
- Checked 19 README/submission Markdown files: all local links resolved.
- Verified every screenshot path named in the screenshot plan exists.
- Placeholder audit found only the documented human dependencies for final URLs, session ID, deadline, and draft license values.
- Private-key, OpenAI-key, AWS-key, and populated SAM-key pattern scan returned no hits.
- Python compilation and JavaScript syntax checks passed.
- Full preservation suite result: **75 passed in 209.15 seconds**.
- Pytest emitted the known Windows `pytest-current` cleanup `PermissionError` after exit code 0; no test failed.
- `git diff --check` passed with line-ending notices only.
- No external deployment, repository publication, license finalization, judge invitation, video upload, paid call, or contest submission occurred.

## Submission Execution Validation

On 2026-07-19, `build-week-submission-execution` was created directly from documentation commit `2933326`. The pass performed the locally executable submission work rather than relying on the existing document inventory.

- Captured 18 final deterministic desktop/mobile screenshots and recorded dimensions plus SHA-256 hashes in `docs/submission/SUBMISSION_EXECUTION_REPORT.md`.
- Completed the browser path through login, field, decision, match, accepted connection, team formation, and detailed pursuit.
- Audited 12 representative routes for landmarks, headings, accessible names, duplicate IDs, overflow, legacy sidebar markup, and console output.
- Found and repaired nine unnamed reviewer-confirmation checkboxes; rebuilt output had 56 named controls and zero unnamed controls.
- Exercised Opportunity Field arrow-key movement and mobile navigation disclosure; manual sequential Tab and screen-reader review remain human checks.
- Built and restarted an isolated non-root Docker container on `127.0.0.1:8197`; schema 5, deterministic mode, and version 0.2.0 remained healthy.
- Verified local CSP, frame denial, MIME protection, permissions policy, Compose configuration, full-history secret patterns, and Git object integrity.
- Repaired `scripts/setup.ps1` so migration and seed commands always execute from its own project root.
- From disposable clean clone `submission-execution-clean-clone-20260719-b`, applied migrations 1-5, reset fixtures to 4 users/4 organizations/5 profiles/12 opportunities, passed **76 tests in 192.89 seconds**, returned healthy schema-5 demo output, and built `swambok-submission-clean-clone-b:local`.
- Final main-workspace validation passed Python compilation, one JavaScript syntax check, **76 tests in 190.09 seconds**, and schema-5 deterministic health.
- Pytest emitted only the known post-success Windows `pytest-current` cleanup warning after exit code 0.
- No command modified `P:\docker\ctg_scanner`; no external deployment, publication, license approval, video upload, paid call, or contest submission occurred.

## Public Repository Preparation Validation

On 2026-07-19, `build-week-public-repository` was created directly from submission-execution commit `f864522`.

- During the initial preparation attempt, bare `gh` was unavailable on the Codex process path; later publication used verified GitHub CLI 2.96.0 at its absolute installation path.
- The connected GitHub app reported login `ExoBoxServer`, no display name, and no installed repositories. Because this did not prove Alexander's intended owner identity, no repository, remote, push, tag, release, or public exposure was created.
- Local Git inventory found 208 tracked files totaling 5,259,549 bytes before preparation; the largest tracked file was 342,607 bytes.
- Referenced history had 11 commits, one safe `build-week@local.invalid` author identity, no remote, submodule, LFS object, tracked archive/database/key/certificate, or executable-mode file.
- Working-tree credential scanning found no live secret. Two history matches were reviewed safe literals: a masking regex and a temporary `SAM_API_KEY=from-file` test value.
- PII review found fixture-only `.demo`/`.test` addresses and no personal phone or postal address in repository content. The ignored `.env` matched `.env.example` and contained blank API keys.
- Added portable judge instructions, an initial publication-status notice, repository security guidance, GitHub Release notes, a public exposure report, and a reproducible judge ZIP script; Apache License 2.0 later superseded the initial notice.
- Python compilation, JavaScript syntax, PowerShell parsing, Compose configuration, and 74-file Markdown link checks passed.
- Full candidate suite: **76 passed in 216.16 seconds** with healthy schema-5 deterministic output. The known Windows pytest cleanup warning followed exit code 0.
- Public remote clone, release download, and GitHub rendering were not claimed during this historical preparation stage; the later publication validation below completed all three.
- Candidate judge ZIP from `2ac98a9` contained 216 files, matched its embedded manifest, exposed no live secret/runtime artifact, and had SHA-256 `ccdc18123e6910b34e88123a9750b6da98ad6c832f0215d7d0f84d746ea6770c`.
- From an extraction outside the source workspace, migrations 1-5 and deterministic reset succeeded, **76 tests passed in 228.35 seconds**, and health used the extracted database path.
- A fresh Docker image built from that extraction; its non-root/no-new-privileges container returned schema-5 demo health on loopback and shut down cleanly.
- The candidate ZIP is not an uploadable final asset because verified GitHub URL tokens are unresolved; regenerate and revalidate it after publication.

## Public Repository Publication Validation

On 2026-07-19, publication resumed after GitHub CLI 2.96.0 and authorized owner `ExoBoxServer` were verified.

- Public repository: `https://github.com/ExoBoxServer/Swambok`; visibility `PUBLIC`; default branch `main`; no homepage.
- Release source: `c03eddf1623affbc434328a216b24e9d5a463eb0`; annotated tag `v0.2.0-build-week`; release published `2026-07-19T22:09:18Z`.
- Final ZIP: 3,831,725 bytes; 217 embedded manifest entries; zero mismatches or forbidden runtime/secret artifacts.
- Local, GitHub-reported, and anonymous-download SHA-256 all matched `67a30ddb46a11602907abdcb487158f82c375f14be3f8fe1e5402a3acdcbb853`.
- Credential-disabled `--no-local` public clone opened on `main` at the release source commit.
- Public-clone Windows setup applied migrations 1-5 and reset 4 users, 4 organizations, 5 profiles, and 12 opportunities.
- Public-clone full suite: **76 passed in 217.48 seconds**; focused deterministic judge journey: **1 passed in 4.79 seconds**. Both commands exited 0 with only the documented Windows pytest cleanup warning.
- Public-clone Docker build succeeded; fresh isolated volume returned schema-5 demo/version-0.2.0 health, ran as `uid=100(swambok) gid=101(swambok)` with `no-new-privileges:true`, and served deterministic Field Entry on `127.0.0.1:8199`.
- Validation resources were removed and port 8199 released; the unrelated listener on documented port 8092 was not disturbed.
- Repository/release/raw README/raw license/representative screenshot returned HTTP 200; all 18 public submission screenshots passed; 86 relative Markdown links across 76 files had zero failures.
- No public hosted application, live API acceptance, paid model call, production claim, or contest submission occurred. No publication action targeted `P:\docker\ctg_scanner`.
