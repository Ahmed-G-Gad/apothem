---
name: "dynamism"
description: "Deterministic dynamism: any value a setting, config file, data source or the project's own files can supply is read from there, never written in as a fixed value, and it is read the same way on every run; code does the deterministic steps and the model is used only for judgment; identical inputs give identically shaped output; method, depth and process are chosen to fit each task, with the choice and its reason recorded, so the same inputs give the same choice; version, badge and release displays render from one live source."
pathFilter: "**/README.md, **/__init__.py, **/site/**, **/pyproject.toml, **/*social-card*, **/.github/workflows/release*.yml, **/commands/**/*.md, **/skills/**/SKILL.md, **/agents/**/*.md, **/rules/**/*.md, **/output-styles/**/*.md, **/statuslines/**/*.md, **/.apothem/**"
alwaysApply: false
---

# Rule: Dynamism — Read Values From Their Source, the Same Way Every Time

## Purpose

Adapt to the work without becoming unpredictable. Every value that can change — a count, a threshold, a limit, a model name, a path, a number of agents, a version — comes from the one place that owns it, and the way it is read is fixed, so the same inputs give the same result on every run.

## Obligations

### 1. Never write in a value a source can supply

A value that a setting, a config file, a data source, a manifest or the project's own files can supply MUST be read from there. Writing it in as a fixed value is a defect: counts, thresholds, retry and round caps, size bands, time limits, model or tier names, file paths, agent and panel sizes, versions. In instructions, name the setting and its default — "the `<key>` setting (default N)" — so the reader knows both where the value lives and what it is when unset. When no setting owns a value yet, state the default and that it is a default, never present it as a fixed law.

### 2. Read it the same way every run

