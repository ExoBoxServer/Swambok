# Pre-Existing Work vs. Build Week Work

This record separates inherited scanner functionality from Swambok work using the baseline inventory, Git history, and validation records. It is evidence for review, not an independent ruling on contest eligibility.

## Source Boundary

- Read-only production reference: `P:\docker\ctg_scanner`.
- Isolated Build Week workspace: `Q:\Swambok`.
- Baseline commit: `fc31ac5` on 2026-07-17.
- Baseline fingerprint: 120 reusable files, 395,803 bytes, aggregate SHA-256 `8DEFBE470574313BDA38341844E213CA48D94954EB3059B2EB398398A38A0DC7`.
- Production `.env`, credentials, databases, logs, reports, runtime files, caches, and virtual environments were excluded.

No command recorded in the project validation log modified, migrated, restarted, or deployed over the production source.

## Inherited Scanner

Observed before Swambok development:

- Python/FastAPI/Jinja/SQLite modular scanner stack.
- SAM.gov contract transport with pagination, bounded retries, timeouts, rate-limit handling, and safe logging.
- SAM normalization, deduplication, selected-field change detection, history, and scan diagnostics.
- Fixed-organization deterministic scoring and recommendation buckets.
- HTML/JSON/CSV reports and an internal scanner dashboard.
- Windows runtime scripts, Docker Compose direction, and 64 scanner-focused tests.

Not present in the inherited baseline: users and tenant authorization, grants, multi-lane profiles, professional marketplace, structured confidence/unknown/evidence model, opportunity-specific matching, combined-team evaluation, connections, teams, pursuit governance, general audit events, deterministic product demo, or browser-level product journey.

## Build Week Sequence

| Commit | Date | Evidence-backed change |
|---|---|---|
| `fc31ac5` | 2026-07-17 | Captured the pre-existing scanner baseline and provenance; 131 files introduced as inherited source, not newly authored product work. |
| `baa7a12` | 2026-07-17 | Built the independent Swambok P0: new schema, users/organizations, profiles, contract/grant fixtures and adapters, decision layer, marketplace, connections, teams, pursuits, audit, UI, tests, and local runtime. |
| `d76eb1e` | 2026-07-17 | Recorded P0 validation and demo evidence. |
| `a9ca68f` | 2026-07-17 | Added the Opportunity Field, Decision Structure, Capability Bridge, Pursuit Space, responsive fallback, and focused experience tests. |
| `d7ddb7a` | 2026-07-17 | Added ontology, raw provenance, requirements/amendments, Decision Engine 2.0, bounded team assembly, pursuit governance, notifications, analytics, visibility, and security hardening. |
| `e1627b6` | 2026-07-17 | Added four Opportunity Lanes, shared profile extensions, Matching Engine 3.0, formal workflow state machines, schema 5, and the 20-case integration catalog. |
| `b455abb` | 2026-07-18 | Propagated the Swambok experience language across entry, profiles, discovery, matching, connections, notifications, analytics, settings, and administration. |
| `8095b48` | 2026-07-18 | Replaced the permanent sidebar with the shared, responsive two-ribbon navigation system and completed the 75-test selected build. |

## Reused Components

The Build Week product deliberately reused the SAM transport pattern, SQLite and FastAPI/Jinja technology choices, selected normalization concepts, safe logging approach, health conventions, pytest direction, and Docker packaging direction. Reuse is disclosed because it accelerated delivery and is not represented as new authorship.

## Replaced or Refactored Components

- Fixed organization assumptions became users, organizations, memberships, lane-scoped context, and tenant-aware repository access.
- Scanner-centric scoring became versioned eligibility, fit, confidence, readiness, evidence, and gap evaluation.
- The scanner dashboard became the Opportunity Field and complete experience system.
- Direct scanner schemas became five explicit migrations supporting product workflows and trust state.
- Production-oriented configuration and runtime state were excluded from the isolated product.

## Deterministic and Optional Boundaries

- Deterministic fixture source: validated locally.
- SAM.gov adapter: mocked transport and normalization validated; live acceptance not performed in the selected build.
- Simpler.Grants.gov adapter: mocked transport and normalization validated; live acceptance not performed.
- GPT-5.6 Sol path: optional integration implemented; no paid/authenticated validation call performed.
- Public deployment and contest submission: not performed.

## Submission Work

The files under `docs/submission/` were added after selected product commit `8095b48` on the isolated documentation branch. They package existing evidence and do not alter application behavior.
