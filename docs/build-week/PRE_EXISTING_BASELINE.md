# Pre-Existing Baseline

Captured locally on 2026-07-17 before substantive Swambok changes.

## Provenance

- Original source: `P:\docker\ctg_scanner`
- Isolated destination: `Q:\Swambok`
- Original source was readable and was not a Git repository.
- Reusable-source fingerprint before copy: 120 files, 395,803 bytes, aggregate SHA-256 `8DEFBE470574313BDA38341844E213CA48D94954EB3059B2EB398398A38A0DC7`.
- The production source remains a read-only reference for this project.

## Factual Observations

The copied application is a Python 3.12 modular scanner using FastAPI, Jinja2 templates, SQLite, `requests`, and pytest. It has a command-line entry point, a server-rendered internal dashboard, JSON configuration taxonomies, PowerShell runtime scripts, and Docker Compose configuration.

Existing source support is limited to SAM.gov contract opportunities. The SAM client includes pagination, bounded retry behavior, timeout handling, response classification, rate-limit handling, safe parameter summaries, and a separate diagnostic path. The scanner normalizes SAM records, deduplicates by notice ID, detects selected field changes, persists scan/query/opportunity/score/report/email/error history, and emits HTML/JSON/CSV reports.

The existing scoring model uses a fixed organization capability profile and deterministic rules for tracked NAICS, set-aside eligibility, term-based capability alignment, hard blockers, urgency, and recommendation buckets. It stores component scores, reasons, blockers, risks, a rule hash, and a model version. A separate optional OpenAI-compatible review path exists, with deterministic fallback, but its response contract is hand-checked and its prompts remain specific to the original organization.

Existing dashboard screens are overview, opportunities, opportunity detail, changes, watchlist, scans, reports, market summary, health, and configuration. The dashboard is operational and scanner-centric rather than account- or workflow-centric.

The copied test suite contains 64 tests across SAM transport, normalization, scoring, duplicate/change behavior, reports, configuration masking, dashboard health/backup, retrieval diagnostics, and Windows runtime operations.

## Existing Data Model

Schema version 2 contains scan runs, query runs, opportunities, opportunity scores, changes, watchlist, reports, email history, operational errors, and cached AI reviews. Schema creation and incremental column additions are implemented directly in Python rather than a standalone migration framework.

## Known Defects and Incomplete Product Areas

These are factual absences observed in the copied source:

- No Grants.gov adapter or normalized grant model.
- No user accounts, sessions, organization membership, roles, or tenant authorization.
- No business/developer profile marketplace.
- No swipe decision ledger or preference reset mechanism.
- No structured confidence/unknown/evidence model matching the Swambok requirements.
- No opportunity-specific collaborator matching or combined-team evaluation.
- No connection requests, pursuit teams, pursuit workspace, tasks, notes, or go/no-go workflow.
- No general audit-event table for cross-domain actions.
- No deterministic end-to-end demo fixtures or labeled recommendation evaluation set.
- No browser-level frontend tests.
- Production-centric paths, task scripts, branding, and a local/LAN operations model are embedded throughout.

## Assumptions

- The copied SAM adapter is worth preserving behind a stable source interface because its transport behavior and tests are mature.
- A modular monolith remains the lowest-risk architecture for the Build Week P0.
- The existing server-rendered FastAPI approach can support a polished deterministic demo faster than introducing a separate JavaScript build system.

These assumptions are implementation hypotheses, not claims about the original scanner.
