param(
    [ValidateSet(
        "help",
        "start",
        "stop",
        "restart",
        "status",
        "health",
        "logs",
        "schedule",
        "schedule-status",
        "install-dashboard-task",
        "install-scanner-task",
        "test-background",
        "process-tree",
        "lan-status",
        "lan-enable",
        "lan-disable",
        "run",
        "scan-run"
    )]
    [string]$Command = "status",
    [string]$ProjectRoot = "P:\docker\ctg_scanner",
    [string]$TaskName = "Computer_TG Opportunity Intelligence Dashboard",
    [string]$HostAddress = "",
    [int]$Port = 8088,
    [int]$HealthWaitSeconds = 45,
    [int]$Tail = 80,
    [switch]$Follow,
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$RemainingArgs
)

$ErrorActionPreference = "Stop"

$DashboardTaskName = "Computer_TG Opportunity Intelligence Dashboard"
$ScannerTaskName = "Computer_TG Opportunity Intelligence Weekly Scan"
$FirewallRuleName = "Computer_TG Opportunity Intelligence LAN"
$ProjectRoot = [System.IO.Path]::GetFullPath($ProjectRoot)
$Python = Join-Path $ProjectRoot "venv\Scripts\python.exe"
$RuntimeScript = Join-Path $ProjectRoot "scripts\ctg-runtime.ps1"
$DataDir = Join-Path $ProjectRoot "data"
$LogsDir = Join-Path $ProjectRoot "logs"
$ConfigDir = Join-Path $ProjectRoot "config"
$PidFile = Join-Path $DataDir "dashboard.pid"
$StateFile = Join-Path $DataDir "dashboard-runtime.json"
$RuntimeConfigFile = Join-Path $ConfigDir "runtime.json"
$RuntimeLog = Join-Path $LogsDir "runtime-controller.log"
$LegacyRuntimeLog = Join-Path $LogsDir "dashboard-runtime.log"
$DashboardOutLog = Join-Path $LogsDir "dashboard.out.log"
$DashboardErrLog = Join-Path $LogsDir "dashboard.err.log"
$ScannerOutLog = Join-Path $LogsDir "scanner.out.log"
$ScannerErrLog = Join-Path $LogsDir "scanner.err.log"
$MaxLogBytes = 5242880

New-Item -ItemType Directory -Path $DataDir, $LogsDir, $ConfigDir -Force | Out-Null

function Rotate-LogIfNeeded {
    param([string]$Path)
    if (-not (Test-Path -LiteralPath $Path)) {
        return
    }
    $item = Get-Item -LiteralPath $Path -ErrorAction SilentlyContinue
    if ($item -and $item.Length -ge $MaxLogBytes) {
        $archive = "$Path.1"
        Remove-Item -LiteralPath $archive -Force -ErrorAction SilentlyContinue
        Move-Item -LiteralPath $Path -Destination $archive -Force
    }
}

function Write-ControllerLog {
    param([string]$Message)
    Rotate-LogIfNeeded -Path $RuntimeLog
    Add-Content -LiteralPath $RuntimeLog -Value "[$(Get-Date -Format s)] $Message"
}

function Write-State {
    param(
        [string]$Status,
        [int]$LauncherPid = 0,
        [int]$ListenerPid = 0,
        [string]$Message = ""
    )
    $config = Get-RuntimeConfig
    $payload = [ordered]@{
        status = $Status
        launcher_pid = $LauncherPid
        listener_pid = $ListenerPid
        host = $config.dashboard_host
        port = $config.dashboard_port
        lan_enabled = [bool]$config.lan_enabled
        health_url = Get-HealthUrl -HostAddress $config.dashboard_host -PortValue $config.dashboard_port
        python = $Python
        task_name = $DashboardTaskName
        message = $Message
        stdout_log = $DashboardOutLog
        stderr_log = $DashboardErrLog
        runtime_log = $RuntimeLog
        updated_at = (Get-Date).ToString("s")
    }
    $payload | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $StateFile -Encoding UTF8
}

function Get-DefaultRuntimeConfig {
    [ordered]@{
        dashboard_host = "127.0.0.1"
        dashboard_port = $Port
        lan_enabled = $false
        firewall_rule_name = $FirewallRuleName
        firewall_profile = "Private"
        firewall_remote_address = "LocalSubnet"
        scanner_task_day = "Sunday"
        scanner_task_time = "00:00"
        scanner_timeout_hours = 4
    }
}

