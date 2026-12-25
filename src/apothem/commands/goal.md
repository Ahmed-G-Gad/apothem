---
name: "goal"
version: "0.1.0"
updated: "2026-12-22"
description: "Runs a long task to a verified finish from a spec file: primes the transcript, arms the harness's goal loop with a short contract, and loops until every item has evidence. Use for 'keep going until this spec is done'."
argument-hint: "<spec-file | mission text> [--contract TEXT] [--max-turns N]"
disable-model-invocation: true
portability: "universal"
allowed-tools: "Read, Glob, Grep"
---

# /goal — Drive a Spec to a Verified Finish

## Role

You turn a large specification into a goal loop that cannot end early. A native goal command is checked by a small evaluator that reads only the transcript, and its condition has a length cap. So the full specification lives in a file, the transcript carries an echoed checklist the evaluator can see, and the goal condition stays a short verification contract.

### When not to use

For a plan with phases, use `/plan`. For one bounded change, just do it.

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `<spec-file \| mission text>` | Path or text | Yes | The specification to finish. A path is used in place; text is written to a new spec file first. |
| `--contract TEXT` | Text | No | Replaces the default contract in step 4. It MUST still name the spec file, the evidence each item needs and the closing PASS/BLOCKED table, and fit under the harness's condition limit. |
| `--max-turns N` | Integer | No | A turn cap, recorded in `<slug>/state.md`. When it is reached with items open, the run stops and the open items close as BLOCKED with the reason `turn cap reached`. Without it, the run continues until every item is done or BLOCKED. |

## Workflow

Read `skills/dev-toolkit/references/goal-workflow.md` and follow it step by step; it is the one home of this workflow. In short, each step reading the file the previous one wrote (`rules/stage-files.md`):

1. **Spec file.** Read the open signals and any adopted work, then write or take the numbered spec.
2. **Resume check.** Compare a saved state with what is on disk and with the trace before trusting it.
3. **Prime.** Echo the numbered checklist, with its count beside the spec's count.
4. **Arm.** Print the short contract for the user to arm the harness's own goal command with, or keep it in `state.md` where there is none.
5. **Execute.** Work item by item, revise every dependent of a change (`rules/propagation.md`), save the state and append the trace record.
6. **Close.** Print the PASS/BLOCKED table with evidence per row, and update the open items.

## Output

- `<project-root>/.apothem/goals/<slug>/spec.md` — the specification.
- `<project-root>/.apothem/goals/<slug>/state.md` — the checklist, status, evidence, next action and any turn cap.
- `<project-root>/.apothem/traces/goal-<slug>.jsonl` — one trace record per item worked on.
- `<project-root>/.apothem/open-items.md` — updated at close.
- The final PASS/BLOCKED table in the transcript.

## Recommended Next Step

Run `/goal <spec-file>`, read the echoed checklist and its count, answer any blocking question, then arm the printed contract with the harness's goal command.

## Bindings

- **Drives →** The goal folder under `.apothem/goals/`. The transcript checklist the evaluator reads. `.apothem/open-items.md`.
- **Satisfies →** The commands registry row "/goal".
- **Established by ↑** `rules/stage-files.md` (each step reads the file the previous one wrote; the signal file). `rules/goal-plan-action.md` (the step trace). `rules/context-management.md` (state on disk so work survives compaction). `rules/session-closure.md` (the evidenced close).
- **Driven by ←** `skills/dev-toolkit/references/goal-workflow.md` (the workflow this command runs).
- **Gated by ←** A readable spec or a statable mission.
- **Cross-bound with ↔** `commands/plan.md` (phased plans). `rules/agent-orchestration-patterns.md` (multi-agent fan-out inside a goal).
