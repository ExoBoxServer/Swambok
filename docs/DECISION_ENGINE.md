# Decision Engine 2.0

Decision Engine 2.0 is deterministic in demo mode and versioned as `swambok-rules-2.0`.

## Phases

1. Eligibility applies expired-date, applicant, set-aside, geography, clearance, certification, and other hard-gate rules before scoring.
2. Strategic fit evaluates capability, NAICS/PSC, technology, experience, scale, agency, geography, delivery model, and business intent.
3. Execution readiness evaluates staffing, credentials, clearance, capacity, timeline, partner dependency, and unresolved mandatory requirements.
4. Recommendation selects `PURSUE`, `TEAM`, `REVIEW`, or `PASS` from explicit rules.

## Separate Measures

- Fit estimates alignment with the opportunity.
- Confidence measures evidence completeness, never desirability.
- Readiness estimates ability to execute now.
- Eligibility is `eligible`, `ineligible`, `conditional`, or `unknown`.

The engine persists score components, blockers, risks, unknowns, gaps, evidence, actions, sensitivity factors, versions, and time. Missing facts remain unknown. Preferences do not currently influence scores; they are inspectable signals only.

## Team and Amendment Comparisons

Prospective teams are evaluated from a combined profile, with original and combined values shown separately. Source amendments create a new requirement version and mark earlier evaluations stale. The system does not claim causal certainty or award probability.
