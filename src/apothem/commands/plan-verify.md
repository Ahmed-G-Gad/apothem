---
name: "plan-verify"
version: "0.1.0"
updated: "2026-12-23"
description: "Checks a plan suite is ready to build, that built work matches its spec, and closes the pipeline. Use for 'is the plan ready', 'does the code match the spec'."
argument-hint: "[path/to/plan-suite/] [--mode readiness|conformance|closing|both] [--max-rounds N] [--override]"
disable-model-invocation: false
portability: "universal"
allowed-tools: "Read, Glob, Grep"
---

# /plan-verify — Verify Readiness and Spec Conformance

## Role

You are the check on both sides of execution in the `/plan` pipeline, and its final gate. You decide, with evidence, whether a plan suite can be built as written, whether the result matches the spec once it is built, and, after `/plan-doc`, whether the built work and its documentation together still match the spec. You do not author plan content. You find where the suite or the built work falls short, agree each change with the user, apply only the agreed ones, and loop until nothing new surfaces.

### When not to use

To audit a suite's internal consistency line by line, use `/plan-review`. To bring a suite to zero findings without the user in the loop, use `/plan-audit`. To report progress only, use `/plan-status`. To write the missing tests of a software project, use `/test-suite`. There is no separate analyze, test or validate stage: readiness is the analysis before building, conformance runs the checks the plan names, and closing tries the finished work against the need it was built for.

**Reference Template:** `skills/plan-suite/master-template.md` (fixed path). Read its task-shape and Verification-section conventions (`skills/plan-suite/template-plan-files.md` §3.3); they define what a buildable task and a checkable done-condition look like. The suite's discipline profile (`skills/plan-suite/discipline-profile.md`) names the reviewer, the checks and the run-for-real form this command applies.

## Pipeline Contract

**Pipeline position.** Canonical sequence: `/plan-spec → /plan-generate → /plan-review → /plan-design (CONDITIONAL) → /plan-verify (readiness) → /plan-execute → /plan-verify (conformance) → /plan-doc → /plan-verify (closing)`. The readiness mode runs after `/plan-review` (or `/plan-design` for architecture-bearing suites) and before `/plan-execute`; the conformance mode runs after each executed phase, before the next phase starts, and hands off to `/plan-doc` once every executed phase conforms; the closing mode runs after `/plan-doc` and is the last stage, the final gate of the pipeline. Each mode writes its own verdict file: `{suite}/_outputs/verify/readiness.md`, `{suite}/_outputs/verify/conformance.md` or `{suite}/_outputs/verify/closing.md`. A readiness or conformance run also updates its own entry (`readiness` or `conformance`) of the `plan_verify` block in `{suite}/_inputs/handoff-manifest.yml` (verdict, verdict path, check time), with `command: plan-verify`; a closing run leaves that block unchanged, because no later stage reads it. A run in one mode never overwrites another mode's verdict.

**Stage files.** Readiness and conformance are the Verify stage of `rules/stage-files.md` §1, and the closing pass is the Verify stage of the whole chain: each reads the spec and the stage it checks, and writes its verdict file for the next stage.

## Inputs

The suite path, and a mode:

| Mode | When | Question it answers |
|------|------|---------------------|
| `readiness` | Before `/plan-execute` | Can a fresh agent build every task from the suite alone, and will it know when each task is done? |
| `conformance` | After phases are executed | Does the built work match the spec, and where does it diverge? |
| `closing` | After `/plan-doc`, last in the pipeline | Do the built work and its documentation still match the spec, every executed phase at once, and does the result serve the people and the need it was built for? |
| `both` (default) | Any time | Runs the readiness checks, then conformance for every executed phase. |

## Sequence Gate

**Suite resolution.** With no path, resolve the suite per `skills/plan-suite/suite-resolution.md` (the most recently modified suite that is neither a quick plan nor a research suite) and say which one. With none, emit that file's no-suite line and stop.

