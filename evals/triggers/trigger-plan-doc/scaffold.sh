#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'docs' 'tidy'

cat > 'README.md' <<'FIXTURE'
# tidy

Sorts the files of a folder into sub-folders by type.

## Use

```bash
tidy FOLDER --by-type
```

See [the options](docs/options.md).
FIXTURE

cat > 'docs/options.md' <<'FIXTURE'
# Options

| Option | Meaning |
| --- | --- |
| `--by-type` | Sort by file type (default). |
| `--dry` | Print what would move. |
FIXTURE

: > 'tidy/__init__.py'

cat > 'tidy/cli.py' <<'FIXTURE'
import argparse
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(prog="tidy", description="Sort a folder's files into sub-folders.")
    parser.add_argument("folder", type=Path)
    parser.add_argument("--by", choices=["type", "year"], default="type", help="how to group the files")
    parser.add_argument("--dry-run", action="store_true", help="print the moves and make none")
    parser.add_argument("--keep", action="append", default=[], help="a file name to leave in place")
    args = parser.parse_args()
    for path in sorted(p for p in args.folder.iterdir() if p.is_file() and p.name not in args.keep):
        group = path.suffix.lstrip(".") or "other" if args.by == "type" else str(path.stat().st_mtime)[:4]
        target = args.folder / group / path.name
        print(f"{path.name} -> {group}/")
        if not args.dry_run:
            target.parent.mkdir(exist_ok=True)
            path.rename(target)
FIXTURE
