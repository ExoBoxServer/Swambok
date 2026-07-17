# SAM API Setup

## Endpoint

Use the proven Dahlerhouse endpoint for CTG:

```env
SAM_API_BASE_URL=https://api.sam.gov/prod/opportunities/v2/search
```

## API Key

Create or regenerate the SAM.gov public API key from the SAM.gov Account Details page.

Set:

```env
SAM_API_KEY=
```

Do not paste the key into reports, screenshots, logs, command output, documentation, or shared URLs.

## Validation

Run:

```powershell
P:\docker\ctg_scanner\venv\Scripts\python.exe -m app validate-api
```

Expected successful state:

- HTTP response is API-level JSON.
- A structured SAM API response is returned.
- No log/report contains the real key.

## Query Shape

CTG OI sends the verified production request shape:

```text
api_key
postedFrom
postedTo
limit
offset
ncode
active=true
```

Dates use `MM/dd/yyyy`.

v1.1.1 retrieval diagnostics proved that `naicsCode` behaved like an unfiltered query on the live
endpoint, while `ncode` returned records whose response `naicsCode` matched the requested filter.
