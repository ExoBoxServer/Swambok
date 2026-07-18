# Judge Testing Instructions

## Fast Path

Requirements: Windows PowerShell, Python 3.12, and first-run network access for PyPI dependencies.

```powershell
git clone <repository-url>
cd Swambok
.\scripts\setup.ps1 -ResetDemo
.\scripts\run-demo.ps1
```

Open `http://127.0.0.1:8092/presentation` and select **Enter as business owner**.

Demo owner: `owner@swambok.demo` / `Demo!Owner2026`

## Five-Minute Product Check

1. Confirm the yellow presentation strip says deterministic fixtures.
2. Pass **Heavy Equipment Fleet Parts and Depot Maintenance**.
3. Open **Zero Trust Cloud Services Modernization**.
4. Inspect eligibility, fit 88, confidence 95, readiness 39, source-backed requirements, and the cybersecurity gaps.
5. Use Team Up or the optimized team request to select Sentinel Ridge Security.
6. Accept the deterministic demo connection and form the pursuit team.
7. Confirm combined fit 100, confidence 95, readiness 82, and the requirements matrix.
8. Select **Go** manually and confirm the active visual state.

## Automated and Docker Checks

```powershell
.\.venv\Scripts\python.exe -m pytest -q
Copy-Item .env.example .env
docker compose up --build
Invoke-RestMethod http://127.0.0.1:8092/healthz
docker compose down
```

Expected health: `status=ok`, `database=ok`, `schema=4`, `mode=demo`, `version=0.2.0`.

The demo is fixture-backed. SAM.gov and Grants transport are mocked in tests, and optional model integration was not live-called during validation.
