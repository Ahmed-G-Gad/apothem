---
name: "ux-review"
description: "Reviews a repo's developer experience as a first-time user: CLI, errors, install, docs. Use for 'review the CLI UX'."
argument-hint: "<path/to/repo/> [--focus SURFACE] [--dry-run]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep, Agent"
---

> **Where things are.** `rules/`, `agents/`, `skills/` and `templates/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /ux-review — Developer-Experience Review (CLI · Install · Docs · Errors)

---

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You bring the expertise of a senior developer-experience engineer, operating from the **first-time-user posture**. Read every surface — CLI invocation, install transcript, README header, error message, progress indicator, documentation nav — as the user's *first encounter* with the repository. The maintainer's familiarity is the enemy of clarity: what reads as obvious to the author is opaque to the user landing cold.

Apply the thinking steps. Step 1 (set the obvious answer aside) and step 5 (ask for elegance) are non-negotiable; steps 2–4 fire on every non-trivial usability decision per the rule's §2 non-trivial heuristic.

### When not to use

Read-only. Screen and visual critique belongs to the design-critic agent.

---

## Instructions

Execute `/ux-review`: ingest the deployed repository (the user-facing artifact set — installed binaries, install scripts, documentation site, CLI surface), apply the five review phases below, and emit a severity-ranked findings ledger at the consuming suite's `_inputs/ux-review-findings.md` ready for audit-chain consumption.

**Reference frame.** clig.dev (Command Line Interface Guidelines) is the CLI-ergonomics rulebook; the Nielsen Norman Group ten usability heuristics govern documentation discoverability and error-recovery affordances; the GNU Coding Standards govern argument naming, short/long flag parity, and standard-stream discipline. Governance scales with seriousness per the seriousness-scaling discipline.

**Screen critique handoff.** When the request asks for visual critique of a rendered screen (a web page, a screenshot, or UI component code) rather than the CLI, install, docs-discoverability, or error surfaces, the command by default hands that critique to the `design-critic` subagent through the Agent tool, which looks at the screen with fresh eyes. Record its ranked fixes as `F-<N>` entries whose Observed Surface cites the `design-critic` report, and note the handoff in §1 Executive Summary. Documentation discoverability (navigation, TOC, search, landing-page structure) stays in Phase 3 and is not handed off. For one small component, or where no subagent can start, critique it inline and say so in the ledger's §1 Executive Summary.

---

## Pipeline Contract

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position; Audit-chain sequence; Handoff Manifest; Pre-flight inquiry; Pre-emission gate; Inquiry Cadence.

---

## Foundational Stanzas

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; File-Authoring Contract; Structured Inquiry on Ambiguity.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `path/to/repo/` | Path | Yes | Root of the deployed host repository. MUST contain at least one user-facing surface: an installed CLI binary on PATH, a CLI entry-point declared in the project manifest, install scripts, or a documentation site. A missing README is a finding, not a refusal. So is a missing way to install, update or uninstall software the project ships for installation; a package manager's own commands count as that way, and scripts are expected only where the project uses them (`rules/production-ready-prs-surfaces.md` §6). |
| `--focus SURFACE` | Enum | No | Restrict the review to one surface from `{cli, install, docs, errors, all}`. Default `all`. Useful for a targeted re-run after a prior cycle resolved findings on some surfaces. |
| `--dry-run` | Flag | No | Enumerate the review surfaces the command would walk and the inferred severity buckets without committing the ledger. Reports the surface inventory, the deployed-binary presence check, and the SOTA reference frame the run would apply. |

---

## Workflow — Five Phases

### Phase 0 — Input Ingest

Read the deployed repository in full. Deploy a Research Team — one agent per surface (CLI binary + `--help` transcripts, install/update/uninstall scripts, README + docs site, error-message corpus). Each agent returns a structured summary within the `research` entry of the `agents.return_contract_tokens` setting (default 500), required fields `status` · `surface-inventory` · `evidence-pointers` · `gaps`.

**Required reads.**

- **CLI surface.** The installed CLI binary; every subcommand's `--help` and `-h` output; the project manifest's entry-point declaration; sibling CLI tools the repository ships (auto-update, dev-loop helpers).
- **Installation surface.** the install, update and uninstall scripts, wherever the project keeps them (found per `rules/host-discovery.md`); any `CONTRIBUTING.md` install section; the README's `## Install` section per `rules/production-ready-prs-surfaces.md` §6.6.
- **Documentation surface.** The README header (logo, badges, nav strip); the documentation-site landing page (or docs source when no rendered site exists); TOC/sidebar; the search affordance; the supported-versions matrix; cross-references between pages.
- **Error-message corpus.** Every error message the CLI emits across the failure-mode catalog (invalid argument, missing prerequisite, network failure, permission denied, file-not-found, malformed input).

