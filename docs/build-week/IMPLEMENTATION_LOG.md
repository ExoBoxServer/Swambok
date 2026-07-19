# Implementation Log

## 2026-07-17 - Baseline

- Validated the production reference path and treated it as read-only.
- Inspected architecture, dependencies, tests, configuration, runtime directories, generated artifacts, databases, and secret-bearing files.
- Copied 120 reusable files to `Q:\Swambok` with evidence-based exclusions.
- Removed copied production-only runtime configuration.
- Recorded provenance, initial scope, human decisions, source hashes, and security review.

## 2026-07-17 - Product Foundation

- Initialized the independent Git repository and committed the copied scanner as pre-existing baseline commit `fc31ac5`.
- Added a versioned SQLite schema for organizations, users, memberships, sessions, profiles, normalized opportunities, evaluations, decisions, searches, connections, teams, pursuits, tasks, notes, source runs, and audit events.
- Added deterministic contract, grant, teaming, profile, and labeled-evaluation fixtures.
- Implemented fixture, SAM.gov, and Simpler.Grants.gov source adapters behind a stable source interface.
- Implemented deterministic eligibility gates, fit, confidence, risks, unknowns, evidence, capability gaps, recommendations, collaborator matching, and combined-team evaluation.
- Added optional GPT-5.6 Sol structured extraction with strict schema validation, bounded retries, timeouts, injection-resistant framing, provenance, and deterministic fallback.

## 2026-07-17 - Complete P0 Journey

- Added PBKDF2 authentication, opaque server-side sessions, CSRF protection, organization membership, admin gates, and tenant-scoped pursuit access.
- Built the opportunity command center, discovery filters, keyboard-accessible decision deck, opportunity evidence view, profile editor, collaborator marketplace, connection workflow, pursuit teams, workspace, checklist, notes, audit timeline, and human go/no-go states.
- Seeded four demo users, four organizations, five profiles, and eight opportunities.
- Completed the deterministic flow from opportunity decisions through a Sentinel Ridge connection, combined-team fit of 100, zero remaining capability gaps, pursuit creation, and human `GO`.

## 2026-07-17 - Stabilization

- Removed the inherited scanner's public application, operator scripts, tests, and product documentation from the active tree while preserving them in the baseline commit and private provenance records.
- Added Windows setup/launch/validation scripts, a non-root Docker image, loopback-only Compose deployment, health checks, safe example configuration, and operator documentation.
- Ran fresh migrations, deterministic seed, fixture ingestion, 31 focused tests, seven labeled evaluations, credential/branding scans, Docker health validation, and desktop/mobile browser checks.
- Repaired a mobile grid min-content overflow discovered during browser QA and captured final screenshots under `screenshots/`.
- Committed the complete product/runtime change as `baa7a12` (`feat: build complete Swambok opportunity pursuit platform`).

## 2026-07-17 - Experience Breakthrough

- Preserved validated P0 with tag `swambok-p0-validated-2026-07-17` and created isolated branch `build-week-experience-breakthrough`; `main` remains at the validated P0 documentation commit.
- Replaced the conventional command center with the Opportunity Field: deterministic spatial fit bands, relationship paths, blocker and uncertainty states, layered opportunity anatomy, and five semantic decision controls.
- Made opportunity-specific collaborator matching visible as a capability bridge that closes only satisfied gaps and leaves risks or unknowns unresolved.
- Reorganized formed pursuits into Pursuit Space while retaining tasks, notes, evidence, audit history, and explicit human go/no-go controls.
- Kept search, profiles, connections, administration, and other support routes conventional by design.
- Added progressive fallback, keyboard traversal, reduced-motion behavior, responsive geometry, design documentation, focused tests, and desktop/mobile screenshots.
- Passed 36 automated tests and the complete browser journey on desktop and mobile with no console errors, no document overflow, and no spatial card/core collisions.

## 2026-07-17 - Opportunity Operating System

