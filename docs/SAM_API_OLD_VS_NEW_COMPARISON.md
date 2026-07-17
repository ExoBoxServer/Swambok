# SAM API Old vs New Comparison

Legacy evidence was inspected from:

```text
B:\ctg_scanner_backups\20260716_145653\ctg_scanner_staging\scanner\sam_scanner.py
B:\ctg_scanner_backups\20260716_145653\ctg_scanner_staging\scanner\sam_scanner - V1.py
```

## Endpoint

Old scripts used:

```text
https://api.sam.gov/prod/opportunities/v2/search
```

Repaired CTG OI default:

```text
https://api.sam.gov/opportunities/v2/search
```

## Parameter Differences

Old scripts sent:

```text
api_key
limit
offset
postedFrom
postedTo
naicsCode
active=true
```

Repaired client sends:

```text
api_key
limit
offset
postedFrom
postedTo
ncode
```

Reason: official GSA documentation lists `ncode` as the request NAICS parameter. `naicsCode` is a response field. `active` is a response field and `status` is the documented request-style status field.

## Pagination

Old scripts incremented `offset` by number of records returned.

Official docs define `offset` as page index. The repaired client increments `offset` by 1 per page.

## Date Range

Old scripts used `MM/dd/yyyy`, which remains correct.

## Timeout and Retry

Old scripts used simple timeouts and limited handling.

Repaired client has bounded timeouts, retry only for transient 429/5xx conditions, Retry-After handling for 429, and no retries for deterministic 4xx query/auth/endpoint failures.

## API Key Handling

Old logs previously included prepared request URLs containing `api_key`.

Repaired CTG OI never logs full URLs with the key and diagnostics mask the key.

## Conclusion

The old implementation contained obsolete request behavior and unsafe logging. It is useful historical evidence, but it should not be copied back into production.