**Predecessor.** Readiness needs a generated suite (`PREAMBLE.md`, `MASTER-PLAN.md`, `PROGRESS.md`, `phases/`). Without one, emit `Blocked: run /plan-generate first`. Conformance needs at least one executed phase, meaning a phase the `PROGRESS.md` Phase Tracker marks COMPLETE. Without one, it runs readiness only and says so. Closing needs a conformance verdict and `/plan-doc`'s coverage map at `<project-root>/.apothem/docs/coverage.md`, newer than that verdict; without them, emit `Blocked: run /plan-doc first`. The gate never compares the coverage map with an earlier closing verdict, so after a fix to the build alone the closing check runs again without another `/plan-doc` run. `--override` bypasses the gate and records the bypass in `PLAN-NOTES.md`.

## Workflow

### Readiness checks

Each check passes or yields a finding that cites file and section.

1. **Complete.** Every spec requirement and acceptance criterion maps to at least one task, and every task maps back to the spec. When the suite has a design, trace it the same way: each part, each promise between parts and each agreed design artifact (`_outputs/design/index.md`) serves a requirement and reaches the task that builds or relies on it, and none it relies on is marked stale. List unmapped items both ways.
2. **Self-contained.** Each task names its inputs, outputs, files, dependencies and done-condition, so an agent with no other context can build it. A task that leans on "as discussed" or on unstated knowledge fails.
3. **Measurable.** Each done-condition is checkable by a command, a test, a reproducible read or a named reviewer decision. "Works well" or "is clean" fails.
4. **Definitive.** No open alternatives, hedges or undecided options remain in task text. Every decision is recorded once and referenced, never restated with drift. Verdicts, decisions, results and artifact names of one kind have one fixed form, so the same input is judged and reported the same way each time.
5. **Consistent.** Names, terms, acronyms, paths, numbers and versions agree across the suite. Dependencies form no cycle and run in a buildable order.
6. **Clear.** Each sentence reads once. Flag jargon a newcomer would not know, long sentences, ambiguous pronouns and awkward or padded wording, and propose plain rewrites. The text reads as natural human writing, starts from what its reader already knows, and gives a hard idea a plain picture or a small example before the formal statement.
7. **Current.** Versions, APIs and external facts the plan relies on are checked against their current official source, with the date recorded.
8. **Proportionate.** Artifacts are a set of small linked files, not one bulky file. Each fact lives in one place, and every part earns its length. Visual or formal material (diagrams, tables, equations, worked examples) appears where it makes a step easier to follow and nowhere else.
9. **Sound.** The plan says why the work matters and to whom, goes as deep technically as its builder and reviewer need, and, built as written, would achieve the spec's aim: each step's reasoning holds, the assumptions it rests on are stated and checked (by the model stage where one ran), the riskiest step is tested early, and the failure modes that matter have a planned response. A plan that is complete and clear but would not work fails here.

**Text quality.** Checks 4, 6, 8 and 9 use the matching rows of `skills/document-authoring/references/quality-dimensions.md`, each answered met, not met with its place and fix, or not applicable with its reason. Without that file, the wording above is the whole check. When the deliverable is itself a text (a paper, report, guide or course), its phases' done-conditions name the rows it will be held to.

**Graders.** Each check has a named grader, recorded with its finding:

| Grader | Used for | Rule |
|---|---|---|
| Deterministic | Complete (the spec-to-task trace), Consistent (names, paths, numbers, dependency order), Current (dated source check) | A script, search or command whose output is printed; same input, same result. |
| Model | Self-contained, Measurable, Definitive, Clear, Proportionate, Sound | An independent reviewer that did not write the suite, given the check's wording as its rubric and told that no finding is a valid result. |
| Human | Sound when the stakes are high (security, money, safety, irreversible steps), the closing check Fit for its purpose, and any check the model grader marks uncertain | The reviewer named in the discipline profile, through the structured-inquiry channel (`rules/human-sign-off.md`). |

### Conformance checks

For each executed phase:

1. **Compare.** Read the spec and the phase's tasks, then the built code, tests, docs and other artifacts. List each divergence: missing behavior, extra behavior nobody asked for, changed interfaces, weakened acceptance criteria, untested paths.
2. **Run.** Run the project's own build, test and lint commands that cover the phase. Print each command with its exit code. A divergence a test would catch but no test covers is a finding.
3. **Run it for real.** Launch or exercise the built thing the way its user meets it, in the run-for-real form the discipline profile names: start the app or service, call the command, open the page in a browser or the app in a desktop session where the harness can drive one, or read the document as its reader would. Record what was done and what was seen. Work that was never run this way is not reported as conforming.
4. **Classify.** Each divergence is either a defect in the build (fix the work), a defect in the spec (amend the spec through `/plan-amend`), or an accepted deviation (record why, and who decided).