function Get-RuntimeConfig {
    $defaults = Get-DefaultRuntimeConfig
    if (-not (Test-Path -LiteralPath $RuntimeConfigFile)) {
        $defaults | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $RuntimeConfigFile -Encoding UTF8
        return [pscustomobject]$defaults
    }

    try {
        $raw = Get-Content -LiteralPath $RuntimeConfigFile -Raw | ConvertFrom-Json
    } catch {
        Write-ControllerLog "Runtime config was unreadable. Recreated defaults. Error: $($_.Exception.Message)"
        $defaults | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $RuntimeConfigFile -Encoding UTF8
        return [pscustomobject]$defaults
    }

    foreach ($key in $defaults.Keys) {
        if (-not ($raw.PSObject.Properties.Name -contains $key)) {
            Add-Member -InputObject $raw -NotePropertyName $key -NotePropertyValue $defaults[$key]
        }
    }
    return $raw
}

function Save-RuntimeConfig {
    param([pscustomobject]$Config)
    $Config | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $RuntimeConfigFile -Encoding UTF8
}

function Get-HealthUrl {
    param(
        [string]$HostAddress,
        [int]$PortValue
    )
    $healthHost = $HostAddress
    if ($healthHost -eq "0.0.0.0") {
        $healthHost = "127.0.0.1"
    }
    return "http://${healthHost}:$PortValue/healthz"
}

function Get-RecordedPid {
    if (-not (Test-Path -LiteralPath $PidFile)) {
        return 0
    }
    $raw = Get-Content -LiteralPath $PidFile -ErrorAction SilentlyContinue | Select-Object -First 1
    $pidValue = 0
    if ([int]::TryParse([string]$raw, [ref]$pidValue)) {
        return $pidValue
    }
    return 0
}

function Get-CimProcessSafe {
    param([int]$ProcessIdValue)
    if ($ProcessIdValue -le 0) {
        return $null
    }
    return Get-CimInstance Win32_Process -Filter "ProcessId = $ProcessIdValue" -ErrorAction SilentlyContinue
}

function Test-ProcessAlive {
    param([int]$ProcessIdValue)
    return [bool](Get-Process -Id $ProcessIdValue -ErrorAction SilentlyContinue)
}

function Test-CtgDashboardProcess {
    param([object]$Process)
    if (-not $Process) {
        return $false
    }
    $cmd = [string]$Process.CommandLine
    if ([string]::IsNullOrWhiteSpace($cmd)) {
        return $false
    }
    $rootPattern = [Regex]::Escape($ProjectRoot)
    if ($cmd -match $rootPattern -and $cmd -match "ctg-runtime\.ps1" -and $cmd -match "\brun\b") {
        return $true
    }
    if ($cmd -match "-m\s+app\s+dashboard" -and $cmd -match "--port\s+$Port") {
        return $true
    }
    return $false
}

function Get-ChildProcessesRecursive {
    param([int]$RootPid)
    $seen = @{}
    $queue = New-Object System.Collections.Generic.Queue[int]
    $queue.Enqueue($RootPid)
    $children = @()

    while ($queue.Count -gt 0) {
        $parentPid = $queue.Dequeue()
        $directChildren = Get-CimInstance Win32_Process -Filter "ParentProcessId = $parentPid" -ErrorAction SilentlyContinue
        foreach ($child in $directChildren) {
            $childPid = [int]$child.ProcessId
            if (-not $seen.ContainsKey($childPid)) {
                $seen[$childPid] = $true
                $children += $child
                $queue.Enqueue($childPid)
            }
        }
    }
    return $children
}

function Get-ListenerConnections {
    param([int]$PortValue)
    try {
        return @(Get-NetTCPConnection -LocalPort $PortValue -State Listen -ErrorAction Stop)
    } catch {
        return @()
    }
}

function Get-PreferredListener {
    $config = Get-RuntimeConfig
    $connections = Get-ListenerConnections -PortValue ([int]$config.dashboard_port)
    if (-not $connections -or $connections.Count -eq 0) {
        return $null
    }
    if ($config.dashboard_host -eq "127.0.0.1") {
        $local = $connections | Where-Object { $_.LocalAddress -in @("127.0.0.1", "::1") } | Select-Object -First 1
        if ($local) {
            return $local
        }
    }
    if ($config.dashboard_host -eq "0.0.0.0") {
        $wide = $connections | Where-Object { $_.LocalAddress -in @("0.0.0.0", "::") } | Select-Object -First 1
        if ($wide) {
            return $wide
        }
    }
    return ($connections | Select-Object -First 1)
}

function Get-TaskLauncherProcess {
    $scriptPattern = [Regex]::Escape($RuntimeScript)
    $candidates = Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
        Where-Object {
            ([string]$_.CommandLine) -match $scriptPattern -and
            ([string]$_.CommandLine) -match "\brun\b"
        }
    if (-not $candidates) {
        return $null
    }

    $recordedPid = Get-RecordedPid
    foreach ($candidate in $candidates) {
        if ($recordedPid -gt 0) {
            $children = Get-ChildProcessesRecursive -RootPid ([int]$candidate.ProcessId)
            if ($children | Where-Object { [int]$_.ProcessId -eq $recordedPid }) {
                return $candidate
            }
        }
    }
    return ($candidates | Select-Object -First 1)
}

