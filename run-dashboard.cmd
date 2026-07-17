@echo off
setlocal
set "CTG_ROOT=P:\docker\ctg_scanner"
set "RUNTIME=%CTG_ROOT%\scripts\ctg-runtime.ps1"

if not exist "%RUNTIME%" (
  echo Missing CTG dashboard runtime controller: %RUNTIME%
  exit /b 1
)

cd /d "%CTG_ROOT%"
powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "%RUNTIME%" run
exit /b %ERRORLEVEL%
