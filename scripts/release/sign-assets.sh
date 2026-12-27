#!/usr/bin/env bash

# Purpose: Sign every release asset in dist/release-assets/ with cosign, without a
#          long-lived key: Fulcio issues a short-lived certificate for the
#          signer's OIDC identity, and Rekor logs each signature.
# Contract: Writes one Sigstore bundle per asset, <asset>.cosign.bundle (the
#           signature, the certificate and the log entry), and
#           SHA256SUMS.cosign.bundle for the manifest: the names
#           .github/workflows/release.yml publishes. Exits 1 when cosign or the
#           folder is missing, and with cosign's code when a signature fails.
# Usage:   bash scripts/release/sign-assets.sh, after build-release-assets.sh
#
# verify-provenance.sh checks the bundles. The SLSA build provenance it also
# checks comes from the release workflow, not from this script.

set -euo pipefail
IFS=$'\n\t'

readonly REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
readonly ASSETS_DIR="${REPO_ROOT}/dist/release-assets"

if ! command -v cosign >/dev/null 2>&1; then
    printf 'sign-assets: cosign not installed; see https://docs.sigstore.dev/cosign/installation/\n' >&2
    exit 1
fi
if [[ ! -d "${ASSETS_DIR}" ]]; then
    printf 'sign-assets: %s not found; run build-release-assets.sh first\n' "${ASSETS_DIR}" >&2
    exit 1
fi

cd "${ASSETS_DIR}"

# Older cosign versions sign without a key only when COSIGN_EXPERIMENTAL is 1.
# Current ones need --yes alone to run without a prompt.
export COSIGN_EXPERIMENTAL=1

# SHA256SUMS is left out of this list because the block below signs it. Each
# signature takes a new certificate and a new log entry, so signing the manifest
# twice would overwrite its bundle and leave one entry in Rekor unused.
#
# `find -printf '%P\n'` is GNU only (macOS has none), so the leading `./` is
# stripped from each name here.
assets=()
while IFS= read -r _asset; do
    assets+=("${_asset#./}")
done < <(find . -maxdepth 1 -type f ! -name '*.cosign.bundle' ! -name '*.sig' ! -name '*.crt' ! -name 'SHA256SUMS')

for asset in "${assets[@]}"; do
    printf 'sign-assets: signing %s\n' "${asset}" >&2
    cosign sign-blob --yes \
        --bundle "${asset}.cosign.bundle" \
        "${asset}"
done

# The manifest is signed last. A reader checks its signature first, then each file
# against it.
signed=${#assets[@]}
if [[ -f SHA256SUMS ]]; then
    printf 'sign-assets: signing SHA256SUMS\n' >&2
    cosign sign-blob --yes \
        --bundle SHA256SUMS.cosign.bundle \
        SHA256SUMS
    signed=$((signed + 1))
fi

printf 'sign-assets: signed %d artifacts\n' "${signed}" >&2
printf 'sign-assets: OK\n' >&2
