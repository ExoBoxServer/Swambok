# Concise Technical Summary

Swambok is a Python 3.12 modular monolith using FastAPI, Jinja2, vanilla JavaScript, and SQLite.

- Four ordered SQLite migrations model identity, profiles, normalized opportunities, ontology, requirements, evaluations, connections, teams, pursuits, notifications, and hash-linked audit events.
- Source adapters normalize SAM.gov, Simpler.Grants.gov, and deterministic fixtures behind one interface while preserving source-specific payloads.
- Decision Engine 2.0 runs deterministic hard gates before weighted fit and readiness analysis, retaining evidence and unknowns.
- The ontology uses curated exact aliases rather than fuzzy equivalence.
- Team assembly evaluates bounded one-to-three-member combinations and re-runs combined evaluation.
- Organization-owned records use tenant-scoped repository queries; mutations require authenticated sessions and CSRF tokens.
- Strict CSP, output encoding, login throttling, mutation rate limits, safe URL checks, untrusted-document framing, and non-root Docker packaging support the local security boundary.
- Optional GPT-5.6 Sol enrichment uses a strict structured schema, bounded retries, timeouts, and deterministic fallback. It was not live-called during validation.

Validated state: schema 4, application 0.2.0, 49 tests at the frozen Opportunity OS commit, and a browser-tested deterministic demonstration.
