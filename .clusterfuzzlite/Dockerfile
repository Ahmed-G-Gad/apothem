# SPDX-License-Identifier: MIT

# The ClusterFuzzLite build image. The OSS-Fuzz Python base ships Python 3.11,
# Atheris and PyInstaller, so this file installs nothing: the targets import
# apothem and its vendored dependencies from the checkout. The base is pinned by
# digest, and Dependabot proposes a new digest (the docker entry for
# /.clusterfuzzlite in .github/dependabot.yml).
FROM gcr.io/oss-fuzz-base/base-builder-python:v1@sha256:14e5e4959046013b03dd824d214812310842f5850604970781c59c7bdcb4082a
COPY . $SRC/apothem
WORKDIR $SRC/apothem
COPY .clusterfuzzlite/build.sh $SRC/