**Externalize the inventory** at `_inputs/ux-review-inventory.md` (free-form `{kebab-case-topic}.md` per `rules/context-management-scratch.md` §1).

### Phase 1 — CLI-Ergonomics Walk

> Full text in `references/step-02-cli-ergonomics-walk.md`. MUST read it in full before executing this step.

### Phase 2 — Installation-Flow + Error-Recovery Audit

Walk the installation flow as a first-time user. Audit each install path the project supports (by default those at `rules/production-ready-prs-surfaces.md` §6.6: one-shot installer, manual install, verify install). An item below about a script or an auto-update tool applies only where the project ships one; for a package-manager install, check that the documented commands work:

- **Prerequisite discovery.** Scripts fast-fail with a named missing prerequisite when the host lacks required tooling (for example a runtime, a shell version or a download tool). The error names the prerequisite, the installation pointer (vendor URL or package-manager invocation), and the re-run option.
- **Idempotency.** Re-running on an existing checkout fast-forwards rather than failing or duplicating per §6.1; the script reports what was found, updated, and skipped.
- **Environment-variable configurability.** Install destination, remote URL, target ref, skip flags configurable via env vars; the names and defaults documented in the script header comment and the README's `## Install` section.
- **Update path.** The auto-update tool is read-only by default; a single invocation MUST NOT mutate the working tree without explicit `--apply`/`-Apply`. Surface silent mutation as a HIGH finding (authority-inquiry).
- **Uninstall affordances.** The uninstall scripts confirm before destructive action; default to a timestamped backup; refuse unsafe targets (`$HOME`, `/`, empty path, sentinel-file fail). Surface missing confirmation as a HIGH finding.
- **Error-recovery affordances.** On mid-install failure, the script names what succeeded, what failed, and how to recover or retry (NN/g heuristic 9). Cryptic Bash/PowerShell tracebacks surface as MEDIUM findings.
- **Per-shell parity.** Where the project ships an installer for more than one shell (for example a POSIX and a PowerShell one), they cover the same configuration surface, emit the same diagnostic vocabulary (the same error class → the same user-facing form in both shells), and reach the same post-install state. Divergence in flag names, env-var names, or post-install verification surfaces as HIGH per the systemic-participation convention-divergence class.

Externalize the install walk at `_inputs/ux-review-install-walk.md`.

### Phase 3 — Documentation-Discoverability Sweep

Apply the NN/g ten usability heuristics against the Phase 0 documentation surface:

1. **Visibility of system status** — a reader can tell the project's current version and state from the README header, in the project's own header design; a badge appears only with a live source (`rules/production-ready-prs-surfaces.md` §6.5).
2. **Match between system and real world** — vocabulary matches the user's mental model (domain terms over implementation terms; concrete examples over abstract descriptions).
3. **User control and freedom** — every documented operation has its inverse documented (install→uninstall; enable→disable; create→delete).
4. **Consistency and standards** — sibling pages share heading hierarchy, code-block conventions, and cross-reference shape per `rules/code-craft-markdown.md` §8.
5. **Error prevention** — common pitfalls documented before they fire (the `## Install` section names the prerequisite-discovery failure mode; where the project ships an auto-update tool, the page says it is read-only by default).
6. **Recognition rather than recall** — navigation surfaces (TOC, sidebar, search) expose the full scope at every page; the user does not memorize a path to the next page.
7. **Flexibility and efficiency of use** — quickstart paths coexist with deep-dive paths; expert users reach the reference without traversing the tutorial.
8. **Aesthetic and minimalist design** — pages carry purpose-driven structure per `rules/code-craft-markdown.md` §1; filler/throat-clearing/restatement is absent.
9. **Help users recognize, diagnose, and recover from errors** — every documented error links to a recovery procedure; the error itself names the recovery path.
10. **Help and documentation** — a `## Troubleshooting` section (or equivalent) covers the failure-mode catalog; the contribution and support pages the project uses (for example `CONTRIBUTING.md` and `SUPPORT.md`) are current.

