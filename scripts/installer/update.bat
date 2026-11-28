@echo off
rem SPDX-License-Identifier: MIT
rem update takes one flag, --allow-downgrade, which maps to update.ps1's
rem -AllowDowngrade as in update.sh; everything else comes from environment
rem overrides (APOTHEM_REF, APOTHEM_HARNESS, APOTHEM_SOURCE, ...). Other
rem arguments, -AllowDowngrade among them, pass through verbatim.
setlocal
set "HERE=%~dp0"
set "ARGS="
:parse
if "%~1"=="" goto run
set "OUT=%1"
if /I "%~1"=="--allow-downgrade" set "OUT=-AllowDowngrade"
set "ARGS=%ARGS% %OUT%"
shift
goto parse
:run
powershell -NoProfile -ExecutionPolicy Bypass -File "%HERE%update.ps1"%ARGS%
exit /b %ERRORLEVEL%
