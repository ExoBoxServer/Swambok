# SAM API Implementation Baseline

Date: 2026-07-16

Updated: 2026-07-17 for v1.1.1 retrieval verification.

## Runtime Endpoint

Current production `.env` and `app/config.py` default to the known-working Dahlerhouse route:

```text
SAM_API_BASE_URL=https://api.sam.gov/prod/opportunities/v2/search
```

## Normal Scan Path

The normal scanner uses only the configured endpoint. It does not auto-discover, fallback, or silently switch endpoints.

The separate `diagnose-sam` command may compare endpoints for troubleshooting, but scans and `validate-api` use the configured endpoint only.

## Request Construction

The CTG adapter now follows `Q:\dahlerhouse\scanner\sam_scanner.py`:

```python
requests.get(
    "https://api.sam.gov/prod/opportunities/v2/search",
    params=params,
    timeout=30,
)
```

with CTG configuration supplying the endpoint and timeout.

## Query Parameters

The normal CTG scanner sends:

```text
api_key=<masked>
limit=<bounded>
offset=<row offset, starting at 0>
postedFrom=MM/dd/yyyy
postedTo=MM/dd/yyyy
ncode=<NAICS code>
active=true
```

v1.1.1 live retrieval verification showed that `naicsCode` is accepted by SAM.gov but behaves like the unfiltered query on the active endpoint. `ncode` returned records whose `naicsCode` matched the requested NAICS and is now the normal scan request parameter.

## Date Formatting

Dates are formatted as `MM/dd/yyyy`, for example:

```text
07/16/2026
```

## Pagination

Dahlerhouse used `offset=0`. CTG keeps the same transport but adds bounded pagination by increasing `offset` by the number of records returned.

## Headers

The normal scanner no longer adds custom headers. This matches Dahlerhouse's module-level `requests.get` behavior.

## API Key Handling

The API key is read from `P:\docker\ctg_scanner\.env`, sent as `api_key`, and never printed as a prepared URL.

`P:\docker\ctg_scanner\.env` is loaded as authoritative for this app process.

## Findings

- The endpoint/transport is repaired to match Dahlerhouse.
- CTG `validate-api` reaches SAM's API layer through the configured `/prod` endpoint.
- Bounded live validation returned HTTP 200 JSON with `opportunitiesData`.
- Complete bounded CTG profile and duplicate scans completed successfully.
- v1.1.1 corrected the live NAICS request filter to `ncode` after retrieval diagnostics proved `naicsCode` was not filtering.
