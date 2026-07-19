# Submission Execution Report

Date: 2026-07-19

Branch: `build-week-submission-execution`

Base commit: `2933326d772d062929d030bd649a4449b305847a`

## Outcome

The locally executable submission-preparation work is complete. This pass captured final deterministic screenshots, exercised the complete browser journey, audited accessibility and responsive behavior, repaired one accessible-name defect, repaired one clean-clone setup defect, validated repository history and placeholders, and proved Windows and Docker startup from a disposable clone.

No public deployment, remote repository, license approval, external account action, video publication, paid API call, or contest submission occurred. `P:\docker\ctg_scanner` was not modified.

## Runtime and Journey

- Built image `swambok-submission-execution-validation:local` and ran isolated container `swambok-submission-execution-validation` on `127.0.0.1:8197`.
- Health returned status `ok`, schema `5`, mode `demo`, and version `0.2.0`.
- Runtime identity was `uid=100(swambok) gid=101(swambok)` with `no-new-privileges:true`.
- Completed the actual owner login, Opportunity Field, Zero Trust Decision Structure, Sentinel Ridge Capability Bridge, connection request, recipient acceptance, pursuit-team formation, and Pursuit Space creation path.
- The resulting combined team evaluation displayed fit 100, confidence 95, and readiness 82 in deterministic fixture state.
- Container restart returned to healthy status.

## Screenshot Evidence

All files are under `screenshots/submission-execution/` and contain deterministic fixture identities only.

| File | Dimensions | SHA-256 |
|---|---:|---|
| `01-field-entry.png` | 1026x990 | `017cef8ae447ce2997f67fbeac59528ab9f7204582e986b3bd73d56dc5f7d4ec` |
| `02-opportunity-field.png` | 1026x990 | `4a1f86d4c3c4e6526391ddba289d168d9b9a8ae73547ab695378cec15f075513` |
| `03-decision-structure.png` | 1026x990 | `abeeb75053746a0be30562749fa334f356acc2926bbe3b8a51e943ae1df82607` |
| `04-capability-bridge.png` | 1026x990 | `5119571472b9f2a39bcf8dd5f06cf04280034296be317a302e502ffeccdacf0a` |
| `05-market-scan.png` | 1026x990 | `f96b06c5a6a63d5359766ec545ee4fab72ed54b4e1eaf2b03d9312d26a9bf2cd` |
| `06-field-events.png` | 1026x990 | `e7456408145f1a5bd447c91fdea8db8f9bfda6d20099135986887bd5179d8f3e` |
| `07-pursuit-space.png` | 1026x990 | `6f32afbbfa4fda19f4910d9b3c07a959e9925199700ccf9bbabb3a6bb495b868` |
| `08-relationship-channels.png` | 1036x1000 | `80d4e65a250ac2402cc377d226691878baca7679e88a3ec05f9bc3df7a012e37` |
| `09-organization-signal-map.png` | 1026x990 | `7ac3c72cce67d1328a7dfb8c09776500b23ca8cd63acc546e7ba4cc71693bf74` |
| `10-opportunity-telemetry.png` | 1026x990 | `1cbf5f16425a50c3fc7fe41653263f0202c4fca5a04e2a384e5f98af44ad37b2` |
| `11-system-calibration.png` | 1026x990 | `1efacc77176719255e46e7c570f848e0e987a3a8d48e7a6c96e3a313b11fa114` |
| `12-empty-state.png` | 1036x1000 | `cb2e4b5d224585021d5c76f703d19d698fe45e38e3cd285af1e95de67a1d5475` |
| `13-professional-signature.png` | 1026x990 | `0cc1c4d4694ceb93731a2c5c8bfbf8525d870435338dbf92ea6678d4d55fe537` |
| `14-network-control.png` | 1026x990 | `ccce57d7dac5dc394fb4ce1b8e2945d568fb4fb47d2c89f70919b0768b402be8` |
| `15-mobile-field-entry.png` | 375x362 | `b8ca8be6a59c0ba1cdadde485ee252089499e2d2c5fac1f22407ba7c6f0c7033` |
| `16-mobile-capability-bridge.png` | 375x811 | `56320434df0036c0b031a1919fa3a5a3f970281b8c8f959d74af4f03690951f8` |
| `17-mobile-navigation-menu.png` | 375x811 | `28d8ba3228ec87feee4d26a817b53c8372a51c31d8ae51d3a0c9fac402e084f7` |
| `18-error-state.png` | 1036x1000 | `b4c636b74351d5617ded90b0d2cfbd9916a9bde7f75dec47be12cca4fd3a30db` |

