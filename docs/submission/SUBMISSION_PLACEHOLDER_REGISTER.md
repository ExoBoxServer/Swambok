# Submission Placeholder Register

This is the authoritative register for unresolved bracketed values. Every token below requires a human decision, credentialed external action, legal approval, or contest-site access. The temporary local URL `http://127.0.0.1:8197` must not replace a public judging URL.

Counts below describe use sites before this register itself and exclude explanatory mentions in this file.

| Token | Use-site count | Owner | Required source | Blocks | Replacement validation |
|---|---:|---|---|---|---|
| `[FINAL_DEMO_URL]` | 6 | Alexander / hosting operator | Approved HTTPS judging deployment | Judge instructions and Devpost testing URL | Anonymous browser opens `/login`; TLS, noindex, fixture mode, reset, and five-minute path verified |
| `[PRIVATE_REPOSITORY_URL]` | 3 | Alexander | Approved private repository | Repository field and judge access | Invited non-owner judge can clone the documented branch/tag |
| `[DEMO_VIDEO_URL]` | 3 | Alexander | Published public or contest-permitted video | Devpost video field | Anonymous playback succeeds and duration/content match the approved narration |
| `[PRIMARY_CODEX_FEEDBACK_SESSION_ID]` | 4 | Alexander | Actual `/feedback` result from the primary Codex session | Codex evidence field | Identifier is copied verbatim and resolves according to contest instructions |
| `[SUBMISSION_DEADLINE_AND_TIMEZONE]` | 2 | Alexander | Official contest rules/site | Final submission scheduling | Date, time, and timezone confirmed from the authoritative contest surface |
| `[COPYRIGHT_OWNER]` | 3 | Alexander / legal reviewer | Approved legal owner name | License finalization | Matches repository ownership and approved license text |
| `[CONTEST_NAME]` | 3 | Alexander / legal reviewer | Exact legal contest name | Evaluation-only license | Matches official rules and license scope |
| `[EVALUATION_END_DATE]` | 3 | Alexander / legal reviewer | Approved judging-access end date | Evaluation-only license | Covers the complete judging period and any required availability window |

## Audit Rule

Only these eight token names are permitted in the submission package. Before release:

1. Replace each token at every use site.
2. Re-run the placeholder scan excluding this register's token-definition column.
3. Confirm zero unresolved use sites.
4. Re-run local-link and factual-claim checks after replacement.
5. Do not substitute guessed URLs, dates, legal names, or session identifiers.

## Locally Resolved Items

Screenshot paths, test counts, selected commit references, fixture counts, schema version, Docker health, local runtime URL, source-validation classifications, and repository provenance are evidence-backed values and no longer use placeholders.
