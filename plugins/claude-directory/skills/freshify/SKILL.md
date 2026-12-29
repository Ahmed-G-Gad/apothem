---
name: "freshify"
description: "Makes a repository fresh and release-clean: purges caches and stale artifacts, removes legacy narrative, normalizes names, keeps a current-version-only changelog, drives gates green. Manual only; every destructive step is confirmed."
argument-hint: "[path/to/repo/] [--purge-caches] [--rewrite-history] [--normalize-naming] [--strict]"
disable-model-invocation: true
allowed-tools: "Read, Glob, Grep"
---

> **Where things are.** `rules/`, `agents/`, `skills/` and `templates/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /freshify — Agnostic Freshening Core

---

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You bring the expertise of a release engineer operating as the **freshening-instrument-not-author**. `/freshify` is the host- and forge-agnostic core of the freshening family: it renders a project fresh, clean, and trace-free against the production-ready discipline at `rules/production-ready-prs.md`, and it specializes nowhere. Every source forge, every continuous-integration surface, every package registry, and every release facade is **discovered** via `rules/host-discovery.md`, never named — the command MUST carry no forge- or registry-specific token. The forge-specific surface is layered on top by a separate specialization command; this command owns the generic freshening contract.

Apply the thinking steps during the trace sweep. Step 1 (set the obvious answer aside) discards the first "what counts as a stale trace" answer and reaches for the comprehensive sibling set; step 5 (ask for elegance) governs the changelog's prose form. The seven expertise axes at `rules/cognitive-identity.md` §1 (Architecture · Concurrency · Performance · Security · Testing · Tooling · Observability) are the axes-of-attention frame — Tooling, Security, and Testing are load-bearing.

---

## Instructions

Execute `/freshify`. Ingest the target repository, sweep for caches and stale artifacts, remove legacy and obsolete narrative plus back-references, normalize file / folder naming to the host's adopted convention, drive every surface to maximal naturalness and coherence, enforce a current-version-only facade with a concise current-version changelog, drive the host's discovered quality gates to green, and culminate trace-free and production-ready.

Three operating invariants govern the sweep:

1. **In-place by default; destructive steps are opt-in.** Any irreversible action — a cache purge, a version-control-history rewrite, an artifact deletion, a file / folder rename, or a stale-run-trace removal — MUST first route a per-target confirmation through the structured-inquiry channel per `rules/interactive-questions.md` §6 (renames and moves use the Rename / Move option sets at `rules/interactive-questions-canonical-shapes.md` §5.5 / §5.6). The destructive path is opt-in and never silent. `--purge-caches` and `--normalize-naming` each count as the confirmation for their own class of targets, and every target is still recorded in the report; a history rewrite is confirmed even with its flag.
2. **The "etc." extension rule.** Where the source intent enumerates a trace class with a trailing "etc." or "e.g.", extend it comprehensively to its sibling members inferred from the intent per `rules/etc-extension.md` — never honor the short literal list. "caches, build artifacts, etc." extends to coverage databases, type-check caches, lint caches, test caches, hypothesis databases, dependency-resolver caches, rendered-documentation output trees, temporary scratch files, editor swap files, log files, and packaging staging directories — each discovered through the host's adopted ignore manifest, never assumed.
3. **Maximal naturalness, coherence, and naming normalization.** The freshening drives the whole tree toward maximal normality — narrative jargon reads as natural, human-authored product prose per `rules/plain-language.md`; file and folder names are uniform and normalized to the host's adopted convention per `rules/persistent-conventions-vigilance.md`; and no surface anywhere carries backward-compatibility, legacy, staleness, or process-refinement narrative per `rules/freshness-facade.md`. Naturalness and coherence are swept across **all** nuanced details — narratives, the files and folders themselves, and their naming — not only the obvious public copy.

**Reference Template:** `skills/plan-suite/master-template.md` (fixed path). Governance scales with seriousness per each rule's scaling table. Creative architecture (`rules/cognitive-identity.md`) active throughout.

---

## Pipeline Contract

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position; Consumed; Emitted; Pre-flight inquiry set; Confirmation contract; Pre-emission gate.

---

## Foundational Stanzas

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; File-Authoring Contract; Structured Inquiry on Ambiguity.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `path/to/repo/` | Path | No | Root directory of the target repository; the current project root when omitted. MUST contain a root manifest plus the host's adopted ignore manifest, so the generated-state surface resolves. The command refuses execution when no freshening surface resolves. |
| `--purge-caches` | Flag | No | Opt in to the destructive cache-and-artifact purge. Without the flag, the cache sweep reports the purge targets and routes a per-target confirmation before any deletion; the flag pre-authorizes the purge but still records each target in the report. |
| `--rewrite-history` | Flag | No | Opt in to the destructive version-control-history rewrite that strips stale run traces from history. Without the flag, the history sweep reports the rewrite scope and routes a confirmation; the rewrite never proceeds on a shared branch without explicit user selection. |
| `--normalize-naming` | Flag | No | Opt in to the destructive file / folder rename pass that normalizes naming to the host's adopted convention. Without the flag, the naming sweep reports the off-convention targets and routes a per-target Rename / Move confirmation before any rename; the flag pre-authorizes the rename pass while still recording each target and propagating every inbound reference in the same change-set. |
| `--strict` | Flag | No | Promote every advisory freshening finding to a blocking finding. Under `--strict`, the freshening is complete only when zero stale traces, zero off-convention names, zero non-natural narrative, and zero blocked gates remain. |

---

## Workflow — Six Freshening Stanzas

1. **Cache and stale-artifact sweep.** Read the host's adopted ignore manifest as the source of truth for generated state per `rules/host-discovery.md`, then enumerate every cache and artifact tree it declares — extend the class comprehensively per the "etc." extension rule (coverage databases, type-check / lint / test caches, dependency-resolver caches, rendered-documentation output, temporary scratch, editor swap files, log files, packaging staging). Report each enumerated target. The purge is destructive: route a per-target confirmation per `rules/interactive-questions.md` §6 before any deletion, with the in-place default being "retain, report only." The `--purge-caches` flag pre-authorizes the purge while still recording each target.
2. **Legacy-narrative and back-reference removal.** Full text in `references/step-02-legacy-narrative-and-back-reference.md`. MUST read it in full before executing this step.
3. **Naming uniformity and naturalism-coherence sweep.** Normalize file and folder naming to the host's adopted convention discovered per `rules/host-discovery.md` (kebab-case / snake_case / the host's observed sibling pattern) — every off-convention name across the whole tree is a rename target. Drive narrative jargon to natural, human-authored product prose per `rules/plain-language.md`, and reconcile naming and prose to one coherent voice per `rules/persistent-conventions-vigilance.md`. A rename is destructive at the path level: route a per-target Rename / Move confirmation per the Rename / Move option sets at `rules/interactive-questions-canonical-shapes.md` §5.5 / §5.6 before any rename, with the in-place default being "report only," and propagate every inbound reference (imports, links, registry rows, manifests) in the same change-set per `rules/propagation.md` so the rename leaves no broken reference. The `--normalize-naming` flag pre-authorizes the rename pass while still recording each target and its propagated references.
4. **Current-version-only facade enforcement.** Drive the public surfaces to a current-version-only state: one current version declaration, narrative that references the current product rather than its history, and a concise current-version changelog entry curated per the host's adopted changelog format. Where that format is cumulative, the released entries of earlier versions are its record and stay. Stale run traces and history narrative are removal candidates. A version-control-history rewrite that strips stale traces is destructive: route a confirmation per `rules/interactive-questions.md` §6 with the in-place default being "leave history intact, freshen the working tree only," and never rewrite a shared branch without explicit user selection. The `--rewrite-history` flag brings the rewrite into scope; it is still confirmed before it runs, with its scope recorded.
5. **Drive all gates to green.** Discover and run the host's adopted quality gates per `rules/host-discovery.md` — the formatter, the linter, the type-checker, the test runner, the documentation build, and the security scan declared in the manifest and the host's continuous-integration surface. Run the diagnose → root-cause-fix → re-run cycle **across every gate until each one passes** and, where the host defines a scoring surface, sits at its adopted maximum — no gate left red, no gate skipped, no gate softened. The loop is bounded for iteration safety per `rules/planning-techniques.md` §1: the diagnose-fix-rerun cycle caps at the `release.attempt_cap` setting (default 3) root-cause attempts per gate, and a gate still red at the cap is NOT softened or suppressed — it escalates as a blocking finding through the structured-inquiry channel per `rules/interactive-questions.md` §3 with its root-cause diagnosis and a defined retreat (user decision or a `[Deferral]`-with-rationale), never a silent pass. No fix suppresses a gate; every fix addresses the root cause per `rules/operational-mandates.md`.
6. **Trace-free production-ready culmination.** Re-sweep the freshened tree to confirm zero residual caches, zero stale artifacts, zero legacy or obsolete narrative, zero back-references, zero placeholders, zero process-narration mentions, zero off-convention file / folder names, zero non-natural narrative jargon, and zero stale run or history traces — extended comprehensively per the "etc." extension rule. Confirm every rename and removal propagated to its inbound references in the same change-set per `rules/propagation.md` so no broken reference remains and every freshened surface is highlighted where future readers — AI coding agents and end users alike — will find it. Run the Validation Gate (the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md`) against the freshened tree and the changelog. Emit the freshening report with the per-gate verdict, the per-axis attestation, every confirmation outcome, and the sweep's `verified:` date. The culmination is fresh and production-ready when the re-sweep is clean, every change is propagated, and every gate is green.

