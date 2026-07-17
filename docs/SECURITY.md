# Security Model

## Implemented P0 Controls

- PBKDF2 password hashing with per-password salts.
- Opaque server-side sessions stored as keyed hashes.
- HttpOnly, SameSite=Lax cookies; Secure cookies configurable for TLS deployments.
- Per-session CSRF tokens on JSON mutations.
- Organization IDs included in private pursuit/task/note lookups.
- Administrator role checks on diagnostics and moderation surfaces.
- Public profile summaries separated from private details.
- Jinja auto-escaping and no unsafe HTML rendering of opportunity content.
- Restrictive Content Security Policy, frame denial, MIME sniffing prevention, and limited browser permissions.
- Source and model keys loaded only from environment variables and never included in prepared-URL logs.
- Opportunity documents treated as untrusted input in AI prompts.
- Strict model-output schema validation, bounded retries, timeouts, input/output limits, and deterministic fallback.
- Non-root Docker runtime with `no-new-privileges` and loopback-only Compose publication.

## Boundaries

The default secret key is suitable only for local deterministic evaluation. Replace it before any shared deployment, enable secure cookies behind TLS, add a production identity provider, rotate source/model keys, and conduct a dedicated security review before production use.

Swambok stores no model chain-of-thought. It preserves only structured, user-facing evidence and provenance.

No route submits a bid, proposal, or grant application.