Dynamic does not mean improvised. The order in which sources are consulted is fixed and stated (an explicit user choice, then the project's own settings, then the profile, then the documented default), so identical inputs resolve to identical values. A value read from a source is reported with where it came from when it changes the outcome.

### 3. Code for the deterministic steps, the model for judgment

A step whose answer is fixed by its inputs — counting, sorting, validating a schema, checking a path, computing a total, rendering a template — runs as code or a tool call, not as model reasoning. The model is used where judgment is needed: weighing options, reading intent, writing prose, choosing among valid designs. A judgment step states the evidence it used.

### 4. Deterministic output shape

Identical inputs MUST produce identically shaped output. The shape contract binds every authored command, skill, output-style and statusline over its structural signature: the frontmatter key set (where the surface has frontmatter); the ordered H2 heading sequence; the recommended-marker count (`**Recommended**` and the `(Recommended)` postfix, per `rules/interactive-questions-detail.md`); the fenced-code language multiset; the presence of the bindings section; and the terminal next-step form (single, multi or absent, per `rules/recommend-next-step.md`). Output-style and statusline definitions are not terminal surfaces and carry no next-step floor.

Any non-determinism MUST be declared with its source named — a surface that embeds a generation date marks the date as its non-deterministic element. A signature that drifts between identical reads with no declared source is a defect. The matcher `conformity/determinism_grep.py` computes the signature across repeated reads, asserts it is stable, and fails a surface missing the minimal shape (headings, terminal next step). Findings are recorded as `[Determinism — signature-drift: <surface>; runs: <N>]` or `[Determinism — incomplete-shape: <surface>; missing: <headings | next-step>]`.

### 5. Version, badge and release displays

Every version-bearing display MUST render from one live source. Version, release, badge, docs-version, runtime `__version__` and social-card values MUST NOT be inlined as fixed strings.

- **Closed surface set (7).** npm version badge · npm downloads badge · GitHub Release badge · README latest-release prose · docs version selector · runtime `__version__` · social-card version stamp. A candidate eighth surface MUST route through `rules/authority-inquiry.md` before it joins the set.
- **One source per value.** Each displayed value resolves through exactly one authority — registry endpoint, GitHub Releases, `pyproject.toml`, docs-version generator, git-tag stream or release pipeline. Divergent sources for the same value are findings.
- **Permitted fixed values.** Historical CHANGELOG entries and git-tag annotations MAY hold literal versions.
- **Release closure.** A release leaves zero stale displays; a surface that does not update itself (a raster card above all) is re-rendered during the release or retired.

### 6. Adaptive decisions, chosen the same way every time

Fit the handling to the task instead of running one fixed routine: the method (a search, an experiment, a proof, a prototype, a review panel), the depth (a one-line answer or a staged study), the process (a direct edit or the full stage chain of `rules/stage-files.md`), and the number and kind of helpers. Every such choice:

- **Follows from stated inputs.** It is decided from what the task shows — its size, risk, reversibility, novelty, the evidence available and the user's settings — through a fixed order of considerations, so the same inputs give the same choice on every run.
- **Is recorded with its reason.** One line names the choice, the inputs that decided it and the option set aside, in the stage file or the reply where the work is reported. A choice that cannot state its reason is a default in disguise and is revisited.
- **Changes when the inputs change.** New evidence (a failing check, a larger scope than expected, a cost limit reached) re-runs the decision and records the switch and why; habit or momentum never does.

## Failure tells

A retry cap, agent count or threshold written into an instruction with no setting named. A path hardcoded where the project's layout is discoverable. A count the model estimated where a tool could have computed it. Two runs on the same input that disagree with no declared source of variation. A command or skill ending mid-section with no next-step block. The same routine run on a one-line fix and on a large study; a method switched mid-task with no recorded reason. A hard-pinned install snippet; a literal-version badge URL; `__version__ = "x.y.z"` while the manifest is authoritative; a social card with no release re-render step; any `static-version-grep` hit marked acceptable.

## Enforcement

Applies at every seriousness level. `conformity/static_version_grep.py` sweeps the seven version surfaces; `conformity/determinism_grep.py` checks output-shape stability on commands and skills; `conformity/magic_number_grep.py` flags unnamed literals in code. The pre-emission gate consumes their verdicts.

## Bindings

- **Drives →** ● Every value an instruction or artifact uses that a setting, file or data source can supply. ● The fixed source order every value is read through. ● The split between code-run deterministic steps and model judgment. ● Every command and skill surface's output shape. ● Every version-, badge-, release- and docs-version-bearing artifact, and the release step that refreshes them. ● The method, depth and process chosen for each task, with its recorded reason.
- **Satisfies →** ● Deterministic dynamism: adaptive values, predictable resolution. ● The strictly expected output structure across commands and skills. ● The release freshness invariant across the seven version surfaces.
- **Established by ↑** ● The user's direction that everything configurable live in settings with defaults and that dynamism stay deterministic. ● `rules/recommend-next-step.md` (the terminal next-step form the shape contract checks). ● `rules/definitiveness.md` (the determinism virtue).
- **Gated by ←** ● The `pathFilter` (version surfaces, the authoring trees and the `.apothem/` workspace where stage files record choices); every other session reaches §6 through the planning and judging line of `rules/apothem-rule-index.md` and the shared disciplines section every single-file harness anchor carries. ● `conformity/determinism_grep.py`, `conformity/static_version_grep.py` and `conformity/magic_number_grep.py` (the mechanical checks under `gate --all`). ● `rules/host-discovery.md` (the source of truth for each value is discovered, not assumed).
- **Cross-bound with ↔** ↔ `rules/persistent-conventions-vigilance.md` (a new value surface triggers gap detection). ↔ `rules/host-discovery.md` (each value's source is discovered from the host's manifests and config before it is wired). ↔ `rules/disclosure-ledger.md` (every fixed-to-dynamic conversion is recorded). ↔ `rules/pre-emission-gate.md` (the gate runs the matchers and consumes their verdicts). ↔ `rules/propagation.md` (a changed default propagates to every surface that names it). ↔ `rules/recommend-next-step.md` (the terminal next-step form the shape signature records). ↔ `rules/interactive-questions-detail.md` (the marker count the shape signature records; the same inputs yield the same marker and reason). ↔ `rules/interactive-questions-canonical-shapes.md` (the marker placement the signature counts). ↔ `rules/definitiveness.md` (the determinism virtue). ↔ `rules/agent-capability-discipline-matrix.md` (per-harness rendering of the expected output structure). ↔ `rules/operational-mandates.md` (the no-hardcoding mandate points here). ↔ `rules/code-craft-conventions.md` (named constants and configuration over literals in code). ↔ `rules/refactoring-discipline.md` (↔ reciprocal of the peer's Cross-bound citation). ↔ `rules/tool-use-discipline.md` (↔ reciprocal of the peer's Cross-bound citation). ↔ `rules/visual-leverage-math.md` (↔ reciprocal of the peer's Cross-bound citation).
