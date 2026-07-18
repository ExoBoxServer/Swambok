# Accessibility

## Complete Experience Requirements

- Semantic HTML and source order remain authoritative.
- Credential fields preserve labels and autocomplete metadata.
- All decisions, lane changes, connection actions, and calibration changes use native buttons, links, inputs, or selects.
- Every geometric state has a text label.
- Visible focus uses the high-contrast amber focus token.
- Keyboard actions retain the established arrow and `1` through `5` controls, with complete button alternatives.
- Opportunity Field retains a conventional list fallback.
- Mobile converts complex structures to vertical signal rails and maintains a 320px minimum viewport without intended horizontal page overflow.
- Reduced motion is honored in CSS.
- Color never carries state alone.
- Private state and fixture-backed state are named explicitly.

- All interactive nodes are native buttons or links.
- Field nodes expose recommendation, fit, confidence, type, and deadline in their accessible names.
- Field relationships have a textual decision transcript alongside the SVG.
- Keyboard users can cycle opportunities, expand, decide, reveal collaborators, and enter Pursuit Space.
- Focus remains visible and is moved only after a user action that changes context.
- `aria-expanded`, `aria-live`, and mutually exclusive `aria-pressed` states communicate interaction state.
- Reduced-motion users receive identical information with no spatial transition dependency.
- High-contrast borders, text labels, patterns, and line styles supplement color.
- Mobile preserves the spatial field, stacks the complete focus anatomy beneath it, and removes collision-prone mission beacons; without JavaScript the semantic opportunity index remains visible.
- With JavaScript disabled, no opportunity or action route is hidden from the document.

Automated rendering tests and browser checks cover semantic controls, keyboard behavior, reduced motion, overflow, and mobile fallback.
