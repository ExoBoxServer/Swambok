# Runtime Process Ownership v1.1.2

## Process Roles

The runtime controller reports separate dashboard process roles:

- `task_launcher_pid`: the hidden PowerShell process started by Task Scheduler.
- `launcher_pid`: the production venv Python process started by the controller.
- `listener_pid`: the Python process that owns TCP `8088`.
- `child`: child processes owned by the CTG dashboard process tree.

Command:

```powershell
P:\docker\ctg_scanner\scripts\ctg-runtime.ps1 process-tree
```

## Why The Listener Can Differ

On this host, the venv launcher starts:

```text
P:\docker\ctg_scanner\venv\Scripts\python.exe
```

The TCP listener is owned by the underlying Python runtime:

```text
C:\Users\eclip\AppData\Local\Programs\Python\Python312\python.exe
```

The controller reports both paths so operators can distinguish configured interpreter intent from the process that owns the socket.

## Stop Behavior

`stop` and `restart` only target CTG-owned dashboard processes. Ownership checks use:

- exact CTG task name
- runtime script command line
- `-m app dashboard`
- configured port
- parent/child process tree

The controller does not stop unrelated Python processes on the workstation.

## Stale PID Protection

If `data\dashboard.pid` points to a dead process, the controller removes it and records the repair in:

```text
P:\docker\ctg_scanner\logs\runtime-controller.log
```

If the PID exists but the command line is not CTG-owned, the controller ignores it and removes the PID file.

## Validated Process Tree

Final v1.1.2 validation reported:

- task launcher: `powershell.exe ... ctg-runtime.ps1 run`
- launcher: `P:\docker\ctg_scanner\venv\Scripts\python.exe -m app dashboard --host 127.0.0.1 --port 8088`
- listener: `python.exe -m app dashboard --host 127.0.0.1 --port 8088`
- listener address: `127.0.0.1:8088`
- `test-background`: `ok=true`
