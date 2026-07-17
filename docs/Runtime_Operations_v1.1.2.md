# Runtime Operations v1.1.2

## Scope

v1.1.2 hardens the production runtime controls for:

- dashboard start, stop, restart, health, status, logs, and process-tree inspection
- weekly scanner task installation and status checks
- local-only versus LAN dashboard binding controls
- standardized runtime, dashboard, and scanner logs

The scanner retrieval, scoring, reporting, email, database, and dashboard application behavior from v1.1.1 is preserved.

## Canonical Command

```powershell
P:\docker\ctg_scanner\scripts\ctg-runtime.ps1 <command>
```

Production root:

```text
P:\docker\ctg_scanner
```

Production Python:

```text
P:\docker\ctg_scanner\venv\Scripts\python.exe
```

Do not create a second virtual environment for this deployment.

## Commands

- `help`: list supported runtime commands.
- `start`: start the dashboard scheduled task.
- `stop`: stop only CTG-owned dashboard processes.
- `restart`: stop and start the dashboard.
- `status`: show dashboard health, binding, task state, interpreter, and PIDs.
- `health`: call dashboard `/healthz`.
- `logs`: show runtime, dashboard, and scanner logs.
- `schedule`: install or repair the weekly scanner task.
- `schedule-status`: show dashboard and scanner scheduled task definitions.
- `install-dashboard-task`: install or repair the dashboard task.
- `install-scanner-task`: install or repair the scanner task.
- `test-background`: verify the dashboard is running independently of the current terminal.
- `process-tree`: show the CTG-owned task launcher, Python launcher, listener, and child processes.
- `lan-status`: show local/LAN binding and firewall state.
- `lan-enable`: request LAN binding and a Private LocalSubnet firewall rule.
- `lan-disable`: return to local-only binding and disable the LAN firewall rule.
- `run`: internal dashboard task launcher.
- `scan-run`: internal scanner task launcher.

## Logs

Standard log files:

```text
P:\docker\ctg_scanner\logs\runtime-controller.log
P:\docker\ctg_scanner\logs\dashboard.out.log
P:\docker\ctg_scanner\logs\dashboard.err.log
P:\docker\ctg_scanner\logs\scanner.out.log
P:\docker\ctg_scanner\logs\scanner.err.log
```

The controller rotates these logs when they exceed the configured size threshold. The older
`dashboard-runtime.log` remains readable through `logs` for historical context.

## Runtime State

Runtime config:

```text
P:\docker\ctg_scanner\config\runtime.json
```

Runtime state:

```text
P:\docker\ctg_scanner\data\dashboard-runtime.json
P:\docker\ctg_scanner\data\dashboard.pid
```

The PID file records the dashboard Python launcher. The controller separately reports the scheduled-task PowerShell launcher and the TCP listener PID.

## Current Validated State

As of v1.1.2 validation:

- Dashboard task: `Running`
- Dashboard bind: `127.0.0.1:8088`
- Dashboard health: `ok`
- Listener: `127.0.0.1:8088`
- LAN mode: `false`
- Production Python reported by runtime: `P:\docker\ctg_scanner\venv\Scripts\python.exe`
