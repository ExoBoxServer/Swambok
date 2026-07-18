# Matching Engine 3.0

Matching Engine 3.0 is deterministic at its foundation (`matching-rules-3.0`, `capability-ontology-1.0`). It compares an opportunity-specific gap set with normalized candidate evidence.

The engine evaluates:

- capability contribution against documented gaps;
- combined-team fit and readiness deltas;
- availability, deadline, location, and remote-delivery alignment;
- role and engagement preferences;
- agency and lane context;
- evidence trust state;
- redundant contribution and conflicts.

Outputs include recommendation, fit, confidence, readiness, eligibility state, contributions, resolved and remaining gaps, evidence, risks, unknowns, timing concerns, recommended role/action, versions, and an input hash. A superficial keyword overlap or redundant capability produces `NO_MATCH`. Missing availability or unresolved timing produces `REVIEW`; it is not hidden inside a high score.

Match records are persisted before feedback. Users can record a false positive, missed capability, rejected reason, preference change, or re-evaluation request. Feedback is audited and does not overwrite verified facts.

`fixtures/integration_evaluation_set.json` defines 20 expected scenarios. It is broader than an accuracy claim: the set verifies known product decisions but is not statistically representative of the federal market.