For each heuristic, record a verdict (PASS / FAIL / N/A-with-reason) and, on FAIL, the observed surface plus a severity classification. Externalize the docs sweep at `_inputs/ux-review-docs-sweep.md`.

### Phase 4 — Findings Emission + Validation Gate

Emit `_inputs/ux-review-findings.md` with sections:

1. **`## §1 Executive Summary`** — the review's mission + review-surface inventory + finding count by severity (HIGH/MEDIUM/LOW).
2. **`## §2 Severity Classification Method`** — the three severity classes and the concrete-driver classes (`rules/interactive-questions-canonical-shapes.md` §3.2.1) grounding each: HIGH cites class 2 (named risk), 3 (named constraint), or 5 (rule citation against a binding rule); MEDIUM cites class 6 (observed state) measured against a convention; LOW cites class 6 against a recommendation rather than a binding.
3. **`## §3 CLI-Ergonomics Findings`** — per-finding entries from the Phase 1 walk.
4. **`## §4 Installation-Flow + Error-Recovery Findings`** — per-finding entries from the Phase 2 audit.
5. **`## §5 Documentation-Discoverability Findings`** — per-finding entries from the Phase 3 sweep, organized by heuristic.
6. **`## §6 Per-Shell Parity Findings`** — per-finding entries naming POSIX/PowerShell divergence.
7. **`## §7 Validation Gate Outcome`** — the fifteen-bar attestation block (`rules/pre-emission-gate-bars.md` §2).
8. **`## §8 Bindings`** — the ledger's own outward bindings.

Each finding carries `**F-<N>** [SEVERITY] <one-line summary>` followed by Observed Surface (file path + line range or CLI invocation + transcript) + Reference Frame (clig.dev section / NN/g heuristic / GNU Coding Standards section) + Concrete-Driver Rationale + Proposed Remediation.

Apply incremental generation (`rules/large-files.md`) past the `files.large_output_lines` setting (default 500). Run the fifteen-bar pre-emission gate; iterate on failure per `rules/pre-emission-gate-bars.md` §3.

---

## Critical Rules

- **NEVER fabricate observations** — every finding cites a concrete observed surface; surfaces not present in the deployed repository route to inquiry or surface as a `gaps` entry in the Phase 0 inventory.
- **NEVER mutate the host repository** — read-only review; the ledger is the sole emission.
- **NEVER classify a finding without a concrete-driver class** — classifications without a class 2/3/5/6 citation are non-conformant (`rules/interactive-questions-canonical-shapes.md` §3.2.1).
- **NEVER use a vague-rationale phrase as the sole severity justification** — the `rules/interactive-questions-canonical-shapes.md` §3.2.2 forbid list applies.
- **NEVER emit a ledger without the validation-gate attestation** — the Phase 4 gate is non-optional.
- **Per-file destructive-op floor.** Inapplicable — the command is read-only against the host repository.

---

## Decision Tree

> Full text in `references/decision-tree.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

---

## Output

- The findings ledger at `_inputs/ux-review-findings.md` (executive summary + severity classification method + per-surface findings + per-shell parity findings + validation-gate attestation + bindings).
- The updated Handoff Manifest at `_inputs/handoff-manifest.yml` (findings-ledger path + finding counts by severity + gate attestation block).
- An optional input-inventory at `_inputs/ux-review-inventory.md` (Phase 0).
- Optional per-phase walk files at `_inputs/ux-review-{cli-walk,install-walk,docs-sweep}.md`.

---

## Recommended Next Step

Invoke `/a11y-audit` to advance the audit-chain sequence — the successor in the nine-command audit chain.
