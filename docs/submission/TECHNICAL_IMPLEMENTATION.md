# Technical Implementation

## Architecture

Swambok is a Python 3.12 modular monolith. FastAPI owns HTTP routing, authentication context, validation, and security headers; Jinja2 renders progressive HTML; vanilla JavaScript enhances decisions and workflows; SQLite stores tenant-scoped state. This architecture was retained intentionally for deterministic operation and a reproducible local demonstration.

Core boundaries:

- `swambok/sources`: fixture, SAM.gov, and Simpler.Grants.gov adapters behind `OpportunitySource.fetch`.
- `swambok/ingestion.py`: normalization, raw-payload preservation, deduplication, source diagnostics, amendments, and requirement versioning.
- `swambok/evaluation.py`: deterministic Decision Engine 2.0.
- `swambok/matching.py`: opportunity-specific Matching Engine 3.0.
- `swambok/team_assembly.py`: bounded one-to-three-member proposal evaluation.
- `swambok/repository.py`: tenant-aware persistence, workflows, and audit records.
- `swambok/web.py`: protected HTML and mutation routes.
- `migrations/001` through `005`: schema evolution and workflow constraints.

## Opportunity Ingestion

The normalized model preserves family, subtype, source language, source identifiers, dates, eligibility, classifications, descriptive content, and source-specific payloads. Four families are represented: procurement, grant, SBA program, and collaboration.

The SAM adapter constructs bounded paginated GET requests to the official opportunity endpoint. The Simpler.Grants.gov adapter constructs the documented POST search envelope. Both are credential-aware. Transport construction and normalization are mocked in tests; **live acceptance tests were not performed in the selected build**. The deterministic fixture adapter is the validated demonstration source.

## Capability and Requirement Intelligence

The deterministic ontology contains 20 curated concepts and 36 exact aliases. Resolution is deliberately conservative: exact canonical names and approved aliases resolve, while unsupported semantic guesses remain unresolved. Profile facts retain original language and trust states such as self-declared, user-confirmed, source-derived, and demo-confirmed.

Source-backed requirements preserve passages, mandatory state, version, and extraction provenance. Amendment ingestion creates a new requirement version and marks earlier evaluations stale. Opportunity text is treated as untrusted input.

## Decision Engine 2.0

Version `swambok-rules-2.0` evaluates in this order:

1. Hard eligibility gates.
2. Strategic fit.
3. Execution readiness.
4. Explicit recommendation selection: `PURSUE`, `TEAM`, `REVIEW`, or `PASS`.

Fit, confidence, readiness, and eligibility are separate outputs. The persisted evaluation includes score components, blockers, positive factors, risks, unknowns, capability gaps, evidence, sensitivity factors, rule version, input hash, and timestamp. Missing information reduces confidence or forces review; it is not silently converted into a favorable or unfavorable fact.

## Matching and Team Optimization

Matching Engine 3.0 compares the current opportunity-specific gap set with normalized public collaborator evidence. It evaluates incremental contribution, combined fit/readiness delta, availability, timing, location, delivery model, strategic preference, trust state, redundancy, and conflicts. Superficial overlap and redundant capability can produce `NO_MATCH`.

The Team Assembly Engine evaluates bounded combinations of one to three collaborators. It re-runs the Decision Engine against the combined profile rather than adding scores. Each proposal reports roles, coverage, remaining gaps, conflicts, eligibility, fit, confidence, and readiness. External members cannot join a team until an accepted opportunity-specific connection exists.

## Pursuit Governance

Pursuit Space stores the source record, current evaluation, requirements matrix, risks, checkpoints, tasks, notes, contacts, questions, team membership, amendments, capture brief, activity, and hash-linked audit history. Workflow transitions are validated in domain code and principal database triggers. Human actions control `GO`, `NO_GO`, submission status, withdrawal, award, and loss.

## Deterministic Mode and Optional AI

The complete judge path runs from local fixtures without API credentials or network access. The fixture seed contains four users, four organizations, five profiles, twelve opportunities, organization lanes, lane extensions, and expected evaluations.

Optional GPT-5.6 Sol enrichment is implemented with schema validation, bounded retries, timeouts, input/output limits, prompt-injection framing, provenance, and deterministic fallback. No paid or authenticated model call was made during validation, and core gates, scores, recommendations, and matching do not require a model.

## Security and Runtime

Implemented local controls include PBKDF2-HMAC-SHA256 password hashing, opaque hashed sessions, HttpOnly/SameSite cookies, CSRF tokens, tenant-keyed object access, administrator gates, strict CSP, Jinja auto-escaping, safe external URL validation, bounded login/mutation limits, field-level profile visibility, and hash-linked audits.

Docker runs as `uid=100(swambok)`, enables `no-new-privileges`, publishes only to loopback by default, and health-checks `/healthz`. SQLite and the in-process rate limiter are local-evaluation choices, not claims of horizontally scaled production infrastructure.

## Validation

The selected commit `8095b48` passed 75 automated tests. The suite covers adapters, deterministic fixtures, decision behavior, matching, team evaluation, workflows, persistence, tenant isolation, CSRF, UI routes, accessibility contracts, responsive navigation, and the complete deterministic journey. Fresh migrations reached schema 5; Docker was healthy before and after restart. See `../build-week/VALIDATION_RESULTS.md` for commands and observed boundaries.
