# Dashboard Guide

Start:

```powershell
P:\docker\ctg_scanner\venv\Scripts\python.exe -m app dashboard
```

Default URL: `http://127.0.0.1:8088`.

Pages:

- Overview
- Opportunities
- Opportunity Detail
- Watchlist
- Changes
- Scan History
- Reports
- Market Intelligence
- System Health
- Configuration Status

Set `DASHBOARD_AUTH_ENABLED=true` and define admin credentials in `.env` when exposing on a trusted LAN/VPN address.
