#!/usr/bin/env bash

# Purpose: Write the committed shell completion scripts again. Run it after a
#          change to the command line; when it changes no file, they are current.
# Contract: Writes src/apothem/cli/completions/apothem.{bash,zsh,fish,ps1}, and
#           replaces each file only when its generator succeeded and printed
#           something. Exits 1 at the first one that did not.
# Usage:   bash scripts/dev/regenerate-completions.sh
# Environment: APOTHEM_PYTHON, the interpreter to use (default python); it must
#          provide click and rich.

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="$ROOT/src/apothem/cli/completions"
mkdir -p "$OUT"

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
PYTHON="${APOTHEM_PYTHON:-python}"

# Each script goes to a temporary file first and takes the committed file's place
# only on success. A shell redirection empties its target before the command runs,
# so a generator that failed would leave an empty file there. One that exits 0 but
# prints nothing is refused for the same reason: the empty file would pass as the
# current one.
for shell in bash zsh fish powershell; do
  case "$shell" in
    powershell) ext="ps1" ;;
    *) ext="$shell" ;;
  esac
  _body="$(mktemp "$OUT/.apothem.$ext.body.XXXXXX")"
  _out="$(mktemp "$OUT/.apothem.$ext.XXXXXX")"
  if ! PYTHONPATH="$ROOT/src${PYTHONPATH:+:$PYTHONPATH}" \
      "$PYTHON" -m apothem completion "$shell" > "$_body"; then
    rm -f "$_body" "$_out"
    echo "error: failed to regenerate apothem.$ext ($PYTHON -m apothem completion $shell failed; set APOTHEM_PYTHON to an interpreter that provides click and rich)" >&2
    exit 1
  fi
  if [ ! -s "$_body" ]; then
    rm -f "$_body" "$_out"
    echo "error: apothem.$ext generated empty; refusing to overwrite the golden" >&2
    exit 1
  fi
  cat "$_body" > "$_out"
  rm -f "$_body"
  mv "$_out" "$OUT/apothem.$ext"
  printf '  ✓ %s\n' "apothem.$ext"
done

echo "Regeneration complete → $OUT"
