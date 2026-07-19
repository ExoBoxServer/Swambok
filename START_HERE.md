# Start Here

Public source: `https://github.com/ExoBoxServer/Swambok`

Verified judge release: `https://github.com/ExoBoxServer/Swambok/releases/tag/v0.2.0-build-week`

The recommended judge route uses Docker Desktop and PowerShell from this directory:

```powershell
Copy-Item .env.example .env
docker compose up --build -d
Invoke-RestMethod http://127.0.0.1:8092/healthz
```

Open `http://127.0.0.1:8092/presentation` after health reports `status: ok`. Choose **Enter as business owner**. No API key is required; the default mode uses controlled fixtures.

Stop with `docker compose down`. Reset and remove all local demo data with `docker compose down --volumes --remove-orphans`.

See [README.md](README.md) and [Public Repository Judge Quick Start](docs/submission/PUBLIC_REPOSITORY_JUDGE_QUICK_START.md) for prerequisites, credentials, tests, troubleshooting, and the complete judge path.
