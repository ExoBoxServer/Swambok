# Testing

## Automated Validation

```powershell
cd Q:\Swambok
.\scripts\validate.ps1
```

The Swambok suite covers:

- contract, grant, and fixture normalization;
- SAM and Grants request construction;
- missing-key and partial-failure reporting;
- GPT-5.6 schema validation and deterministic fallback;
- hard gates, fit, confidence, unknowns, recommendations, and capability gaps;
- labeled evaluation outcomes;
- opportunity-specific and combined-team matching;
- password/session behavior, CSRF, admin gates, and cross-tenant IDOR prevention;
- decisions, connections, teams, pursuits, tasks, notes, and audit events;
- discovery, deck controls, keyboard actions, explainability, matching, empty/error states;
- and the complete deterministic demonstration journey.

The selected unified-navigation build contains 75 tests. Its original validation passed all 75 in 205.51 seconds; the documentation-branch preservation run passed all 75 in 209.15 seconds. A Windows temp-symlink cleanup warning can appear after successful exit code 0; it is recorded in `docs/build-week/KNOWN_LIMITATIONS.md`.

Seven selected-build navigation tests additionally cover public and authenticated ribbons, active state, role-gated destinations, organization and lane state, deterministic/live state, events, account controls, professional authorization, representative routes, responsive contracts, focus contracts, and removal of the permanent sidebar.

## Evaluation Set

`fixtures/evaluation_set.json` contains expected results for obvious pursue, obvious pass, strong fit needing a teammate, grant eligibility failure, missing-data review, expired opportunity, and capability mismatch.

## Manual Demo Check

1. Reset and seed the demo.
2. Start the app on loopback.
3. Enter as business owner.
4. Complete the sequence in `docs/build-week/DEMO_SCRIPT.md`.
5. Verify all five decision buttons with mouse and keyboard. Record manual keyboard traversal as passed only if it is actually completed; the final in-app browser controller did not advance Tab focus reliably, so the selected-build record claims automated keyboard contracts rather than a completed manual Tab audit.
6. Verify the combined fit changes after Sentinel Ridge joins.
7. Set a human go/no-go state and confirm the audit timeline updates.
8. Check the layout at desktop and mobile widths.
