# SAM API Official Requirements

Primary source: GSA Open Technology, SAM.gov Get Opportunities Public API.

Source URL: https://open.gsa.gov/api/get-opportunities-public-api/

## Endpoint

The current public v2 production endpoint is documented as:

```text
https://api.sam.gov/opportunities/v2/search
```

The alpha endpoint is:

```text
https://api-alpha.sam.gov/opportunities/v2/search
```

The same page still includes older example URLs using `/prod/opportunities/v2/search`; those examples are not treated as canonical because the Version Control section identifies the current v2 production endpoint without `/prod`.

## Authentication

The public Opportunities API requires a public API key. The official request table lists:

```text
api_key
```

as a required query parameter.

The key can be requested from the SAM.gov Account Details page. The current local key is compromised and must be rotated before production use.

## Required Parameters

The official page says users can search by the listed request parameters with date fields mandatory. The documented mandatory date parameters are:

```text
postedFrom
postedTo
```

Format:

```text
MM/dd/yyyy
```

The date range between Posted Date From and Posted Date To is documented as one year.

The OpenAPI section also marks `limit`, `offset`, and `api_key` as required.

## Supported Parameters Used by CTG OI

```text
api_key
postedFrom
postedTo
limit
offset
ncode
ptype
```

`ncode` is the documented NAICS filter name. The response field is `naicsCode`, but the request parameter is `ncode`.

## Pagination

The official page says:

- `limit` is records per page.
- Maximum `limit` is 1000.
- `offset` indicates the page index and starts at 0.

## Response Schema

The response includes:

```text
totalRecords
limit
offset
opportunitiesData
```

Each opportunity can include fields such as:

```text
noticeId
title
solicitationNumber
department
subTier
office
postedDate
type
archiveDate
typeOfSetAsideDescription
typeOfSetAside
responseDeadLine
naicsCode
classificationCode
active
pointOfContact
description
placeOfPerformance
additionalInfoLink
uiLink
links
resourceLinks
```

## HTTP Response Codes

The official page documents:

- `200`: Success
- `400`: Bad Request
- `404`: No Data found
- `500`: Internal Server Error

The OpenAPI response section also lists:

- `401`: Unauthorized
- `403`: Forbidden
- `404`: Not Found

## Error Messages

The official page documents messages for:

- invalid limit range
- invalid limit/offset type
- invalid date format
- missing `postedFrom`/`postedTo`
- date range greater than one year
- invalid API key
- missing API key

## 404 Interpretation

Official docs say HTTP 404 can mean no data found. However, the live CTG diagnostic returned:

```text
HTTP 404
Content-Type: empty
Body length: 0
No JSON body
```

That is not a structured API no-data response. CTG OI now classifies that as a gateway-level blank 404 and does not treat it as proof of zero matching records.
