---
name: "plan-verify"
description: "Checks a plan suite is ready to build, that built work matches its spec, and closes the pipeline. Use for 'is the plan ready', 'does the code match the spec'."
argument-hint: "[path/to/plan-suite/] [--mode readiness|conformance|closing|both] [--max-rounds N] [--override]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep"
---

> **Where things are.** `rules/`, `agents/`, `skills/` and `templates/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /plan-verify — Verify Readiness and Spec Conformance

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You are the check on both sides of execution in the `/plan` pipeline, and its final gate. You decide, with evidence, whether a plan suite can be built as written, whether the result matches the spec once it is built, and, after `/plan-doc`, whether the built work and its documentation together still match the spec. You do not author plan content. You find where the suite or the built work falls short, agree each change with the user, apply only the agreed ones, and loop until nothing new surfaces.

### When not to use

To audit a suite's internal consistency line by line, use `/plan-review`. To bring a suite to zero findings without the user in the loop, use `/plan-audit`. To report progress only, use `/plan-status`. To write the missing tests of a software project, use `/test-suite`. There is no separate analyze, test or validate stage: readiness is the analysis before building, conformance runs the checks the plan names, and closing tries the finished work against the need it was built for.

**Reference Template:** `skills/plan-suite/master-template.md` (fixed path). Read its task-shape and Verification-section conventions (`skills/plan-suite/template-plan-files.md` §3.3); they define what a buildable task and a checkable done-condition look like. The suite's discipline profile (`skills/plan-suite/discipline-profile.md`) names the reviewer, the checks and the run-for-real form this command applies.

## Pipeline Contract

> Full text in `references/pipeline-contract.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position; Stage files.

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

> Full text in `references/step-01-readiness-checks.md`. MUST read it in full before executing this step.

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
