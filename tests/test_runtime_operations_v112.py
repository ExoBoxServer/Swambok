from __future__ import annotations

import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RUNTIME = PROJECT_ROOT / "scripts" / "ctg-runtime.ps1"


def _runtime_text() -> str:
    return RUNTIME.read_text(encoding="utf-8")


def test_runtime_controller_exposes_operator_commands():
    text = _runtime_text()
    for command in [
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
        "scan-run",
    ]:
        assert f'"{command}"' in text


def test_runtime_config_defaults_to_local_only_lan_disabled():
    config = json.loads((PROJECT_ROOT / "config" / "runtime.json").read_text(encoding="utf-8-sig"))

    assert config["dashboard_host"] == "127.0.0.1"
    assert config["dashboard_port"] == 8088
    assert config["lan_enabled"] is False
    assert config["firewall_rule_name"] == "Computer_TG Opportunity Intelligence LAN"
    assert config["firewall_profile"] == "Private"
    assert config["firewall_remote_address"] == "LocalSubnet"


def test_dashboard_and_scanner_tasks_remain_separate_and_exactly_named():
    text = _runtime_text()

    assert '$DashboardTaskName = "Computer_TG Opportunity Intelligence Dashboard"' in text
    assert '$ScannerTaskName = "Computer_TG Opportunity Intelligence Weekly Scan"' in text
    assert "Install-DashboardTask" in text
    assert "Install-ScannerTask" in text
    assert "Unregister-ScheduledTask -TaskName $DashboardTaskName" in text
    assert "Unregister-ScheduledTask -TaskName $ScannerTaskName" in text
    assert "-TaskName *" not in text


def test_weekly_scanner_schedule_is_sunday_midnight_with_safe_settings():
    text = _runtime_text()

    assert "New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At 12:00am" in text
    assert "-StartWhenAvailable" in text
    assert "-MultipleInstances IgnoreNew" in text
    assert "-ExecutionTimeLimit (New-TimeSpan -Hours ([int]$config.scanner_timeout_hours))" in text
    assert "scanner_timeout_hours = 4" in text
    assert "WorkingDirectory $ProjectRoot" in text


def test_runtime_uses_project_venv_and_standard_log_names():
    text = _runtime_text()

    assert 'Join-Path $ProjectRoot "venv\\Scripts\\python.exe"' in text
    assert '$DashboardOutLog = Join-Path $LogsDir "dashboard.out.log"' in text
    assert '$DashboardErrLog = Join-Path $LogsDir "dashboard.err.log"' in text
    assert '$ScannerOutLog = Join-Path $LogsDir "scanner.out.log"' in text
    assert '$ScannerErrLog = Join-Path $LogsDir "scanner.err.log"' in text
    assert '$RuntimeLog = Join-Path $LogsDir "runtime-controller.log"' in text
    assert '@("-m", "app", "scan")' in text
    assert '@("-m", "app", "dashboard", "--host", $hostAddress, "--port", $portValue)' in text


def test_process_ownership_distinguishes_task_launcher_launcher_and_listener():
    text = _runtime_text()

    assert "task_launcher_pid" in text
    assert "launcher_pid" in text
    assert "listener_pid" in text
    assert "Get-TaskLauncherProcess" in text
    assert "Get-PreferredListener" in text
    assert "Test-CtgDashboardProcess" in text
    assert "Removed stale dashboard launcher PID" in text
    assert "Stop-Process -Id $pidValue -Force" in text
    assert "Get-CtgProcessTree" in text


def test_lan_mode_is_private_subnet_only_and_reversible():
    text = _runtime_text()

    assert '$FirewallRuleName = "Computer_TG Opportunity Intelligence LAN"' in text
    assert 'dashboard_host = "127.0.0.1"' in text
    assert '$config.dashboard_host = "0.0.0.0"' in text
    assert '$config.dashboard_host = "127.0.0.1"' in text
    assert "New-NetFirewallRule" in text
    assert "-Profile Private" in text
    assert "-RemoteAddress LocalSubnet" in text
    assert "Disable-NetFirewallRule" in text
    assert "Dashboard authentication is disabled" in text


def test_wrappers_delegate_to_runtime_controller():
    install_dashboard = (PROJECT_ROOT / "install-dashboard-task.ps1").read_text(encoding="utf-8")
    install_scanner = (PROJECT_ROOT / "install-task.ps1").read_text(encoding="utf-8")
    run_scan = (PROJECT_ROOT / "run-scan.cmd").read_text(encoding="utf-8")

    assert "install-dashboard-task" in install_dashboard
    assert "install-scanner-task" in install_scanner
    assert "scan-run" in run_scan
    assert "venv\\Scripts\\python.exe" not in run_scan


def test_dashboard_cli_no_longer_blocks_runtime_lan_bind():
    cli = (PROJECT_ROOT / "app" / "cli.py").read_text(encoding="utf-8")
    config = (PROJECT_ROOT / "app" / "config.py").read_text(encoding="utf-8")

    assert "Refusing to bind dashboard to 0.0.0.0" not in cli
    assert '{"127.0.0.1", "localhost", "0.0.0.0"}' in config