- Preserved Opportunity Field commit `a9ca68f` with annotated tag `swambok-opportunity-field-validated-2026-07-17` and branched to `build-week-hyper-engineered-platform`; `main` remained unchanged.
- Added migrations for capability ontology, profile fact candidates and visibility, raw source provenance, source diagnostics, versioned requirements and amendments, evaluation readiness/eligibility/staleness, pursuit governance, notifications, watches, preferences, capture briefs, feature flags, login throttling, connection lifecycle, and audit-chain integrity.
- Added conservative ontology and source-backed requirement intelligence, Decision Engine 2.0, bounded Team Assembly Engine, opportunity comparison, controlled command search, operational analytics, capture briefs, source health, in-app notifications, Opportunity Field modes, and presentation reset.
- Expanded onboarding, Opportunity Anatomy, collaborator contribution, Pursuit Space requirements/risk/checkpoint controls, administration, responsive styling, and strict-CSP JavaScript interactions.
- Corrected fixture trust language from `verified` to `demo-confirmed` and added audited profile visibility plus pending/accepted/declined/withdrawn/expired/converted connection states.
- Added 13 focused Opportunity Operating System tests while preserving the earlier 36 tests; the final suite contains 49 passing tests.
- Rebuilt and restart-tested the non-root Docker runtime at schema 4/application 0.2.0, then completed desktop/mobile browser rehearsal.
- Corrected a browser-discovered governance defect by requiring accepted opportunity-specific connections before any external profile can join a team.

## 2026-07-17 - Integrated Platform Branch

- Confirmed a clean worktree and preserved Opportunity OS commit `d7ddb7a` with its existing annotated tag.
- Created `build-week-integrated-platform` directly from `d7ddb7a`; `main`, submission-final, and prior validated branches remain unchanged.
- Began schema-5 integration around normalized opportunity families, configurable organization lanes, shared profile extensions, Matching Engine 3.0 records, and formal workflow transitions.
- Added deterministic family/subtype classification for procurement, grant, SBA-program, and collaboration opportunities while preserving source notice types.
- Added session-scoped organization and lane selection, organization lane activation, public/private lane extensions, lane-specific anatomy, and pursuit task templates.
- Replaced tag-only collaborator ranking with Matching Engine 3.0 incremental contribution, combined evaluation, availability, remote/location, strategy, trust, conflict, evidence, and version outputs.
- Added persisted match records and audited correction feedback without overwriting verified facts.
- Formalized connection, pursuit, requirement, and SBA workflow transitions in domain rules and database constraints; external team members require accepted opportunity-specific connections.
- Unified sign-in, navigation, profiles, discovery, matching, connections, and pursuits around the Opportunity Field visual grammar.
- Expanded deterministic fixtures from 8 to 12 opportunities and added a 20-case integration evaluation catalog.
- Repaired browser-discovered desktop header overflow and synchronized formal `GO`/`NO_GO` workflow transitions with the human status control.
- Captured 16 integrated-platform screenshots and completed schema-5 non-root Docker build, health, and restart validation.

## 2026-07-18 - Complete Experience Identity

- Preserved integrated-platform commit `e1627b6` and tag `swambok-integrated-platform-validated-2026-07-17`; created `build-week-complete-experience` directly from that commit.
- Added centralized Jinja experience primitives and a shared token/component layer without changing matching, evaluation, source, workflow, or tenant semantics.
- Rebuilt login as Field Entry with semantic credentials, deterministic entry, governed-environment language, and a dormant/forming/ready organization signal.
- Reinterpreted organization onboarding as Signal Construction, organization profile as a Signal Map, and professional/public collaborator profiles as Capability Signatures.
- Replaced discovery card grids with Market Scan relationship rows and replaced marketplace cards with contribution-oriented bridge records.
- Reframed connections as Relationship Channels, notifications as Field Events, analytics as Opportunity Telemetry, settings as System Calibration, and administration as Network Control.
- Added a `/settings` orchestration route using existing lane, preference, privacy, accessibility, data, and security controls; no new product domain was introduced.
- Added eight complete-experience tests covering public entry, authenticated route archetypes, accessibility contracts, mobile rules, reduced motion, blocked states, and fallbacks.
- Preserved established user-facing compatibility labels after the first full suite identified five text-contract regressions.
- Started a loopback-only development server at `127.0.0.1:8193`; health reported schema 5, deterministic demo mode, and application 0.2.0.
- Browser attachment was blocked by the desktop sandbox before session creation. No after screenshots or browser-console claims were fabricated.
- No command targeted `P:\docker\ctg_scanner`; no external deployment, publication, paid model call, or production promotion occurred.

## 2026-07-18 - Unified Two-Ribbon Navigation

