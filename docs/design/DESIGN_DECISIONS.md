# Design Decisions

## Why DOM and SVG

The field uses semantic DOM controls over a generated SVG relationship layer. This keeps text selectable, controls accessible, layout deterministic, tests direct, and hardware requirements modest. Canvas and WebGL were rejected because the data volume does not justify their accessibility and testing cost.

## Why Supporting Screens Stay Conventional

Profile editing, broad search, connection history, administration, tasks, and notes benefit from familiar controls. They retain the shared visual language but do not become forced spatial diagrams. The Opportunity Field and Pursuit Space carry the signature product grammar.

## Avoiding Deceptive AI Presentation

- Distance communicates ordered fit, not probability.
- Confidence remains separately labeled.
- Blocked, missing, and unknown states use distinct structures.
- A collaborator closes only requirements present in `capabilities_added`.
- Remaining gaps and concerns stay visible after preview.
- Combined fit is computed by the deterministic decision engine.
- The human selects team membership and go/no-go state.
- Fixture and live provenance remain explicit.

## Change Boundary

The validated domain engine, API contracts, persistence, security model, deterministic fixtures, and deployment path remain intact. Backend changes are limited to deterministic presentation data for the new experience.
