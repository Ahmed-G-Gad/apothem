<#
.SYNOPSIS
    The Apothem command-line launcher for PowerShell.

.DESCRIPTION
    Runs `apothem <subcommand>` through the matching script (install.ps1,
    update.ps1, uninstall.ps1): the one in the root of a release archive, else
    the one in scripts/installer/ of a source checkout. Answers --help and
    --version itself.

    Exit codes: the script's own code; 0 for --help, --version and no
    subcommand; 64 for an unknown subcommand. A missing file of the release, or
    a pyproject.toml that names no version, ends the run with an error.

.NOTES
    Siblings: scripts/apothem (bash) and scripts/apothem.cmd (the wrapper that
    starts this script from cmd.exe).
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

# Show-Usage - print the help text.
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

# Get-ProjectVersion - print "apothem <version>" from pyproject.toml; stop with an
# error when the file is missing or names no version.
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

# Invoke-Subscript SCRIPTNAME ARGS - run SCRIPTNAME with ARGS and exit with its code.
# SCRIPTNAME comes from the release root, else from scripts/installer; stop with an
# error when neither holds it.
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

# Invoke-Main ARGV - route the first argument to its script, or to the help text.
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
