# Alignment Calibration Report v1.1

## Summary

The v1.0 scoring model allowed NAICS match, set-aside fit, and timing to raise unrelated notices into
actionable buckets. Version 1.1 fixes that by requiring a CTG capability gate before an opportunity can
become actionable.

## Historical Audit

Command:

```powershell
P:\docker\ctg_scanner\venv\Scripts\python.exe -m app alignment-audit --latest
```

Result from scan run `2`:

- Historical scored rows: `103`
- Demoted rows: `73`
- Promoted rows: `0`
- Old weak-fit actionable candidates reduced: `34`
- Persisted evaluation: `false`
- Email sent: `false`
- Artifacts:
  - `P:\docker\ctg_scanner\reports\alignment_audits\2026-07-17_142833\alignment_audit.json`
  - `P:\docker\ctg_scanner\reports\alignment_audits\2026-07-17_142833\alignment_audit.csv`
  - `P:\docker\ctg_scanner\reports\alignment_audits\2026-07-17_142833\alignment_audit.html`

Transition matrix:

| Old | New | Count |
| --- | --- | ---: |
| DISQUALIFIED | DISQUALIFIED | 30 |
| REVIEW | IGNORE | 18 |
| REVIEW | NON-CORE | 13 |
| REVIEW | DISQUALIFIED | 3 |
| TEAM | IGNORE | 1 |
| WATCH | DISQUALIFIED | 3 |
| WATCH | IGNORE | 30 |
| WATCH | NON-CORE | 5 |

## Regression Dataset

Deterministic tests were added in `tests/test_alignment_scoring_v11.py`.

Non-core or disqualified examples must not become actionable:

- drydock
- forestry/fuels reduction
- hazardous waste
- concrete berm
- rocket parts
- helium
- janitorial
- aircraft washing
- heavy equipment
- valves/hoses/springs/seals/gaskets
- mental-health counselor
- microscope maintenance

Technology examples must survive as actionable:

- endpoint support
- laptop/workstation procurement
- systems design
- application development
- IT asset management
- workflow governance
- computer repair/data migration/printer support

Additional edge cases:

- Generic support/repair/maintenance terms alone do not pass the capability gate.
- SDVOSB set-aside disqualifies when `CTG_SDVOSB=false`.
- Small Business set-aside remains eligible when `CTG_SMALL_BUSINESS=true`.

## Test Result

Final test pass:

```text
47 passed
```

Pytest emitted a Windows temp-directory cleanup warning after success; it did not affect test results.
