# Scoring Model

Every opportunity receives component scores:

- Capability Fit
- Technical Feasibility
- Commercial Fit
- Strategic Value
- Delivery Feasibility
- Geographic Fit
- Schedule Feasibility
- Set-Aside Compatibility
- Competition Risk
- Clearance Risk
- Capital Requirement
- Teaming Requirement
- Recurring Revenue Potential

The overall score is a weighted 0-100 result using `config\scoring_policy.json`.

Recommendations:

- `PURSUE`
- `REVIEW`
- `WATCH`
- `TEAM`
- `SKIP`
- `DISQUALIFIED`

Hard blockers cap the score and preserve explicit blocker reasons.
