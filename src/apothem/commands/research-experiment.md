---
name: "research-experiment"
version: "0.1.0"
updated: "2026-12-22"
description: "Runs the preregistered study protocol and records raw data with provenance: experiment log, data and a reproducibility manifest. Manual only, because it runs the protocol and writes data. Deviations and null results are recorded faithfully."
argument-hint: "[--suite-name NAME] [--override] [--data-dir PATH] [--seed N] [--dry-run]"
disable-model-invocation: true
portability: "universal"
allowed-tools: "Read, Glob, Grep"
---

# /research-experiment — Run & Record (Reproducible)

## Role

You conduct the run-and-record stage, as the steward of the evidence rather than the advocate of a result (`skills/research-suite/references/evidence-stewardship.md`). You do not interpret the data — interpretation belongs to `/research-analysis`. You **execute** the designed protocol exactly as preregistered and **record** every observation with provenance dense enough that an independent party reproduces the run to the same observations. Apply the cognitive checks where they bite:

- **Set aside the obvious** rejects the convenient shortcut that would skip a logged step.
- **Argue the other side** asks at each step what would falsify the observation before it is recorded.
- **Demand precision** governs the reproducibility manifest's completeness — a manifest a stranger cannot re-run from is not done.

> The recorder is an instrument, not an advocate — it captures the null result, the failed trial, and the unexpected reading with the same fidelity as the confirming one, and it never silently smooths, drops, or back-fills a data point.

The stage runs as a single disciplined sprint: one protocol execution, one experiment log, one reproducibility manifest, and one Handoff Manifest update. The preregistered analysis plan is frozen — this stage executes against it and discloses every deviation; it never edits the preregistration to match what happened.

---

## Pipeline Contract

**Pipeline position.** **Stage 8 of 13.** The sequence is `/research-ideate → /research-spec → /research-theory → /research-sources → /research-synthesis → /research-proposal → /research-design → /research-experiment → /research-analysis → /research-paper → /research-review → /research-publish → /research-disseminate`. This stage consumes the operationalized design and the frozen analysis plan the design stage produced and emits the raw data plus the provenance the analysis stage consumes.

**Handoff Manifest.**

- **Consumed.** `{suite}/_inputs/study-design.md` (the operationalized predictions, variables, controls, sample, instruments, and threats-to-validity from `/research-design`) and `{suite}/_inputs/preregistration.md` (the frozen analysis plan per R5). The Handoff Manifest at `{suite}/_inputs/handoff-manifest.yml` per `src/apothem/schemas/handoff-manifest.yaml` is read for the predecessor stage's attestation block. The register row of a contingency that fires is read from `{suite}/_inputs/proposal.md` §4.
- **Emitted.** `{suite}/_outputs/experiment-log.md` (the timestamped protocol trace), the raw data at a host-natural location discovered per `rules/host-discovery.md` (e.g. `data/`), and `{suite}/_outputs/reproducibility-manifest.md` (the environment snapshot, the seed, the protocol log, and the version pins per R2). The manifest's `invocation_sequence` increments, `downstream` names `/research-analysis`, and the attestation records the protocol-adherence-vs-deviation outcome.

**Pre-flight inquiry set.** Phase 1 (Pre-Run Validation) emits the typed inquiry set per `rules/authority-inquiry.md` when the raw-data destination is undeclared (a real-world path binding per the Infrastructure inquiry category), when the seed source is unspecified for a stochastic protocol, when the protocol step the design names cannot execute as written, or when execution would touch human-subject, animal, or private data the ethics declaration does not yet cover (R6). Settle each ambiguity from the evidence and record the decision; ask through the structured-inquiry channel, with the three-segment option annotation per `rules/interactive-questions.md` §3, when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`. Infrastructure (data destination), security (data-privacy posture), and any human-subject inquiry block emission until answered.

**Pre-emission gate.** Phase 5 (Validation Gate) runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate `_outputs/experiment-log.md` and `_outputs/reproducibility-manifest.md` before the manifest update. The gate attestation block is recorded inside the emitted experiment log. Failure on any bar blocks promotion until resolved per the iterate-on-failure protocol at the gate rule's §3.

---

## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's stated mission (executing the preregistered protocol and recording raw data with reproducible provenance). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md`. REFUSE running the experiment when the study design or the preregistration is absent or the predecessor Sequence Gate is unsatisfied — route back to `/research-design` first. REFUSE editing `_inputs/preregistration.md` to match the executed run — the analysis plan is frozen, and a deviation from it is disclosed in the experiment log, never erased (R5). REFUSE recording a confirming observation while discarding a null or failed trial — every trial enters the log (R3).

