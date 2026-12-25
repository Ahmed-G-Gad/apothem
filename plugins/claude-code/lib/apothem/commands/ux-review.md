---
name: "ux-review"
version: "0.1.0"
updated: "2026-12-23"
description: "Reviews a repo's developer experience as a first-time user: CLI, errors, install, docs. Use for 'review the CLI UX'."
argument-hint: "<path/to/repo/> [--focus SURFACE] [--dry-run]"
disable-model-invocation: false
portability: "universal"
allowed-tools: "Read, Glob, Grep, Agent"
---

# /ux-review — Developer-Experience Review (CLI · Install · Docs · Errors)

---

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

**Pipeline position.** The audit chain's developer-experience slot. It consumes the deployed host repository plus its user-facing surfaces and emits the developer-experience findings ledger the audit chain phase aggregates alongside sibling reviews (`/a11y-audit`, `/docs-review`, etc.). It modifies no source.

**Audit-chain sequence.** Position **4 of 9**. **Upstream:** `/architecture-review`. **Downstream:** `/a11y-audit`. Sequence: `/code-audit → /security-audit → /architecture-review → /ux-review → /a11y-audit → /docs-review → /dependency-audit → /supply-chain-audit → /threat-model-audit`.

**Handoff Manifest.**

- **Consumed.** The deployed repository at the supplied path — the installed CLI binary, the install/update/uninstall scripts at the repo root, the rendered documentation site (or the source Markdown when no site is built), the README header, and every CLI subcommand's `--help` output. When a Handoff Manifest exists at `_inputs/handoff-manifest.yml`, the upstream design artifact's CLI-surface declarations are honored as the adopted contract the review measures against.
- **Emitted.** The findings ledger at `_inputs/ux-review-findings.md` carrying per-finding severity (HIGH/MEDIUM/LOW), concrete-driver rationale, observed surface (file path + line range or CLI invocation + stderr capture), and proposed remediation. The downstream audit-chain phase reads it as one of N sibling review outputs.

**Pre-flight inquiry.** Phase 0 emits the typed inquiry set per `rules/authority-inquiry.md`. Every scope ambiguity — target shell (POSIX, PowerShell or both), the documentation site's rendered URL when build artifacts are absent, the supported-versions matrix, the deployment mode (local checkout / installed binary / containerized) — that the evidence does not settle surfaces with the three-segment option annotation per `rules/interactive-questions.md` §3.

**Pre-emission gate.** Phase 4 runs the fifteen-bar pre-emission gate (`rules/pre-emission-gate.md`) over the candidate ledger; the attestation block is recorded inside it and surfaced in the Handoff Manifest; any bar failure blocks promotion until resolved per the iterate-on-failure protocol.

### Inquiry Cadence

Ask through the structured channel, never in free-form prose, whenever a call is genuinely uncertain: the review scope, a severity on a boundary, or a gate bar marked `n/a`. Each question carries the three-segment body per `rules/interactive-questions.md` §3 (`rationale:` / `recommendation:` / `default-pointer:`); every non-neutral recommendation cites a concrete-driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1. Batch questions up to the harness's own per-call limit; never trade a needed question for fewer interruptions.

---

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

