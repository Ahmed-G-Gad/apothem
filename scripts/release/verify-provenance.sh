#!/usr/bin/env bash

# Verify a downloaded Apothem GitHub Release asset set:
#   1. git verify-tag       — the release tag carries a valid signature from
#                             the maintainer key SECURITY.md publishes, and
#                             the signed tag object names this release
#   2. cosign verify-blob   — every signature bundle, against the exact
#                             certificate identity of the release workflow at
#                             this tag, the GitHub Actions OIDC issuer and,
#                             once layer 1 ran, the signed tag's commit
#                             (--certificate-github-workflow-sha)
#   3. sha256               — the platform archives against the manifest
#                             (SHA256SUMS), which cosign checked first
#   4. slsa-verifier        — the SLSA build provenance (provenance.intoto.jsonl)
#                             for the wheel, the sdist and, when present,
#                             apothem.vsix and the signed SBOM, bound to the
#                             source repo and tag
#
# Usage:
#   verify-provenance.sh --tag vX.Y.Z [--require-all] [--git-repo URL|PATH]
#                        [ASSETS_DIR]
#
# ASSETS_DIR defaults to the current directory (where `gh release download`
# puts the assets). Name the release you meant to check with --tag (or
# APOTHEM_RELEASE_TAG). Without it the tag is read from the wheel's file
# name, which only says what the files claim to be; --require-all needs it.
#
# Layer 1 fetches the tag alone from --git-repo (default
# https://github.com/<repo>, or a local clone for an offline check) into a
# scratch repository, then runs `git verify-tag`. It needs git and gpg, with
# the maintainer public key in the keyring gpg reads. The workflow signature
# of layer 2 alone does not show that the maintainer released the commit:
# the release workflow signs the files for any tag that is pushed.
#
# Identity checks are case-sensitive and the certificates carry the owner as
# GitHub reports it, `Ahmed-G-Gad`, so the default repository uses that
# casing. The identity is exact, never a regular expression: an unanchored
# pattern also matches a forged subject that merely contains the repo path.
#
# Signature bundles are `<asset>.cosign.bundle`. Releases up to v1.1.0 named
# the platform-archive and SHA256SUMS bundles `<asset>.sig`; both are accepted.
#
# Layer 3 opens only the platform archives of this release
# (apothem-vX.Y.Z-{darwin,linux}.tar.gz, apothem-vX.Y.Z-windows.zip); a
# SHA256SUMS line that names any other path fails the check.
#
# Returns non-zero on the first failure, naming the failing layer. A layer
# whose tool (git, cosign, slsa-verifier) or file (SHA256SUMS) is missing is
# skipped. Layer 1 is the exception once git is on PATH: it then fails, and
# does not skip, when gpg is missing or the --git-repo remote cannot be
# reached, so for an offline check pass --git-repo a local clone that holds
# the tag. The last line names the layers that ran and the ones skipped; only
# "chain OK (4 of 4 layers verified: ...)" means the release was verified.
# A partial check exits 0 unless --require-all is given; with it, any skipped
# layer exits 1, so a caller can rely on the exit status alone.

set -euo pipefail
IFS=$'\n\t'

GITHUB_REPO="${APOTHEM_GITHUB_REPO:-Ahmed-G-Gad/apothem}"
OIDC_ISSUER="${APOTHEM_COSIGN_OIDC_ISSUER:-https://token.actions.githubusercontent.com}"
# The primary-key fingerprint SECURITY.md publishes; fixed here, never read
# from the environment, so nothing outside this script can widen it.
readonly MAINTAINER_FINGERPRINT="5C8998F9F241720445D3F28B70396FED9C634163"
TAG="${APOTHEM_RELEASE_TAG:-}"
GIT_REPO=""
ASSETS_DIR="."
REQUIRE_ALL=0

while (( $# > 0 )); do
    case "$1" in
        --tag) TAG="${2:?--tag needs a value}"; shift 2 ;;
        --tag=*) TAG="${1#--tag=}"; shift ;;
        --git-repo) GIT_REPO="${2:?--git-repo needs a value}"; shift 2 ;;
        --git-repo=*) GIT_REPO="${1#--git-repo=}"; shift ;;
        --require-all) REQUIRE_ALL=1; shift ;;
        -h|--help) sed -n '4,53p' "${BASH_SOURCE[0]}"; exit 0 ;;
        *) ASSETS_DIR="$1"; shift ;;
    esac
