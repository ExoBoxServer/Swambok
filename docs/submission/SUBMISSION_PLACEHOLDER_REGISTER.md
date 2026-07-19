# Submission Placeholder Register

This is the authoritative register for unresolved release values. Counts describe use sites outside this register and must be regenerated after publication changes.

| Token | Uses | Locations | Owner/source | Replacement validation |
|---|---:|---|---|---|
| `[[REPOSITORY_URL_REQUIRED]]` | 8 | README; Devpost; final checklist; release notes; judge instructions; open items; public report; public quick start | Confirmed GitHub owner and verified public repository | Anonymous HTTPS clone succeeds and default branch renders |
| `[[RELEASE_URL_REQUIRED]]` | 5 | Devpost; final checklist; judge instructions; open items; public report | Verified GitHub Release | Asset downloads without authentication |
| `[[PUBLICATION_COMMIT_REQUIRED]]` | 2 | Release notes; open items | Final pushed release target | Matches release tag target exactly |
| `[[RELEASE_SHA256_REQUIRED]]` | 2 | Release notes; open items | Final uploaded judge ZIP | Fresh download hash matches |
| `[DEMO_VIDEO_URL]` | 3 | Devpost; final checklist; open items | Alexander / published YouTube video | Anonymous playback succeeds and duration is under three minutes |
| `[PRIMARY_CODEX_FEEDBACK_SESSION_ID]` | 4 | collaboration record; Devpost; final checklist; open items | Alexander / actual `/feedback` output | Copied verbatim from the primary session |
| `[SUBMISSION_DEADLINE_AND_TIMEZONE]` | 2 | final checklist; open items | Official contest site | Confirmed against authoritative rules |
| `[COPYRIGHT_OWNER]` | 3 | license recommendation; open items | Alexander / legal reviewer | Matches approved ownership wording |
| `[CONTEST_NAME]` | 3 | license recommendation; open items | Official contest rules / legal reviewer | Exact legal contest name |
| `[EVALUATION_END_DATE]` | 3 | license recommendation; open items | Alexander / legal reviewer | Covers the approved judging period |

## Replacement Rule

1. Never replace a token with a guessed URL, identifier, date, owner, hash, or commit.
2. Replace repository and release tokens only after public/anonymous verification.
3. Re-run Markdown link, screenshot, placeholder, claim, secret, PII, and local-path audits.
4. The final public judge branch and GitHub Release notes must not contain unresolved release tokens.

Locally resolved facts include screenshot hashes, fixture counts, schema version, test counts, Docker health, controlled local URLs, provenance commits, and the no-reuse license status.