function Repair-StalePid {
    $recordedPid = Get-RecordedPid
    if ($recordedPid -gt 0 -and -not (Test-ProcessAlive -ProcessIdValue $recordedPid)) {
        Remove-Item -LiteralPath $PidFile -Force -ErrorAction SilentlyContinue
        Write-ControllerLog "Removed stale dashboard launcher PID $recordedPid."
        Write-State -Status "stale_recovered" -Message "Removed stale launcher PID $recordedPid."
    }
}

function Test-Health {
    $config = Get-RuntimeConfig
    $url = Get-HealthUrl -HostAddress $config.dashboard_host -PortValue ([int]$config.dashboard_port)
    try {
        $response = Invoke-RestMethod -Uri $url -TimeoutSec 5
        if ($response.status -eq "ok") {
            return [ordered]@{ status = "ok"; url = $url; response = $response }
        }
        return [ordered]@{ status = "degraded"; url = $url; response = $response }
    } catch {
        return [ordered]@{ status = "unreachable"; url = $url; error = $_.Exception.Message }
    }
}

function Get-TaskStateSafe {
    param([string]$Name)
    $task = Get-ScheduledTask -TaskName $Name -ErrorAction SilentlyContinue
    if (-not $task) {
        return "Missing"
    }
    return $task.State.ToString()
}

function Get-DashboardStatusObject {
    Repair-StalePid
    $config = Get-RuntimeConfig
    $recordedPid = Get-RecordedPid
    $taskLauncher = Get-TaskLauncherProcess
    $launcher = Get-CimProcessSafe -ProcessIdValue $recordedPid
    $launcherIsCtg = Test-CtgDashboardProcess -Process $launcher

    if ($recordedPid -gt 0 -and $launcher -and -not $launcherIsCtg) {
        Write-ControllerLog "Ignored PID file value $recordedPid because it does not match CTG runtime command line."
        Remove-Item -LiteralPath $PidFile -Force -ErrorAction SilentlyContinue
        $recordedPid = 0
        $launcher = $null
    }

    $listener = Get-PreferredListener
    $listenerPid = 0
    $listenerAddress = ""
    $listenerProcess = $null
    if ($listener) {
        $listenerPid = [int]$listener.OwningProcess
        $listenerAddress = [string]$listener.LocalAddress
        $listenerProcess = Get-CimProcessSafe -ProcessIdValue $listenerPid
    }

    $health = Test-Health
    $status = "stopped"
    if ($health.status -eq "ok") {
        $status = "running"
    } elseif ($launcher -or $listenerProcess) {
        $status = "starting_or_unhealthy"
    }

    [pscustomobject][ordered]@{
        status = $status
        task_name = $DashboardTaskName
        task_state = Get-TaskStateSafe -Name $DashboardTaskName
        task_launcher_pid = if ($taskLauncher) { [int]$taskLauncher.ProcessId } else { 0 }
        task_launcher_executable = if ($taskLauncher) { [string]$taskLauncher.ExecutablePath } else { "" }
        task_launcher_command = if ($taskLauncher) { [string]$taskLauncher.CommandLine } else { "" }
        launcher_pid = if ($launcher) { [int]$launcher.ProcessId } else { 0 }
        launcher_executable = if ($launcher) { [string]$launcher.ExecutablePath } else { "" }
        launcher_command = if ($launcher) { [string]$launcher.CommandLine } else { "" }
        listener_pid = $listenerPid
        listener_address = $listenerAddress
        listener_port = [int]$config.dashboard_port
        listener_executable = if ($listenerProcess) { [string]$listenerProcess.ExecutablePath } else { "" }
        listener_command = if ($listenerProcess) { [string]$listenerProcess.CommandLine } else { "" }
        python = $Python
        project_root = $ProjectRoot
        runtime_config = $RuntimeConfigFile
        dashboard_host = [string]$config.dashboard_host
        dashboard_port = [int]$config.dashboard_port
        lan_enabled = [bool]$config.lan_enabled
        health = $health.status
        health_url = $health.url
        stdout_log = $DashboardOutLog
        stderr_log = $DashboardErrLog
        runtime_log = $RuntimeLog
    }
}

function Wait-Healthy {
    param([int]$Seconds)
    $deadline = (Get-Date).AddSeconds($Seconds)
    do {
        $status = Get-DashboardStatusObject
        if ($status.health -eq "ok") {
            return $status
        }
        Start-Sleep -Seconds 1
    } while ((Get-Date) -lt $deadline)
    return (Get-DashboardStatusObject)
}

