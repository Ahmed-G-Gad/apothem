# SPDX-License-Identifier: MIT

# The ClusterFuzzLite build image. The OSS-Fuzz Python base ships Python 3.11,
# Atheris and PyInstaller, so this file installs nothing: the targets import
# apothem and its vendored dependencies from the checkout. The base is pinned by
# digest, and Dependabot proposes a new digest (the docker entry for
# /.clusterfuzzlite in .github/dependabot.yml).
FROM gcr.io/oss-fuzz-base/base-builder-python:v1@sha256:555fd42d9373f7ca4b3dcc1f2f7c7e38b77c614ebe34a127967e08d83d7f6fae
COPY . $SRC/apothem
WORKDIR $SRC/apothem
COPY .clusterfuzzlite/build.sh $SRC/
