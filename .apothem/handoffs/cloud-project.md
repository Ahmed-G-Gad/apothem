# Handoff: work on Apothem from cloud threads

Updated 2026-12-29, for any thread that starts without other context.

**State.** `main` holds twenty harness adapters, the rules, skills and commands with the nine expert roles, the
planning life cycle, and this committable workspace. The latest release is v3.0.0 (2026-12-29); `CHANGELOG.md` lists
what `main` has gained since then.

**Where things are.**

| Place | Holds |
| --- | --- |
| GitHub, this repository | The only working copy, and its history. Clone, edit, test and push here |
| `.apothem/memory/` | Working knowledge; start with `MEMORY.md` |
| `.apothem/open-items.md` | What is open, and who must act |

**First steps.**

1. Read `AGENTS.md`, `.apothem/memory/MEMORY.md` and `.apothem/open-items.md`.
2. If the environment has no setup script, run the setup in `.apothem/memory/cloud-threads.md`.
3. Pick an open item, or the task you were given. Work on your thread's branch and open one draft pull request.

**Needs the maintainer's word each time:** a merge, a release or any publishing step, an advisory, closing or deleting
something on GitHub, a paid eval run, and a commit of `.apothem/` state.