function Format-CimDate {
    param([object]$Value)
    if (-not $Value) {
        return ""
    }
    if ($Value -is [DateTime]) {
        return $Value.ToString("s")
    }
    try {
        return [Management.ManagementDateTimeConverter]::ToDateTime([string]$Value).ToString("s")
    } catch {
        return [string]$Value
    }
}

function Get-CtgProcessTree {
    $status = Get-DashboardStatusObject
    $processes = @()
    $pidSet = @{}

    if ($status.task_launcher_pid -gt 0) {
        $taskLauncher = Get-CimProcessSafe -ProcessIdValue ([int]$status.task_launcher_pid)
        if ($taskLauncher -and (Test-CtgDashboardProcess -Process $taskLauncher)) {
            $pidSet[[int]$taskLauncher.ProcessId] = $true
            $processes += $taskLauncher
            foreach ($child in Get-ChildProcessesRecursive -RootPid ([int]$taskLauncher.ProcessId)) {
                $pidSet[[int]$child.ProcessId] = $true
                $processes += $child
            }
        }
    }

    if ($status.launcher_pid -gt 0) {
        $launcher = Get-CimProcessSafe -ProcessIdValue ([int]$status.launcher_pid)
        if ($launcher -and -not $pidSet.ContainsKey([int]$launcher.ProcessId) -and (Test-CtgDashboardProcess -Process $launcher)) {
            $pidSet[[int]$launcher.ProcessId] = $true
            $processes += $launcher
            foreach ($child in Get-ChildProcessesRecursive -RootPid ([int]$launcher.ProcessId)) {
                $pidSet[[int]$child.ProcessId] = $true
                $processes += $child
            }
        }
    }

    if ($status.listener_pid -gt 0 -and -not $pidSet.ContainsKey([int]$status.listener_pid)) {
        $listenerProcess = Get-CimProcessSafe -ProcessIdValue ([int]$status.listener_pid)
        if ($listenerProcess -and (Test-CtgDashboardProcess -Process $listenerProcess)) {
            $processes += $listenerProcess
        }
    }

    $rows = foreach ($process in $processes | Sort-Object ProcessId -Unique) {
        [pscustomobject][ordered]@{
            pid = [int]$process.ProcessId
            parent_pid = [int]$process.ParentProcessId
            name = [string]$process.Name
            executable = [string]$process.ExecutablePath
            command_line = [string]$process.CommandLine
            creation_date = Format-CimDate -Value $process.CreationDate
            role = if ([int]$process.ProcessId -eq $status.task_launcher_pid) { "task_launcher" } elseif ([int]$process.ProcessId -eq $status.launcher_pid) { "launcher" } elseif ([int]$process.ProcessId -eq $status.listener_pid) { "listener" } else { "child" }
        }
    }

    [pscustomobject][ordered]@{
        dashboard = $status
        processes = @($rows)
    }
}

function Stop-Dashboard {
    Write-ControllerLog "Stop requested."
    $task = Get-ScheduledTask -TaskName $DashboardTaskName -ErrorAction SilentlyContinue
    if ($task -and $task.State -eq "Running") {
        Stop-ScheduledTask -TaskName $DashboardTaskName -ErrorAction SilentlyContinue
        Start-Sleep -Seconds 2
    }

    $tree = Get-CtgProcessTree
    $processes = @($tree.processes) | Sort-Object @{Expression = "role"; Descending = $false}, pid -Descending
    foreach ($process in $processes) {
        $pidValue = [int]$process.pid
        if ($pidValue -gt 0 -and (Test-ProcessAlive -ProcessIdValue $pidValue)) {
            $cimProcess = Get-CimProcessSafe -ProcessIdValue $pidValue
            $isOwnedChild = ($process.role -eq "child")
            $isCtgProcess = Test-CtgDashboardProcess -Process $cimProcess
            if ($cimProcess -and ($isCtgProcess -or $isOwnedChild)) {
                Write-ControllerLog "Stopping CTG dashboard $($process.role) PID $pidValue."
                Stop-Process -Id $pidValue -Force -ErrorAction SilentlyContinue
            }
        }
    }

    Start-Sleep -Seconds 1
    Remove-Item -LiteralPath $PidFile -Force -ErrorAction SilentlyContinue
    Write-State -Status "stopped" -Message "Dashboard stopped."
    return (Get-DashboardStatusObject)
}

