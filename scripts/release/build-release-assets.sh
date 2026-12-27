#!/usr/bin/env bash

# Purpose: Build every file a GitHub Release of Apothem attaches, for the version
#          in pyproject.toml.
# Contract: Empties dist/release-assets/ first, so the folder holds one build
#           only. Signs nothing: sign-assets.sh does that next. Exits 1 when
#           pyproject.toml has no version, and with the failing command's code
#           when a build step fails.
# Needs: bash, a Python 3.11 or newer named `python`, and uv or the `build`
#        package when dist/ holds no sdist and wheel.
#
# Usage:
#     bash scripts/release/build-release-assets.sh
#
# Emits the following into dist/release-assets/:
#   apothem-v<VERSION>-darwin.tar.gz runtime tarball (scripts/build_release_tarball.py)
#   apothem-v<VERSION>-linux.tar.gz  runtime tarball (scripts/build_release_tarball.py)
#   apothem-v<VERSION>-windows.zip   runtime zip (scripts/build_release_tarball.py)
#   apothem-<VERSION>.tar.gz         sdist (copied from dist/; supply-chain evidence)
#   apothem-<VERSION>-py3-none-any.whl wheel (copied from dist/; supply-chain evidence)
#   sbom.cdx.json                    CycloneDX SBOM of the wheel and sdist (generate-sbom.sh)
#   install.ps1                      Windows installer, when dist/install/ holds one
#   SHA256SUMS                       sha256 manifest of every asset above
#
# sign-assets.sh then adds a Sigstore bundle, *.cosign.bundle, for each asset
# and for SHA256SUMS.
#
# The sdist + wheel attach to the GitHub Release as supply-chain evidence;
# this script builds them on demand when dist/ does not already carry them.

set -euo pipefail
IFS=$'\n\t'

readonly REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
readonly DIST_DIR="${REPO_ROOT}/dist"
readonly ASSETS_DIR="${DIST_DIR}/release-assets"
# tomllib is in the standard library from Python 3.11.
readonly VERSION="$(
    python - "${REPO_ROOT}/pyproject.toml" <<'PY'
from pathlib import Path
import sys
import tomllib

manifest = Path(sys.argv[1])
metadata = tomllib.loads(manifest.read_text(encoding="utf-8"))
print(metadata["project"]["version"], end="")
PY
)"

if [[ -z "${VERSION}" ]]; then
    printf 'build-release-assets: pyproject.toml project.version is empty\n' >&2
    exit 1
fi

printf 'build-release-assets: building asset matrix for v%s\n' "${VERSION}" >&2

# A file left by an earlier build would be hashed and published with this one.
rm -rf "${ASSETS_DIR}"
mkdir -p "${ASSETS_DIR}"

# One runtime archive per platform.
if [[ -f "${REPO_ROOT}/scripts/build_release_tarball.py" ]]; then
    for platform in darwin linux windows; do
        python "${REPO_ROOT}/scripts/build_release_tarball.py" \
            --root "${REPO_ROOT}" \
            --out-dir "${ASSETS_DIR}" \
            --name apothem \
            --version "${VERSION}" \
            --platform "${platform}"
    done
fi

# The sdist and wheel, built here when dist/ does not hold them yet.
if ! ls "${DIST_DIR}"/apothem-*.tar.gz >/dev/null 2>&1 || ! ls "${DIST_DIR}"/apothem-*-py3-none-any.whl >/dev/null 2>&1; then
    printf 'build-release-assets: sdist + wheel absent; building into %s\n' "${DIST_DIR}" >&2
    if command -v uv >/dev/null 2>&1; then
        (cd "${REPO_ROOT}" && uv build --out-dir "${DIST_DIR}")
    else
        (cd "${REPO_ROOT}" && python -m build --outdir "${DIST_DIR}")
    fi
fi

cp "${DIST_DIR}"/apothem-*.tar.gz "${ASSETS_DIR}/"
cp "${DIST_DIR}"/apothem-*-py3-none-any.whl "${ASSETS_DIR}/"

# The SBOM reads the wheel and sdist copied above, so it comes after them.
if [[ -f "${REPO_ROOT}/scripts/release/generate-sbom.sh" ]]; then
    bash "${REPO_ROOT}/scripts/release/generate-sbom.sh" "${ASSETS_DIR}/sbom.cdx.json" "${ASSETS_DIR}"
fi

# The Windows installer, so the release page offers it as a download.
if [[ -f "${REPO_ROOT}/dist/install/install.ps1" ]]; then
    cp "${REPO_ROOT}/dist/install/install.ps1" "${ASSETS_DIR}/install.ps1"
fi

# The manifest comes last, because it covers every file above. The hasher is
# chosen first, so a failed hash stops the script under `set -e` and does not
# fall through to the other tool. macOS has shasum and no sha256sum.
cd "${ASSETS_DIR}"
if command -v sha256sum >/dev/null 2>&1; then
    sha256sum -- * > SHA256SUMS
else
    find . -maxdepth 1 -type f ! -name 'SHA256SUMS*' -exec shasum -a 256 {} \; > SHA256SUMS
fi

printf 'build-release-assets: asset matrix emitted at %s\n' "${ASSETS_DIR}" >&2
ls -la "${ASSETS_DIR}" >&2

printf 'build-release-assets: OK (signing deferred to sign-assets.sh)\n' >&2
