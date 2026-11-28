@echo off
rem SPDX-License-Identifier: MIT
rem update takes one flag, --allow-downgrade, which maps to update.ps1's
rem -AllowDowngrade as in update.sh; everything else comes from environment
rem overrides (APOTHEM_REF, APOTHEM_HARNESS, APOTHEM_SOURCE, ...). Other
rem arguments, -AllowDowngrade among them, pass through to update.ps1, which
rem ignores all but -AllowDowngrade with a warning. The loop below is
rem install.bat's parse loop, so an argument that holds a cmd special
rem character (an ampersand, caret or percent sign) is read as install.bat
rem reads it. PowerShell is started by its full path: cmd.exe looks in the
rem current folder before PATH.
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
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "%HERE%update.ps1"%ARGS%
exit /b %ERRORLEVEL%
