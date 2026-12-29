# evals

> **Role.** The behavioural eval suite: realistic prompts plus graders that check whether Apothem's components fire when they should, stay quiet when they should not, produce their outcome, and whether a rule changes behaviour. It covers every command, every skill, every subagent, every parent rule, every hook the plugin registers, every output style, the status line, the orchestration settings that are on by default, and the install path. The cases are plain data in the plugin-eval case format (`schema_version: "1.1"`), so `claude plugin eval` runs them today and another runner can read the same files later.

## Files

| File | Purpose |
| --- | --- |
| `case.schema.json` | JSON Schema (draft 2020-12) for one case: `prompt.md` frontmatter, `case.yaml`, and each grader. It also documents how each grader type maps to a runner-neutral check. `tests/unit/test_eval_suite.py` validates every case against it. |
| `triggers/` | Trigger cases, one directory per case: `trigger-`, `no-trigger-` and `no-auto-trigger-`. |
| `outcomes/plan/`, `outcomes/research/`, `outcomes/audit/` | One outcome case per pipeline stage, plus extra cases for some modes. |
| `outcomes/goal/` | One outcome case for `/goal`, a user-workflow command that is not a pipeline stage. |
| `outcomes/commands/` | One outcome case per command outside the stage pipelines (`outcome-command-<name>`); `/research` has its case in `outcomes/research/`. |
| `outcomes/skills/`, `outcomes/agents/` | One outcome case per skill (`outcome-skill-<name>`) and per subagent (`outcome-agent-<name>`). A skill that belongs to a stage pipeline (`plan-suite`, `research-suite`) is covered by that pipeline's cases. |
| `outcomes/hooks/` | One case per hook the plugin registers: the SessionStart hook and each message file `hooks.json` names (`outcome-hook-<name>`). |
| `outcomes/output-styles/` | One case per output style (`outcome-output-style-<name>`). A run selects no style, so the case carries its text in `append_system_prompt`. |
| `outcomes/statusline/` | One case that runs the status line script on a seeded plan suite. |
| `outcomes/settings/` | One case per orchestration setting that is on by default (`outcome-setting-<key>`), and one for the setting that is off, `auto_skill_building`, all run with the defaults. |
| `outcomes/install/` | Cases for installing Apothem from a session: preview first, and only tools that are present. |
| `rules/` | A rule-effect pair (`rule-<name>-on`, `rule-<name>-off`) for every parent rule, plus one for the companion `interactive-questions-detail` (the rule-scoping regression set). The other companion rules (`<parent>-<part>`) have no pair: each holds detail that its parent sends the reader to, so the parent's pair is the one that measures behaviour. |

## Counts

`tests/unit/test_eval_suite.py` fails when this table and the suite disagree, so update it in the change that adds or removes a case.

| Tag | Cases |
| --- | --- |
| `trigger` | 86 |
| `no-trigger` | 75 |
| `no-auto-trigger` | 21 |
| `outcome` | 123 |
| `rule-effect` | 118 |
| `pipeline:plan` | 12 |
| `pipeline:research` | 18 |
| `pipeline:audit` | 10 |
| `pipeline:goal` | 2 |
| `class:command` | 8 |
| `class:skill` | 33 |
| `class:agent` | 12 |
| `class:hook` | 14 |
| `class:setting` | 6 |
| `class:install` | 2 |
| `class:output-style` | 5 |
| `class:statusline` | 1 |

The `class:` rows count outcome cases only; trigger cases carry `class:` tags too.

## Case layout

Each case is a directory whose name is the case name. An outcome or rule-effect case keeps its prompt and its graders in files of their own:

```text
<case>/
├── prompt.md        # frontmatter: case fields (tags, limits, tools); body: the prompt
├── graders/<name>.md  # frontmatter: one grader (type and options); body: the rubric of an llm grader
├── case.yaml        # optional: schema_version, name, context.scaffold_script
└── scaffold.sh      # optional: seeds the empty workspace (runs only with --scaffold)
```

A trigger case is short, so it is one `case.yaml`: `tags`, `description` and `expected_outcome` at the top level, the prompt and the limits under `execution`, and the grader under `graders`. The repository has to stay under the 10,000 files and folders that Claude's plugin directory accepts, and a prompt file and a grader file for every trigger case would add about 390.

An outcome case's seed script therefore sits at `outcomes/<pipeline>/<case>/scaffold.sh`. A trigger case that seeds files keeps its script at `triggers/<case>/scaffold.sh`.

Unknown keys fail a case at load time, so metadata travels in `tags`:

| Tag | Meaning |
| --- | --- |
| `trigger`, `no-trigger`, `no-auto-trigger`, `outcome`, `rule-effect` | The case kind (exactly one). |
| `component:<name>` | The command, subagent or stage under test. |
| `class:command`, `class:skill`, `class:agent` | What kind of component a trigger case targets. On an outcome case, `class:command`, `class:skill` or `class:agent` marks a component case. |
| `class:hook`, `class:setting`, `class:install`, `class:output-style`, `class:statusline` | An outcome case for a hook (`component:hook-<name>`), a setting (`component:setting-<key>`), the install path, an output style (`component:output-style-<name>`) or the status line. |
| `pipeline:plan`, `pipeline:research`, `pipeline:audit`, `pipeline:goal` | The pipeline of an outcome case; `pipeline:goal` marks the `/goal` case, which belongs to no stage pipeline. |
| `needs-bash` | The case lists `Bash` in `allowed_tools`, so it runs only in the shell run (see Running). |
| `user-invoked-only` | Only the user starts the command or skill (`disable-model-invocation: true`). |
| `rule:<name>`, `condition:rule-on`, `condition:rule-off`, `rule-scoping-regression` | A rule-effect pair and its condition. |

## Case kinds

- **Trigger.** Every model-invocable command, every model-invocable skill and every subagent has a `trigger-<name>` case (a request in its domain, phrased as a user would type it, never naming it); a few components have extra cases for kinds of request their description must keep catching, such as `research-review`'s `-rebuttal`, `-recover` and `-referee` and `dev-toolkit`'s `-skills-first`. Each is graded by `tool_used` on `Skill` or `Agent` with the component's name in `input_match`, and a `no-trigger-<name>` near miss graded by the same check with `min: 0`, `max: 0`, `arm: both`. Every command and skill that only the user may start has a `no-auto-trigger-<name>` case instead of `trigger-<name>`: a request that matches it exactly must still not start it (`release` has one per mode, `elevate` one for its hardening scope). `plan-suite` and `research-suite` have neither, because they are templates that nobody invokes. A `trigger-<name>` case whose prompt names files (a draft, a module, a plan suite, "this repository") carries a `scaffold.sh` that seeds them, so the model meets the work it is asked about instead of an empty folder; run trigger cases with `--scaffold`, as the CI workflow does.
- **Outcome.** Stage cases: one per plan stage, research stage and audit dimension, plus cases for the `--lens craft` mode of `/code-audit`, the rebuttal and recovery modes of `/research-review`, the full research loop and a humanities spec, and one for `/goal`. The prompt runs the stage as a user would (`/apothem:<stage> …`) on a workspace seeded by `scaffold.sh`, and free graders check the artifact the stage contract names (`file_exists`, `regex` over the file or the reply). Audit cases plant one defect per dimension and also assert the audit is report-only (no `Edit` of the seeded sources). Component cases run a skill as `/apothem:<skill> …`, or ask for a subagent by name and grade its `Agent` dispatch, on a seeded task with one planted defect or a known result. Hook cases make the hook fire (a write, an edit, a plan written to the wrong folder, a git dependency, `eval` on model output, a question) and grade what it changes. Four hook cases (`outcome-hook-pretooluse-edit`, `outcome-hook-pretooluse-notebookedit`, `outcome-hook-pretooluse-usage-pause` and `outcome-hook-posttooluse-proactive-compaction`) check only that the work finishes with the hook registered: they pass without the hook too. `outcome-hook-pretooluse-askuserquestion-recommended` and `outcome-setting-interactive-planning` need `AskUserQuestion`; whether a non-interactive run offers that tool is not confirmed, so read a failure of either as unknown, not as a regression. Setting cases run with the profile defaults and grade the behaviour each default gives; a changed setting has no case, because a run has no profile and cannot be given one. Output-style cases grade what the style asks for (the code first, a findings table, no empty praise); the run without the plugin gets the same appended text, so run them with `--ablation none`. No outcome case needs an `llm` grader.
- **Rule effect.** A plugin eval run loads no rules and no `CLAUDE.md`, so each parent rule has a `rule-<name>-on` and a `rule-<name>-off` case that differ only by `append_system_prompt`, which carries the rule's runtime text (the rule file without frontmatter and without `## Bindings`). The graders check the behaviour the rule asks for, so the pair measures what the rule adds; a pair where both conditions pass shows a behaviour the model has without the rule.

## Grader types, runner-neutral

| Type | Neutral check |
| --- | --- |
| `regex` | A JavaScript-syntax pattern over the final reply (`last_message`), the transcript (`trace`), the created-path list (`files`), or one file (`{source: file, path}`); `match` is `contains`, `not_contains` or `count:N`; case-insensitivity goes in `flags`, never inline. |
| `tool_used` | The number of calls to `tool` whose JSON input matches `input_match` lies in `[min, max]`. |
| `tool_order` | The first matching call of `before` precedes the first of `after`. |
| `file_exists` | A file created during the run matches the `path` glob (or none does, with `exists: false`). |
| `llm` | A judge model votes PASS on the rubric (the grader body) in two of three votes. |

## Running

Every run calls the model and is billed; never run the suite without a cost ceiling. The suite runs against the shipped plugin package, so stage it into a scratch copy of the plugin and keep `plugins/claude-code/` itself untouched:

```bash
tmp="$(mktemp -d)" && cp -R plugins/claude-code "$tmp/plugin" && cp -R evals "$tmp/plugin/evals"
# Leave out the cases that need a shell; they have a run of their own below.
grep -rl --include=prompt.md --include=case.yaml '^tags:.*needs-bash' "$tmp/plugin/evals" | while read -r p; do rm -r "$(dirname "$p")"; done
claude plugin eval "$tmp/plugin" --trust-plugin --scaffold --allow-tools Write Edit \
  --model <model-id> --judge-model <model-id> --max-cost-usd <usd> --no-publish --json results.json
```

A case's `allowed_tools` cannot grant a tool: `Write`, `Edit` and `Bash` reach a case only through `--allow-tools`, which applies to every case of the run. The cases tagged `needs-bash` therefore run apart, from a fresh staged copy that still holds them:

```bash
claude plugin eval "$tmp/plugin" --trust-plugin --scaffold --tag needs-bash --allow-tools Write Edit Bash \
  --model <model-id> --judge-model <model-id> --max-cost-usd <usd> --no-publish --json results-shell.json
```

Claude Code runs a granted `Bash` only inside its sandbox and refuses the run where there is none: use macOS, Linux with `bubblewrap` and `socat`, or WSL2, not native Windows ([Shell grants need a sandbox](https://code.claude.com/docs/en/plugin-evals#shell-grants-need-a-sandbox)). In that sandbox the home folder cannot be read and no host can be reached, so the install cases grade the commands the session runs, not a finished install.

`--tag rule-scoping-regression --ablation none` runs only the rule-effect pairs; `--tag trigger`, `--tag class:hook` and so on select one group. CI runs the same command from the manual `Evals` workflow (`.github/workflows/evals.yml`), gated on the repository variable `RUN_PAID_EVALS` and the `ANTHROPIC_API_KEY` secret; its `shell_cases` input picks the shell run. The runner sends each case's prompt body verbatim, with no header line added.

**What a run costs.** On 2026-12-27 a full `--tag trigger --ablation none` run with `claude-sonnet-5-6` (86 cases, three runs each) cost 22.63 USD by the runner's estimate, about 0.26 USD per case, and took 82 minutes. Set the ceiling to about 25 USD. A ceiling that is too low ends the run as partial (exit 2), and the cases left over are the last ones by name.

**Trigger cases that do not always pass.** In that run 61 cases passed all three runs and the 25 below did not. In each of their 60 failed runs Claude Code began the work itself, with no `Skill` or `Agent` call: 19 runs ended that way, and 41 reached the case's limit of three turns, so they don't show whether the call would have come later. The plugin keeps this behavior on purpose, because telling every session to delegate would add text to every session and could send near misses to a subagent. A run that includes these cases exits 1.

| Passed | Cases |
| --- | --- |
| No run of three | `trigger-convention-auditor`, `trigger-design-critic`, `trigger-dev-toolkit-restart`, `trigger-dev-toolkit-skills-first`, `trigger-mcp-builder`, `trigger-memory-auditor`, `trigger-optimize-everyday`, `trigger-paper-toolkit`, `trigger-plan-doc`, `trigger-projectify`, `trigger-prompt-evaluator`, `trigger-refactor-surgeon`, `trigger-research-review-recover`, `trigger-surgical-guard` |
| One run of three | `trigger-dev-toolkit`, `trigger-knowledge-wiki-notes`, `trigger-knowledge-wiki-synthesize`, `trigger-plan-status`, `trigger-research-review-rebuttal`, `trigger-security-audit-whole-repo`, `trigger-security-scanner` |
| Two runs of three | `trigger-citation-auditor`, `trigger-decision-matrix`, `trigger-dependency-auditor`, `trigger-dev-toolkit-interview` |

One lost run of three can be chance. When a case outside this table fails, run it again before you change its description; when it fails again, read it as a regression.

## Operating in this folder

- **Adding a case:** create `<kind-dir>/<case-name>/prompt.md` and at least one `graders/<name>.md` (for a trigger case, one `case.yaml` that holds both), tag it, and keep the directory name equal to the case name. Prefer free graders (`regex`, `tool_used`, `file_exists`); an `llm` grader states concrete PASS and FAIL conditions.
- **A grader that must never fire** (`max: 0`) sets `min: 0` and `arm: both`, so the no-plugin baseline is scored the same way.
- **Copied text drifts with its source.** After editing a parent rule or an output style, run `python scripts/dev/sync_eval_rule_cases.py`; the test fails until the case text matches.
- **Run output is not source.** `evals/results/` is written by each run and ignored by git; record a run's `results.json` with the model ids and the cost it reports.
- Validate a change with `python -m pytest tests/unit/test_eval_suite.py` (free; no model call).

## Related

- [`../tests/unit/test_eval_suite.py`](../tests/unit/test_eval_suite.py) — schema validation and the coverage contract.
- [`../scripts/dev/sync_eval_rule_cases.py`](../scripts/dev/sync_eval_rule_cases.py) — keeps the rule-effect pairs and the output-style cases in step with their sources.
- [`../.github/workflows/evals.yml`](../.github/workflows/evals.yml) — the manual, cost-capped CI run.
- [`../site/content/docs/how-to/evals.mdx`](../site/content/docs/how-to/evals.mdx) — the how-to page (Run the behavioural evals).