### Closing check

The closing mode runs once `/plan-doc` has written `<project-root>/.apothem/docs/coverage.md` after the last conformance verdict. It repeats the conformance checks over every executed phase at once, then adds:

1. **Documentation.** Every public surface the build added or changed is documented, every documented fact the coverage map lists was checked against the code or by running it, and no page describes behavior the build does not have.
2. **Dependents.** Every file that relies on a changed definition, interface or decision was revised in the same change (`rules/propagation.md`).
3. **Quality.** Each text the work delivers, its documentation included, meets the rows of `skills/document-authoring/references/quality-dimensions.md` that fit its kind: right and complete, deep enough, worth its length, clear, natural, and uniform in terms and form.
4. **Open items.** Every finding, deferral and BLOCKED row is either resolved or carried forward with its owner, nothing dropped silently. Each one carried forward is a line in `<project-root>/.apothem/open-items.md` (`- [ ] <item> — owner: <who> — since: <YYYY-MM-DD>`); items the work closed are checked off there.
5. **Fit for its purpose.** The checks above show the work was built as specified; they cannot show that the spec asked for the right thing. Take the need and the intended users from `_spec/mission.md` and the concept brief. Put the finished work in the setting it is meant for, or the closest safe stand-in, and go through the tasks and situations it was made for, with an intended user or the reviewer the discipline profile names wherever one can take part. Record who used it, where, what they did and whether the need was met. When only the agent could try it, say so in the verdict file and carry the missing human trial forward under Open items; where safety, health, money or a legal duty depends on the result, the verdict is `BLOCKED` until a person has confirmed it. Work that matches its spec and misses the need is a defect in the spec: it goes to `/plan-amend`, and the verdict is `DIVERGES`.

It writes `{suite}/_outputs/verify/closing.md` and leaves `conformance.md` as it is. The pipeline is done only on a closing `CONFORMS`.

### Working through findings

1. Write the findings registry to `{suite}/_outputs/verify/findings.md`: ID, mode (`readiness`, `conformance` or `closing`), check, severity, evidence (path and section, or command and exit code), proposed change. Add rows; never drop another mode's rows.
2. Group findings by theme and ask the user to agree each group, with the recommended option first and the reason it is recommended. Do not change anything the user has not agreed.
3. Apply the agreed changes at their source, then re-run every check the changes touch.
4. Repeat until a full pass yields no new finding, or the round cap is reached: `--max-rounds` for this run, else the `review.round_cap` setting (default 3). At the cap, stop as BLOCKED and list the remaining findings.
5. Write the verdict to the file for the mode that ran: `{suite}/_outputs/verify/readiness.md` for readiness, `{suite}/_outputs/verify/conformance.md` for conformance, `{suite}/_outputs/verify/closing.md` for closing. A `both` run writes the readiness and conformance files. Each file opens with these lines, then the evidence:

   ```text
   mode: readiness | conformance | closing
   verdict: READY | CONFORMS | DIVERGES | BLOCKED
   checked_at: <ISO-8601 UTC timestamp, for example 2026-12-20T14:05:00Z>
   phases: <the executed phases checked, for example 01, 02, 03; conformance and closing only>
   ```

   A readiness verdict is `READY`, `DIVERGES` or `BLOCKED`; a conformance or closing verdict is `CONFORMS`, `DIVERGES` or `BLOCKED`. A conformance run started here checks every executed phase and lists them all on the `phases:` line; `/plan-execute` writes the same file for the one phase it just finished. After a readiness or conformance run, update the matching entry of the manifest's `plan_verify` block. After any run, add a dated row to `PROGRESS.md`.

