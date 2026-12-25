<#
.SYNOPSIS
    Apothem — PowerShell subcommand router (paired with scripts/apothem POSIX sibling).

.DESCRIPTION
    Dispatches `apothem <subcommand>` to the matching PowerShell script
    in the release-archive root first, then falls back to scripts/installer/
    inside a source checkout. Two metadata subcommands are served inline:
    --help and --version.

.NOTES
    Cross-shell parity: scripts/apothem (POSIX bash) and scripts/apothem.cmd
    (CMD wrapper) are the parallel siblings.
#>

#Requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if ($PSScriptRoot) {
    $Script:ScriptDir = $PSScriptRoot
} elseif ($PSCommandPath) {
    $Script:ScriptDir = Split-Path -Path $PSCommandPath -Parent
} else {
    $Script:ScriptDir = Split-Path -Path $MyInvocation.MyCommand.Definition -Parent
}
$Script:RepoRoot  = Split-Path -Path $Script:ScriptDir -Parent
$Script:PyProject = Join-Path -Path $Script:RepoRoot -ChildPath 'pyproject.toml'

# Print the usage text.
function Show-Usage {
    @'
Usage: apothem <subcommand> [options]

Subcommands:
  install       Install Apothem, or install it again
  update        Check for a newer version; add --apply to install it
  uninstall     Uninstall Apothem; it asks first and keeps a backup
  --help        Show this help
  --version     Show the installed version

Documentation: https://apothem.ahmedgad.com
Source: https://github.com/ahmed-g-gad/apothem
'@
}

# Print "apothem <version>" from pyproject.toml; exit 2 when it has none.
function Get-ProjectVersion {
    if (-not (Test-Path -LiteralPath $Script:PyProject)) {
        Write-Error -Message "apothem: cannot read $($Script:PyProject). Download the Apothem release again: https://github.com/ahmed-g-gad/apothem/releases" -Category ResourceUnavailable
        exit 2
    }
    $line = Select-String -LiteralPath $Script:PyProject -Pattern '^version\s*=\s*"([^"]+)"' | Select-Object -First 1
    if ($null -eq $line) {
        Write-Error -Message "apothem: $($Script:PyProject) names no version. Download the Apothem release again: https://github.com/ahmed-g-gad/apothem/releases" -Category ObjectNotFound
        exit 2
    }
    $version = $line.Matches[0].Groups[1].Value
    Write-Output "apothem $version"
}

# Run one installer script from the repository root or scripts/installer, with
# the arguments passed on; exit 2 when it is missing.
function Invoke-Subscript {
    param(
        [Parameter(Mandatory=$true)][string]$ScriptName,
        [Parameter(ValueFromRemainingArguments=$true)][string[]]$Forwarded
    )
    $target = Join-Path -Path $Script:RepoRoot -ChildPath $ScriptName
    if (-not (Test-Path -LiteralPath $target)) {
        $target = Join-Path -Path $Script:RepoRoot -ChildPath (Join-Path -Path 'scripts/installer' -ChildPath $ScriptName)
    }
    if (-not (Test-Path -LiteralPath $target)) {
        Write-Error -Message "apothem: $ScriptName is missing at $target. Download the Apothem release again: https://github.com/ahmed-g-gad/apothem/releases" -Category ObjectNotFound
        exit 2
    }
    $argsToPass = @()
    if ($null -ne $Forwarded) { $argsToPass = $Forwarded }
    & $target @argsToPass
    exit $LASTEXITCODE
}

# Route the first argument to its script or to the usage text.
function Invoke-Main {
    param([string[]]$Argv)
    if ($null -eq $Argv -or $Argv.Count -eq 0) {
        Show-Usage
        return
    }
    $sub = $Argv[0]
    $rest = @()
    if ($Argv.Count -gt 1) { $rest = $Argv[1..($Argv.Count - 1)] }
    switch ($sub) {
        'install'   { Invoke-Subscript -ScriptName 'install.ps1'   @rest }
        'update'    { Invoke-Subscript -ScriptName 'update.ps1'    @rest }
        'uninstall' { Invoke-Subscript -ScriptName 'uninstall.ps1' @rest }
        '-h'        { Show-Usage }
        '--help'    { Show-Usage }
        'help'      { Show-Usage }
        '-V'        { Get-ProjectVersion }
        '--version' { Get-ProjectVersion }
        default {
            [Console]::Error.WriteLine("apothem: unknown subcommand '$sub'`n")
            [Console]::Error.WriteLine((Show-Usage))
            exit 64
        }
    }
}

Invoke-Main -Argv $args