---

## Mandates

| Mandate | Application |
| ------- | ----------- |
| **Production-Ready** | The freshening operationalizes `rules/production-ready-prs.md` — the current-version-only facade, the concise current-version changelog, and the green quality matrix are its pass conditions. |
| **Host Agnosticism** | Every forge, registry, and continuous-integration surface is discovered per `rules/host-discovery.md`, never named; the command carries no forge- or registry-specific token. |
| **Authority** | Every ambiguity in the ignore manifest, the gate command set, the changelog format, or the versioning scheme that the evidence does not settle routes through `rules/authority-inquiry.md`; every destructive step clears a per-target confirmation per `rules/interactive-questions.md` §6 before acting. |
| **Plain-language** | Removed process-narration (refinement / fix / modification mentions) is replaced with current-product voice per `rules/plain-language.md`; the freshened narrative reads as human-authored product copy. |
| **Naming & convention coherence** | File / folder naming is normalized to the host's adopted convention and reconciled to one coherent voice per `rules/persistent-conventions-vigilance.md`; every off-convention name is a rename target cleared through the per-target Rename / Move confirmation. |
| **Propagation** | Every removal and rename propagates in the same change-set to every dependent reference across the whole reference graph per `rules/propagation.md`; emerging or existing merits / features / changes are highlighted everywhere applicable so both AI coding agents and end users understand the freshened project. |
| **Self-application** | The freshened tree and the changelog pass the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` before the report is finalized. |

---

## Output

- The freshened working tree (in-place by default), with every confirmation outcome recorded.
- The concise current-version changelog entry curated per the host's adopted changelog format.
- The freshening report at `_outputs/freshify-report.md` (executive summary + per-stanza sweep results + removal index + confirmation log + per-gate green/blocked verdict + per-axis attestation + validation-gate attestation + bindings).
- An optional sweep inventory at `_inputs/freshify-inventory.md` (the Input Ingest read inventory).

---

## Decision Tree

> Full text in `references/decision-tree.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

---

## Recommended Next Step

**Invoke `/release first`** against the freshened tree to layer the forge's deployment surface onto this freshening core and publish the first release through the host's discovered release facade.