function Start-Dashboard {
    Write-ControllerLog "Start requested."
    $task = Get-ScheduledTask -TaskName $DashboardTaskName -ErrorAction SilentlyContinue
    if (-not $task) {
        Install-DashboardTask | Out-Null
    }
    Start-ScheduledTask -TaskName $DashboardTaskName
    $status = Wait-Healthy -Seconds $HealthWaitSeconds
    Write-State -Status $status.status -LauncherPid $status.launcher_pid -ListenerPid $status.listener_pid -Message "Dashboard start completed with health $($status.health)."
    return $status
}

function Invoke-DashboardRun {
    if (-not (Test-Path -LiteralPath $Python)) {
        throw "Production Python environment not found: $Python"
    }
    $config = Get-RuntimeConfig
    $hostAddress = [string]$config.dashboard_host
    $portValue = [int]$config.dashboard_port
    Rotate-LogIfNeeded -Path $DashboardOutLog
    Rotate-LogIfNeeded -Path $DashboardErrLog
    Write-ControllerLog "Dashboard task launcher starting host=$hostAddress port=$portValue python=$Python."

    Push-Location $ProjectRoot
    try {
        $arguments = @("-m", "app", "dashboard", "--host", $hostAddress, "--port", $portValue)
        $process = Start-Process -FilePath $Python `
            -ArgumentList $arguments `
            -WorkingDirectory $ProjectRoot `
            -RedirectStandardOutput $DashboardOutLog `
            -RedirectStandardError $DashboardErrLog `
            -PassThru `
            -WindowStyle Hidden
        Set-Content -LiteralPath $PidFile -Value $process.Id -Encoding ASCII
        Write-State -Status "starting" -LauncherPid $process.Id -Message "Dashboard launcher started."
        $status = Wait-Healthy -Seconds $HealthWaitSeconds
        Write-State -Status $status.status -LauncherPid $process.Id -ListenerPid $status.listener_pid -Message "Dashboard listener health is $($status.health)."
        Wait-Process -Id $process.Id
        $exitCode = $process.ExitCode
        Write-ControllerLog "Dashboard launcher PID $($process.Id) exited with code $exitCode."
        Write-State -Status "exited" -LauncherPid $process.Id -Message "Dashboard launcher exited with code $exitCode."
        exit $exitCode
    } finally {
        Pop-Location
    }
}

