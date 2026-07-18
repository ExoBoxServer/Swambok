# Portal Architecture

Swambok is a FastAPI/Jinja modular monolith backed by SQLite. One authenticated account can hold one or more organization memberships. The selected organization and Opportunity Lane are session-scoped lenses; they do not duplicate accounts or profiles.

## Request path

1. `swambok.web` authenticates the session, verifies CSRF on mutations, and establishes the selected organization and lane.
2. `swambok.repository` enforces tenant ownership and persists normalized domain records and audits.
3. `swambok.evaluation`, `swambok.matching`, and `swambok.team_assembly` perform deterministic decision, match, and team calculations.
4. Jinja templates render progressive HTML; `swambok.js` enhances decisions, lane changes, corrections, and workflows.

## Opportunity Lanes

`PROCUREMENT`, `GRANT`, `SBA_PROGRAM`, and `COLLABORATION` share a canonical organization profile and add lane-specific extensions. A lane controls field modes, anatomy, decision rules, pursuit task templates, and visual tone. The marketplace remains usable independently and in an opportunity context.

## Integration boundaries

Source adapters normalize into `NormalizedOpportunity`. Deterministic fixture mode is the validated demonstration path. Live adapters remain credential-aware and are not required for the demo. GPT-5.6 Sol extraction is optional, schema validated, and falls back to deterministic extraction; core eligibility, scoring, and matching do not require a model call.

The application does not submit bids, grants, SBA applications, or external messages automatically.
