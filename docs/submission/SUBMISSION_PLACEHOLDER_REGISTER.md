# Submission Placeholder Register

This is the authoritative register for unresolved release values. Counts describe use sites outside this register and must be regenerated after publication changes.

| Token | Uses | Locations | Owner/source | Replacement validation |
|---|---:|---|---|---|
| `[DEMO_VIDEO_URL]` | 3 | Devpost; final checklist; open items | Alexander / published YouTube video | Anonymous playback succeeds and duration is under three minutes |
| `[PRIMARY_CODEX_FEEDBACK_SESSION_ID]` | 4 | collaboration record; Devpost; final checklist; open items | Alexander / actual `/feedback` output | Copied verbatim from the primary session |
| `[SUBMISSION_DEADLINE_AND_TIMEZONE]` | 2 | final checklist; open items | Official contest site | Confirmed against authoritative rules |
| `[CONTEST_NAME]` | 3 | license recommendation; open items | Official contest rules / legal reviewer | Exact legal contest name |
| `[EVALUATION_END_DATE]` | 3 | license recommendation; open items | Alexander / legal reviewer | Covers the approved judging period |

## Replacement Rule

1. Never replace a token with a guessed URL, identifier, date, owner, hash, or commit.
2. Do not reintroduce resolved repository, release, commit, checksum, licensing, or copyright tokens.
3. Re-run Markdown link, screenshot, placeholder, claim, secret, PII, and local-path audits.
4. The final public judge branch and GitHub Release notes must not contain unresolved release tokens.

Resolved publication facts include the public repository URL, release URL, release-tag source commit, judge ZIP checksum, Apache License 2.0, and `Copyright 2026 Alexander Dahl`. The public repository report records their verification evidence.
