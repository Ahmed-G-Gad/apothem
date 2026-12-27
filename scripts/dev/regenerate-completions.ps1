# Purpose: Write the committed shell completion scripts again (the PowerShell
#          counterpart of regenerate-completions.sh). Run it after a change to the
#          command line; when it changes no file, they are current.
# Contract: Writes src/apothem/cli/completions/apothem.{bash,zsh,fish,ps1}, and
#           replaces each file only when its generator succeeded and printed
#           something. Throws at the first one that did not.
# Usage:   pwsh -NoProfile -File scripts/dev/regenerate-completions.ps1
# Environment: APOTHEM_PYTHON, the interpreter to use (default python); it must
#          provide click and rich.

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
$Root = (Resolve-Path "$PSScriptRoot\..\..").Path
$Out = Join-Path $Root "src\apothem\cli\completions"
New-Item -ItemType Directory -Force -Path $Out | Out-Null

# The committed files are ASCII with LF line endings and no byte order mark. In
# Windows PowerShell `>` writes UTF-16 with a byte order mark and CRLF, so the
# output is captured and written as UTF-8 without one, with LF.
#
# Each file is the output of `apothem completion <shell>`, which fixes the program
# name `apothem` and the variable _APOTHEM_COMPLETE, so the text does not depend
# on how the interpreter was started. Click's own `<shell>_source` protocol
# takes the program name from the invocation, and `python -m apothem` would give
# functions bound to that command.
#
# The command always runs from this checkout: src/ goes first on PYTHONPATH, and
# nothing is looked up on PATH. An `apothem` found there is usually the shim an
# installer wrote, which runs the installed release, so the files would describe
# that release and not the tree being committed. APOTHEM_PYTHON names another
# interpreter, as it does for the npm shim.
#
# PYTHONPATH is put back at the end, because a change to $env: outlives the script
# in the calling session.
$Python = if ($env:APOTHEM_PYTHON) { $env:APOTHEM_PYTHON } else { "python" }
$Utf8NoBom = New-Object System.Text.UTF8Encoding($false)
$Extensions = [ordered]@{ bash = "bash"; zsh = "zsh"; fish = "fish"; powershell = "ps1" }
$SavedPythonPath = $env:PYTHONPATH
$SrcDir = Join-Path $Root "src"
$env:PYTHONPATH = if ($SavedPythonPath) {
    $SrcDir + [System.IO.Path]::PathSeparator + $SavedPythonPath
} else {
    $SrcDir
}
try {
    foreach ($shell in $Extensions.Keys) {
        $name = "apothem.$($Extensions[$shell])"
        $target = Join-Path $Out $name
        $output = $null
        try {
            $output = & $Python -m apothem completion $shell
        } catch {
            throw "failed to regenerate $name ($Python could not run: $($_.Exception.Message); set APOTHEM_PYTHON to an interpreter that provides click and rich)"
        }
        if ($LASTEXITCODE -ne 0) {
            throw "failed to regenerate $name ($Python -m apothem completion $shell exited $LASTEXITCODE; set APOTHEM_PYTHON to an interpreter that provides click and rich)"
        }
        # A generator that exits 0 but prints nothing is refused before the
        # write: the empty file would pass as the current one.
        if (-not $output) {
            throw "$name generated empty; refusing to overwrite the golden"
        }
        [System.IO.File]::WriteAllText($target, (($output -join "`n") + "`n"), $Utf8NoBom)
        Write-Host "  + $name"
    }
} finally {
    $env:PYTHONPATH = $SavedPythonPath
}

Write-Host "Regeneration complete -> $Out"