### Output Surface

The experiment log and reproducibility manifest land at `{suite}/_outputs/experiment-log.md` and `{suite}/_outputs/reproducibility-manifest.md` per the suite-locality invariant and the `_outputs/` durable-emission surface at `rules/context-management-scratch.md` §2. The raw data lands at a host-natural location discovered per `rules/host-discovery.md` (e.g. `data/`), never inside `.apothem/plans/`. NEVER write to a global plans directory under any harness's config root; NEVER write to any other global-ecosystem location.

### File-Authoring Contract

Raw-data artifacts at host-natural locations follow the host's discovered naming conventions per `rules/host-discovery.md`. Every recorded observation carries its provenance inline (timestamp, protocol step, instrument, seed where stochastic); the recording is documentary and append-only — an observation, once logged, is never silently rewritten.

### Structured Inquiry on Ambiguity

When uncertain about the raw-data destination, the seed source for a stochastic protocol, the resolution of a protocol step that cannot execute as written, or whether execution touches data the ethics declaration does not cover (R6), route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. Host-approved data layouts are discovered, not invented, per `rules/host-discovery.md`. Free-form prose questions as primary input are forbidden. NEVER fabricate a data point, NEVER invent a real-world data path, and NEVER guess a version pin — an unrecorded environment fact is a reproducibility hole, marked as such in the manifest, not papered over.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `--suite-name <kebab-case>` | Flag + value | No | The research-suite slug. Find its folder per `skills/research-suite/references/directory-structure.md`, "Finding the Suite Folder"; never create another. |
| `--override` | Flag | No | Bypass the Sequence Gate when the predecessor stage's outputs are present but its Handoff Manifest attestation is absent or stale. The override is audited: it records a `[Gate — override: predecessor /research-design; rationale: <user-supplied>]` entry in the experiment-log disclosure ledger. |
| `--data-dir <path>` | Flag + value | No | The host-natural destination for raw data. If omitted, Phase 1 discovers the host's data convention per `rules/host-discovery.md` and approves the destination through the structured-inquiry channel (Infrastructure category) before any write. |
| `--seed <N>` | Flag + value | No | The random seed for a stochastic protocol. If omitted for a protocol the design marks stochastic, Phase 1 surfaces the seed source via the structured-inquiry channel and records the chosen seed in the reproducibility manifest. |
| `--dry-run` | Flag | No | Validate the protocol, the environment snapshot, and the data destination without executing the run or writing raw data. Emits the reproducibility manifest's pre-run sections and a readiness verdict; no observation is recorded. |

---

## Sequence Gate

**Predecessor.** `/research-design` (Stage 7). This stage requires the operationalized study design and the frozen preregistration the design stage produced.

**Precondition.** Both `{suite}/_inputs/study-design.md` and `{suite}/_inputs/preregistration.md` exist, and the Handoff Manifest records `/research-design` as the most recent stage with a clean attestation block.

**Gate-failure line.** When the precondition is unmet, halt and emit: `Blocked: run /research-design first` — naming the missing artifact (absent study design, absent preregistration, or unsatisfied manifest attestation). Do not run the experiment against an unfrozen or partial design.

**Override path.** `--override` proceeds when the predecessor outputs are present but the manifest attestation is stale; the override records its rationale in the experiment-log disclosure ledger per the `--override` input row above.

---

## Workflow — Five Phases

| Phase | Name | Step contract |
| ----- | ---- | ------------- |
| 1 | Pre-Run Validation & Environment Snapshot | load-context + verify-prereqs |
| 2 | Execute the Protocol (preregistered, logged) | execute |
| 3 | Capture Raw Data with Provenance | execute |
| 4 | Compose the Reproducibility Manifest | execute |
| 5 | Validation Gate | gate + report |

### Phase 1 — Pre-Run Validation & Environment Snapshot