## Accessibility and Browser Audit

- Sampled 12 public, authenticated, professional, and administrative routes.
- Every sampled route had one `main`, one `h1`, a skip link, no duplicate IDs, no unnamed links, no horizontal overflow, no legacy `.sidebar`, and no browser console warnings or errors.
- The first detailed pursuit audit found nine unnamed reviewer-confirmation checkboxes. Each now receives an opportunity-specific `aria-label`, with a regression assertion in `test_field_experience.py`.
- The rebuilt pursuit page exposed 56 named controls and zero unnamed controls.
- Opportunity Field keyboard logic was exercised directly: `ArrowRight` moved the active field node and updated expanded state.
- Mobile Field Entry, Capability Bridge, and navigation disclosure had zero document overflow; the open menu stayed inside the viewport.
- Reduced-motion and keyboard contracts remain covered by automated tests. The in-app controller did not advance sequential native Tab focus, so successful manual sequential Tab and screen-reader review are not claimed.

## Repository and Hosting Readiness

- `git fsck --full` found no corruption; three unreachable objects were reported as dangling and do not affect referenced history.
- Referenced Git history contained no credential-pattern hits. `.env.example` was the only history path matching the sensitive environment-file class.
- No Git remote or project license was configured during this historical pass. A later publication pass superseded that state with approved Apache License 2.0 and `Copyright 2026 Alexander Dahl`.
- `docker compose config --quiet` passed without printing resolved secrets.
- Local `/login` returned HTTP 200 with CSP, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, and Permissions Policy.
- `X-Robots-Tag` is not emitted locally and must be configured before external judge exposure.
- The local container is not configured with a read-only root filesystem and its direct restart policy is `no`; host-specific hardening and orchestration remain deployment decisions.

## Clean-Clone Proof

A disposable clone at `Q:\Swambok\data\submission-execution-clean-clone-20260719-b` was assembled from base `2933326` plus the execution candidate and committed locally for validation only.

- Clone parent: `2933326d772d062929d030bd649a4449b305847a`.
- Clone status before setup: clean.
- `scripts/setup.ps1 -ResetDemo` applied migrations 1 through 5 to the clone's own `data\swambok.db` and seeded 4 users, 4 organizations, 5 profiles, and 12 opportunities.
- `scripts/validate.ps1` completed with **76 passed in 192.89 seconds** and healthy schema-5 demo output.
- `docker build -t swambok-submission-clean-clone-b:local .` succeeded.
- Pytest emitted the known Windows `pytest-current` cleanup `PermissionError` after exit code 0; it did not fail the suite.

This proof exposed and repaired an operator defect: `scripts/setup.ps1` previously did not change to its project root before migration and seed commands. It now mirrors `validate.ps1` and `run-demo.ps1`, and a regression test enforces command ordering.

The final main-workspace validation then passed Python compilation, one JavaScript syntax check, **76 tests in 190.09 seconds**, and schema-5 deterministic health.

## Command Incidents

- An initial `git cat-file -e 2933326^{commit}` invocation was parsed by PowerShell and returned `error: unknown switch 'n'`; verification was repeated successfully with `git rev-parse --verify '2933326^{commit}'`.
- A proposed recursive disposable-clone removal command was rejected by command policy before execution. No deletion occurred; unique clone paths were used instead.
- The first second-clone orchestration used a one-second wrapper timeout and returned exit 124 immediately after cloning. Inspection showed only the clone operation completed; copying and validation were then run as explicit bounded commands.
- The first final-suite wrapper also used the short bound and returned exit 124 before completion. The identical checks were rerun with a ten-minute bound and completed successfully in 193.1 seconds total.

## Residual Human Gates

The only remaining actions are listed in `OPEN_ITEMS_FOR_ALEXANDER.md` and the five unresolved values are controlled by `SUBMISSION_PLACEHOLDER_REGISTER.md`. They require owner decisions, legal approval, recording, contest-site access, or human accessibility/security review.

## Public Repository Continuation

The subsequent `build-week-public-repository` pass preserved this commit, applied the approved Apache License 2.0, published `https://github.com/ExoBoxServer/Swambok`, and released the verified judge build as `v0.2.0-build-week`. A credential-disabled public clone passed setup, migrations 1-5, deterministic reset, 76 tests, the focused judge journey, Docker build/runtime checks, public link checks, and screenshot checks. See `PUBLIC_GITHUB_REPOSITORY_REPORT.md` for exact commits, hash, timestamps, and validation evidence.
