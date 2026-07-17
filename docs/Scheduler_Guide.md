# Scheduler Guide

Task name:

```text
Computer_TG Opportunity Intelligence Weekly Scan
```

Default schedule: every Monday at 07:00 local time.

Install:

```powershell
P:\docker\ctg_scanner\install-task.ps1
```

Manual trigger:

```powershell
schtasks /Run /TN "Computer_TG Opportunity Intelligence Weekly Scan"
```

Uninstall:

```powershell
P:\docker\ctg_scanner\uninstall-task.ps1
```

The task uses `run-scan.cmd`, absolute production paths, and `MultipleInstances IgnoreNew`. The scanner also uses `data\scan.lock`.
