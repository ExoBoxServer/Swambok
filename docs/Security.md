# Security

Security posture:

- Internal service only.
- Default dashboard bind address is `127.0.0.1`.
- No public DNS, tunnel, public registration, or public authentication system.
- Secrets live only in `.env`.
- Logs mask common secret-bearing patterns.
- HTML report content is escaped.
- Dashboard report serving is restricted to the configured reports directory.
- SQLite operations use parameterized statements.
- AI review is disabled by default and never controls deterministic scoring.

Use Windows Firewall and LAN/VPN policy to restrict non-local dashboard binding.
