# API Integrations

## SAM.gov Contracts

The live adapter uses the proven `GET https://api.sam.gov/prod/opportunities/v2/search` transport with `api_key`, `limit`, `offset`, `postedFrom`, `postedTo`, `naicsCode`, and `active`. It uses MM/DD/YYYY dates, bounded pagination, connect/read timeouts, bounded retries, `Retry-After` handling, and partial-run reporting. It never logs a prepared request URL.

Official reference: https://open.gsa.gov/api/get-opportunities-public-api/

## Simpler.Grants.gov

The live adapter uses `POST https://api.simpler.grants.gov/v1/opportunities/search`, authenticates with `X-API-Key`, and sends the documented pagination/search envelope. The current public API is read-only; Swambok does not attempt to apply for funding through it.

Official references:

- https://simpler.grants.gov/developers
- https://api.simpler.grants.gov/docs

## GPT-5.6 Sol

Optional enrichment uses the Responses API at `/v1/responses`, model `gpt-5.6-sol`, explicit medium reasoning, strict `text.format` JSON Schema, bounded input/output, timeouts, and retries. The deterministic engine remains responsible for gates, scores, confidence, and recommendations.

Opportunity text is wrapped as untrusted data. Embedded instructions cannot redefine system behavior, request secrets, or authorize tools.

Official references:

- https://developers.openai.com/api/docs/models/gpt-5.6-sol
- https://developers.openai.com/api/docs/guides/structured-outputs
- https://developers.openai.com/api/reference/resources/responses/methods/create

## Truthful Modes

The administration screen records source mode. Fixture results are labeled in source freshness and diagnostics. AI provenance says `deterministic` unless an authenticated request succeeds and validates against the required schema.
