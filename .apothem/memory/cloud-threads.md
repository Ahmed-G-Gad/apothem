---
name: cloud-threads
description: How to set up and use a fresh cloud clone of this repository, and what the cloud session cannot do
metadata:
  type: reference
---

# Cloud threads

**Roles.** GitHub holds the working copy and its history. Google Drive is storage only, for files that must not be
public: source PDFs, private notes, sensitive files. Read or write Drive only when a task needs such a file. A
thread that finds private material in a tracked file moves it out before it commits.

**Setup.** A cloud clone is shallow and has almost no release tags. Some tests compare the tree with release tags,
so fetch them. Tested on a fresh clone on 2026-12-25 (about 15 seconds):

```bash
git fetch -q --tags --depth=1 origin
python3 -m venv .venv
.venv/bin/pip install -q -e ".[dev]" pre-commit
npm ci --prefix site --no-audit --no-fund
```

Run `git fetch --unshallow origin` when a task needs the history.

**Checks.** Run the gates in `AGENTS.md` through `.venv/bin/python -m`. The full suite has more than 16,000 tests:
split it by folder under `tests/`, and give each `pytest` run its own `--basetemp`. Run the tests in place, because
`tests/conftest.py` keeps them out of the real home folder.

**Limits seen on 2026-12-25.** The cloud GitHub access serves REST through `gh api`; `gh pr`, `gh run` and GraphQL
are refused. It also refuses repository settings (description, topics), Pages status and deleting refs outside
`refs/heads/`. It adds an AI credit footer to any pull request text it writes. The maintainer does those steps.
The Google Drive connector takes files up to about 7 MB.

**Nothing uncommitted survives.** Push work in progress to the thread's branch. State goes in `.apothem/`, and is
committed only when the maintainer says so.