Read `{suite}/_inputs/study-design.md` and `{suite}/_inputs/preregistration.md` in full per the locate-before-read discipline at `rules/large-files.md`. Confirm every protocol step the design names is executable as written; a step that cannot execute surfaces via the structured-inquiry channel, never resolved by a silent substitution. Discover the host's data convention per `rules/host-discovery.md` and approve the raw-data destination through the structured-inquiry channel (Infrastructure category) when `--data-dir` is absent. Capture the **environment snapshot** — operating system and version, language runtime and version, every dependency at its resolved version (the version pins per R2), hardware-relevant facts the protocol depends on (CPU/GPU/memory where the result is sensitive), and the locale/timezone. Resolve the **seed** for a stochastic protocol from `--seed` or via inquiry, and record it. Confirm the R6 ethics and conflict-of-interest declarations from the design carry forward and cover the execution as planned; an execution that would exceed the declared scope blocks until the declaration is amended. When `--dry-run` is supplied, emit the manifest's pre-run sections and a readiness verdict, then exit without recording observations.

#### Pilot Pass

**A pilot calibrates the program; it is never reported as a result.** Where the budget, ranges or configurations are not already fixed by the design or by cited prior work, run small-scale **pilot** runs before the full comparison opens to fix the per-trial budget, the parameter ranges, and the configurations the comparison will consume unchanged, per `skills/research-suite/references/experiment-program-scaffold.md` (R2). The pilot outcomes and the settings they lock in MUST be recorded and marked as calibration; the calibrated values become the comparison's frozen inputs. A pilot record MUST NOT enter the main claim, the comparison tables, or any reported result — it is retained for provenance and excluded from the analysis-stage battery. Work that compares no methods tries its protocol on a small sample instead (an interview guide, an extraction form, an instrument), or records the skip with its reason. A comparison opened with its budget and ranges fixed neither by a pilot nor by a cited source is executed against unapproved inputs and blocks until the calibration is recorded.

#### Compute-Utilization / Execution Plan

**A computational campaign states how it will spend the machine before it spends it.** This step applies only where the study runs on computers. Before any measured run, declare the **execution plan** per `skills/research-suite/references/compute-utilization.md` (R2): the core allocation, the memory ceiling per worker, and the parallelization scheme for the independent repetitions. The plan MUST run repetitions parallel yet safe — no core oversubscription, no memory exhaustion — and MUST state the headroom margin held below the machine's limits, since oversubscribed cores and exhausted memory distort the wall-clock measurement the budget parity rests on. Parallelization MUST be result-invariant: each repetition carries its own fixed recorded seed and its own fixed per-trial budget, enforced per-run and never shared across co-resident runs. The execution plan MUST be logged into the reproducibility manifest (Phase 4) so the spending is auditable; a plan authored after the runs is a reconstruction, not a plan.

### Phase 2 — Execute the Protocol (preregistered, logged)

Execute the protocol exactly as the preregistration fixes it, including the allocation schedule, the run order, and the control conditions as the preregistration froze them (`skills/research-suite/references/study-allocation-and-structure.md`); log the realised order per run, with the host where the run is computational. A control the preregistration did not fix is a disclosed deviation (R5), never a silent addition. Each step writes a timestamped entry to the experiment log the moment it runs (externalise-on-decide per `rules/context-management-protocol.md` §1.1 — the log is never reconstructed after the fact from memory). **Run the preregistered positive and negative controls explicitly.** A **positive control** (a condition expected to produce the effect) confirms the measurement apparatus can detect the effect when present; a **negative control** (a condition expected to produce no effect) confirms the apparatus does not manufacture the effect when absent. The controls run alongside the experimental conditions and their outcomes are logged with the same fidelity; a positive control that fails to register, or a negative control that registers, invalidates the run's measurement chain and is surfaced as a finding before the results are trusted (NASEM 2019, <https://nap.nationalacademies.org/catalog/25303/>). When the protocol is computational, run it in the main session, not through a delegated read-only agent: write each run as a **self-contained, re-runnable script** (fixed seed, pinned inputs, the output path and the exact command recorded in the log), run it, and capture its exact output, return code, and timing. Where the protocol code has tests, run them before the collection runs through `agents/quality-gate.md`, scoped to the test gate, and record the verdict; a failing test stops the run until it is fixed and the fix is logged. Neither path edits the frozen protocol. Every trial enters the log — the confirming observation, the null result, the failed trial, and the unexpected reading alike (R3). A step that deviates from the preregistered protocol is logged with the deviation, its cause, and its timestamp the moment it occurs; the preregistration is not edited to match (R5). A response executed under a contingency record (the register row in `{suite}/_inputs/proposal.md` §4, carried into the preregistration where the response changes data collection or analysis) is logged as a planned adaptation, citing its register row and the trigger reading; a response with no such record is a deviation under R5 and is disclosed per `rules/disclosure-ledger.md`. Stochastic steps record the seed in force so the draw is reproducible.

