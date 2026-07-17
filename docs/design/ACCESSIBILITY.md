# Accessibility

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
