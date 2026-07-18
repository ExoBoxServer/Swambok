# Security, Privacy, and Limitations

This document describes controls observed in the selected local build. It is not a certification, penetration-test report, legal opinion, or production-readiness declaration.

## Implemented Controls

### Identity and Sessions

- PBKDF2-HMAC-SHA256 password hashing with per-password salts and 310,000 iterations.
- Opaque random session tokens stored as keyed hashes rather than plaintext tokens.
- HttpOnly and SameSite=Lax cookies; Secure cookies are configurable for TLS deployments.
- Login throttling and bounded in-process mutation rate limits with `Retry-After` behavior.

### Authorization and Tenant Isolation

- Organization memberships establish the active tenant context.
- Private pursuit, requirement, task, note, match-feedback, and related object lookups include the organization key.
- Administrator routes require an administrator role.
- Automated tests cover cross-tenant pursuit denial, organization-switch membership scope, collaborator response authorization, and private/public profile separation.

These are tested application controls, not an independent assurance that every future route is free from authorization defects.

### Request and Browser Security

- Per-session CSRF tokens are required for JSON mutations.
- Jinja auto-escaping is used; opportunity text is not rendered as trusted HTML.
- Restrictive CSP permits local scripts/styles and denies framing.
- MIME sniffing prevention and limited browser permissions are configured.
- Safe external URL validation rejects loopback targets, embedded credentials, and non-HTTP(S) schemes.

### Profile Privacy

Public profile summaries are separated from private details. Field visibility supports public, connected, pursuit-team, organization-only, and private states, with changes recorded in the audit history. Sensitive SBA and eligibility details are private by default. The current relationship-aware projection remains deliberately limited and should be independently reviewed before shared production deployment.

### Audit and Human Checkpoints

Important actions persist actor, object, action, time, source, and relevant state. Audit events are hash-linked so missing or reordered local records are detectable. This is not a certified immutable ledger.

Connection acceptance, external team membership, reviewer-confirmed requirements, and human go/no-go remain explicit checkpoints. Swambok cannot automatically submit bids, grant applications, SBA applications, or external messages.

## Source and AI Boundaries

- Source and model keys load from environment variables and are not printed in prepared request URLs.
- Opportunity documents are treated as untrusted model input.
- Optional model output must pass a strict schema and bounded retry/timeout policy.
- AI-inferred profile candidates remain unconfirmed until a user accepts them.
- Swambok stores structured user-facing evidence, not model chain-of-thought.
- Deterministic fallback preserves the complete demo when credentials or network access are absent.

No live SAM.gov, Simpler.Grants.gov, SBA, or paid GPT-5.6 request was performed for selected-build validation.

## Container and Network Boundary

The validated image runs as `uid=100(swambok) gid=101(swambok)`, enables `no-new-privileges`, publishes to `127.0.0.1` by default, and health-checks schema and database state. These controls support local evaluation. They do not replace TLS, centralized identity, managed secrets, backups, monitoring, a production database, distributed rate limiting, or an independent review.

## Known Limitations

- SQLite and in-memory rate limits are not horizontally scaled production infrastructure.
- The deterministic dataset is curated and not current market coverage.
- Live source acceptance tests and paid model validation were not performed.
- The 20-case evaluation catalog verifies expected scenarios but is not statistically representative.
- Partner credentials are self-declared or demo-confirmed unless explicitly source-derived.
- Team optimization evaluates at most three collaborators and does not solve pricing, legal partnership, conflict-of-interest, bonding, or complete compliance analysis.
- Capture briefs are editable Markdown decision-support drafts, not proposals or legal review.
- Notifications are local/in-app; no scheduler, email, SMS, or webhook delivery is active.
- Document upload, OCR, malware scanning, and website crawling are not implemented.
- Successful manual Tab traversal was not completed through the final in-app browser controller; automated keyboard and semantic contracts passed.
- No independent accessibility, security, privacy, legal, procurement, or contest-compliance audit has been completed.
- No public or production deployment has occurred.

## User Notices

Swambok is not affiliated with OpenAI, SAM.gov, Grants.gov, GSA, SBA, or any government agency. Recommendations are decision support, not legal, procurement, grant, financing, or certification advice. Users must verify official notices and remain responsible for eligibility, compliance, deadlines, submissions, and human decisions.