- Preserved complete-experience commit `b455abb` and created `build-week-unified-navigation` directly from it.
- Replaced the inherited sidebar markup with one shared `app_header.html` include used by every public and authenticated route.
- Centralized primary and secondary navigation definitions, authorization gates, active-route state, unread events, organization state, and lane state in the common page context.
- Added persistent identity and operating ribbons with organization, lane, environment, notifications, account, sign-out, primary workflow, More menu, and administrator gating.
- Aligned Field Entry to the same ribbon geometry while retaining semantic credentials and deterministic entry.
- Restored the full horizontal content area on every supporting route; no authenticated page renders the old permanent sidebar.
- Added motion-free mobile active-route alignment after browser inspection found Collaborators partially obscured by More.
- Repaired a mobile account wrap and a closed-details menu leak found during browser validation.
- Added seven navigation tests while preserving the prior 68 tests; final suite result is 75 passing tests.
- Captured nine desktop/mobile navigation screenshots and validated desktop, tablet, mobile, Docker, console, overflow, active state, and role-gated navigation.
- No matching, evaluation, workflow, authorization, tenant, source, or deterministic data semantics changed.

## 2026-07-18 - Submission Documentation Package

- Preserved selected product commit `8095b48` and created `build-week-submission-documentation` for documentation-only work.
- Audited Git history, baseline provenance, architecture, migrations, sources, engines, workflows, tests, Docker configuration, security controls, design records, screenshots, and validation history.
- Added 18 linked submission documents covering Devpost copy, public/technical/design narratives, provenance, collaboration, judge testing, demo production, screenshots, claims, security, licensing, hosting, repository sharing, final gates, and human-only actions.
- Updated README and stale documentation references without modifying application behavior.
- Re-ran all 75 tests, compilation, JavaScript syntax, local-link, screenshot-path, placeholder, secret, and patch checks.
- No public deployment, publication, paid call, license finalization, judge invitation, video upload, or contest submission occurred.

## 2026-07-19 - Submission Execution

- Created `build-week-submission-execution` directly from documentation commit `2933326`.
- Captured and inspected 18 final deterministic screenshots spanning Field Entry, Opportunity Field, Decision Structure, Capability Bridge, Pursuit Space, supporting operations, mobile, empty, and error states.
- Ran the actual request, acceptance, team, and pursuit journey in an isolated loopback Docker runtime.
- Repaired missing accessible names on pursuit reviewer-confirmation controls and added regression coverage.
- Repaired clean-clone setup directory handling and added a regression guard.
- Proved Windows setup, schema-5 migration, fixture reset, 76 tests, health, and Docker build from a disposable clean clone.
- Added the execution report and authoritative placeholder register; reduced owner open items to human or external gates.
- Kept production, public deployment, remote publication, license, paid APIs, video publication, and contest submission untouched.

## 2026-07-19 - Public Repository Preparation

- Created `build-week-public-repository` from submission-execution commit `f864522`.
- Audited tracked files, ignored state, referenced history, authors, PII candidates, screenshots, archives, LFS, submodules, executable files, Docker context, absolute paths, and license claims.
- Replaced machine-specific judge commands with portable clone, Docker, reset, health, stop, removal, test, and troubleshooting instructions.
- Added an initial publication-status notice, root security guidance, `START_HERE.md`, GitHub Release template, exposure report, and reproducible judge-build script; the notice was later superseded by approved Apache License 2.0.
- Reframed submission documents around a public source repository and downloadable local judge build; public web hosting is no longer required.
- Passed 76 tests and local documentation/configuration checks.
- Withheld publication because `gh` was unavailable and connected login `ExoBoxServer` was not proven to be Alexander's intended account.

## 2026-07-19 - Public Repository Publication

- Verified GitHub CLI 2.96.0 and authorized owner `ExoBoxServer`; confirmed the target repository did not already exist and no unrelated remote was configured.
- Added the canonical Apache License 2.0 text, `Copyright 2026 Alexander Dahl`, `NOTICE`, and consistent licensing/submission documentation.
- Published `ExoBoxServer/Swambok` publicly without force, set `main` as default, and preserved the publication/provenance branches plus validation tags.
- Repaired `scripts/build-judge-release.ps1` for Windows PowerShell 5.1 after its first final-build attempt exposed unsupported `Path.GetRelativePath` usage.
- Generated release source commit `c03eddf`, published annotated tag `v0.2.0-build-week`, and uploaded only the judge ZIP plus checksum manifest.
- Verified anonymous download SHA-256 `67a30ddb46a11602907abdcb487158f82c375f14be3f8fe1e5402a3acdcbb853`.
- From a credential-disabled public clone outside `Q:`, applied migrations 1-5, reset 4 users/4 organizations/5 profiles/12 opportunities, passed 76 tests and the focused judge journey, and validated non-root Docker health on isolated loopback port 8199.
- Verified 86 repository-relative links and all 18 submission screenshots through public GitHub endpoints with zero failures.
- Left only five genuine human/external placeholders and did not create a hosted application or submit the contest entry.
