# Rollback Guide v1.1.2

## Rollback Package

Pre-change package:

```text
P:\docker\backups\ctg_scanner\20260717_155102-v1.1.2-pre
```

Use this package to return production to the state before the v1.1.2 runtime operations pass.

## Before Rolling Back

Confirm the target is production:

```text
P:\docker\ctg_scanner
```

Do not restore into `Q:` for this rollback.

## Suggested Steps

1. Stop the dashboard runtime:

   ```powershell
   P:\docker\ctg_scanner\scripts\ctg-runtime.ps1 stop
   ```

2. Preserve the current v1.1.2 tree if further comparison is needed.

3. Restore source files from:

   ```text
   P:\docker\backups\ctg_scanner\20260717_155102-v1.1.2-pre\source_tree
   ```

4. Restore configuration from the backup package. Use the masked copy only for review; do not replace `.env` with `.env.masked`.

5. Restore scheduled tasks from the backup package if needed:

   ```text
   P:\docker\backups\ctg_scanner\20260717_155102-v1.1.2-pre\tasks
   ```

6. If a LAN firewall rule exists and rollback should be local-only, disable or remove:

   ```text
   Computer_TG Opportunity Intelligence LAN
   ```

7. Start the restored dashboard:

   ```powershell
   P:\docker\ctg_scanner\scripts\ctg-runtime.ps1 start
   P:\docker\ctg_scanner\scripts\ctg-runtime.ps1 health
   ```

## Rollback Verification

Verify:

- dashboard health is `ok`
- listener is `127.0.0.1:8088`
- scanner task remains separate from dashboard task
- weekly scanner schedule matches the restored task definition
- no unexpected firewall rule exposes port `8088`

## Notes

v1.1.2 changed runtime operations and scheduling controls only. It did not alter the SAM.gov request baseline, v1.1.1 `ncode` correction, scoring model, report filtering behavior, or email configuration.
