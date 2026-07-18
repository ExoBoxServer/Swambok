# Opportunity Taxonomy

Every opportunity has a normalized `family`, a normalized `subtype`, a preserved `opportunity_type`, and `classification_version=taxonomy-1.0`.

| Family | Supported subtypes |
|---|---|
| `PROCUREMENT` | `RFP`, `RFQ`, `RFI`, `SOURCES_SOUGHT`, `SPECIAL_NOTICE`, `PRESOLICITATION`, `COMBINED_SYNOPSIS_SOLICITATION`, `SUBCONTRACTING_NOTICE`, `OTHER` |
| `GRANT` | `DISCRETIONARY_GRANT`, `COOPERATIVE_AGREEMENT`, `FORMULA_GRANT`, `RESEARCH_GRANT`, `CHALLENGE`, `OTHER` |
| `SBA_PROGRAM` | `CERTIFICATION`, `FINANCING`, `COUNSELING`, `MENTOR_PROTEGE`, `SUBCONTRACTING`, `EXPORT_ASSISTANCE`, `DISASTER_ASSISTANCE`, `BUSINESS_DEVELOPMENT`, `OTHER` |
| `COLLABORATION` | `TEAMING_REQUEST`, `PRIME_LOOKING_FOR_SUB`, `SUB_LOOKING_FOR_PRIME`, `BUSINESS_PARTNER`, `INDEPENDENT_DEVELOPER`, `TECHNICAL_SPECIALIST`, `CONSULTANT`, `OTHER` |

Classification is deterministic and keeps source language. In particular, Sources Sought, RFIs, and special notices are not represented as RFPs. Unknown source types map to `OTHER` rather than being overclassified.
