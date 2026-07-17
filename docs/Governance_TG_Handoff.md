# Governance_TG Handoff

The system does not modify Governance_TG.

Generate a handoff package:

```powershell
P:\docker\ctg_scanner\venv\Scripts\python.exe -m app handoff <opportunity_id> --output-dir B:\ctg_handoffs\<notice_id>
```

Package files:

- `opportunity.json`
- `summary.md`
- `requirements.md`
- `contacts.csv`
- `resources.json`
- `score.json`
- `change_history.json`

Future Governance_TG import should treat this package as a read-only source bundle.
