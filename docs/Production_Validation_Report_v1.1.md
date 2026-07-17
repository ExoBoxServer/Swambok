# Production Validation Report v1.1

## Scope

Production root:

```text
P:\docker\ctg_scanner
```

No `Q:` staging tree was recreated. SAM transport, endpoint, database location, reporting pipeline,
email configuration, and weekly scanner scheduling were not redesigned.

## Rollback

Rollback package created before edits:

```text
P:\docker\backups\ctg_scanner\20260717_141104-alignment-v1.1
```

## Static Validation

Compile:

```text
python -m compileall app tests
```

Result: passed.

Tests:

```text
47 passed
```

Pytest emitted a Windows temp-directory cleanup warning after success; tests still passed.

## SAM Live Transport Validation

One-NAICS probe:

- Endpoint: `https://api.sam.gov/prod/opportunities/v2/search`
- Method: `GET`
- NAICS: `541511`
- Lookback: 2 days
- Limit: 1
- HTTP status: `200`
- Content-Type: `application/json`
- Classification: `ok_records`
- JSON keys included `opportunitiesData`
- Total records reported by SAM: `4251`
- Returned records: `1`

Bounded pagination probe:

- NAICS: `541511`
- Lookback: 2 days
- Page size: 1
- Max records: 2
- Result: `success`
- Records: `2`
- Request count: `2`

No prepared request URL or API key was printed.

## Complete CTG Profile Scan

Command shape:

```text
python -m app scan --days-back 2 --max-results 10
```

Result:

- Scan run ID: `3`
- Status: `success`
- Exit code: `0`
- Duration: `838.06` seconds
- Total NAICS queries: `13`
- Failed queries: `0`
- Request count: `13`
- Total SAM records fetched: `130`
- Unique opportunities persisted/scored: `10`
- New opportunities: `10`
- Changed opportunities: `0`
- Email status: `sent`

Recommendation distribution:

| Recommendation | Count | Score Range |
| --- | ---: | --- |
| IGNORE | 5 | 39-39 |
| DISQUALIFIED | 3 | 29-29 |
| NON-CORE | 2 | 38-39 |

The scan produced no actionable opportunities in the two-day live window, which is expected under the
new gate when the returned records do not contain CTG capability alignment.

## Persistence and Metadata

For scan run `3`:

- Score rows: `10`
- Rows with `alignment_model_version`: `10`
- Rows with `rule_hash`: `10`
- Rows with `eligibility_status`: `10`

Duplicate persistence test:

- Re-upserted a persisted scan-3 source record.
- Original opportunity ID: `105`
- Upsert opportunity ID: `105`
- `is_new`: `false`
- Changes: `0`
- Rows for notice ID: `1`

## Reports

Report directory:

```text
P:\docker\ctg_scanner\reports\2026\07\2026-07-17_144847
```

Artifacts:

- `ctg_opportunity_report.html`
- `ctg_opportunity_report.json`
- `ctg_opportunity_report.csv`

JSON validation:

- Total opportunities: `10`
- Rows with model version `1.1`: `10`
- Rows with next action: `10`
- Recommendations present: `DISQUALIFIED`, `IGNORE`, `NON-CORE`

Email:

- Status: `sent`
- Recipient: `puterthegame@gmail.com`
- Subject: `CTG OI scan success: 10 new, 0 changed`

## Dashboard Validation

Runtime:

- Controller: `P:\docker\ctg_scanner\scripts\ctg-runtime.ps1`
- Final health: `ok`
- URL: `http://127.0.0.1:8088`
- Listener: `127.0.0.1:8088`
- Listener count after duplicate-start test: `1`

Pages validated over localhost:

| Page | HTTP Status |
| --- | ---: |
| `/` | 200 |
| `/opportunities` | 200 |
| `/reports` | 200 |
| `/health` | 200 |

## Scheduled Task

Dashboard task:

```text
Computer_TG Opportunity Intelligence Dashboard
```

Registered via `install-dashboard-task.ps1` with current-user AtLogOn fallback in this session.
The task action runs `scripts\ctg-runtime.ps1 run`, uses the production working directory, hides the
runtime window, prevents duplicates, restarts after failure, and has no execution timeout.

Weekly scan task was not reconfigured beyond existing production state.

## Alignment Audit

Historical audit against scan run `2`:

- Total scored: `103`
- Demoted: `73`
- Promoted: `0`
- Old weak-fit actionable candidates reduced: `34`
- Persisted evaluation: `false`
- Email: `not_sent`

Artifacts:

```text
P:\docker\ctg_scanner\reports\alignment_audits\2026-07-17_142833
```

## Result

v1.1 production validation passed. The CTG SAM transport remains on the proven endpoint, scoring is now
capability-gated, reports/dashboard expose v1.1 metadata, and the dashboard runtime is controlled by the
new headless PowerShell controller.
