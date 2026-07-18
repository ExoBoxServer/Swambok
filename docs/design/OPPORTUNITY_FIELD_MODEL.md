# Opportunity Field Model

## Deterministic Geometry

Opportunity layout is calculated server-side by `swambok.field.build_field_nodes`.

- Slot: one of eight fixed positions keyed by stable opportunity ID order.
- Proximity: fit places each node in a documented `near` (70-100), `mid` (45-69), or `far` (0-44) band.
- Confidence: low-confidence nodes use an interrupted outline and carry an explicit label.
- Hard blockers: blocked nodes use a fractured border and never imply a viable path.
- Deadline pressure: opportunities closing within 30 days receive an urgency marker.
- Decision state: saved nodes anchor, review nodes pin, passed nodes recede, and active pursuits become missions.

The geometry is ordinal and explanatory, not a mathematically exact probability model. Coordinates are emitted both as CSP-safe presentation classes and SVG relationship endpoints. Score bars likewise use bounded CSS classes rather than inline styles, preserving the strict local-only content security policy.

## Relationships

The line between the organization and a focused opportunity represents a persisted evaluation. Satisfied requirements illuminate complete segments. Missing requirements create labeled breaks. Unknown requirements remain unresolved and are never rendered as satisfied.

Collaborators appear only when an actual `CollaboratorMatch` identifies capabilities they add. Previewed bridge segments close only for `capabilities_added`; `remaining_gaps` stay visibly open.

## Progressive Fallback

The server renders every opportunity as semantic HTML with real controls and links. Without JavaScript, the complete market list and full opportunity-detail routes remain usable. Supporting routes now use the complete Swambok experience archetypes and shared two-ribbon navigation while retaining conventional controls where clarity and accessibility require them.
