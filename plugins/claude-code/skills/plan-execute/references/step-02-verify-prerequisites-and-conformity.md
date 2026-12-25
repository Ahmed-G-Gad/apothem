### Step 2: Verify Prerequisites and Conformity

Deploy an Audit Team (CM-25A) for parallel conformity checks. Return pass/fail verdicts only (CM-25C return contract: the `audit` entry of the `agents.return_contract_tokens` setting, default 200, per agent).

- Confirm prerequisites complete in PROGRESS.md. If prerequisites are incomplete (a dependent phase is still Pending/In Progress/Blocked): STOP. Invoke the structured-inquiry channel: question `Prerequisite phases are incomplete; how should execution proceed?`; header `Prereq stop`; options in §3 of `skills/plan-suite/execute-inquiries.md`; `multiSelect: false`. Name the incomplete prerequisite phases in the question body.
- **Target phase status:** If the target phase is not Pending, STOP and inform the user of the recorded state, then offer the options below (record rationale in PLAN-NOTES.md for any override/re-execute path):

  | Status | Inform user of | Option (a) | Option (b) | Option (c) |
  | ------ | -------------- | ---------- | ---------- | ---------- |
  | COMPLETE | phase already complete | re-execute | resume from a specific task | abort |
  | BLOCKED | recorded blocker | resolve blocker and re-execute | force-execute | abort |
  | SKIPPED | upstream blocker that caused the skip | resolve upstream blocker first | force-execute | abort |
  | IN PROGRESS | last-completed task (per Resumption Contract) | resume from next incomplete task (default) | re-execute from phase start | abort |

- Confirm inputs exist. If inputs are missing and not caught by the prerequisite check: STOP and invoke the structured-inquiry channel: question `A declared input is missing from the producing phase's outputs; how should the phase proceed?`; header `Missing input`; options in §4 of `skills/plan-suite/execute-inquiries.md`; `multiSelect: false`. Name the absent inputs in the question body.
- Read Scope — IN vs. OUT. Do not exceed scope.
- Identify the phase's success metric. If no success metric is defined in the phase file, use the Scope's "Success looks like" statement; if that is also absent, log it as a watch item and proceed.
- **Pre-Execution Conformity (CM-11):** Dependencies match the graph, inputs resolve to outputs, decisions match records, tasks align with the preamble. Fail → STOP, recommend `/plan-review`. Near-misses → log as watch items.
- **Review Gate:** The Sequence Gate has already required Review Scorecards, so the no-scorecard and fallback branches here apply only to a run started with `--override`. At EXPLORING: no further scorecard check. At SHARED+ seriousness, verify scorecards exist in PLAN-NOTES.md — check `## Review Scorecards` first; if absent, fall back to `## Generation Scorecards`. Review scorecards take precedence when both exist. If Review Scorecards include a `Review Scope:` field with unaudited dimensions: at PUBLIC_LAUNCH → STOP, require full `/plan-review` before execution; at SHARED → notify the user that unaudited dimensions exist and recommend full `/plan-review` before proceeding. If no scorecards are found at PUBLIC_LAUNCH → STOP, recommend `/plan-review` before execution. If no scorecards are found at SHARED → invoke the structured-inquiry channel: question `No review scorecards were found; should execution proceed without a prior review?`; header `No review`; options in §5 of `skills/plan-suite/execute-inquiries.md`; `multiSelect: false`. If either scorecard is FAIL: at PUBLIC_LAUNCH → hard block, no override — STOP, recommend `/plan-review`; at SHARED → STOP and invoke the structured-inquiry channel: question `A review scorecard failed; the override path requires rationale. How should execution proceed?`; header `Scorecard fail`; options in §6 of `skills/plan-suite/execute-inquiries.md`; `multiSelect: false`. At PERSONAL_USE: if scorecards exist (from either source) and either is FAIL, notify the user (advisory only — do not block).
- If `--dry-run`: analyze and report what would be done. **STOP.**
