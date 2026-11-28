@echo off
rem SPDX-License-Identifier: MIT
rem update takes one flag, --allow-downgrade (update.ps1 reads it as
rem -AllowDowngrade), and is otherwise driven by environment overrides
rem (APOTHEM_REF, APOTHEM_HARNESS, APOTHEM_SOURCE, ...), mirroring update.sh.
rem %* passes through verbatim. PowerShell is started by its full path:
rem cmd.exe looks in the current folder before PATH.
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "%~dp0update.ps1" %*
