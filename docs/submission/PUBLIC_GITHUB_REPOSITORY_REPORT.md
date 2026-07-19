# Public GitHub Repository Report

Status: **public repository package prepared locally; publication blocked**

Prepared: 2026-07-19

## Publication Gate

- Local branch: `build-week-public-repository`
- Starting commit: `f864522097546aeb3d734e0823471202a5d7ced6`
- Intended repository name: `Swambok`
- Intended description: `Structured opportunity intelligence and pursuit decision support for federal contracting teams.`
- Intended visibility: public
- Intended default branch: `build-week-public-repository`
- GitHub CLI: unavailable; `gh --version` returned that `gh` is not recognized.
- Connected GitHub identity: `ExoBoxServer` (`id 173858708`), no profile name, no installed repositories.
- Identity decision: the connected identity is not proven to be Alexander's intended publication account, so no repository was created and no remote was added.
- Public repository URL: `[[REPOSITORY_URL_REQUIRED]]`
- GitHub Release URL: `[[RELEASE_URL_REQUIRED]]`

## Local Exposure Audit

- Tracked tree: 208 files and 5,259,549 bytes before this preparation pass; largest tracked file was 342,607 bytes.
- Repository working directory occupied 348,587,445 bytes because ignored virtual environments, local databases, output archives, and disposable validation clones were present; none are tracked.
- Git history: 11 commits at audit time, one safe `build-week@local.invalid` author identity, no configured remote, no submodules, no Git LFS objects, no tracked archives/databases/keys/certificates/executables.
- Working-tree credential scan: no live credential-pattern hits.
- History scan: two reviewed safe test/redaction literals, not credentials: a SAM key masking regex and `SAM_API_KEY=from-file` in a temporary test fixture.
- Ignored `.env`: untracked, ignored, byte-identical to `.env.example`, blank optional API keys, development-only secret placeholder.
- PII scan: fixture-only `.demo` and `.test` addresses; no personal phone number or postal-address result. GitHub connector profile data was not copied into product fixtures or public screenshots.
- Screenshots: 57 tracked PNG files, 4,380,633 bytes; final submission captures were previously visually reviewed as deterministic fixture state. PNG property records contained image table data, not text profile metadata.
- Object integrity: `git fsck --full` found no corruption; two unreachable blobs and one unreachable tag remain local housekeeping objects and are not referenced by published history.
- Production provenance paths remain only where needed to document the inherited baseline and read-only boundary. Judge commands use repository-relative paths.

## Intended Publication Set

The judge-ready branch contains the full linear provenance for baseline `fc31ac5`, validated product `8095b48`, submission documentation `2933326`, submission execution `f864522`, and this preparation commit. The safe publication plan is the judge-ready branch plus existing validated milestone tags. Unnecessary local branch names and the Git bundle are not release assets.

Suggested topics: `federal-contracting`, `opportunity-management`, `decision-support`, `python`, `javascript`, `docker`, `codex`, `gpt-5-6`.

## License Status

No project reuse license has been approved. `LICENSE_STATUS.md` states that source is viewable for evaluation and contest judging while copying, modification, redistribution, and commercial reuse are not granted. Third-party notices remain separate.

## Local Candidate Validation

- Python compilation, JavaScript syntax, PowerShell release-script parsing, and `docker compose config --quiet` passed.
- All **76 tests passed in 216.16 seconds**; health returned schema 5 in deterministic demo mode.
- Pytest emitted only the known post-success Windows `pytest-current` cleanup warning after exit code 0.
- Seventy-four Markdown files had zero broken repository-relative links before the preparation commit.
- Public judge commands contain no local drive dependency; remaining `P:`/`Q:` references are factual provenance or internal validation records.
- Public remote clone, release download, and GitHub-rendered checks are not claimed because publication is blocked.

## Candidate Judge Build

- Source commit: `2ac98a9d1599af291e1e881bd0ae23718219df34`
- Asset: `swambok-build-week-judge-test-build.zip`
- Local candidate SHA-256: `ccdc18123e6910b34e88123a9750b6da98ad6c832f0215d7d0f84d746ea6770c`
- Inventory: 216 files including `START_HERE.md`, `LICENSE_STATUS.md`, and `JUDGE_BUILD_MANIFEST.sha256`; no `.git`, live `.env`, database, virtual environment, cache, key, certificate, bundle, or live secret.
- Embedded manifest: zero missing or mismatched files.
- Independent extraction outside the source workspace: migrations 1-5 applied to the extracted directory, deterministic reset produced 4 users/4 organizations/5 profiles/12 opportunities, and **76 tests passed in 228.35 seconds**.
- Independent extracted Docker build: succeeded; container ran as `uid=100(swambok) gid=101(swambok)` with `no-new-privileges:true`, returned healthy schema-5 demo/version-0.2.0 JSON on `127.0.0.1:8198`, and stopped cleanly.

This is not the final upload asset because the package still contains registered repository/release tokens. After GitHub publication, replace verified URLs, commit those updates, regenerate the ZIP, repeat the inventory/hash checks, and upload only that final artifact.

## Remaining Publication Proof

These fields must be completed only after Alexander confirms the intended account and installs/authenticates GitHub CLI:

- authenticated GitHub owner;
- public repository and release URLs;
- publication commit;
- branches and tags actually pushed;
- public visibility and default-branch verification;
- anonymous remote clone;
- public-clone tests, Docker, migration, fixture, health, and judge journey;
- release upload and unauthenticated download verification.