done

# fail TEXT — print TEXT as one error line and exit 1.
fail() { printf 'verify-provenance: %s\n' "$*" >&2; exit 1; }

[[ -n "${GIT_REPO}" ]] || GIT_REPO="https://github.com/${GITHUB_REPO}"
case "${GIT_REPO}" in
    -*) fail "--git-repo must be a repository URL or path, not an option: ${GIT_REPO}" ;;
    /*|*:*) ;;
    # git runs in a scratch folder, so a relative path is made absolute here.
    *) [[ -e "${GIT_REPO}" ]] && GIT_REPO="$(cd -P -- "${GIT_REPO}" && pwd -P)" ;;
esac

[[ -d "${ASSETS_DIR}" ]] || fail "${ASSETS_DIR} not found"
cd "${ASSETS_DIR}"
shopt -s nullglob

TAG_GIVEN=1
if [[ -z "${TAG}" ]]; then
    (( REQUIRE_ALL == 0 )) \
        || fail "--require-all needs --tag vX.Y.Z: the release you meant to check, not the one the files name"
    TAG_GIVEN=0
    wheels=(apothem-*-py3-none-any.whl)
    (( ${#wheels[@]} == 1 )) \
        || fail "cannot derive the release tag from the wheel name; pass --tag vX.Y.Z"
    version="${wheels[0]#apothem-}"
    TAG="v${version%-py3-none-any.whl}"
fi
[[ "${TAG}" =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]] || fail "tag ${TAG} is not vMAJOR.MINOR.PATCH"
readonly IDENTITY="https://github.com/${GITHUB_REPO}/.github/workflows/release.yml@refs/tags/${TAG}"
printf 'verify-provenance: %s, identity %s\n' "${TAG}" "${IDENTITY}" >&2
if (( TAG_GIVEN == 0 )); then
    printf 'verify-provenance: the tag %s comes from the wheel'"'"'s file name; pass --tag with the release you meant to check\n' "${TAG}" >&2
fi

# Count the layers that ran and name them. Each layer depends on a tool or
# file being present, and a run that verified nothing must not report success.
layers_run=0
layers_ok=""
layers_skipped=""
# ran_layer NAME — count a layer that passed and add NAME to the summary.
ran_layer() { layers_run=$((layers_run + 1)); layers_ok+="${layers_ok:+, }$1"; }
# skipped_layer NAME — add NAME, a layer that did not run, to the summary.
skipped_layer() { layers_skipped+="${layers_skipped:+, }$1"; }

# Layer 1: the maintainer's signature on the release tag. Only the tag and
# the commit it points at are fetched, into a scratch repository made here,
# so no configuration of another repository applies to these git commands.
TAG_COMMIT=""
if command -v git >/dev/null 2>&1; then
    printf 'verify-provenance: layer 1 — git verify-tag\n' >&2
    scratch="$(mktemp -d)"
    trap 'rm -rf -- "${scratch}"' EXIT
    # sgit ARGS — run git with ARGS on the scratch repository, with no fsmonitor
    # program and no ext:: transport.
    sgit() {
        (cd -- "${scratch}" && GIT_CEILING_DIRECTORIES="${scratch}" \
            git --git-dir="${scratch}/tag.git" -c core.fsmonitor= \
                -c protocol.ext.allow=never "$@")
    }
    (cd -- "${scratch}" && git init --quiet --bare "${scratch}/tag.git") >&2 \
        || fail "layer 1: could not create a scratch repository"
    sgit fetch --quiet --depth=1 --no-tags "${GIT_REPO}" \
        "+refs/tags/${TAG}:refs/tags/${TAG}" >&2 \
        || fail "layer 1: could not fetch the ${TAG} tag from ${GIT_REPO} (offline? pass --git-repo with a local clone)"
    tag_object="$(sgit rev-parse --verify --quiet "refs/tags/${TAG}")" \
        || fail "layer 1: ${GIT_REPO} has no ${TAG} tag"
    [[ "$(sgit cat-file -t "${tag_object}")" == tag ]] \
        || fail "layer 1: ${TAG} is not a signed tag object"
    # The signed tag object must name itself TAG and point at a commit: a
    # signed tag for another release, re-pointed at this name, is refused.
    sgit cat-file tag "${tag_object}" | awk -v want="${TAG}" '
        /^$/ { exit }
        $1 == "type" { type = $0 }
        $1 == "tag" { name = $0 }
        END { exit (type == "type commit" && name == "tag " want) ? 0 : 1 }' \
        || fail "layer 1: the signed tag object is not the ${TAG} release tag (it names another tag, or no commit), so it was re-pointed"
    status="$(sgit verify-tag --raw "${tag_object}" 2>&1)" || {
        case "${status}" in
            *"[GNUPG:] NO_PUBKEY "*)
                fail "layer 1: the maintainer public key is not in the keyring. Import it (curl -fsSL https://github.com/ahmed-g-gad.gpg | gpg --import), check that 'gpg --fingerprint 70396FED9C634163' shows ${MAINTAINER_FINGERPRINT}, then re-run" ;;
            *) fail "layer 1: the ${TAG} tag's signature did not verify: $(printf '%s' "${status}" | tail -n 2 | tr '\n' ' ')" ;;
        esac
    }
    # git verify-tag accepts a key the local keyring trusts. Every VALIDSIG
    # line (at least one) must name the maintainer key as its primary key,
    # the last field.
    printf '%s\n' "${status}" | awk -v want="${MAINTAINER_FINGERPRINT}" '
        $1 == "[GNUPG:]" && $2 == "VALIDSIG" { seen = 1; if ($NF != want) other = 1 }
        END { exit (seen && !other) ? 0 : 1 }' \
        || fail "layer 1: the ${TAG} tag is not signed by the maintainer key ${MAINTAINER_FINGERPRINT} alone"
    TAG_COMMIT="$(sgit rev-parse --verify --quiet "${tag_object}^{commit}")" \
        || fail "layer 1: could not read the commit the ${TAG} tag points at"
    printf 'verify-provenance: %s is signed by the maintainer key and points at %s\n' "${TAG}" "${TAG_COMMIT}" >&2
    ran_layer "tag signature"
else
    printf 'verify-provenance: git absent; skipping layer 1\n' >&2
    skipped_layer "tag signature (git not found)"
fi

# bundle_for ASSET — print the name of the bundle that signs ASSET,
# ASSET.cosign.bundle, else ASSET.sig; print nothing when neither is there.
bundle_for() {
    if [[ -f "$1.cosign.bundle" ]]; then
        printf '%s\n' "$1.cosign.bundle"
    elif [[ -f "$1.sig" ]]; then
        printf '%s\n' "$1.sig"
    fi
}

# Layer 2: every release asset must carry a bundle, and every bundle must
# verify against the exact workflow identity and, once layer 1 ran, a run on
# the signed tag's commit. SHA256SUMS goes first, before layer 3 reads it.
if command -v cosign >/dev/null 2>&1; then
    printf 'verify-provenance: layer 2 — cosign verify-blob\n' >&2
    commit_args=()
    if [[ -n "${TAG_COMMIT}" ]]; then
        commit_args=(--certificate-github-workflow-sha "${TAG_COMMIT}")
    fi
    signed=0
    for asset in SHA256SUMS apothem-* apothem.vsix sbom.cdx.json; do
        [[ -f "${asset}" ]] || continue
        case "${asset}" in *.cosign.bundle|*.sig) continue ;; esac
        bundle="$(bundle_for "${asset}")"
        if [[ -z "${bundle}" ]]; then
            # Releases up to v1.1.0 did not sign the SBOM; it is checked when signed.
            [[ "${asset}" == sbom.cdx.json ]] && continue
            fail "layer 2: ${asset} has no signature bundle (${asset}.cosign.bundle)"
        fi
        cosign verify-blob \
            --bundle "${bundle}" \
            --certificate-identity "${IDENTITY}" \
            --certificate-oidc-issuer "${OIDC_ISSUER}" \
            ${commit_args[@]+"${commit_args[@]}"} \
            "${asset}" >&2 \
            || fail "layer 2: cosign verify-blob failed on ${asset}"
        signed=$((signed + 1))
    done
    (( signed > 0 )) || fail "layer 2: no signed release asset found in ${ASSETS_DIR}"
    ran_layer "cosign signatures"
else
    printf 'verify-provenance: cosign absent; skipping layer 2\n' >&2
    skipped_layer "cosign signatures (cosign not found)"
fi

# sha256_of FILE — print FILE's SHA-256 hex digest with sha256sum, else with
# shasum (macOS has no sha256sum); return 1 when neither is there.
sha256_of() {
    if command -v sha256sum >/dev/null 2>&1; then
        sha256sum -- "$1" | cut -d' ' -f1
    elif command -v shasum >/dev/null 2>&1; then
        shasum -a 256 -- "$1" | cut -d' ' -f1
    else
        return 1
    fi
}

# Layer 3: the sha256 manifest of the platform archives. Each line must name
# one of this release's three archive names, so no path the manifest names
# (an absolute or ../ path, a device, a FIFO) is ever opened; only those
# files are hashed.
if [[ -f SHA256SUMS ]]; then
    printf 'verify-provenance: layer 3 — sha256 manifest\n' >&2
    tag_re="${TAG//./\\.}"
    entry_re="^([0-9a-f]{64}) [ *](apothem-${tag_re}-(darwin|linux)\.tar\.gz|apothem-${tag_re}-windows\.zip)$"
    listed=0
    line_no=0
    while IFS= read -r row || [[ -n "${row}" ]]; do
        line_no=$((line_no + 1))
        row="${row%$'\r'}"
        [[ -n "${row}" ]] || continue
        [[ "${row}" =~ ${entry_re} ]] \
            || fail "layer 3: SHA256SUMS line ${line_no} does not name a ${TAG} platform archive; no file it names was opened"
        want="${BASH_REMATCH[1]}"
        name="${BASH_REMATCH[2]}"
        [[ -f "${name}" && ! -L "${name}" ]] \
            || fail "layer 3: ${name}, listed in SHA256SUMS, is not in ${ASSETS_DIR}"
        got="$(sha256_of "${name}")" || fail "layer 3: neither sha256sum nor shasum found"
        [[ "${got}" == "${want}" ]] || fail "layer 3: sha256 manifest mismatch on ${name}"
        printf '%s: OK\n' "${name}" >&2
        listed=$((listed + 1))
    done < SHA256SUMS
    (( listed > 0 )) || fail "layer 3: SHA256SUMS lists no platform archive"
    ran_layer "SHA256SUMS manifest"
else
    printf 'verify-provenance: no SHA256SUMS; skipping layer 3\n' >&2
    skipped_layer "SHA256SUMS manifest (no SHA256SUMS file)"
fi

# Layer 4: SLSA build provenance. One provenance file covers the build job's
# outputs: the wheel, the sdist, apothem.vsix (in every release that ships it)
# and, from the release that started signing it, the SBOM. The platform
# archives are not its subjects.
if command -v slsa-verifier >/dev/null 2>&1; then
    printf 'verify-provenance: layer 4 — slsa-verifier\n' >&2
    [[ -f provenance.intoto.jsonl ]] || fail "layer 4: provenance.intoto.jsonl not found"
    subjects=(apothem-[0-9]*-py3-none-any.whl apothem-[0-9]*.tar.gz)
    (( ${#subjects[@]} > 0 )) || fail "layer 4: no wheel or sdist to verify"
    if [[ -f apothem.vsix ]]; then
        subjects+=(apothem.vsix)
    fi
    if [[ -f sbom.cdx.json && -f sbom.cdx.json.cosign.bundle ]]; then
        subjects+=(sbom.cdx.json)
    fi
    slsa-verifier verify-artifact \
        --provenance-path provenance.intoto.jsonl \
        --source-uri "github.com/${GITHUB_REPO}" \
        --source-tag "${TAG}" \
        "${subjects[@]}" >&2 \
        || fail "layer 4: slsa-verifier failed"
    ran_layer "SLSA provenance"
else
    printf 'verify-provenance: slsa-verifier absent; skipping layer 4\n' >&2
    skipped_layer "SLSA provenance (slsa-verifier not found)"
fi

(( layers_run > 0 )) \
    || fail "no verification performed — no git, no cosign, no SHA256SUMS manifest, no slsa-verifier"

if (( layers_run == 4 )); then
    printf 'verify-provenance: chain OK (4 of 4 layers verified: %s)\n' "${layers_ok}" >&2
else
    printf 'verify-provenance: partial check, %d of 4 layers verified (%s); skipped: %s. The release is not verified until all four layers run.\n' \
        "${layers_run}" "${layers_ok}" "${layers_skipped}" >&2
    (( REQUIRE_ALL == 0 )) || exit 1
fi