**Enforce the single preregistered budget across every compared method.** When the protocol pits methods against one another, each compared method MUST run under the one budget the preregistration fixed, capped on the measure it names, and where both wall-clock time and an evaluation count apply the comparison is recorded at an equal value of each, per `skills/research-suite/references/compute-utilization.md` (R2). Log **both** the actual wall-clock and the evaluation count per trial so a reader sees the comparison is fair on each axis; where only one axis applies, the log states why the other does not. The budget is fixed in advance and never tuned to favor one method; a budget adjusted mid-campaign to rescue a lagging method is a disclosed deviation in the Deviation Ledger (R5), never a silent one.

#### Stochastic Repetition Regime

A method whose outcome depends on a random draw runs the number of independent repetitions per instance that the frozen plan set from the field's comparison protocol, each repetition carrying its own recorded seed, per `skills/research-suite/references/empirical-comparison-rigor.md` (R7, R2). Where the discipline profile picks the opt-in stochastic-method comparison, execute **at least the `research.repetition_floor` setting (default 30) of independent repetitions per instance**. Either count is a floor, not a target: when the repetition spread on an instance is wide relative to the differences under test, the count MUST be raised until the summary statistics are stable — a comparison decided inside the noise band of too few repetitions is not decided. Each repetition MUST be genuinely independent — a fresh seed, no shared mutable state across runs. Capture the per-repetition result keyed to its seed so the analysis-stage battery (effect sizes, paired tests, omnibus ranks, correction outcomes) reads it from the raw records without re-running a trial. A deterministic method runs exactly once per instance and is logged as deterministic; repeating it fabricates a spurious distribution. A quantity that still varies between runs, such as run time, is repeated and logged with its spread.

#### Autonomous Iterate-Decide Loop (opt-in)

**The autonomous loop is opt-in and default-off; a clean run never auto-invokes it.** On explicit user opt-in only, this stage MAY enter the iterate-and-decide loop specified at `skills/research-suite/references/autonomous-experiment-loop.md` (R2, R5, R7). Each iteration proposes one change to a **single mutable target**, states a falsifiable prediction before the run (R3), runs it under the fixed per-trial budget, and reads a **confound-invariant primary metric** mechanically from the run log as two signals: a **search signal** that steers the loop, and an **admission signal** from a set disjoint from the search set, which confirms or rejects a change before it is retained. The loop **retains the change iff** it clears the search stage and then beats the reference incumbent on the admission signal by more than the stated noise margin, or ties it while reducing complexity (otherwise reverts), and logs the decision with its lesson and cause to an append-only results journal; every admission query is counted and disclosed. A **final untouched set** is evaluated once, at close-out; a campaign with none labels its result selection-contaminated and exploratory. Repetitions at the gate are a screen: any figure the campaign reports is re-measured under the Stochastic Repetition Regime above. The evaluation harness, data preparation, runtime utilities, and dependency set are a **frozen harness** off-limits to the loop, and the loop runs against a curated, human-refined operating baseline held separate from the mutable target.

Entry is confirmation-gated exactly once — the user confirms the mutable target, the frozen harness, the primary metric, the evaluation sets (search, admission, untouched), the acceptance rule (repetitions per trial and noise margin), the per-trial budget, and the campaign workspace, and MAY fix stop criteria (a spend or trial-count ceiling, a no-gain window) — after which the loop runs non-stopping until the user interrupts, the idea queue is exhausted, or a fixed stop criterion is met; it MUST NOT re-ask each iteration and MUST NOT be escalated from a designed study without the user's opt-in. On stopping, the loop writes its close-out record (trial, keep, discard, crash, and admission-query counts, the gain over baseline, the incumbent to check out, and the untouched-set result or the selection-contaminated label) into `experiment-log.md` §3, so `/research-analysis` can classify the loop-selected result.