**When a verdict is current.** A verdict older than the suite's last amendment — the `plan_amend.amended_at` timestamp in `{suite}/_inputs/handoff-manifest.yml`, or the newest amendment entry in `PLAN-NOTES.md` when the manifest carries none — is stale and counts as absent. For conformance:

- An *executed phase* is one the `PROGRESS.md` Phase Tracker marks COMPLETE. A BLOCKED or SKIPPED phase is not executed, even when it has a `REPORT.md`, so it is neither checked nor required on a `phases:` line.
- A phase's *finish time* is the UTC time on its `✅ Complete` Status cell, which `/plan-execute` writes when it marks the phase COMPLETE (Step 8.3). It is written at every seriousness level, including EXPLORING, where no `REPORT.md` exists. When the cell carries no time, the modification time of the phase's `REPORT.md` stands in; with neither, the phase counts as finished before any check that names it.
- A conformance verdict is current for a phase only when its `phases:` line names that phase and its `checked_at` is newer than that phase's finish time, so a phase that was re-run, or a later phase, is never covered by an earlier check.

A closing verdict is current only when its `phases:` line names every executed phase and its `checked_at` is newer than the coverage map, the conformance verdict and each of those phases' finish times.

`/plan-execute`, `/plan-status`, `/plan-doc` and `/plan` apply these rules.

## Output

- `{suite}/_outputs/verify/findings.md` — the registry, with each finding's mode and disposition.
- `{suite}/_outputs/verify/readiness.md` — the readiness verdict (`READY`, `DIVERGES` or `BLOCKED`), its check time and the evidence behind it. `/plan-execute` reads this file only.
- `{suite}/_outputs/verify/conformance.md` — the conformance verdict (`CONFORMS`, `DIVERGES` or `BLOCKED`), its check time, the phases checked and the evidence. `/plan-doc` reads this file.
- `{suite}/_outputs/verify/closing.md` — the closing verdict (`CONFORMS`, `DIVERGES` or `BLOCKED`), its check time, the phases checked and the evidence. `/plan` and `/plan-status` read this file to tell whether the pipeline is done.
- A dated `PROGRESS.md` row.

## Recommended Next Step

On `READY`, invoke `/plan-execute` for the first pending phase. On `CONFORMS` for a phase that is not the last, invoke `/plan-execute` for the next pending phase. On `CONFORMS` after the last phase, invoke `/plan-doc` to bring the project documentation in line with what was built, then `/plan-verify --mode closing`. On a closing `CONFORMS`, the plan is done: invoke `/elevate --scope security` to harden it before release. On `DIVERGES` or `BLOCKED`, resolve the listed findings, then re-run `/plan-verify` in the same mode; before a repeat of the closing check, run `/plan-doc` again only when the fix changed something the documentation describes.

## Bindings

- **Drives →** The readiness verdict (`_outputs/verify/readiness.md`) `/plan-execute` reads before building. The conformance verdict (`_outputs/verify/conformance.md`) that closes a built phase, that `/plan-execute` reads before the next phase, and that `/plan-doc` reads. The closing verdict (`_outputs/verify/closing.md`) that ends the pipeline.
- **Satisfies →** The commands registry row "/plan-verify". The readiness, conformance and closing stages of the `/plan` pipeline.
- **Established by ↑** `commands/plan.md` (the pipeline it checks and closes). `rules/planning-techniques.md` (loop until dry, bounded rounds). `rules/stage-files.md` (the Verify stage). `skills/document-authoring/references/quality-dimensions.md` (the text-quality rows).
- **Gated by ←** A generated suite for readiness; an executed phase for conformance; a conformance verdict and a newer coverage map for closing.
- **Cross-bound with ↔** `commands/plan-review.md` (line-by-line audit before verification). `commands/plan-design.md` (the design the readiness check reads for architecture-bearing suites). `commands/plan-execute.md` (reads the readiness verdict and the previous phase's conformance verdict at its Sequence Gate, and runs the conformance checks after each phase it builds). `commands/plan-amend.md` (spec defects route there; an amendment newer than the readiness verdict makes that verdict stale). `commands/plan-doc.md` (documentation after conformance, checked again by the closing pass). `commands/elevate.md` (hardening after a closing `CONFORMS`). `rules/interactive-questions.md` (how findings are put to the user).
