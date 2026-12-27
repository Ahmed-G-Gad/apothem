@echo off
rem
rem Runs the install.ps1 beside this file, so it is for a checkout or an
rem extracted release archive only; it is not a network installer. To
rem install over the network, use the install.ps1 one-liner from the docs.
rem PowerShell is started by its full path: cmd.exe looks in the current
rem folder before PATH, so a bare `powershell` could run a powershell.exe or
rem powershell.bat placed there.
rem
rem POSIX->PowerShell flag translation: the documented POSIX installer flags
rem (--clean, --fresh, --dry-run, --yes, --allow-downgrade) are mapped to
rem install.ps1's PowerShell parameters so a CMD user gets the same flag UX
rem as the .sh / .ps1 siblings. Already-PowerShell-style tokens (-Clean,
rem -Yes, ...) and any other argument pass through verbatim, matching
rem install.ps1's own handling. %~dp0 is captured before the loop because
rem `shift` also rewrites %0.
setlocal
set "HERE=%~dp0"
if not exist "%HERE%install.ps1" (
    echo install.bat: install.ps1 is not beside this file; run it from a checkout or an extracted release archive. 1>&2
    exit /b 1
)
set "ARGS="
:parse
if "%~1"=="" goto run
set "TOKEN=%~1"
set "OUT=%1"
if /I "%TOKEN%"=="--clean"   set "OUT=-Clean"
if /I "%TOKEN%"=="--fresh"   set "OUT=-Fresh"
if /I "%TOKEN%"=="--dry-run" set "OUT=-DryRun"
if /I "%TOKEN%"=="--yes"     set "OUT=-Yes"
if /I "%TOKEN%"=="--allow-downgrade" set "OUT=-AllowDowngrade"
set "ARGS=%ARGS% %OUT%"
shift
goto parse
:run
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "%HERE%install.ps1"%ARGS%
exit /b %ERRORLEVEL%
