# Headless Runtime Guide v1.1

## Dashboard Controller

Canonical command:

```powershell
P:\docker\ctg_scanner\scripts\ctg-runtime.ps1 <command>
```

Supported commands:

- `start`
- `stop`
- `restart`
- `status`
- `health`
- `logs`

The internal `run` command is used by Task Scheduler.

## Runtime Behavior

- Dashboard binds to `127.0.0.1:8088`.
- No public tunnel, proxy, or firewall exposure is configured.
- PID file: `P:\docker\ctg_scanner\data\dashboard.pid`
- Runtime state: `P:\docker\ctg_scanner\data\dashboard-runtime.json`
- Controller log: `P:\docker\ctg_scanner\logs\dashboard-runtime.log`
- Dashboard stdout: `P:\docker\ctg_scanner\logs\dashboard.out.log`
- Dashboard stderr: `P:\docker\ctg_scanner\logs\dashboard.err.log`

The controller prevents duplicate dashboard launches, recovers stale PID files, checks the active
localhost listener, and validates `/healthz`.

## Scheduled Task

Task name:

```text
Computer_TG Opportunity Intelligence Dashboard
```

Installer:

```powershell
P:\docker\ctg_scanner\install-dashboard-task.ps1
```

The installer uses:

- explicit working directory `P:\docker\ctg_scanner`
- hidden PowerShell action
- `scripts\ctg-runtime.ps1 run`
- duplicate suppression via Task Scheduler `MultipleInstances IgnoreNew`
- restart-after-failure settings
- no execution timeout

In this validation session, SYSTEM-at-startup registration was attempted but the feasible registration
path was current-user AtLogOn fallback. The task still runs hidden/background and is controlled by the
same runtime script.

## Validation

Validated commands:

- `status`: returned running/stopped state and health metadata.
- `start`: launched the dashboard and reported health `ok`.
- `restart`: stopped and relaunched successfully.
- duplicate `start`: kept a single listener.
- `stop`: stopped the dashboard and made `/healthz` unreachable.
- final `start`: restored healthy dashboard service.
- `logs`: returned controller/stdout/stderr paths and recent output.

Final dashboard state:

- Health: `ok`
- Local URL: `http://127.0.0.1:8088`
- Listener: `127.0.0.1:8088`
