# SPDX-License-Identifier: MIT

#Requires -Version 7.0
<#
.SYNOPSIS
    Verify a downloaded apothem GitHub Release asset set.

.DESCRIPTION
    Four verification layers, mirroring verify-provenance.sh:
        1. git verify-tag  the release tag carries a valid signature from the
                           maintainer key SECURITY.md publishes, and the
                           signed tag object names this release
        2. cosign          every signature bundle, against the exact certificate
                           identity of the release workflow at this tag, the
                           GitHub Actions OIDC issuer and, once layer 1 ran,
                           the signed tag's commit
                           (--certificate-github-workflow-sha)
        3. SHA256          the platform archives against the manifest
                           (SHA256SUMS), which cosign checked first
        4. slsa-verifier   the SLSA build provenance (provenance.intoto.jsonl)
                           for the wheel, the sdist and, when present,
                           apothem.vsix and the signed SBOM, bound to the
                           source repo and tag

    Name the release you meant to check with -Tag (or APOTHEM_RELEASE_TAG).
    Without it the tag is read from the wheel's file name, which only says
    what the files claim to be; -RequireAll needs it.

    Layer 1 fetches the tag alone from -GitRepo (default
    https://github.com/<repo>, or a local clone for an offline check) into a
    scratch repository, then runs git verify-tag. It needs git and gpg, with
    the maintainer public key in the keyring gpg reads. The workflow
    signature of layer 2 alone does not show that the maintainer released the
    commit: the release workflow signs the files for any tag that is pushed.

    Identity checks are case-sensitive and the certificates carry the owner as
    GitHub reports it, Ahmed-G-Gad, so the default repository uses that
    casing. The identity is exact, never a regular expression.

    Signature bundles are <asset>.cosign.bundle. Releases up to v1.1.0 named
    the platform-archive and SHA256SUMS bundles <asset>.sig; both are accepted.

    Layer 3 opens only the platform archives of this release
    (apothem-vX.Y.Z-darwin.tar.gz, -linux.tar.gz, -windows.zip); a SHA256SUMS
    line that names any other path fails the check.

    Throws on the first failure, naming the failing layer. A layer whose tool
    (git, cosign, slsa-verifier) or file (SHA256SUMS) is missing is skipped.
    Layer 1 is the exception once git is on PATH: it then fails, and does not
    skip, when gpg is missing or the -GitRepo remote cannot be reached, so for
    an offline check pass -GitRepo a local clone that holds the tag.
    The last line names the layers that ran and the ones skipped; only
    "chain OK (4 of 4 layers verified: ...)" means the release was verified.
    A partial check exits 0 unless -RequireAll is given; with it, any skipped
    layer fails the run, so a caller can rely on the exit status alone.

.PARAMETER AssetsDir
    Directory holding the downloaded assets. Defaults to the current directory.

.PARAMETER Tag
    Release tag (vX.Y.Z) you meant to check. Defaults to the tag the wheel
    file name carries; -RequireAll needs it.

.PARAMETER GitRepo
    Repository to fetch the release tag from: a URL or a local clone.
    Defaults to https://github.com/<repo>.

.PARAMETER RequireAll
    Fail unless all four layers ran.
#>

[CmdletBinding()]
param(
    [string] $AssetsDir = '.',
    [string] $Tag = $env:APOTHEM_RELEASE_TAG,
    [string] $GitRepo = '',
    [switch] $RequireAll
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$GithubRepo = if ($env:APOTHEM_GITHUB_REPO) { $env:APOTHEM_GITHUB_REPO } else { 'Ahmed-G-Gad/apothem' }
$OidcIssuer = if ($env:APOTHEM_COSIGN_OIDC_ISSUER) { $env:APOTHEM_COSIGN_OIDC_ISSUER } else { 'https://token.actions.githubusercontent.com' }
# The primary-key fingerprint SECURITY.md publishes; fixed here, never read
# from the environment, so nothing outside this script can widen it.
$MaintainerFingerprint = '5C8998F9F241720445D3F28B70396FED9C634163'

if (-not $GitRepo) { $GitRepo = "https://github.com/$GithubRepo" }
if ($GitRepo.StartsWith('-')) {
    throw "verify-provenance: -GitRepo must be a repository URL or path, not an option: $GitRepo"
}
# git runs in a scratch folder, so a local path is made a full path here.
if ($GitRepo -notmatch '^[A-Za-z][A-Za-z0-9+.-]*://' -and (Test-Path -LiteralPath $GitRepo)) {
    $GitRepo = (Resolve-Path -LiteralPath $GitRepo).ProviderPath
}

if (-not (Test-Path -LiteralPath $AssetsDir -PathType Container)) {
    throw "verify-provenance: $AssetsDir not found"
}
$Scratch = $null
Push-Location $AssetsDir
try {
    $TagGiven = [bool]$Tag
    if (-not $Tag) {
        if ($RequireAll) {
            throw 'verify-provenance: -RequireAll needs -Tag vX.Y.Z: the release you meant to check, not the one the files name'
        }
        $wheels = @(Get-ChildItem -File -Filter 'apothem-*-py3-none-any.whl')
        if ($wheels.Count -ne 1) {
            throw 'verify-provenance: cannot derive the release tag from the wheel name; pass -Tag vX.Y.Z'
        }
        $Tag = 'v' + ($wheels[0].Name -replace '^apothem-', '' -replace '-py3-none-any\.whl$', '')
    }
    if ($Tag -cnotmatch '^v[0-9]+\.[0-9]+\.[0-9]+\z') { throw "verify-provenance: tag $Tag is not vMAJOR.MINOR.PATCH" }
    $Identity = "https://github.com/$GithubRepo/.github/workflows/release.yml@refs/tags/$Tag"
    Write-Information "verify-provenance: $Tag, identity $Identity" -InformationAction Continue
    if (-not $TagGiven) {
        Write-Information "verify-provenance: the tag $Tag comes from the wheel's file name; pass -Tag with the release you meant to check" -InformationAction Continue
    }

    $layersRun = 0
    $layersOk = [System.Collections.Generic.List[string]]::new()
    $layersSkipped = [System.Collections.Generic.List[string]]::new()

    # Layer 1: the maintainer's signature on the release tag. Only the tag
    # and the commit it points at are fetched, into a scratch repository
    # made here, so no configuration of another repository applies.
    $TagCommit = ''
    if (Get-Command -Name git -CommandType Application -ErrorAction SilentlyContinue) {
        Write-Information 'verify-provenance: layer 1 — git verify-tag' -InformationAction Continue
        $Scratch = Join-Path ([System.IO.Path]::GetTempPath()) ('apothem-verify-' + [System.Guid]::NewGuid().ToString('N'))
        New-Item -ItemType Directory -Path $Scratch | Out-Null
        $TagRepo = Join-Path $Scratch 'tag.git'
        $SavedCeiling = $env:GIT_CEILING_DIRECTORIES
        $env:GIT_CEILING_DIRECTORIES = $Scratch
        Push-Location -LiteralPath $Scratch
        $prior = $ErrorActionPreference
        $ErrorActionPreference = 'Continue'
        try {
            $sgit = @('--git-dir', $TagRepo, '-c', 'core.fsmonitor=', '-c', 'protocol.ext.allow=never')
            & git init --quiet --bare $TagRepo 2>&1 | Out-Null
            if ($LASTEXITCODE -ne 0) { throw 'verify-provenance: layer 1: could not create a scratch repository' }
            & git @sgit fetch --quiet --depth=1 --no-tags $GitRepo "+refs/tags/${Tag}:refs/tags/$Tag" 2>&1 | Out-Null
            if ($LASTEXITCODE -ne 0) {
                throw "verify-provenance: layer 1: could not fetch the $Tag tag from $GitRepo (offline? pass -GitRepo with a local clone)"
            }
            $TagObject = "$(& git @sgit rev-parse --verify --quiet "refs/tags/$Tag" 2>$null)".Trim()
            if ($LASTEXITCODE -ne 0 -or -not $TagObject) { throw "verify-provenance: layer 1: $GitRepo has no $Tag tag" }
            $ObjectType = "$(& git @sgit cat-file -t $TagObject 2>$null)".Trim()
            if ($ObjectType -cne 'tag') { throw "verify-provenance: layer 1: $Tag is not a signed tag object" }
            # The signed tag object must name itself TAG and point at a
            # commit: a signed tag for another release, re-pointed at this
            # name, is refused. The header runs to the first empty line.
            $TagType = ''
            $TagName = ''
            foreach ($TagLine in @(& git @sgit cat-file tag $TagObject 2>$null)) {
                $TagText = [string]$TagLine
                if ($TagText -eq '') { break }
                $TagField = @($TagText.Trim() -split '\s+')[0]
                if ($TagField -ceq 'type') { $TagType = $TagText }
                elseif ($TagField -ceq 'tag') { $TagName = $TagText }
            }
            if (-not ($TagType -ceq 'type commit' -and $TagName -ceq "tag $Tag")) {
                throw "verify-provenance: layer 1: the signed tag object is not the $Tag release tag (it names another tag, or no commit), so it was re-pointed"
            }
            $Status = @(& git @sgit verify-tag --raw $TagObject 2>&1 | ForEach-Object { [string]$_ })
            $VerifyExit = $LASTEXITCODE
            if ($VerifyExit -ne 0) {
                if ($Status -match '^\[GNUPG:\] NO_PUBKEY ') {
                    throw "verify-provenance: layer 1: the maintainer public key is not in the keyring. Import it (curl -fsSL https://github.com/ahmed-g-gad.gpg | gpg --import), check that 'gpg --fingerprint 70396FED9C634163' shows $MaintainerFingerprint, then re-run"
                }
                throw "verify-provenance: layer 1: the $Tag tag's signature did not verify: $(($Status | Select-Object -Last 2) -join ' ')"
            }
            # git verify-tag accepts a key the local keyring trusts. Every
            # VALIDSIG line (at least one) must name the maintainer key as its
            # primary key, the last field.
            $Primaries = @($Status | Where-Object { $_ -match '^\[GNUPG:\] VALIDSIG ' } | ForEach-Object { @($_.Trim() -split '\s+')[-1] })
            if ($Primaries.Count -eq 0 -or @($Primaries | Where-Object { $_ -cne $MaintainerFingerprint }).Count -gt 0) {
                throw "verify-provenance: layer 1: the $Tag tag is not signed by the maintainer key $MaintainerFingerprint alone"
            }
            $TagCommit = "$(& git @sgit rev-parse --verify --quiet "$TagObject^{commit}" 2>$null)".Trim()
            if ($LASTEXITCODE -ne 0 -or -not $TagCommit) { throw "verify-provenance: layer 1: could not read the commit the $Tag tag points at" }
        } finally {
            $ErrorActionPreference = $prior
            Pop-Location
            $env:GIT_CEILING_DIRECTORIES = $SavedCeiling
        }
        Write-Information "verify-provenance: $Tag is signed by the maintainer key and points at $TagCommit" -InformationAction Continue
        $layersRun++
        $layersOk.Add('tag signature')
    } else {
        Write-Information 'verify-provenance: git absent; skipping layer 1' -InformationAction Continue
        $layersSkipped.Add('tag signature (git not found)')
    }

    # Layer 2: every release asset must carry a bundle that verifies against
    # the exact workflow identity and, once layer 1 ran, a run on the signed
    # tag's commit. SHA256SUMS goes first, before layer 3 reads it.
    if (Get-Command -Name cosign -ErrorAction SilentlyContinue) {
        Write-Information 'verify-provenance: layer 2 — cosign verify-blob' -InformationAction Continue
        $commitArgs = @()
        if ($TagCommit) { $commitArgs = @('--certificate-github-workflow-sha', $TagCommit) }
        $candidates = @(Get-ChildItem -File -Filter 'SHA256SUMS') + @(Get-ChildItem -File -Filter 'apothem-*') + @(Get-ChildItem -File -Filter 'apothem.vsix') + @(Get-ChildItem -File -Filter 'sbom.cdx.json')
        $signed = 0
        foreach ($item in $candidates) {
            $asset = $item.Name
            if ($asset -like '*.cosign.bundle' -or $asset -like '*.sig') { continue }
            $bundle = if (Test-Path -LiteralPath "$asset.cosign.bundle") { "$asset.cosign.bundle" }
                      elseif (Test-Path -LiteralPath "$asset.sig") { "$asset.sig" }
                      else { $null }
            if (-not $bundle) {
                # Releases up to v1.1.0 did not sign the SBOM; it is checked when signed.
                if ($asset -eq 'sbom.cdx.json') { continue }
                throw "verify-provenance: layer 2: $asset has no signature bundle ($asset.cosign.bundle)"
            }
            & cosign verify-blob `
                --bundle $bundle `
                --certificate-identity $Identity `
                --certificate-oidc-issuer $OidcIssuer `
                @commitArgs `
                $asset
            if ($LASTEXITCODE -ne 0) { throw "verify-provenance: layer 2: cosign verify-blob failed on $asset" }
            $signed++
        }
        if ($signed -eq 0) { throw "verify-provenance: layer 2: no signed release asset found in $AssetsDir" }
        $layersRun++
        $layersOk.Add('cosign signatures')
    } else {
        Write-Information 'verify-provenance: cosign absent; skipping layer 2' -InformationAction Continue
        $layersSkipped.Add('cosign signatures (cosign not found)')
    }

    # Layer 3: the sha256 manifest of the platform archives. Each line must
    # name one of this release's three archive names, so no path the
    # manifest names is ever opened; only those files are hashed.
    if (Test-Path -LiteralPath 'SHA256SUMS' -PathType Leaf) {
        Write-Information 'verify-provenance: layer 3 — SHA256 manifest' -InformationAction Continue
        $tagRe = [regex]::Escape($Tag)
        $entryRe = "^([0-9a-f]{64}) [ *](apothem-$tagRe-(?:darwin|linux)\.tar\.gz|apothem-$tagRe-windows\.zip)\z"
        $listed = 0
        $lineNo = 0
        foreach ($row in Get-Content -LiteralPath 'SHA256SUMS') {
            $lineNo++
            if ($row -eq '') { continue }
            if ($row -cnotmatch $entryRe) {
                throw "verify-provenance: layer 3: SHA256SUMS line $lineNo does not name a $Tag platform archive; no file it names was opened"
            }
            $expected = $Matches[1]
            $file = $Matches[2]
            $entry = Get-Item -LiteralPath $file -ErrorAction SilentlyContinue
            if (-not $entry -or $entry.PSIsContainer -or $entry.LinkType) {
                throw "verify-provenance: layer 3: $file, listed in SHA256SUMS, is not in $AssetsDir"
            }
            $actual = (Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash.ToLowerInvariant()
            if ($expected -ne $actual) { throw "verify-provenance: layer 3: hash mismatch on $file" }
            $listed++
        }
        if ($listed -eq 0) { throw 'verify-provenance: layer 3: SHA256SUMS lists no platform archive' }
        $layersRun++
        $layersOk.Add('SHA256SUMS manifest')
    } else {
        Write-Information 'verify-provenance: no SHA256SUMS; skipping layer 3' -InformationAction Continue
        $layersSkipped.Add('SHA256SUMS manifest (no SHA256SUMS file)')
    }

    # Layer 4: SLSA build provenance for the wheel, the sdist, apothem.vsix (in
    # every release that ships it) and the signed SBOM. The platform archives
    # are not its subjects.
    if (Get-Command -Name slsa-verifier -ErrorAction SilentlyContinue) {
        Write-Information 'verify-provenance: layer 4 — slsa-verifier' -InformationAction Continue
        if (-not (Test-Path -LiteralPath 'provenance.intoto.jsonl')) {
            throw 'verify-provenance: layer 4: provenance.intoto.jsonl not found'
        }
        $subjects = @(Get-ChildItem -File | Where-Object {
                $_.Name -match '^apothem-\d[^/]*-py3-none-any\.whl$' -or $_.Name -match '^apothem-\d[^/]*\.tar\.gz$'
            } | ForEach-Object { $_.Name })
        if ($subjects.Count -eq 0) { throw 'verify-provenance: layer 4: no wheel or sdist to verify' }
        if (Test-Path -LiteralPath 'apothem.vsix') {
            $subjects += 'apothem.vsix'
        }
        # From the release that started signing the SBOM, it is a subject too.
        if ((Test-Path -LiteralPath 'sbom.cdx.json') -and (Test-Path -LiteralPath 'sbom.cdx.json.cosign.bundle')) {
            $subjects += 'sbom.cdx.json'
        }
        & slsa-verifier verify-artifact `
            --provenance-path provenance.intoto.jsonl `
            --source-uri "github.com/$GithubRepo" `
            --source-tag $Tag `
            @subjects
        if ($LASTEXITCODE -ne 0) { throw 'verify-provenance: layer 4: slsa-verifier failed' }
        $layersRun++
        $layersOk.Add('SLSA provenance')
    } else {
        Write-Information 'verify-provenance: slsa-verifier absent; skipping layer 4' -InformationAction Continue
        $layersSkipped.Add('SLSA provenance (slsa-verifier not found)')
    }

    if ($layersRun -eq 0) {
        throw 'verify-provenance: no verification performed — no git, no cosign, no SHA256SUMS manifest, no slsa-verifier'
    }
    if ($layersRun -eq 4) {
        Write-Information "verify-provenance: chain OK (4 of 4 layers verified: $($layersOk -join ', '))" -InformationAction Continue
    } else {
        Write-Information "verify-provenance: partial check, $layersRun of 4 layers verified ($($layersOk -join ', ')); skipped: $($layersSkipped -join ', '). The release is not verified until all four layers run." -InformationAction Continue
        if ($RequireAll) { throw "verify-provenance: -RequireAll: $layersRun of 4 layers ran" }
    }
} finally {
    Pop-Location
    if ($Scratch) { Remove-Item -LiteralPath $Scratch -Recurse -Force -ErrorAction SilentlyContinue }
}
