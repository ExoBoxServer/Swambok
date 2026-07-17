# CTG Alignment Model v1.1

## Purpose

Version 1.1 changes scoring from additive opportunity scoring to gated CTG alignment scoring.
An opportunity must show explicit Computer_TG technology capability alignment before procurement
access, NAICS fit, or timing can make it actionable.

## Core Rule

If no CTG capability gate is met:

- `overall_score` is capped at `39`.
- Recommendation is limited to `IGNORE`, `NON-CORE`, or `DISQUALIFIED`.
- Set-aside compatibility, favorable deadline, or tracked NAICS cannot lift the record into `REVIEW`,
  `PARTNER`, `TEAM`, or `PURSUE`.

## Alignment Domains

The v1.1 score result stores these deterministic domains:

- `capability_fit`
- `naics_fit`
- `delivery_fit`
- `business_feasibility`
- `procurement_access`
- `timing`
- `strategic_value`
- `risk`
- `overall_score`

## Capability Gate

The model uses `config/ctg_alignment_model.json` as the rule source. Prime-ready phrases include
software development, app/platform work, workflow automation, endpoint support, help desk, Windows
deployment, IT asset management, workstation/laptop procurement, printer support, computer repair,
data migration, governance workflows, compliance tracking, and related CTG technology work.

Generic terms such as `support`, `system`, `repair`, `maintenance`, `management`, `engineering`,
`api`, `component`, `configuration`, `installation`, `delivery`, `diagnostics`, and `migration`
do not pass the gate by themselves.

## Eligibility

Production configuration now exposes explicit CTG eligibility fields:

- `CTG_SMALL_BUSINESS=true`
- `CTG_WOSB=false`
- `CTG_EDWOSB=false`
- `CTG_SDVOSB=false`
- `CTG_VOSB=false`
- `CTG_HUBZONE=false`
- `CTG_8A=false`

Ineligible socioeconomic set-asides are not described as compatible and can disqualify actionability.

## Recommendations

- `PURSUE`: Strong aligned prime candidate.
- `REVIEW`: Aligned opportunity requiring manual review.
- `PARTNER`: Aligned but supplier/partner path is likely required.
- `TEAM`: Reserved for teaming-path opportunities.
- `WATCH`: Aligned but below action threshold.
- `IGNORE`: No CTG action recommended.
- `NON-CORE`: Scope is outside CTG capability model.
- `DISQUALIFIED`: Hard blocker, expired/inactive notice, or incompatible eligibility.

Each score stores `alignment_model_version`, `evaluation_timestamp`, `rule_hash`,
`matched_capabilities`, `eligibility_status`, and `next_action` where practical.
