## Pipeline Contract

**Pipeline position.** The audit chain's developer-experience slot. It consumes the deployed host repository plus its user-facing surfaces and emits the developer-experience findings ledger the audit chain phase aggregates alongside sibling reviews (`/a11y-audit`, `/docs-review`, etc.). It modifies no source.

**Audit-chain sequence.** Position **4 of 9**. **Upstream:** `/architecture-review`. **Downstream:** `/a11y-audit`. Sequence: `/code-audit → /security-audit → /architecture-review → /ux-review → /a11y-audit → /docs-review → /dependency-audit → /supply-chain-audit → /threat-model-audit`.

**Handoff Manifest.**

- **Consumed.** The deployed repository at the supplied path — the installed CLI binary, the install/update/uninstall scripts at the repo root, the rendered documentation site (or the source Markdown when no site is built), the README header, and every CLI subcommand's `--help` output. When a Handoff Manifest exists at `_inputs/handoff-manifest.yml`, the upstream design artifact's CLI-surface declarations are honored as the adopted contract the review measures against.
- **Emitted.** The findings ledger at `_inputs/ux-review-findings.md` carrying per-finding severity (HIGH/MEDIUM/LOW), concrete-driver rationale, observed surface (file path + line range or CLI invocation + stderr capture), and proposed remediation. The downstream audit-chain phase reads it as one of N sibling review outputs.

**Pre-flight inquiry.** Phase 0 emits the typed inquiry set per `rules/authority-inquiry.md`. Every scope ambiguity — target shell (POSIX, PowerShell or both), the documentation site's rendered URL when build artifacts are absent, the supported-versions matrix, the deployment mode (local checkout / installed binary / containerized) — that the evidence does not settle surfaces with the three-segment option annotation per `rules/interactive-questions.md` §3.

**Pre-emission gate.** Phase 4 runs the fifteen-bar pre-emission gate (`rules/pre-emission-gate.md`) over the candidate ledger; the attestation block is recorded inside it and surfaced in the Handoff Manifest; any bar failure blocks promotion until resolved per the iterate-on-failure protocol.

### Inquiry Cadence

Ask through the structured channel, never in free-form prose, whenever a call is genuinely uncertain: the review scope, a severity on a boundary, or a gate bar marked `n/a`. Each question carries the three-segment body per `rules/interactive-questions.md` §3 (`rationale:` / `recommendation:` / `default-pointer:`); every non-neutral recommendation cites a concrete-driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1. Batch questions up to the harness's own per-call limit; never trade a needed question for fewer interruptions.

## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task exceeding this command's mission (a developer-experience review ledger for a deployed host repository). Refusal is explicit: name what was refused, name the mission boundary crossed, and surface an escalation option through the structured-inquiry channel. REFUSE review of a repository with no user-facing surface at all (no CLI, no install scripts, no documentation) — route through the deployment pipeline first; when only some are missing, review the rest and record each absence as a finding, never as a fabricated observation. REFUSE review whose target surface exceeds the `--focus` scope when the flag is set.

### Output Surface

The ledger lands at the consuming suite's `_inputs/ux-review-findings.md` per the suite-locality invariant (`rules/context-management-scratch.md` §2); the Handoff Manifest update is suite-internal. With no suite (none named, and none this session is working in), the review folder `<project-root>/.apothem/plans/<YYYY-MM-DD>-review-<slug>/` stands for the suite: create it with `_inputs/` and `_outputs/`, or reuse the one this review already has. In a git project, before the first write, run `git check-ignore -q .apothem/private` at the project root; when it fails, add the `.gitignore` block of `rules/canonical-layout.md` §8, which a read-only command may do too, and tell the user. NEVER write outside the suite folder; NEVER modify any artifact in the host repository under review (the review is read-only against the host).

### File-Authoring Contract

Every host-repository quote (a snippet from `scripts/installer/install.sh`, a `--help` transcript, a README header excerpt) is documentary; the host artifact is unmodified.

### Structured Inquiry on Ambiguity

Route through the structured-inquiry channel with the three-segment annotation (`rules/interactive-questions.md` §3) on any question the evidence does not settle about review scope, target-shell selection, severity classification, or any branch-point that materially affects findings. Free-form prose questions as primary input are forbidden. NEVER fabricate observations against surfaces not present in the deployed repository.
