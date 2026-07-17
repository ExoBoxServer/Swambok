# LAN Access v1.1.2

## Default Mode

The production dashboard remains local-only by default:

```text
127.0.0.1:8088
```

Runtime config:

```text
P:\docker\ctg_scanner\config\runtime.json
```

Default values:

```json
{
  "dashboard_host": "127.0.0.1",
  "dashboard_port": 8088,
  "lan_enabled": false
}
```

## Commands

Check LAN state:

```powershell
P:\docker\ctg_scanner\scripts\ctg-runtime.ps1 lan-status
```

Enable LAN mode:

```powershell
P:\docker\ctg_scanner\scripts\ctg-runtime.ps1 lan-enable
```

Disable LAN mode:

```powershell
P:\docker\ctg_scanner\scripts\ctg-runtime.ps1 lan-disable
```

## Firewall Rule

LAN mode requests this exact firewall rule:

```text
Computer_TG Opportunity Intelligence LAN
```

Rule settings:

- Direction: inbound
- Action: allow
- Protocol: TCP
- Local port: 8088
- Profile: Private
- Remote address: LocalSubnet

No Public-profile rule, router forwarding, or internet exposure is configured.

## Authentication Warning

If `DASHBOARD_AUTH_ENABLED=false`, `lan-enable` emits a warning before attempting LAN exposure.

The current production `.env` has dashboard authentication disabled, so LAN mode should only be enabled intentionally on a trusted private subnet.

## Validation Result

During v1.1.2 validation, `lan-enable` was attempted and Windows denied firewall-rule creation:

```text
New-NetFirewallRule : Access is denied.
```

The runtime controller restored the previous local-only config after the firewall failure.

`lan-disable` was then executed successfully and left the service in this final state:

- mode: local-only
- bind: `127.0.0.1:8088`
- listener: `127.0.0.1:8088`
- firewall rule: not present
- dashboard health: `ok`

To validate LAN exposure later, rerun `lan-enable` from an elevated PowerShell session, verify the Private LocalSubnet firewall rule, then run `lan-disable` unless LAN access is still required.