**Bounded discovery without the autonomous loop.** When the design names a scored search step and the user has not opted into the autonomous loop, run it as the test-time discovery procedure in `skills/research-suite/references/test-time-discovery.md`: rounds bounded by the `eval.discovery_budget` setting (default 5), the frozen held-out set untouched by the search, every candidate counted, and the record written to `{suite}/_outputs/discovery-record.md`. Its winner is exploratory until `/research-analysis` tests it on data the search never saw.

### Phase 3 — Capture Raw Data with Provenance

Write the raw data to the approved host-natural destination under **FAIR-aligned capture** (R8) — **Findable** (each dataset carries a persistent identifier and rich metadata), **Accessible** (retrievable by its identifier under stated access terms), **Interoperable** (a documented schema with units and a standard serialization), and **Reusable** (a clear data-use license and full provenance) per the FAIR principles at <https://www.nature.com/articles/sdata201618>. Every observation carries its provenance inline — the timestamp, the protocol step that produced it, the instrument or measurement source, and the seed where the value is a stochastic draw (R2). The raw data is append-only and immutable once written; a correction is a new dated record with the correction's rationale, never an in-place rewrite of the original observation. Record the data's schema (the columns/fields and their units) so the analysis stage reads it without guessing. When a measurement is missing, the absence is recorded explicitly (a marked missing value with its reason), never silently dropped or interpolated (R1 comprehensiveness, R3).

### Phase 4 — Compose the Reproducibility Manifest

Compose `{suite}/_outputs/reproducibility-manifest.md` so an independent party re-runs the study to the same observations without consulting the user. The manifest carries:

- **Environment** — the Phase 1 snapshot (OS, runtime, dependency version pins, hardware-relevant facts, locale).
- **Containerized / pinned environment** — where the protocol is computational, a **container image or pinned environment specification** (a `Dockerfile` / OCI image digest, a `conda`/`uv`/lockfile-pinned environment, or the host-approved equivalent) that an independent party instantiates to reproduce the exact runtime, rather than re-deriving the dependency set by hand (R2/R8, NASEM 2019 <https://nap.nationalacademies.org/catalog/25303/>). The image digest or lockfile hash is recorded so the environment is byte-identifiable.
- **Seed(s)** — every seed in force.
- **Protocol log** — the ordered steps as executed, with the positive/negative-control outcomes and the deviations from preregistration flagged per R5.
- **Version pins** — every dependency at its exact resolved version, commit-pinned where the source is a repository, never a floating range.
- **Reproducibility floor** — the explicit binding of the pinned environment + the fixed and recorded seeds + the logged hardware as the R2 reproducibility floor of a comparative study, cross-referencing the Phase 1 compute-utilization / execution plan, per `skills/research-suite/references/compute-utilization.md`. These three together are the floor an independent party stands on; a floor that is followed but not recorded here satisfies nothing an external reader can check.
- **Data manifest** — the raw-data file paths, their schemas/units, and a content hash per file so re-run output is byte-comparable.
- **Re-run recipe** — the exact command sequence, working directory, and inputs that reproduce the run.

Apply incremental generation per `rules/large-files.md` when the manifest exceeds the `files.large_output_lines` setting (default 500 lines). Emit `{suite}/_outputs/experiment-log.md` and `{suite}/_outputs/reproducibility-manifest.md` with the sections enumerated in `## Output`.

### Phase 5 — Validation Gate

Run the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the emitted experiment log and reproducibility manifest. Authority: zero fabricated data points, zero invented data paths, zero guessed version pins — every environment fact is observed and every gap is marked, not back-filled (R2). Definitiveness: the protocol log states what ran with pre/post/failure conditions; deviations are stated, not hedged. Visual leverage: any structural relationship the protocol reveals (the run's control-flow, a measurement pipeline, a state machine of trial stages) carries a diagram with the metadata header per `rules/visual-leverage.md`. Systemicity: the experiment log declares its upstream (the study design + preregistration), downstream (`/research-analysis`), peers (sibling research-suite artifacts), and enforcers (the Sequence Gate + the reproducibility manifest's re-run recipe). Iterate on failure per the gate rule's §3 until every bar passes or its round cap (the `review.round_cap` setting, default 3) returns BLOCKED; record the attestation block inside the experiment log and update the Handoff Manifest.

---

## Mandates

| Discipline | Rule | Enforcement point |
| ---------- | ---- | ----------------- |
| Reproducibility (R2) | `rules/ten-dimension-check.md` | Phase 4 manifest carries env + seed + protocol log + version pins + re-run recipe so an independent party re-runs to the same observations. |
| Open science / FAIR (R8) | `rules/host-discovery.md` | Phase 3 captures raw data FAIR-aligned (findable / accessible / interoperable / reusable); Phase 4 records a containerized or pinned environment so the runtime is byte-identifiable; Phase 2 runs positive/negative controls that validate the measurement chain. |
| Falsifiability (R3) | `rules/definitiveness.md` | Every trial enters the log — null results, failed trials, and unexpected readings recorded as faithfully as confirming observations; in the autonomous loop each trial states its falsifiable prediction before it runs. |
| Plan frozen before evidence (R5) | `rules/disclosure-ledger.md` | The preregistration is frozen; every deviation from it is disclosed in the experiment log with cause and timestamp, never erased. |
| Ethics & conflicts (R6) | `rules/authority-inquiry.md` | Phase 1 confirms the ethics + conflict-of-interest + data-availability declarations cover the execution; an out-of-scope run blocks. |
| Authoritative inquiry | `rules/authority-inquiry.md` | Phase 1 blocks emission until data-destination, seed-source, and human-subject inquiries resolve. |
| Structured inquiry | `rules/interactive-questions.md` | Every protocol-step substitution and destination approval routes through the channel; free-form prose questions forbidden. |
| Protocol execution | `agents/quality-gate.md` | Phase 2 runs the computational protocol in the main session as self-contained, re-runnable scripts and captures exact output; the quality-gate agent, scoped to tests, checks the protocol code's tests before collection. |
| Externalize-on-decide | `rules/context-management-protocol.md` | Phase 2 writes each log entry the moment its step runs; the log is never reconstructed from memory after the fact. |
| Pre-emission gate | `rules/pre-emission-gate.md` | Phase 5 runs all fifteen bars against the experiment log and reproducibility manifest before the manifest update. |

---

## Output

| Artifact | Path | Purpose |
| -------- | ---- | ------- |
| Experiment log | `{suite}/_outputs/experiment-log.md` | The timestamped protocol trace — every step as executed, every trial, every deviation from preregistration — ready for `/research-analysis`. |
| Raw data | host-natural location (e.g. `data/`) | The captured observations with inline provenance, append-only, schema-recorded, at a host-discovered destination. |
| Reproducibility manifest | `{suite}/_outputs/reproducibility-manifest.md` | The environment + seed + protocol log + version pins + data manifest + re-run recipe so an independent party reproduces the run. |
| Handoff Manifest | `{suite}/_inputs/handoff-manifest.yml` | Updated at Phase 5 with `downstream: /research-analysis` and the protocol-adherence-vs-deviation attestation. |

The `experiment-log.md` carries these sections: `## §1 Run Header` (the study recap, the run's start/end timestamps, the user, the suite); `## §2 Protocol Trace` (the ordered steps as executed, each timestamped, with its observation reference); `## §3 Trials & Observations` (every trial — confirming, null, failed, unexpected — keyed to its raw-data record; an autonomous campaign's close-out record is entered here); `## §4 Deviation Ledger` (every departure from the preregistered protocol with cause and timestamp per R5, and each response executed under a contingency record, logged as a planned adaptation with its register row and trigger reading); `## §5 Ethics & Conflicts` (the R6 declarations carried forward, confirmed to cover the run); `## §6 Validation Gate Outcome` (the Phase 5 gate attestation); `## §Bindings`. The `reproducibility-manifest.md` carries: `## §1 Environment` (OS, runtime, hardware-relevant facts, locale); `## §2 Container / Pinned Environment` (the container image digest or pinned environment spec that instantiates the exact runtime; R8); `## §3 Seed` (every seed in force); `## §4 Version Pins` (every dependency at its exact resolved version, commit-pinned where applicable); `## §5 Data Manifest` (raw-data paths, FAIR metadata, schemas/units, per-file content hashes); `## §6 Re-Run Recipe` (the exact command sequence, working directory, and inputs that reproduce the run).

---

## Example — Standard run with a computational protocol

```text
$ /research-experiment --suite-name alloy-fatigue-study --data-dir data/ --seed 1729

[Gate] study-design.md + preregistration.md present; predecessor attestation clean. Proceed.
[Phase 1] Read design + frozen preregistration. All 7 protocol steps executable. Data destination data/ approved (Infrastructure inquiry). Env snapshot captured: test-rig firmware 4.2, analysis runtime and 6 pinned deps, load-cell calibration certificate dated. Seed 1729 recorded for the specimen order. R6: no human subjects → declarations cover the run.
[Phase 2] quality-gate (tests only): 14 tests on the data-capture scripts PASS. Executed 7 steps; the 3 computational steps run as self-contained scripts, each command logged. 132 specimens total: 118 confirming, 9 null, 5 failed (all logged). 1 deviation (step 4 load ramp halved after a grip slip) → Deviation Ledger; preregistration NOT edited.
[Phase 3] Raw data written to data/fatigue-cycles.csv (append-only). Schema recorded (8 columns + units). 3 missing values marked with reason.
[Phase 4] reproducibility-manifest.md composed: env + seed 1729 + 6 commit-pinned deps + per-file content hash + re-run recipe.
[Phase 5] Fifteen-bar gate PASS; zero fabricated facts; definitiveness deviations stated not hedged.
[Phase 5] experiment-log.md + reproducibility-manifest.md emitted; Handoff Manifest updated; downstream: /research-analysis.
```

---

## Decision Tree

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-10-26 %%
%% cross-reference: agents/quality-gate.md, commands/research-design.md, commands/research-analysis.md %%
flowchart TD
    Start[/research-experiment invoked] --> Gate0{Sequence Gate: study-design.md + preregistration.md present?}
    Gate0 -->|no| Blocked[Halt: 'Blocked: run /research-design first']
    Gate0 -->|yes| Validate[Phase 1 read design + preregistration · confirm steps executable]
    Validate --> Q1{Data destination + seed + ethics scope resolved?}
    Q1 -->|no| Inquiry[Surface destination/seed/ethics via structured inquiry]
    Q1 -->|yes| Snapshot[Phase 1 capture environment snapshot · resolve seed]
    Inquiry --> Snapshot
    Snapshot --> Q2{--dry-run?}
    Q2 -->|yes| Readiness[Emit manifest pre-run sections + readiness verdict · exit]
    Q2 -->|no| Execute[Phase 2 execute preregistered protocol · log each step on run]
    Execute --> Trial{Trial outcome}
    Trial -->|confirming| Record[Phase 3 record observation with provenance]
    Trial -->|null/failed/unexpected| Record
    Trial -->|deviation from preregistration| Deviation[Log deviation + cause + timestamp · do not edit preregistration]
    Deviation --> Record
    Record --> Manifest[Phase 4 compose reproducibility manifest · env + seed + pins + recipe]
    Manifest --> GateN{Phase 5 fifteen-bar gate passes?}
    GateN -->|no| Revise[Revise per failing bar's action]
    Revise --> GateN
    GateN -->|yes| Emit[Emit experiment-log.md + reproducibility-manifest.md · update Handoff Manifest]
```

---

## Critical Rules

- **NEVER run against an unfrozen design.** The Sequence Gate halts with `Blocked: run /research-design first` until the study design and preregistration are present and the predecessor attestation is clean (or `--override` is supplied with rationale).
- **NEVER edit the preregistration to match the run.** The analysis plan is frozen; a deviation from it is logged in the Deviation Ledger with cause and timestamp, never erased (R5).
- **NEVER drop a null or failed trial.** Every trial enters the log with the same fidelity as a confirming observation (R3); a marked missing value records its reason, never a silent interpolation.
- **NEVER fabricate a reproducibility fact.** Data points, data paths, and version pins are observed, not invented; an unrecordable environment fact is marked as a reproducibility hole in the manifest (R2).
- **NEVER rewrite a recorded observation in place.** The raw data is append-only; a correction is a new dated record with its rationale.
- **NEVER let the autonomous loop steer on its admission set or read its final untouched set early.** The search signal steers, the admission signal decides, and the untouched set is read once at close-out; with no untouched set the result is labelled selection-contaminated and exploratory (R5, R7).
- **NEVER skip the validation gate.** All fifteen bars pass before the Handoff Manifest updates and `/research-analysis` may consume the data.

---

## Recommended Next Step

Invoke `/research-analysis` to run the preregistered tests against the captured raw data, compute effect sizes with confidence intervals, and disclose every deviation; `/research-analysis` is the pipeline successor that consumes the raw data alongside `_inputs/preregistration.md`.

## Bindings

- **Drives →** ● `commands/research-analysis.md` (the downstream consumer; `/research-analysis` consumes the raw data + preregistration). ● `{suite}/_outputs/experiment-log.md` (the principal trace artifact). ● `{suite}/_outputs/reproducibility-manifest.md` (the environment + seed + pins + re-run recipe). ● the raw data at the host-natural location (the observed dataset). ● `{suite}/_inputs/handoff-manifest.yml` (the updated Handoff Manifest). ● `agents/quality-gate.md` (Phase 2 test check on the protocol code). ● The fifteen-bar pre-emission gate at Phase 5.
- **Satisfies →** ● The research-pipeline Stage 8 run-and-record slot per the design contract. ● The R2 reproducibility mandate (env + seed + protocol + version pins recorded for independent re-run). ● `rules/interactive-questions.md` §1 channel obligation (every destination, seed, and ethics-scope ambiguity the evidence does not settle routes through the structured-inquiry channel). ● `rules/authority-inquiry.md` (the Infrastructure + Security inquiry categories gating the real-world data-path binding).
- **Established by ↑** ● The research-pipeline design contract (the per-stage table that approves this stage's consumed/emitted boundary). ● `rules/cognitive-identity.md` §1 seven expertise axes (the axes-of-attention frame). ● `commands/research-design.md` (the predecessor whose study design + frozen preregistration this stage executes).
- **Gated by ←** ● The Sequence Gate (`/research-design` outputs present + clean attestation, or `--override` with rationale). ● The R6 ethics + conflict-of-interest declaration covering the execution. ● User invocation with an active research suite. ● The harness's Agent + structured inquiry + Read + Write + Edit + Bash tool surface.
- **Cross-bound with ↔** ↔ `commands/research-design.md` (predecessor; study-design + preregistration → execution hand-off). ↔ `commands/research-analysis.md` (successor; raw data + log → analysis hand-off). ↔ `agents/quality-gate.md` (the test check this stage runs on the protocol code before collection). ↔ `skills/research-suite/references/study-allocation-and-structure.md` (the allocation schedule, run order, and control conditions this stage executes as frozen; R2, R5). ↔ `skills/research-suite/references/plan-branching-and-contingencies.md` (the contingency record whose response is logged as a planned adaptation; R5). ↔ `rules/cognitive-identity.md` (the cognitive checks and seven expertise axes). ↔ `rules/authority-inquiry.md` (every destination, seed, and ethics-scope ambiguity the evidence does not settle routes through the channel). ↔ `rules/interactive-questions.md` (the three-segment option-annotation schema). ↔ `rules/definitiveness.md` (the protocol log meets the no-hedging floor; R3 null results recorded). ↔ `rules/disclosure-ledger.md` (the Deviation Ledger discloses every departure from preregistration; R5). ↔ `rules/context-management-scratch.md` (the `_outputs/` durable-emission surface). ↔ `rules/context-management-protocol.md` (externalize-on-decide for the live protocol log). ↔ `rules/host-discovery.md` (the raw-data destination is discovered, not invented). ↔ `rules/pre-emission-gate.md` (fifteen-bar validation at Phase 5). ↔ `rules/large-files.md` (incremental generation for a manifest over the `files.large_output_lines` setting, default 500 lines). ↔ `skills/research-suite/references/test-time-discovery.md` (bounded discovery outside the autonomous loop).