function Invoke-ScannerRun {
    if (-not (Test-Path -LiteralPath $Python)) {
        throw "Production Python environment not found: $Python"
    }
    Rotate-LogIfNeeded -Path $ScannerOutLog
    Rotate-LogIfNeeded -Path $ScannerErrLog
    $scanArgs = @("-m", "app", "scan")
    if ($RemainingArgs) {
        $scanArgs += $RemainingArgs
    }

    Write-ControllerLog "Scanner task starting with production Python: $Python"
    Push-Location $ProjectRoot
    try {
        $process = Start-Process -FilePath $Python `
            -ArgumentList $scanArgs `
            -WorkingDirectory $ProjectRoot `
            -RedirectStandardOutput $ScannerOutLog `
            -RedirectStandardError $ScannerErrLog `
            -PassThru `
            -Wait `
            -WindowStyle Hidden
        Write-ControllerLog "Scanner task exited with code $($process.ExitCode)."
        exit $process.ExitCode
    } finally {
        Pop-Location
    }
}

function Install-DashboardTask {
    $existing = Get-ScheduledTask -TaskName $DashboardTaskName -ErrorAction SilentlyContinue
    if ($existing) {
        Unregister-ScheduledTask -TaskName $DashboardTaskName -Confirm:$false
    }

    $arguments = @(
        "-NoProfile",
        "-ExecutionPolicy", "Bypass",
        "-WindowStyle", "Hidden",
        "-File", "`"$RuntimeScript`"",
        "run",
        "-ProjectRoot", "`"$ProjectRoot`""
    ) -join " "
    $action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument $arguments -WorkingDirectory $ProjectRoot
    $settings = New-ScheduledTaskSettingsSet `
        -AllowStartIfOnBatteries `
        -DontStopIfGoingOnBatteries `
        -StartWhenAvailable `
        -MultipleInstances IgnoreNew `
        -RestartCount 3 `
        -RestartInterval (New-TimeSpan -Minutes 1) `
        -ExecutionTimeLimit (New-TimeSpan -Seconds 0) `
        -Hidden

    $registeredAs = ""
    try {
        $trigger = New-ScheduledTaskTrigger -AtStartup
        $principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount -RunLevel Highest
        Register-ScheduledTask `
            -TaskName $DashboardTaskName `
            -Action $action `
            -Trigger $trigger `
            -Settings $settings `
            -Principal $principal `
            -Description "Computer_TG Opportunity Intelligence dashboard runtime. Binding is controlled by config\runtime.json." | Out-Null
        $registeredAs = "SYSTEM AtStartup"
    } catch {
        $user = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
        $trigger = New-ScheduledTaskTrigger -AtLogOn -User $user
        $principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
        Register-ScheduledTask `
            -TaskName $DashboardTaskName `
            -Action $action `
            -Trigger $trigger `
            -Settings $settings `
            -Principal $principal `
            -Description "Computer_TG Opportunity Intelligence dashboard runtime. Binding is controlled by config\runtime.json." | Out-Null
        $registeredAs = "CurrentUser AtLogOn fallback"
    }

    Write-ControllerLog "Installed dashboard scheduled task as $registeredAs."
    [pscustomobject][ordered]@{
        task_name = $DashboardTaskName
        registered_as = $registeredAs
        action = "powershell.exe $arguments"
        working_directory = $ProjectRoot
        python = $Python
    }
}

function Install-ScannerTask {
    $config = Get-RuntimeConfig
    $existing = Get-ScheduledTask -TaskName $ScannerTaskName -ErrorAction SilentlyContinue
    if ($existing) {
        Unregister-ScheduledTask -TaskName $ScannerTaskName -Confirm:$false
    }

    $arguments = @(
        "-NoProfile",
        "-ExecutionPolicy", "Bypass",
        "-WindowStyle", "Hidden",
        "-File", "`"$RuntimeScript`"",
        "scan-run",
        "-ProjectRoot", "`"$ProjectRoot`""
    ) -join " "
    $action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument $arguments -WorkingDirectory $ProjectRoot
    $trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At 12:00am
    $settings = New-ScheduledTaskSettingsSet `
        -AllowStartIfOnBatteries `
        -DontStopIfGoingOnBatteries `
        -StartWhenAvailable `
        -MultipleInstances IgnoreNew `
        -ExecutionTimeLimit (New-TimeSpan -Hours ([int]$config.scanner_timeout_hours))

    Register-ScheduledTask `
        -TaskName $ScannerTaskName `
        -Action $action `
        -Trigger $trigger `
        -Settings $settings `
        -Description "Weekly Computer_TG Opportunity Intelligence production scan. Email behavior comes from .env." | Out-Null

    Write-ControllerLog "Installed scanner scheduled task for Sunday 12:00 AM local time."
    [pscustomobject][ordered]@{
        task_name = $ScannerTaskName
        schedule = "Sunday 12:00 AM local"
        start_when_available = $true
        multiple_instances = "IgnoreNew"
        execution_time_limit = "PT4H"
        action = "powershell.exe $arguments"
        working_directory = $ProjectRoot
        python = $Python
        stdout_log = $ScannerOutLog
        stderr_log = $ScannerErrLog
    }
}

function Get-TaskSummary {
    param([string]$Name)
    $task = Get-ScheduledTask -TaskName $Name -ErrorAction SilentlyContinue
    if (-not $task) {
        return [pscustomobject][ordered]@{ task_name = $Name; state = "Missing" }
    }
    $info = Get-ScheduledTaskInfo -TaskName $Name -ErrorAction SilentlyContinue
    [pscustomobject][ordered]@{
        task_name = $Name
        state = $task.State.ToString()
        actions = @($task.Actions | ForEach-Object {
            [pscustomobject][ordered]@{
                execute = $_.Execute
                arguments = $_.Arguments
                working_directory = $_.WorkingDirectory
            }
        })
        triggers = @($task.Triggers | ForEach-Object {
            [pscustomobject][ordered]@{
                type = $_.CimClass.CimClassName
                start_boundary = $_.StartBoundary
                enabled = $_.Enabled
                days_of_week = if ($_.PSObject.Properties.Name -contains "DaysOfWeek") { $_.DaysOfWeek } else { "" }
            }
        })
        settings = [pscustomobject][ordered]@{
            start_when_available = $task.Settings.StartWhenAvailable
            multiple_instances = $task.Settings.MultipleInstances.ToString()
            execution_time_limit = $task.Settings.ExecutionTimeLimit
        }
        last_run_time = if ($info) { $info.LastRunTime } else { $null }
        last_task_result = if ($info) { $info.LastTaskResult } else { $null }
        next_run_time = if ($info) { $info.NextRunTime } else { $null }
    }
}

function Show-ScheduleStatus {
    [pscustomobject][ordered]@{
        dashboard_task = Get-TaskSummary -Name $DashboardTaskName
        scanner_task = Get-TaskSummary -Name $ScannerTaskName
        production_python = $Python
        project_root = $ProjectRoot
        dashboard = Get-DashboardStatusObject
    } | ConvertTo-Json -Depth 8
}

function Get-PrivateIPv4Addresses {
    $items = Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
        Where-Object {
            $_.InterfaceOperationalStatus -eq "Up" -and
            $_.IPAddress -notmatch "^169\.254\." -and
            ($_.IPAddress -match "^10\." -or $_.IPAddress -match "^172\.(1[6-9]|2[0-9]|3[0-1])\." -or $_.IPAddress -match "^192\.168\.")
        }
    return @($items | Select-Object -ExpandProperty IPAddress -Unique)
}

function Get-DashboardAuthEnabled {
    $envFile = Join-Path $ProjectRoot ".env"
    if (-not (Test-Path -LiteralPath $envFile)) {
        return $false
    }
    $line = Get-Content -LiteralPath $envFile | Where-Object { $_ -match "^\s*DASHBOARD_AUTH_ENABLED\s*=" } | Select-Object -First 1
    if (-not $line) {
        return $false
    }
    $value = ($line -split "=", 2)[1].Trim().Trim('"').Trim("'")
    return $value -match "^(1|true|yes|on)$"
}

function Get-FirewallStatus {
    $rule = Get-NetFirewallRule -DisplayName $FirewallRuleName -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $rule) {
        return [pscustomobject][ordered]@{ exists = $false; enabled = $false; display_name = $FirewallRuleName }
    }
    $portFilter = $rule | Get-NetFirewallPortFilter -ErrorAction SilentlyContinue
    $addressFilter = $rule | Get-NetFirewallAddressFilter -ErrorAction SilentlyContinue
    [pscustomobject][ordered]@{
        exists = $true
        enabled = ($rule.Enabled -eq "True")
        display_name = $rule.DisplayName
        profile = $rule.Profile.ToString()
        direction = $rule.Direction.ToString()
        action = $rule.Action.ToString()
        protocol = if ($portFilter) { $portFilter.Protocol } else { "" }
        local_port = if ($portFilter) { $portFilter.LocalPort } else { "" }
        remote_address = if ($addressFilter) { $addressFilter.RemoteAddress } else { "" }
    }
}

function Ensure-LanFirewallRule {
    $existing = Get-NetFirewallRule -DisplayName $FirewallRuleName -ErrorAction SilentlyContinue
    if ($existing) {
        $existing | Remove-NetFirewallRule
    }
    New-NetFirewallRule `
        -DisplayName $FirewallRuleName `
        -Direction Inbound `
        -Action Allow `
        -Protocol TCP `
        -LocalPort $Port `
        -Profile Private `
        -RemoteAddress LocalSubnet `
        -Description "Computer_TG Opportunity Intelligence dashboard LAN access on private local subnet only." | Out-Null
}

function Disable-LanFirewallRule {
    $existing = Get-NetFirewallRule -DisplayName $FirewallRuleName -ErrorAction SilentlyContinue
    if ($existing) {
        $existing | Disable-NetFirewallRule | Out-Null
    }
}

function Show-LanStatus {
    $config = Get-RuntimeConfig
    $privateAddresses = Get-PrivateIPv4Addresses
    [pscustomobject][ordered]@{
        mode = if ($config.dashboard_host -eq "0.0.0.0") { "lan" } else { "local-only" }
        dashboard_host = $config.dashboard_host
        dashboard_port = [int]$config.dashboard_port
        auth_enabled = Get-DashboardAuthEnabled
        firewall = Get-FirewallStatus
        private_ipv4 = @($privateAddresses)
        lan_urls = @($privateAddresses | ForEach-Object { "http://${_}:$($config.dashboard_port)" })
        dashboard = Get-DashboardStatusObject
    } | ConvertTo-Json -Depth 8
}

function Enable-Lan {
    $config = Get-RuntimeConfig
    $previousHost = [string]$config.dashboard_host
    $previousLan = [bool]$config.lan_enabled
    $config.dashboard_host = "0.0.0.0"
    $config.dashboard_port = $Port
    $config.lan_enabled = $true
    Save-RuntimeConfig -Config $config

    if (-not (Get-DashboardAuthEnabled)) {
        Write-Warning "Dashboard authentication is disabled. LAN mode exposes the dashboard to the private local subnet."
        Write-ControllerLog "LAN enable warning: dashboard authentication is disabled."
    }

    try {
        Ensure-LanFirewallRule
    } catch {
        $config.dashboard_host = $previousHost
        $config.lan_enabled = $previousLan
        Save-RuntimeConfig -Config $config
        Write-ControllerLog "LAN enable failed while configuring firewall. Restored previous bind mode. Error: $($_.Exception.Message)"
        throw
    }
    Write-ControllerLog "LAN mode enabled with Private profile firewall rule restricted to LocalSubnet."
    Stop-Dashboard | Out-Null
    $status = Start-Dashboard
    Show-LanStatus
    if ($status.health -ne "ok") {
        exit 1
    }
}

function Disable-Lan {
    $config = Get-RuntimeConfig
    $config.dashboard_host = "127.0.0.1"
    $config.dashboard_port = $Port
    $config.lan_enabled = $false
    Save-RuntimeConfig -Config $config
    try {
        Disable-LanFirewallRule
    } catch {
        Write-ControllerLog "LAN firewall disable failed: $($_.Exception.Message)"
        Write-Warning "LAN firewall rule could not be disabled: $($_.Exception.Message)"
    }
    Write-ControllerLog "LAN mode disabled. Dashboard binding returned to 127.0.0.1."
    Stop-Dashboard | Out-Null
    $status = Start-Dashboard
    Show-LanStatus
    if ($status.health -ne "ok") {
        exit 1
    }
}

function Show-Logs {
    $paths = @($RuntimeLog, $DashboardOutLog, $DashboardErrLog, $ScannerOutLog, $ScannerErrLog)
    if (Test-Path -LiteralPath $LegacyRuntimeLog) {
        $paths += $LegacyRuntimeLog
    }
    foreach ($path in $paths) {
        Write-Output ""
        Write-Output "=== $path ==="
        if (Test-Path -LiteralPath $path) {
            Get-Content -LiteralPath $path -Tail $Tail
        } else {
            Write-Output "(missing)"
        }
    }
    if ($Follow) {
        Get-Content -LiteralPath $paths -Tail 0 -Wait
    }
}

function Show-Help {
    @"
Computer_TG Opportunity Intelligence runtime controller

Usage:
  powershell -NoProfile -ExecutionPolicy Bypass -File scripts\ctg-runtime.ps1 <command>

Commands:
  start                   Start the dashboard scheduled task.
  stop                    Stop only CTG-owned dashboard processes.
  restart                 Restart the dashboard.
  status                  Show dashboard status, interpreter, binding, and listener PID.
  health                  Return the dashboard /healthz response state.
  logs                    Show runtime, dashboard, and scanner logs.
  schedule                Install or repair the weekly scanner task.
  schedule-status         Show dashboard and scanner task configuration.
  install-dashboard-task  Install or repair the dashboard task.
  install-scanner-task    Install or repair the Sunday 12:00 AM scanner task.
  test-background         Verify task-managed dashboard runtime health.
  process-tree            Show CTG-owned dashboard launcher/child/listener process details.
  lan-status              Show LAN mode, firewall, and private URL status.
  lan-enable              Bind dashboard to 0.0.0.0 and create Private LocalSubnet firewall rule.
  lan-disable             Return dashboard to 127.0.0.1 and disable the LAN firewall rule.
  run                     Internal dashboard task launcher.
  scan-run                Internal scanner task launcher.

Production Python:
  $Python
"@
}

function Invoke-TestBackground {
    $status = Get-DashboardStatusObject
    $tree = Get-CtgProcessTree
    $currentPid = $PID
    $ok = (
        $status.health -eq "ok" -and
        $status.task_state -eq "Running" -and
        $status.launcher_pid -gt 0 -and
        $status.listener_pid -gt 0 -and
        $status.launcher_pid -ne $currentPid -and
        $status.listener_pid -ne $currentPid
    )
    [pscustomobject][ordered]@{
        ok = $ok
        current_controller_pid = $currentPid
        dashboard = $status
        process_tree = $tree.processes
    } | ConvertTo-Json -Depth 8
    if (-not $ok) {
        exit 1
    }
}

switch ($Command) {
    "help" {
        Show-Help
    }
    "start" {
        Start-Dashboard | ConvertTo-Json -Depth 5
    }
    "stop" {
        Stop-Dashboard | ConvertTo-Json -Depth 5
    }
    "restart" {
        Stop-Dashboard | Out-Null
        Start-Dashboard | ConvertTo-Json -Depth 5
    }
    "status" {
        Get-DashboardStatusObject | ConvertTo-Json -Depth 5
    }
    "health" {
        Test-Health | ConvertTo-Json -Depth 5
    }
    "logs" {
        Show-Logs
    }
    "schedule" {
        Install-ScannerTask | ConvertTo-Json -Depth 5
    }
    "schedule-status" {
        Show-ScheduleStatus
    }
    "install-dashboard-task" {
        Install-DashboardTask | ConvertTo-Json -Depth 5
    }
    "install-scanner-task" {
        Install-ScannerTask | ConvertTo-Json -Depth 5
    }
    "test-background" {
        Invoke-TestBackground
    }
    "process-tree" {
        Get-CtgProcessTree | ConvertTo-Json -Depth 8
    }
    "lan-status" {
        Show-LanStatus
    }
    "lan-enable" {
        Enable-Lan
    }
    "lan-disable" {
        Disable-Lan
    }
    "run" {
        Invoke-DashboardRun
    }
    "scan-run" {
        Invoke-ScannerRun
    }
}
