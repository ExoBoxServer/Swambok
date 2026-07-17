# SAM API Remaining Blockers

## SAM Transport Status

No SAM transport blocker remains for the CTG staging scanner.

`Q:\ctg_scanner` now validates against:

```text
https://api.sam.gov/prod/opportunities/v2/search
```

using the CTG `SAM_API_KEY` from:

```text
Q:\ctg_scanner\.env
```

## Still Not Completed By Design

These items were intentionally left untouched during this repair pass:

- Email configuration.
- Scheduled task installation.
- Promotion to `P:\docker\ctg_scanner`.
- Removal of `Q:\ctg_scanner`.

## Production Caution

The scanner is repaired in staging. Before any later production promotion, review secret exposure history and rotate the SAM key if required by local policy.
