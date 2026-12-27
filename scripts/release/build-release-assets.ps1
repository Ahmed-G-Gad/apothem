#Requires -Version 7.0
<#
.SYNOPSIS
    Build every file a GitHub Release of Apothem attaches, for the version in
    pyproject.toml.

.DESCRIPTION
    Empties dist/release-assets/ first, so the folder holds one build only, then
    writes into it:
        apothem-v<VERSION>-darwin.tar.gz     runtime tarball
        apothem-v<VERSION>-linux.tar.gz      runtime tarball
        apothem-v<VERSION>-windows.zip       runtime zip
        apothem-<VERSION>.tar.gz             sdist (supply-chain evidence)
        apothem-<VERSION>-py3-none-any.whl   wheel (supply-chain evidence)
        sbom.cdx.json                        CycloneDX SBOM of the wheel and sdist
        install.ps1                          Windows installer, when
                                             dist/install/ holds one
        SHA256SUMS                           sha256 manifest of every file above

    The sdist and wheel are copied from dist/, and built there when it does not
    hold them. Signs nothing: sign-assets.ps1 does that next. Stops at the first
    build step that fails.

    Needs a Python 3.11 or newer named python, and uv or the build package when
    dist/ holds no sdist and wheel.

.EXAMPLE
    pwsh -NoProfile -File scripts/release/build-release-assets.ps1
#>

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$RepoRoot   = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..' '..')).Path
$DistDir    = Join-Path $RepoRoot 'dist'
$AssetsDir  = Join-Path $DistDir 'release-assets'
$Version    = (& python -c 'import pathlib, sys, tomllib; data = tomllib.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")); print(data["project"]["version"], end="")' (Join-Path $RepoRoot 'pyproject.toml')).Trim()
if ($LASTEXITCODE -ne 0) {
    throw 'build-release-assets: failed to read pyproject.toml project.version'
}

if ([string]::IsNullOrWhiteSpace($Version)) {
    throw 'build-release-assets: pyproject.toml project.version is empty'
}
Write-Information "build-release-assets: building asset matrix for v$Version" -InformationAction Continue

# A file left by an earlier build would be hashed and published with this one.
if (Test-Path -LiteralPath $AssetsDir) {
    Remove-Item -LiteralPath $AssetsDir -Recurse -Force
}
New-Item -ItemType Directory -Force -Path $AssetsDir | Out-Null

# One runtime archive per platform.
$tarballScript = Join-Path $RepoRoot 'scripts' 'build_release_tarball.py'
if (Test-Path -LiteralPath $tarballScript) {
    foreach ($platform in @('darwin', 'linux', 'windows')) {
        & python $tarballScript `
            --root $RepoRoot `
            --out-dir $AssetsDir `
            --name apothem `
            --version $Version `
            --platform $platform
        # $ErrorActionPreference does not stop on a native command's exit code.
        if ($LASTEXITCODE -ne 0) { throw "build-release-assets: archive build failed for $platform (exit $LASTEXITCODE)" }
    }
}

# The sdist and wheel, built here when dist/ does not hold them yet.
$sdist = @(Get-ChildItem -LiteralPath $DistDir -Filter 'apothem-*.tar.gz'           -File -ErrorAction SilentlyContinue)
$wheel = @(Get-ChildItem -LiteralPath $DistDir -Filter 'apothem-*-py3-none-any.whl' -File -ErrorAction SilentlyContinue)
if ($sdist.Count -eq 0 -or $wheel.Count -eq 0) {
    Write-Information "build-release-assets: sdist + wheel absent; building into $DistDir" -InformationAction Continue
    Push-Location $RepoRoot
    try {
        if (Get-Command -Name uv -ErrorAction SilentlyContinue) {
            & uv build --out-dir $DistDir
        } else {
            & python -m build --outdir $DistDir
        }
        if ($LASTEXITCODE -ne 0) { throw "build-release-assets: package build failed (exit $LASTEXITCODE)" }
    } finally {
        Pop-Location
    }
    $sdist = @(Get-ChildItem -LiteralPath $DistDir -Filter 'apothem-*.tar.gz'           -File)
    $wheel = @(Get-ChildItem -LiteralPath $DistDir -Filter 'apothem-*-py3-none-any.whl' -File)
}
$sdist | Copy-Item -Destination $AssetsDir
$wheel | Copy-Item -Destination $AssetsDir

# The SBOM reads the wheel and sdist copied above, so it comes after them.
$sbomScript = Join-Path $RepoRoot 'scripts' 'release' 'generate-sbom.ps1'
if (Test-Path -LiteralPath $sbomScript) {
    $sbomOut = Join-Path $AssetsDir 'sbom.cdx.json'
    & pwsh -NoProfile -File $sbomScript -OutputPath $sbomOut -DistDir $AssetsDir
    if ($LASTEXITCODE -ne 0) { throw "build-release-assets: SBOM generation failed (exit $LASTEXITCODE)" }
}

# The Windows installer, so the release page offers it as a download.
$installScript = Join-Path $RepoRoot 'dist' 'install' 'install.ps1'
if (Test-Path -LiteralPath $installScript) {
    Copy-Item -LiteralPath $installScript -Destination (Join-Path $AssetsDir 'install.ps1')
}

# The manifest comes last, because it covers every file above.
$manifestPath = Join-Path $AssetsDir 'SHA256SUMS'
$rows = Get-ChildItem -LiteralPath $AssetsDir -File | Where-Object { $_.Name -notlike 'SHA256SUMS*' } | ForEach-Object {
    $hash = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
    "$hash  $($_.Name)"
}
Set-Content -LiteralPath $manifestPath -Value $rows -Encoding utf8

Write-Information "build-release-assets: asset matrix emitted at $AssetsDir" -InformationAction Continue
Get-ChildItem -LiteralPath $AssetsDir | Format-Table Name, Length | Out-String | Write-Information -InformationAction Continue
Write-Information 'build-release-assets: OK (signing deferred to sign-assets.ps1)' -InformationAction Continue
