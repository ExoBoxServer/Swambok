# Complete Experience Evidence Index

## Preserved Before State

The validated integrated-platform screenshots remain unchanged under `screenshots/integrated-platform/`. They document the pre-pass login, onboarding, profiles, market, matching, connections, pursuits, empty state, and mobile routes.

## Required After Capture Set

The expected after-capture directory is `screenshots/complete-experience/` with login, onboarding, organization profile, professional profile, search, matching, connections, notifications, analytics, settings, administration, empty state, mobile login, and mobile matching.

Automated in-app browser attachment was blocked by the desktop sandbox before a browser session could be created (`EPERM` while resolving the local browser runtime). No after screenshots are claimed in this pass until the authorized browser surface can attach. Route rendering, semantic structures, responsive contracts, and HTTP behavior are covered by automated tests; visual evidence remains an explicit validation item rather than a fabricated artifact.

## Unified Navigation Evidence

The later unified-navigation pass successfully attached the authorized browser surface and captured final viewport evidence under `screenshots/unified-navigation/`:

- `login-desktop.png`
- `opportunity-field-desktop.png`
- `collaborators-desktop.png`
- `connections-desktop.png`
- `pursuits-desktop.png`
- `settings-desktop.png`
- `administration-desktop.png`
- `mobile-navigation.png`
- `mobile-navigation-menu.png`

These images demonstrate a single two-ribbon shell, recovered content width, active route and lane state, role-aware secondary controls, and the compact mobile navigation sheet.

## Submission Execution Evidence

The final, internally consistent capture set is under `screenshots/submission-execution/`. It contains 18 viewport images spanning Field Entry, Opportunity Field, Decision Structure, Capability Bridge, Market Scan, Field Events, detailed Pursuit Space, Relationship Channels, organization and professional profiles, telemetry, calibration, empty/error states, Network Control, and mobile entry/matching/navigation.

Unlike the provisional integrated-platform references, Decision Structure, Capability Bridge, Market Scan, Field Events, and detailed Pursuit Space now use the selected two-ribbon shell. The manifest and checksums are recorded in `docs/submission/SUBMISSION_EXECUTION_REPORT.md`.
