# Computer_TG Opportunity Intelligence Version History

## v1.1.2 - Runtime Operations, Weekly Scheduling, and LAN-Ready Hardening

Date: 2026-07-17 local / 2026-07-17 UTC

Released a targeted production operations pass.

Validated capabilities:

- Promoted `scripts\ctg-runtime.ps1` to the canonical operator interface.
- Added `help`, `schedule`, `schedule-status`, `install-dashboard-task`, `install-scanner-task`, `test-background`, `process-tree`, `lan-status`, `lan-enable`, and `lan-disable`.
- Preserved separate dashboard and scanner scheduled tasks.
- Reinstalled the weekly scanner task for Sunday 12:00 AM local time with `StartWhenAvailable`, `MultipleInstances IgnoreNew`, a 4-hour timeout, and explicit production working directory.
- Standardized runtime, dashboard, and scanner logs.
- Added process ownership reporting for task launcher, production venv launcher, and TCP listener PID.
- Added stale PID protection and CTG-owned process-tree stop behavior.
- Added local-only/LAN runtime config with Private LocalSubnet firewall rule intent.
- Left the dashboard in final local-only mode on `127.0.0.1:8088`.

Validation highlights:

- Tests: `64 passed`.
- Dashboard health: `ok`.
- Background test: `ok=true`.
- No-email scan run `5`: `13` queries, `13` records, `13` unique opportunities, `0` failed queries, email `not_sent`.
- Reports generated under:
  `P:\docker\ctg_scanner\reports\2026\07\2026-07-17_161519`.
- Dashboard `/reports` listed the latest report directory.
- LAN enable attempted; Windows denied firewall-rule creation in this non-elevated session. Runtime config was restored to local-only and `lan-disable` verified final local binding.

Rollback package:

```text
P:\docker\backups\ctg_scanner\20260717_155102-v1.1.2-pre
```

Production target:

```text
P:\docker\ctg_scanner
```

Non-goals:

- No production email sent.
- No SAM transport redesign.
- No scoring/reporting/dashboard model redesign.
- No promotion to another drive.
- No `Q:` recreation or removal.
- No public dashboard exposure.

## v1.1.1 - Retrieval Verification and Interactive Reports

Date: 2026-07-17 local / 2026-07-17 UTC

Released a targeted retrieval verification and report usability pass.

Validated capabilities:

- Added standalone interactive HTML report filters.
- Converted summary metrics to accessible `<button>` controls.
- Added filter controls for Show All, Actionable Only, Market Intelligence, and Ignored / Disqualified.
- Added normalized opportunity data attributes for recommendation, bucket, new state, and changed state.
- Added vanilla JavaScript filtering, empty-state behavior, result counts, section hiding, hash navigation, and active visual state.
- Preserved progressive no-JavaScript readability.
- Verified the generated report from disk and through the dashboard report route.
- Added bounded `retrieval-diagnostic` command and artifacts.
- Identified that `naicsCode` was not filtering live SAM.gov results on the active endpoint.
- Corrected the normal scan NAICS parameter to `ncode`.
- Validated corrected retrieval with a no-email production scan.

Validation highlights:

- Tests: `55 passed`.
- Live parameter probe: `ncode=541511` returned NAICS 541511; `naicsCode=541511` behaved like the unfiltered query.
- Retrieval diagnostic after correction: `2` queries, `2` unique notices, `0` NAICS mismatches, conclusion `retrieval_verified`.
- Corrected scan run `4`: `13` NAICS queries, `13` records, `13` unique opportunities, `0` failed queries, `0` returned-NAICS mismatches.
- Latest interactive report:
  `P:\docker\ctg_scanner\reports\2026\07\2026-07-17_153127\ctg_opportunity_report.html`.

Rollback package:

```text
P:\docker\backups\ctg_scanner\20260717_150252-v1.1.1-pre
```

Production target:

```text
P:\docker\ctg_scanner
```

## v1.1 - Alignment Calibration and Headless Runtime

Date: 2026-07-17 local / 2026-07-17 UTC

Released a targeted production calibration and operations hardening pass.

Validated capabilities:

- Replaced additive scoring with gated CTG alignment scoring.
- Added v1.1 scoring domains, model metadata, rule hash, eligibility status, matched capabilities, and next action.
- Added explicit CTG eligibility flags with conservative defaults.
- Added deterministic regression tests for non-core suppression and technology actionability.
- Added `alignment-audit` command with HTML, JSON, and CSV artifacts.
- Added historical rescore transition reporting without SAM calls or score persistence by default.
- Prioritized actionable rows in reports and suppressed non-core rows from email details.
- Added canonical headless dashboard runtime controller:
  `P:\docker\ctg_scanner\scripts\ctg-runtime.ps1`.
- Hardened dashboard scheduled task to run through the runtime controller.
- Validated local-only dashboard display on `127.0.0.1:8088`.
- Ran bounded live SAM transport probes and a controlled all-profile production scan.
- Sent one controlled production scan digest email.

Validation highlights:

- Tests: `47 passed`.
- Historical audit: `34` weak-fit actionable candidates reduced.
- Live scan run `3`: `13` NAICS queries, `0` failed, `10` unique opportunities, email `sent`.
- Reports: HTML, JSON, and CSV generated under
  `P:\docker\ctg_scanner\reports\2026\07\2026-07-17_144847`.

Rollback package:

```text
P:\docker\backups\ctg_scanner\20260717_141104-alignment-v1.1
```

Production target:

```text
P:\docker\ctg_scanner
```

Non-goals:

- No `Q:` staging tree recreation.
- No SAM transport redesign.
- No public dashboard exposure.
- No weekly scanner promotion or scheduling change.

## v1.0 - Production Release

Date: 2026-07-16 local / 2026-07-17 UTC

Released the first production version of Computer_TG Opportunity Intelligence.

Validated capabilities:

- SAM.gov transport on the proven Dahlerhouse `/prod` endpoint.
- CTG SAM API key integration.
- Pagination and bounded retry behavior.
- CTG NAICS profile scanning.
- SQLite persistence and duplicate detection.
- Change detection.
- Opportunity scoring against Computer_TG capability lanes.
- HTML, JSON, and CSV reports.
- ExoBoxServer Gmail digest delivery.
- Internal dashboard.
- Weekly scheduled scan.
- Dashboard autostart task.
- Source and rollback backup package.
- Secret-safe logs/reports/output.

Production target:

```text
P:\docker\ctg_scanner
```

Staging cleanup policy:

```text
Q:\ctg_scanner removed after successful production validation.
```
