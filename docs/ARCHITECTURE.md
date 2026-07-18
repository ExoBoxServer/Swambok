# Swambok Architecture

Swambok is a Python 3.12 modular monolith. FastAPI owns HTTP routing and validation, Jinja2 renders the product shell, vanilla JavaScript provides progressive interactions, and SQLite stores tenant-scoped workflow and audit state.

## Domain Boundaries

- `swambok/sources`: stable opportunity-source interface plus SAM.gov, Simpler.Grants.gov, and deterministic fixture adapters.
- `swambok/models.py`: typed opportunities, profiles, ontology concepts, requirements, evaluations, evidence, gaps, and team proposals.
- `swambok/ontology.py`: conservative canonical capability and exact-alias resolution.
- `swambok/intelligence.py`: source-backed requirement and profile-candidate extraction with untrusted-input controls.
- `swambok/evaluation.py`: Decision Engine 2.0 eligibility, fit, confidence, readiness, decomposition, sensitivity, and combined evaluation.
- `swambok/ai.py`: optional GPT-5.6 Sol structured enrichment. It cannot override hard gates or human authority.
- `swambok/matching.py`: opportunity-specific collaborator comparison against current gaps.
- `swambok/team_assembly.py`: bounded one-to-three-member team optimization.
- `swambok/operations.py`: comparison, analytics, controlled search, preferences, and capture briefs.
- `swambok/repository.py`: persistence, organization boundaries, decisions, connections, teams, pursuits, and audit records.
- `swambok/web.py`: authenticated product and JSON mutation routes.
- `migrations`: ordered database migrations.
- `fixtures`: deterministic opportunities, profiles, and labeled evaluation outcomes.

## Data Flow

1. A source adapter returns `NormalizedOpportunity` records while retaining `source_specific` data.
2. Ingestion preserves raw payloads, validates and normalizes data, deduplicates content, correlates amendments, versions requirements, and records source diagnostics.
3. Decision Engine 2.0 evaluates each organization profile and marks prior results stale when source content changes.
4. Hard gates execute before recommendation selection.
5. Fit, confidence, blockers, factors, risks, unknowns, gaps, evidence, and rule version are stored together.
6. User decisions are persisted separately as transparent preference signals.
7. Team Up compares missing capabilities with public collaborator profiles.
8. Accepted connections can form a pursuit team; team assembly shows incremental value, roles, conflicts, and remaining gaps before the engine re-evaluates the combined profile.
9. Pursuit Space records a compliance matrix, risks, checkpoints, tasks, notes, capture briefs, amendments, audit history, and explicit human go/no-go state.

## Authorization

Sessions are opaque random tokens stored as keyed hashes. Passwords use PBKDF2-HMAC-SHA256. Organization-owned queries require the active membership's organization ID, and object lookup includes that tenant key. Public profile summaries and private details are separated; user-controlled field visibility is audited. Mutating JSON routes require a per-session CSRF token. Login throttling, bounded mutation rate limits, strict CSP, safe URL handling, and hash-linked audit events provide additional local safeguards.

## Extension Points

New sources implement `OpportunitySource.fetch`. New evaluation rules should add user-facing evidence and increment `EVALUATION_VERSION`. New opportunity types extend `OpportunityKind` without changing source-specific payload retention.
