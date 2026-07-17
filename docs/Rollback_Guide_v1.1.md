# Rollback Guide v1.1

## Rollback Package

Rollback package created before v1.1 code edits:

```text
P:\docker\backups\ctg_scanner\20260717_141104-alignment-v1.1
```

Contents include:

- source tree snapshot
- protected `.env` copy and `.env.masked`
- production database copy
- scheduled task XML exports
- deployment manifest
- checksums
- rollback instructions

## Rollback Scope

Use this package to return the production tree to the pre-v1.1 alignment/runtime state.

Do not restore into `Q:`. The v1.1 repair pass is production-only and `Q:\ctg_scanner` is intentionally
not recreated.

## Suggested Rollback Steps

1. Stop the dashboard runtime:

   ```powershell
   P:\docker\ctg_scanner\scripts\ctg-runtime.ps1 stop
   ```

2. Preserve the current v1.1 tree if additional forensic comparison is needed.

3. Restore source/config/database from:

   ```text
   P:\docker\backups\ctg_scanner\20260717_141104-alignment-v1.1
   ```

4. Re-register scheduled tasks from the exported XML files in the rollback package if necessary.

5. Start the restored dashboard and verify:

   ```powershell
   P:\docker\ctg_scanner\scripts\ctg-runtime.ps1 start
   P:\docker\ctg_scanner\scripts\ctg-runtime.ps1 health
   ```

## Notes

- SAM endpoint transport was not redesigned in v1.1.
- Email configuration was not changed except for sending the controlled validation digest.
- Weekly scan scheduling was not promoted or moved.
- No public dashboard exposure was added.
