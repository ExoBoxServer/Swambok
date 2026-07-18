# Opportunity Ingestion

Adapters implement the stable source contract under `swambok/sources`. Implemented adapters cover SAM.gov, Simpler.Grants.gov, and deterministic fixtures. State, municipal, prime portal, commercial RFP, and innovation sources are documented extension points, not active integrations.

## Pipeline

Retrieval passes through raw-payload preservation, schema validation, normalization, deduplication, amendment correlation, requirement/eligibility/deadline extraction, capability mapping, evaluation, and Opportunity Field publication.

Source runs persist attempted/completed times, received/accepted/rejected counts, duplicates, schema failures, pages, partial status, and bounded errors. Payload hashes prevent duplicate records. Changed normalized content creates an amendment with changed fields, deadline/requirement flags, and a human-review marker.

Every extracted requirement includes source location, source passage, confidence, mandatory status, extraction method, confirmation state, and version. Opportunity documents are untrusted data; embedded prompt-like text is not treated as instruction.

## Evidence Status

Fixture ingestion was executed locally and is deterministic. SAM and Grants request behavior is covered by mocked adapter tests. No live third-party retrieval was performed in this phase.