Run the real CLI and, for web surfaces, render the real page when a terminal, browser or desktop-control capability is available: invoke `--help`, a typo, a missing argument and a normal run, and record the actual output rather than inferring it from source. Fall back to reading the source when no such capability exists, and say so. Judge the Phase 0 CLI surface against the project's own documented CLI convention and its platform's (a PowerShell module follows PowerShell's). Where both are silent, apply clig.dev and the GNU Coding Standards:

- **Argument naming.** Short flags single-character and conventional (`-h` help, `-v` verbose, `-f` force, `-o` output, `-q` quiet). Long flags kebab-case, descriptive, paired with short flags where the short flag exists. Boolean flags read as predicates (`--dry-run`, `--no-color`); valued flags carry their value separator (`--output=PATH` or `--output PATH` per the host's adopted style).
- **Help text.** Each `--help` opens with a one-line synopsis, then a one-paragraph description, then a flag table, then an examples block, then a `See also:` list. Long help stays readable: it goes through a pager only when stdout is a terminal. `-h` is a synonym for `--help`.
- **Error messages.** Errors land on stderr (not stdout); the exit code is non-zero and documented; the message names what failed, why, and what the user can do next (NN/g heuristic 9 — error recognition and recovery). Stack traces are suppressed unless `--verbose`/`--debug`; the user-facing form is one or two sentences with a remediation pointer.
- **Progress indicators.** Long-running operations (install, build, network sync) emit progress to stderr at a cadence matching duration — sub-second operations emit none, multi-second emit a spinner or bar, multi-minute emit elapsed-time + ETA.
- **Standard streams.** Result to stdout; diagnostics (errors, warnings, progress) to stderr; stdin read when designed to compose in pipelines. The exit code is the success signal (0 success; non-zero failure with the failure class encoded per the host's exit-code catalog).
- **TTY-awareness.** Color enabled when stdout is a TTY and `NO_COLOR` is unset or empty (per `https://no-color.org/`); disabled when output is redirected. Progress indicators degrade gracefully when stderr is not a TTY.

Externalize the CLI walk at `_inputs/ux-review-cli-walk.md`.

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

The audit-chain phase skeleton lives at `skills/ecosystem-audit/SKILL.md` §Audit-Fortress Phase Skeleton; this command's parameter-table row specifies its deltas — `tools-probed:` CLI-ergonomics walker · installation-flow probe · error-recovery walk · documentation-discoverability sweep · `borderline-classes:` surface-gap disposition (inventory completeness) · `focus-semantics:` `--focus SURFACE` restricts the walk to a single named surface (cli / install / docs / errors) · `pipeline-tail-handoff:` findings go to `/a11y-audit` and to remediation.

---

## Output

- The findings ledger at `_inputs/ux-review-findings.md` (executive summary + severity classification method + per-surface findings + per-shell parity findings + validation-gate attestation + bindings).
- The updated Handoff Manifest at `_inputs/handoff-manifest.yml` (findings-ledger path + finding counts by severity + gate attestation block).
- An optional input-inventory at `_inputs/ux-review-inventory.md` (Phase 0).
- Optional per-phase walk files at `_inputs/ux-review-{cli-walk,install-walk,docs-sweep}.md`.

---

## Recommended Next Step

Invoke `/a11y-audit` to advance the audit-chain sequence — the successor in the nine-command audit chain.

## Bindings

- **Drives →** `commands/a11y-audit.md` (audit-chain next-step). The consuming suite's developer-experience review slot (the audit chain phase aggregates this ledger alongside sibling outputs). Every subsequent remediation pass in the host repository (HIGH findings block release-tier governance per `rules/production-ready-prs.md` §7 CI-Green Discipline). The maintainer-facing remediation backlog the host tracks against the ledger.
- **Driven by ←** `commands/architecture-review.md` (audit-chain upstream).
- **Satisfies →** The audit-chain command catalog's developer-experience slot. The `commands/README.md` command catalog's Audit/review-passes row for `/ux-review`. The consuming suite's developer-experience acceptance criteria.
- **Established by ↑** clig.dev Command Line Interface Guidelines (the CLI-ergonomics rulebook this command projects). The Nielsen Norman Group ten usability heuristics (the documentation-discoverability and error-recovery rulebook). The GNU Coding Standards (argument naming, short/long flag parity, standard-stream discipline). The `commands/README.md` command catalog. `rules/cognitive-identity.md` §1 (the Senior DX Engineer role's cognitive-insurgent posture).
- **Gated by ←** The deployed-repository presence (at least one user-facing surface). The harness's Agent + structured-inquiry + Read + Write tool surface. The consuming suite's spec approval of the audit-chain catalog.
- **Cross-bound with ↔** Sibling review commands (`/a11y-audit`, `/docs-review`, and other audit-chain siblings — each emits a findings ledger the audit chain aggregates). `commands/plan-execute.md` (the audit chain phase invokes this command). `rules/production-ready-prs.md` (§6 Modern Project Surface — the install/update/uninstall/README-header/install-guide surfaces this command audits). `rules/production-ready-prs-surfaces.md` (§6.1–§6.7 the audit measures against). `rules/code-craft-markdown.md` (the documentation-discoverability sweep applies its purpose-driven-structure and link-discipline rules). `rules/interactive-questions-canonical-shapes.md` (§3.2.1 concrete-driver classes ground every severity classification). `rules/authority-inquiry.md` (review-scope ambiguities route through the channel). `rules/pre-emission-gate.md` (fifteen-bar validation). `skills/ecosystem-audit/SKILL.md` (audit-chain phase skeleton home).
