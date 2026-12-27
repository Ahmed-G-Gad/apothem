#Requires -Version 7.0
<#
.SYNOPSIS
    Sign every release asset in dist/release-assets/ with cosign, without a
    long-lived key.

.DESCRIPTION
    Fulcio issues a short-lived certificate for the signer's OIDC identity, and
    Rekor logs each signature. Writes one Sigstore bundle per asset,
    <asset>.cosign.bundle (the signature, the certificate and the log entry),
    and SHA256SUMS.cosign.bundle for the manifest: the names release.yml
    publishes. Stops when cosign or the folder is missing, or when a signature
    fails. Run it after build-release-assets.ps1; verify-provenance.ps1 checks
    the bundles.

.EXAMPLE
    pwsh -NoProfile -File scripts/release/sign-assets.ps1
#>

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$RepoRoot  = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..' '..')).Path
$AssetsDir = Join-Path $RepoRoot 'dist' 'release-assets'

if (-not (Get-Command -Name cosign -ErrorAction SilentlyContinue)) {
    throw 'sign-assets: cosign not installed; see https://docs.sigstore.dev/cosign/installation/'
}
if (-not (Test-Path -LiteralPath $AssetsDir)) {
    throw "sign-assets: $AssetsDir not found; run build-release-assets.ps1 first"
}

Push-Location $AssetsDir
try {
    # Older cosign versions sign without a key only when this is 1.
    $env:COSIGN_EXPERIMENTAL = '1'
    # SHA256SUMS is left out of this list because the block below signs it. Each
    # signature takes a new certificate and a new log entry, so signing the
    # manifest twice would overwrite its bundle and leave one entry in Rekor
    # unused.
    $assets = @(Get-ChildItem -LiteralPath $AssetsDir -File | Where-Object {
        $_.Name -notlike '*.cosign.bundle' -and $_.Name -notlike '*.sig' -and $_.Name -notlike '*.crt' -and
        $_.Name -ne 'SHA256SUMS'
    })

    foreach ($asset in $assets) {
        Write-Information "sign-assets: signing $($asset.Name)" -InformationAction Continue
        & cosign sign-blob --yes `
            --bundle "$($asset.Name).cosign.bundle" `
            $asset.Name
        if ($LASTEXITCODE -ne 0) { throw "cosign sign-blob failed on $($asset.Name)" }
    }

    $signed = $assets.Count
    if (Test-Path -LiteralPath 'SHA256SUMS') {
        Write-Information 'sign-assets: signing SHA256SUMS' -InformationAction Continue
        & cosign sign-blob --yes `
            --bundle 'SHA256SUMS.cosign.bundle' `
            'SHA256SUMS'
        if ($LASTEXITCODE -ne 0) { throw 'cosign sign-blob failed on SHA256SUMS' }
        $signed++
    }

    Write-Information "sign-assets: signed $signed artifacts" -InformationAction Continue
    Write-Information 'sign-assets: OK' -InformationAction Continue
} finally {
    Pop-Location
}
