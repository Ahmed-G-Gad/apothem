<!-- SPDX-License-Identifier: MIT -->

### Phase 2 — Installation-Flow + Error-Recovery Audit

Walk the installation flow as a first-time operator. For each install path at `rules/production-ready-prs-surfaces.md` §6.6 (one-shot installer, manual install, verify install), audit:

- **Prerequisite discovery.** Scripts fast-fail with a named missing prerequisite when the host lacks required tooling (git, Python, curl, PowerShell version). The error names the prerequisite, the installation pointer (vendor URL or package-manager invocation), and the re-run option.
- **Idempotency.** Re-running on an existing checkout fast-forwards rather than failing or duplicating per §6.1; the script reports what was found, updated, and skipped.
- **Environment-variable configurability.** Install destination, remote URL, target ref, skip flags configurable via env vars; the names and defaults documented in the script header comment and the README's `## Install` section.
- **Update path.** The auto-update tool is read-only by default per §6.2; a single invocation MUST NOT mutate the working tree without explicit `--apply`/`-Apply`. Surface silent mutation as a HIGH finding (M5 authority-inquiry).
- **Uninstall affordances.** The uninstall scripts confirm before destructive action; default to a timestamped backup; refuse unsafe targets (`$HOME`, `/`, empty path, sentinel-file fail). Surface missing confirmation as a HIGH finding.
- **Error-recovery affordances.** On mid-install failure, the script names what succeeded, what failed, and how to recover or retry (NN/g heuristic 9). Cryptic Bash/PowerShell tracebacks surface as MEDIUM findings.
- **Per-harness parity.** The POSIX `install.sh` and PowerShell `install.ps1` cover the same configuration surface, emit the same diagnostic vocabulary (the same error class → the same operator-facing form across harnesses), and reach the same post-install state. Per-harness divergence in flag names, env-var names, or post-install verification surfaces as HIGH per the systemic-participation convention-divergence class.

Externalize the install walk at `_inputs/ux-review-install-walk.md`.
