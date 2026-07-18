# Domain Model

Swambok is a modular monolith with one relational source of truth. The domain graph is deliberately connected rather than a collection of screens.

## Core Graph

- An `Organization` has users, memberships, an organization `Profile`, decisions, watches, notifications, teams, and pursuits.
- A professional user owns a `Profile`; profiles carry original facts plus normalized `Capability` links and field-level visibility.
- An `Opportunity` preserves its source payload, normalized form, source documents, amendments, and versioned `Requirements`.
- An `Evaluation` joins one profile to one opportunity and persists eligibility, fit, confidence, readiness, blockers, risks, unknowns, evidence, gaps, decomposition, and sensitivity.
- A `Connection` is human-directed and progresses through pending, accepted, declined, withdrawn, expired, or converted.
- A `Team` assigns profiles to roles for one opportunity. Team evaluation never erases unresolved gaps.
- A `Pursuit` owns its requirements matrix, risks, checkpoints, tasks, notes, contacts, questions, capture brief, activity, and human decision.
- An `AuditEvent` records consequential transitions with actor, tenant, before/after state, version provenance, and a hash link to the preceding event.

## Ownership

Organization workflow data is queried with `organization_id`. Public collaborator discovery reads only searchable public summaries. Private details and field visibility are stored separately. Object-level mutations verify the active organization or profile owner.

## Versioning

Requirements carry extraction version and source passage. Evaluations carry rule, extraction, model, evaluator, and timestamp metadata. Amendments mark prior evaluations stale and require human review where source facts changed.
