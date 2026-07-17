# Swambok Architecture

Swambok is a Python 3.12 modular monolith. FastAPI owns HTTP routing and validation, Jinja2 renders the product shell, vanilla JavaScript provides progressive interactions, and SQLite stores tenant-scoped workflow and audit state.

## Domain Boundaries

- `swambok/sources`: stable opportunity-source interface plus SAM.gov, Simpler.Grants.gov, and deterministic fixture adapters.
- `swambok/models.py`: typed normalized opportunities, profiles, evaluations, evidence, gaps, and collaborator matches.
- `swambok/evaluation.py`: deterministic hard gates, fit, confidence, unknown handling, evidence, and combined-team evaluation.
- `swambok/ai.py`: optional GPT-5.6 Sol structured enrichment. It cannot override hard gates or human authority.
- `swambok/matching.py`: opportunity-specific collaborator comparison against current gaps.
- `swambok/repository.py`: persistence, organization boundaries, decisions, connections, teams, pursuits, and audit records.
- `swambok/web.py`: authenticated product and JSON mutation routes.
- `migrations`: ordered database migrations.
- `fixtures`: deterministic opportunities, profiles, and labeled evaluation outcomes.

## Data Flow

1. A source adapter returns `NormalizedOpportunity` records while retaining `source_specific` data.
2. Ingestion persists a content hash and source-run status.
3. The deterministic decision engine evaluates each organization profile.
4. Hard gates execute before recommendation selection.
5. Fit, confidence, blockers, factors, risks, unknowns, gaps, evidence, and rule version are stored together.
6. User decisions are persisted separately as transparent preference signals.
7. Team Up compares missing capabilities with public collaborator profiles.
8. Accepted connections can form a pursuit team; the engine re-evaluates the combined profile.
9. A pursuit workspace records checklist, notes, team state, audit history, and an explicit human go/no-go status.

## Authorization

Sessions are opaque random tokens stored as keyed hashes. Passwords use PBKDF2-HMAC-SHA256. Organization-owned queries require the active membership's organization ID, and object lookup includes that tenant key. Professional public summaries are searchable, while private details are stored separately. Mutating JSON routes require a per-session CSRF token.

## Extension Points

New sources implement `OpportunitySource.fetch`. New evaluation rules should add user-facing evidence and increment `EVALUATION_VERSION`. New opportunity types extend `OpportunityKind` without changing source-specific payload retention.
