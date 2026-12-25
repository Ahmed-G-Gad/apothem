# bin/

`apothem.mjs` is the npm launcher: the root `package.json` maps the `apothem` command
to it, so `npx @ahmed-g-gad/apothem <command>` (or `npx github:ahmed-g-gad/apothem`)
runs the CLI from the downloaded package.

It finds Python 3.10 or newer, puts the vendored dependencies and then the engine on
`PYTHONPATH`, and runs `python -m apothem` with your arguments. The engine needs the
`click` and `rich` packages, and prints the `pip` command when they are missing.

- **Which Python:** the first that works of `APOTHEM_PYTHON`, `python3`, `python` and
  `py -3`. Only full paths in `PATH` are searched, never the current folder, and the
  Microsoft Store stub is skipped. Give `APOTHEM_PYTHON` a full path or a bare name; a
  relative path is ignored.
- **Exit code:** the engine's. When the launcher itself fails, it exits 1 with a message
  on stderr.
- **Requirements:** Node 18 or newer. The launcher imports only `node:` built-ins; keep
  it that way.

## Changing it

- The Python 3.10 minimum and the Microsoft Store check are also in
  `scripts/installer/install.sh`, `scripts/installer/install.ps1` and
  `src/apothem/hooks/lib/`. Change them together.
- To rename the file, update `bin` in the root `package.json`.
- Check it with `node bin/apothem.mjs --version` and `tests/unit/test_npm_shim.py`. The
  `npm-shim.yml` workflow runs it on Node 18, 20, 22 and 24.
