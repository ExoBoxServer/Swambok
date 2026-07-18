# Profile Model

An organization has one canonical organization profile. Professionals may own one professional profile. Database uniqueness prevents duplicate organization profiles.

Shared facts include identity, location, service area, capabilities, technologies, certifications, experience, availability, capacity, preferred agencies and scale, verification state, and collaboration preferences. Facts retain trust labels such as self-declared, user-confirmed, source-derived, or demo-confirmed.

Lane extensions are stored separately in `profile_lane_extensions`:

- Procurement: SAM/UEI/CAGE readiness, NAICS/PSC, set-aside and prime/sub preferences, insurance, bonding, clearances, and agency preferences.
- Grant: applicant type, mission areas, program history, service population, cost-share capacity, fiscal-sponsor and management readiness.
- SBA: business age, certification/financing/counseling interests, documentation readiness, and private voluntary eligibility facts.
- Collaboration: role, engagement type, availability, delivery preference, portfolio, and disclosure settings.

Public profile reads merge only `public_details_json`. Owners receive private extension details. Opportunity matching never silently promotes preference feedback into a verified fact.
