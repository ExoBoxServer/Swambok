# Security

Swambok is a local deterministic judge build, not a production security certification.

Do not include credentials, personal data, customer data, or live opportunity documents in a public issue. If GitHub private vulnerability reporting is enabled for the repository, use it. Otherwise, open a minimal issue requesting a private reporting channel without disclosing exploit details.

The default `.env.example` contains no live credentials. Keep `.env`, databases, logs, sessions, and API keys untracked. Replace the development secret and review identity, persistence, rate limiting, backups, monitoring, and TLS before any non-local deployment.

Implemented controls and validated boundaries are documented in [docs/SECURITY.md](docs/SECURITY.md) and [docs/submission/SECURITY_PRIVACY_AND_LIMITATIONS.md](docs/submission/SECURITY_PRIVACY_AND_LIMITATIONS.md).
