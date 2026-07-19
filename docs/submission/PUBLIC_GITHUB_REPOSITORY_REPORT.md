# Public GitHub Repository Report

Status: **published and independently validated**

Published and validated: 2026-07-19

## Public Coordinates

- Owner: `ExoBoxServer`
- Repository: `https://github.com/ExoBoxServer/Swambok`
- Visibility: public
- Description: `Structured opportunity intelligence and pursuit decision support for federal contracting teams.`
- Homepage: unset; the selected route is public source plus a local judge build.
- Default branch: `main`
- Publication branch: `build-week-public-repository`
- Release source commit: `c03eddf1623affbc434328a216b24e9d5a463eb0`
- Release tag: `v0.2.0-build-week`
- Release: `https://github.com/ExoBoxServer/Swambok/releases/tag/v0.2.0-build-week`
- Release published: `2026-07-19T22:09:18Z`
- Release asset: `swambok-build-week-judge-test-build.zip` (3,831,725 bytes)
- Verified SHA-256: `67a30ddb46a11602907abdcb487158f82c375f14be3f8fe1e5402a3acdcbb853`

The release tag is annotated and peels to the exact release source commit above. The later publication-evidence commit advances `main` and `build-week-public-repository`; it does not move the release tag or alter the uploaded asset.

## Published Provenance

The following branches were pushed without force:

- `main`
- `build-week-public-repository`
- `build-week-submission-execution`
- `build-week-submission-documentation`
- `build-week-submission-final`
- `build-week-unified-navigation`
- `build-week-complete-experience`
- `build-week-integrated-platform`
- `build-week-hyper-engineered-platform`
- `build-week-experience-breakthrough`

Existing validation tags were preserved and pushed:

- `swambok-integrated-platform-validated-2026-07-17`
- `swambok-opportunity-field-validated-2026-07-17`
- `swambok-opportunity-os-validated-2026-07-17`
- `swambok-p0-validated-2026-07-17`
- `swambok-submission-final-2026-07-17`
- `v0.2.0-build-week`

Repository topics are `codex`, `decision-support`, `docker`, `federal-contracting`, `gpt-5-6`, `javascript`, `opportunity-management`, and `python`. Issues and wiki were left disabled. No unrelated remote was replaced and no Git bundle was uploaded.

## Exposure and License Audit

- Referenced history contains one safe `build-week@local.invalid` author identity and no tracked live environment, database, archive, key, certificate, log, virtual environment, cache, or executable binary.
- Working-tree credential scanning found no live secret. Reviewed history matches were safe test/redaction literals, not credentials.
- PII review found fixture-only `.demo` and `.test` addresses and no personal phone or postal address in public product data.
- The ignored local `.env` matched `.env.example`; optional SAM, Grants, and OpenAI keys were blank.
- Production provenance paths occur only in private historical documentation; public judge commands have no `Q:` or `P:` runtime dependency.
- Apache License 2.0 exactly matches the official license text after line-ending normalization. Copyright is `Copyright 2026 Alexander Dahl`; `NOTICE`, `LICENSE_STATUS.md`, and `THIRD_PARTY_NOTICES.md` remain separate and linked.
- Only the five registered human/external placeholders remain. No publication URL, commit, checksum, license, or copyright placeholder remains.

## Release Asset Verification

The Windows PowerShell release script initially failed because PowerShell 5.1 lacks `[System.IO.Path]::GetRelativePath`. Commit `c03eddf` replaced that call with a compatible bounded substring operation; the script then completed successfully under Windows PowerShell.

The final ZIP was generated from clean commit `c03eddf` and independently extracted outside `Q:\Swambok`:

- 217 embedded manifest entries and 218 total files including the manifest;
- zero missing or mismatched manifest files;
- `LICENSE`, `NOTICE`, `LICENSE_STATUS.md`, `THIRD_PARTY_NOTICES.md`, `START_HERE.md`, and `JUDGE_BUILD_MANIFEST.sha256` present;
- no `.git`, live `.env`, database, virtual environment, cache, key, certificate, log, bundle, or package directory;
- no unresolved publication tokens;
- only the five approved human/external placeholders.

GitHub reported the uploaded ZIP digest as the expected SHA-256. A fresh unauthenticated HTTPS download produced 3,831,725 bytes and the exact same hash. The 107-byte checksum manifest was the only additional release asset.

## Anonymous Public Clone Validation

A fresh clone was made with terminal prompts disabled, credential helpers disabled, and `--no-local` into:

`C:\Users\eclip\Documents\Codex\swambok-public-clone-d311bda1893946c3b328da936a4d701c`

The clone opened on `main` at `c03eddf` before this evidence update and used only `https://github.com/ExoBoxServer/Swambok.git` as origin.

Observed Windows results:

- `scripts\setup.ps1 -ResetDemo` installed pinned dependencies and applied migrations 1 through 5.
- Reset produced 4 users, 4 organizations, 5 profiles, and 12 opportunities in the clone-local database.
- `scripts\validate.ps1` passed all **76 tests in 217.48 seconds** and returned schema-5 demo health.
- The focused `test_full_deterministic_demo_journey` passed independently in **4.79 seconds**.
- Pytest emitted only the documented post-success Windows `pytest-current` cleanup `PermissionError`; both commands exited 0.

Observed Docker results from the same public clone:

- Compose configuration and image build succeeded.
- An isolated fresh volume ran on `127.0.0.1:8199` because documented port 8092 was already occupied and was not disturbed.
- Health returned status `ok`, schema 5, demo mode, and version 0.2.0.
- Runtime identity was `uid=100(swambok) gid=101(swambok)` with `no-new-privileges:true`.
- `/presentation` returned HTTP 200 and the deterministic business-owner entry.
- The validation container, network, and volume were removed; port 8199 was released with zero residual validation resources.

## Public Rendering and Link Audit

- Repository page, release page, raw README, raw license, and representative screenshot returned HTTP 200 without repository authentication.
- All 18 `screenshots/submission-execution/*.png` files returned HTTP 200 from public `main`.
- Across 76 Markdown files, 86 repository-relative links resolved and zero were broken.
- README, `START_HERE.md`, and judge quick-start instructions contained no `Q:` or `P:` runtime dependency.
- The deterministic route requires no paid API credential and does not claim live SAM.gov, Simpler.Grants.gov, or GPT-5.6 acceptance.

## Boundary

This report verifies a public source repository and downloadable local judge build. It does not claim a hosted Swambok deployment, production readiness, contest eligibility, contest submission, live third-party API acceptance, paid model execution, independent security certification, or complete manual accessibility certification. `P:\docker\ctg_scanner` was not accessed or modified during publication execution.
