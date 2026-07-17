# Retrieval Verification Report v1.1.1

## Finding

The v1.1 scanner used the proven SAM endpoint, authentication, dates, timeout, retry, and pagination
behavior, but the live retrieval diagnostic showed that the `naicsCode` query parameter was not
filtering results on the active SAM.gov search endpoint.

Observed with `naicsCode`:

- Requested `541511` and `541512`
- Both returned the same notice ID
- Returned record NAICS was `236220`
- `totalRecords` matched the unfiltered query

## Parameter Verification

Bounded live probes compared parameter variants without printing prepared URLs or API keys.

| Variant | Total Records | First Returned NAICS | Result |
| --- | ---: | --- | --- |
| `naicsCode=541511` | 4284 | 236220 | Not filtering |
| `naics=541511` | 4284 | 236220 | Not filtering |
| `naicsCodes=541511` | 4284 | 236220 | Not filtering |
| no NAICS parameter | 4284 | 236220 | Baseline unfiltered |
| `ncode=541511` | 17 | 541511 | Filtering |

## Fix

`SamGovClient.build_search_params()` now sends:

```text
ncode=<NAICS>
```

The rest of the SAM transport behavior remains unchanged:

- Endpoint: `https://api.sam.gov/prod/opportunities/v2/search`
- Method: `GET`
- Authentication: `api_key`
- Dates: `postedFrom` / `postedTo` in `MM/DD/YYYY`
- Active filter: `active=true`
- Pagination: `limit` / `offset`
- Timeouts, bounded retries, 429 handling, and secret-safe logging remain in place.

## Post-Fix Diagnostic

Command:

```powershell
P:\docker\ctg_scanner\venv\Scripts\python.exe -m app retrieval-diagnostic --naics 541511,541512 --days-back 2 --limit 1
```

Result:

- Query count: `2`
- Failed queries: `0`
- Records returned: `2`
- Unique notice IDs: `2`
- Cross-NAICS overlap: `0`
- Returned NAICS mismatches: `0`
- Conclusion: `retrieval_verified`

Artifacts:

```text
P:\docker\ctg_scanner\reports\retrieval_diagnostics\2026-07-17_151701
```

## Corrected Scanner Validation

Controlled no-email scan:

```powershell
P:\docker\ctg_scanner\venv\Scripts\python.exe -m app scan --days-back 2 --max-results 1 --no-email
```

Result:

- Scan run ID: `4`
- Status: `success`
- Total queries: `13`
- Failed queries: `0`
- Records returned: `13`
- Unique opportunities: `13`
- Cross-query duplicates: `0`
- Returned NAICS mismatches: `0`
- Email: `not_sent`

Report directory:

```text
P:\docker\ctg_scanner\reports\2026\07\2026-07-17_153127
```
