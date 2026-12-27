# Skills

Skill definitions — reusable, detectable techniques the harness loads on demand. Each skill is **one folder** whose entry point is `SKILL.md`: a Markdown file with YAML frontmatter declaring the skill's identity and trigger surface, and a body specifying the procedure.

## Index

| Skill | Purpose | Invocability |
|-------|---------|--------------|
| [`academic-reviewer/`](academic-reviewer/) | A referee's view of scholarly work, as reviewer and handling editor in one: a numbered brief review, an eight-section full review or a consultative answer, one verdict from a fixed set, prioritized revisions, and a confidential note to the editor. Also judges revisions, rebuttals and sets of reviews. | User-invocable only (it sets how the whole conversation runs, so the user starts it by name). |
| [`decision-matrix/`](decision-matrix/) | A weighted, evidence-cited choice between a few named options: dealbreakers first, a sensitivity check on the weights, a runner-up, and the cheapest reversible first step. Many or continuous options go to `optimize`. | Model-invocable and user-invocable. |
| [`deck-architect/`](deck-architect/) | A high-stakes deck written as Markdown slide source, one slide at a time: intake, storyboard, build on one theme, a severity-graded review, rehearsal and question preparation, and a delivery bundle. | User-invocable only (it sets how the whole conversation runs, so the user starts it by name). |
| [`dependency-upgrade/`](dependency-upgrade/) | Changelog-reviewed, pinned, check-verified dependency upgrades for any package ecosystem: finds the manifest, lockfile, outdated query, and audit command, reviews each changelog for breaking changes, applies pinned bumps, and runs the project's checks. | User-invocable only (it changes manifests and lockfiles). |
| [`dev-toolkit/`](dev-toolkit/) | Build loops for any deliverable: reproduce-first debugging, check-first changes, vertical slices, requirement-to-issue breakdown, spec interviews sized to the task, mockups before a front end, a spec carried to a verified finish (also where `/goal` is left out), repeatable procedures saved as skills, and clean restarts of drifted work. | Model-invocable and user-invocable. |
| [`diagram-authoring/`](diagram-authoring/) | Diagrams and charts chosen by the question they answer: a typed source, validated before rendering, looked at after, and exported as vector and raster images. | Model-invocable and user-invocable. |
| [`document-authoring/`](document-authoring/) | Long cited documents (thesis, report, manual, book) in a discovered format: an approved outline, small linked files, verified citations, a rule-based build, a look at the output, and publishing as a separate approved step. | Model-invocable and user-invocable. |
| [`ecosystem-audit/`](ecosystem-audit/) | An audit of the user's own agent setup (instruction files, rules, skills, hooks, tool configuration, memory) for stale, conflicting, duplicated, or dangling rules and unused tools; FIX-class findings apply under `--fix`. An `apothem` mode audits an Apothem source checkout. | Model-invocable and user-invocable; also dispatchable from `/plan-execute` discovery. |
| [`eval-harness/`](eval-harness/) | Reproducible evaluation of any scorable candidate (a model, prompt, skill, workflow, solver, or process): a labeled dataset with a held-out split, a tested grader, a runner, and a report with one number and its error bar; `skill` mode compares runs with and without a skill. | Model-invocable and user-invocable. |
| [`incident-runbook/`](incident-runbook/) | Runbooks for any system or process: Trigger, Diagnosis, Action, Verification, and Rollback, with a rollback per action, a confirmation gate on anything that cannot be undone, and each fixed incident turned into a new check. | Model-invocable and user-invocable. |
| [`issue-lifecycle/`](issue-lifecycle/) | Issue to fix with evidence at each stage: duplicate-checked issue drafts, read-only sizing, a failing-check checkpoint, an ours-or-dependency fix decision, a drafted reporter request, and an opt-in draft pull request. | User-invocable only (it drafts outward-facing text; it pushes and opens a draft pull request only in `publish`, after three confirmations, and never posts the reporter request). |
| [`knowledge-wiki/`](knowledge-wiki/) | A Markdown knowledge base grown from project sources, plus cited syntheses of given documents: source pages with their reading basis, typed relations with confidence, consensus and contested claims kept apart, the user's own notes filed one idea to a page, answers from the base first, a review of recent notes, a lint, a drift report, and hub analysis. | Model-invocable and user-invocable. |
| [`manuscript-architect/`](manuscript-architect/) | A journal manuscript as compile-ready LaTeX, one unit at a time, in six modes: concept to draft, refinement, hostile review, contribution statement, response to reviewers, and submission dossier, with a session ledger and one alternative kept open each turn. | User-invocable only (it sets how the whole conversation runs, so the user starts it by name). |
| [`media-authoring/`](media-authoring/) | Video, animation and audio, alone or together: a brief, a two-column script and a storyboard, a rough version of the whole before any polish, sound and picture timed to each other, captions, transcript and description, and a check of the delivered file that says what was measured, seen, heard or left for a person. | Model-invocable and user-invocable. |
| [`metaheuristic-architect/`](metaheuristic-architect/) | Metaheuristics treated as stochastic processes: the metaphor stripped to a transition kernel, a novelty verdict against known operators, a seven-probe stress test, repaired variants, a vectorized implementation, and a fair benchmark, across six modes. | User-invocable only (it sets how the whole conversation runs, so the user starts it by name). |
| [`monograph-architect/`](monograph-architect/) | Research and drafts turned into a press-ready scholarly book in six phases: concept, narrative outline, drafting, technical chapters, evidence audit and commercial copy, delivered as modular LaTeX that ends on Architect's Notes. | User-invocable only (it sets how the whole conversation runs, so the user starts it by name). |
| [`optimize/`](optimize/) | Optimization of decisions with many possible answers (schedules, routes, budgets, mixes, cutting plans, parameter tuning): a stated model, a method chosen by problem class, a device setting with a CPU fallback, an independent check, and benchmarks against baselines with seeds and statistics. | Model-invocable and user-invocable. |
| [`paper-toolkit/`](paper-toolkit/) | Work on papers and other source documents without a research suite: reading notes, comparisons, a related-work draft from supplied sources, an author-side critique, a novelty check, a reference style pass, and reference entries built from identifiers. | Model-invocable and user-invocable. |
| [`perspectives/`](perspectives/) | A contested question argued from several separate viewpoints, then reconciled: agreement, real disagreements and what would settle each, a recommendation with its confidence, and the strongest dissent kept visible. | Model-invocable and user-invocable. |
| [`plan-suite/`](plan-suite/) | The plan-suite template: suite structure, mandates, and principles that the `/plan` pipeline stages read. | Reference only: not user-invocable and not model-invocable. The `/plan` pipeline stages read the template by path. |
| [`prompt-architect/`](prompt-architect/) | One prompt designed, repaired, run, taught, compared or stress-tested in conversation: one mode per reply, one copy-ready block, and a review of the strategy, the failure modes and the settings to adjust. It shares its technique and failure references with `prompt-engineering`. | User-invocable only (it sets how the whole conversation runs, so the user starts it by name). |
| [`prompt-engineering/`](prompt-engineering/) | Structured prompts checked against eval cases: the task contract, a prompt with role, instructions, and output schema, happy, edge, and adversarial cases, and revisions tied to failing cases. `--team` designs a small agent team for one workflow. | Model-invocable and user-invocable. |
| [`refactor-extract/`](refactor-extract/) | Behavior-preserving extraction of one symbol or file: a duplicate scan first, the behavior recorded as a specification, a fresh re-derivation that fixes a named weakness, a dependents sweep, and verification that behavior held. | Model-invocable and user-invocable. |
| [`research-architect/`](research-architect/) | A vague interest turned into a defended research blueprint for the user's academic level: calibration questions, three or four distinct trajectories with a feasibility matrix, a six-section blueprint, a hostile review of it with one verdict, and three ways to go on. | User-invocable only (it sets how the whole conversation runs, so the user starts it by name). |
| [`research-suite/`](research-suite/) | The research-suite template: suite layout, the ten rigor mandates (R1 to R10), and the 13-stage research lifecycle, one stage per `/research-<stage>` command. | Reference only: not user-invocable and not model-invocable. The `/research` pipeline stages read the template by path. |
| [`secret-rotation/`](secret-rotation/) | Rotation of a leaked credential: find every exposure, revoke at the issuer first, re-issue with least privilege, rewire configuration through indirection, and confirm no plaintext is left with the project's own scanner. | User-invocable only (it revokes and re-issues live credentials). |
| [`software-architect/`](software-architect/) | A principal-level software advisor in six modes: a quick answer, a design, code, a review with severities and a verdict, a clarification round, and a stop on unsafe practice with the correct standard. | User-invocable only (it sets how the whole conversation runs, so the user starts it by name). |
| [`surgical-guard/`](surgical-guard/) | Minimal, anchored edits followed by a review of only their diff (clean code, tests, and comments checked against the signature) and a sweep of everything that depends on the change. | Model-invocable and user-invocable. |
| [`teaching-pack/`](teaching-pack/) | A teaching pack from one source of any kind: goals, a curriculum, walk-throughs, worked examples, a quiz with an answer key, and a glossary, each line marked with its source; when the user is the learner, a measure, plan, teach, practice loop. | Model-invocable and user-invocable. |
| [`test-authoring/`](test-authoring/) | Behavior-first tests for one unit in any language: checks written first and proved to fail, happy, edge, and failure paths at the right level, and residual gaps reported. Writes tests only. | Model-invocable and user-invocable. |
| [`thesis-architect/`](thesis-architect/) | A thesis or dissertation engineered as a compile-clean, multi-file LaTeX project by a co-author who argues with its logic, in four modes: a full project, one revised file with its preamble changes, a bibliography delta, and a strategic response that settles the spine before any prose. | User-invocable only (it sets how the whole conversation runs, so the user starts it by name). |
| [`ui-design/`](ui-design/) | Interface design, mockups, redesign, and audit to a banded floor: clickable mockups to choose from, an audit before any redesign, passes in a fixed order, a build record and log, and reviews before delivery. | Model-invocable and user-invocable. |
| [`vuln-triage/`](vuln-triage/) | Triage of one named vulnerability or advisory: severity, the affected surface, reachability, a remediation route, and a recorded disposition with its reasons. | Model-invocable and user-invocable. |

A skill is model-invocable when `disable-model-invocation` is `false`: the model may load it when a request matches its description. The default is `false` for read-only and advisory skills. A skill is user-invocable only (`true`) when running it changes state outside the working tree, depends on the user choosing the moment, or sets how the whole conversation runs. Of the 33 skills, 19 are model-invocable, 12 are user-invocable only (`dependency-upgrade`, `secret-rotation`, `issue-lifecycle`, `academic-reviewer` and the eight whose names end in `-architect`), and 2 are reference-only templates (`plan-suite`, `research-suite`). The session-start skill index lists the model-invocable and manual names by area; see the Hooks reference page.

## What a skill is

A skill packages a technique with a **detection signal** — the frontmatter `description` enumerates the phrasings or contexts that match the skill — and a **procedure** — the body that runs once matched. The harness offers a matched skill to the model, which invokes it.

**Skill or command.** A skill is reusable know-how loaded on demand when a task matches it. A command is a workflow the user starts on purpose, usually with arguments and a fixed sequence of steps. One name is either a skill or a command, never both. The two templates (`plan-suite`, `research-suite`) stay skills because skills are the folder form a command can read by path in every install: each holds the shared template and references its pipeline's commands load, and neither is listed or invoked on its own. The full test and its reasons are in [ADR 0007](https://apothem.ahmedgad.com/docs/adr/0007-skill-command-pillars/); `tests/unit/test_pillars.py` enforces it.

## Progressive disclosure

Skills load on demand. Keep `description` precise enough that the harness can
match the skill from the user's request, touched paths, or task class without
pulling unrelated procedures into baseline context. When a skill applies only to
one subtree, name the subtree or file class in the detection signal and keep
supporting references beside `SKILL.md` so the procedure can load them
selectively.

## The skill convention

- **One folder per skill**, named in kebab-case, under `skills/`.
- **Entry point is always `SKILL.md`** with YAML frontmatter validated against [`../schemas/skill.schema.json`](../schemas/skill.schema.json). Required frontmatter fields (per `skill.schema.json`): `name`, `version`, `updated`, `description` (the detection signal), `archetype` (the skill's shape class, e.g. `audit-template`, `workflow-template`), `userInvocable` (the Claude Code emission spells it `user-invocable`; the schema requires exactly one of the two spellings), `disable-model-invocation`, and `allowed-tools`; the optional `argument-hint` field may also appear.
- **Supporting files** live alongside `SKILL.md` in the same folder. The `plan-suite/` skill ships `master-template.md`, the plan-suite template the `/plan` pipeline stages read, and `plan-review-workflow.md`, the `/plan-review` per-pass reference.

## Folder contents

| Path | Role |
|------|------|
| `ecosystem-audit/SKILL.md` | The audit skill's entry point: the `config` and `apothem` modes and the finding classes. |
| `ecosystem-audit/references/procedure.md` | The improvement classification and cadence guidance, plus the `apothem`-mode five-phase procedure, harness-component alignment checks, and failure-recovery table. |
| `ecosystem-audit/references/audit-fortress.md` | The shared review-command skeleton (flowchart and per-command parameter table) the nine review commands cite. |
| `plan-suite/SKILL.md` | The plan-suite skill's entry point. |
| `plan-suite/master-template.md` | The plan-suite template resolved by `/plan-spec`, `/plan-generate`, `/plan-review`, `/plan-audit`, `/plan-design`, `/plan-verify`, `/plan-execute`, `/plan-status`, `/plan-amend`, and the `/plan` orchestrator that runs them; `/plan-doc` loads the skill for pipeline context only. |
| `plan-suite/suite-resolution.md` | Which suite a `/plan` stage works on when no path is given, and what it says when there is none. |
| `plan-suite/plan-review-workflow.md` | The per-pass workflow detail (Steps 1 to 12) of `/plan-review`, read section by section by that command. |
| `research-suite/SKILL.md` | The research-suite skill's entry point. |
| `research-suite/research-template.md` | The research-suite template the `/research-<stage>` commands read. |
| `research-suite/references/directory-structure.md` | The research-suite directory map. |
| `research-suite/references/rigor-mandates.md` | The ten rigor mandates (R1 to R10) in full. |
| `research-suite/references/lifecycle.md` | The 13-stage research lifecycle and the per-stage invoking-surfaces table. |
| `research-suite/references/evidence-stewardship.md` | The six evidence-stewardship commitments a study keeps. |
| `research-suite/references/advancement-gate.md` | The gate a stage must clear before the lifecycle advances. |
| `research-suite/references/analysis-discipline.md` | Test selection by design, unit of analysis, missing data, reading a null, Bayesian plans and result-level bias appraisal. |
| `research-suite/references/autonomous-experiment-loop.md` | The unattended experiment loop and its stopping conditions. |
| `research-suite/references/blinding-and-disclosure.md` | Blinding protocol and the disclosure obligations that accompany it. |
| `research-suite/references/comparator-provenance.md` | How a comparator's origin and version are recorded so a result stays attributable. |
| `research-suite/references/compute-utilization.md` | Compute accounting for a run — what is measured and what is reported. |
| `research-suite/references/empirical-comparison-rigor.md` | The bar an empirical comparison clears before its claim may be stated. |
| `research-suite/references/experiment-program-scaffold.md` | The scaffold an experiment program is laid out against. |
| `research-suite/references/figure-integrity.md` | The honesty, disclosure and accessibility floor for research figures and experimental images. |
| `research-suite/references/plan-branching-and-contingencies.md` | The plan stress test, evidence labels on plan inputs and the contingency records that complete the `/research-proposal` risk register. |
| `research-suite/references/power-and-sample-size.md` | Recorded sizing inputs, effect-range sensitivity, sizing for the planned analysis, clustering, attrition, simulation power and sequential looks. |
| `research-suite/references/search-record.md` | The search record, study-level flow counts, integrity status and risk-of-bias record `/research-sources` keeps in the source ledger. |
| `research-suite/references/study-allocation-and-structure.md` | The experimental unit, allocation, masking, nuisance factors and run order, within-unit and multi-factor layouts, and control conditions. |
| `research-suite/references/talk-and-poster.md` | Talk intake, time budget, poster adaptation, the figure rule and the compiled-artifact check for `/research-disseminate` and `/research-publish`. |
| `research-suite/references/venue-profiles.md` | Generic venue profiles, the axis-to-verdict rule and the recommendation-scale mappings that `/research-review --paper` applies. |
| `research-suite/references/external-paper-checks.md` | Paper types, reviewer roles and the equation, ablation, baseline and consistency checks for a paper outside any suite. |
| `research-suite/references/novelty-check.md` | The shared novelty check: a recorded search for the closest prior work, a verdict per component of the contribution and on their combination, a comparison per claimed contribution, and novelty sentences that name the closest work; used by `paper-toolkit novelty` and the research stages. |
| `research-suite/references/submission-readiness.md` | The readiness check a manuscript passes before submission to any venue. |
| `research-suite/references/rebuttal-and-recovery.md` | Responding to reviews and recovering from a rejection, shared by `/research-review --rebuttal` and `--recover`, `/research-publish`, and `/research-proposal --resubmission`. |
| `research-suite/references/discipline-profile.md` | The fields of a suite's discipline profile, how to discover each, and the method-family table. |
| `research-suite/references/test-time-discovery.md` | The bounded search for a better approach on the task at hand, scored each round, with a held-out check and the round budget from the `eval.discovery_budget` setting; used by `/research-design`, `/research-experiment`, `/plan-execute`, `/test-suite`, `/eval`, `optimize` and `test-authoring`. |
| `research-suite/references/source-discovery.md` | Finding, fetching, and cross-checking sources for a question, read by `/research --depth light` and `/research-sources`. |
| `research-suite/references/study-type-checks.md` | The checks each study type owes: question alignment, constructs, sampling, statistics, causal designs, surveys, qualitative work, clustered data, and the claim language each supports. |
| `research-suite/references/learned-model-evaluation.md` | Evaluating a learned model: the evidence each claim needs, leakage, state-of-the-art claims, metrics and thresholds, calibration, external validation, ablations, language models and agents, benchmarks and datasets. |
| `research-suite/references/artifact-and-reproducibility.md` | Reproducibility terms and an evidence ladder, availability statements, preregistration, artifact review, and the checks for software, simulation, formal and security work. |
| `research-suite/references/reporting-standards.md` | The reporting guideline each study type owes, where it lives and what it demands, ethics frameworks, and how to check for a newer version. |
| `research-suite/references/integrity-signals.md` | Integrity signals in citations, text, images, data and statistics, three tiers of wording for them, and when to tell the editor. |
| `research-suite/references/ideation-lenses.md` | Five lenses that produce research questions beyond the gaps a synthesis found, and how to combine them and keep the results distinct. |
| `test-authoring/SKILL.md` | The test-authoring skill's entry point and procedure. |
| `refactor-extract/SKILL.md` | The refactor-extract skill's entry point and procedure. |
| `dependency-upgrade/SKILL.md` | The dependency-upgrade skill's entry point and procedure. |
| `incident-runbook/SKILL.md` | The incident-runbook skill's entry point and procedure. |
| `secret-rotation/SKILL.md` | The secret-rotation skill's entry point and procedure. |
| `vuln-triage/SKILL.md` | The vuln-triage skill's entry point and procedure. |
| `optimize/SKILL.md` | The optimize skill's entry point and procedure. |
| `optimize/references/problem-classes.md` | How to classify an optimization model, the class table, everyday examples, routing variants, and pitfalls that change the class. |
| `optimize/references/method-selection.md` | Method choice by class and size, the method families, the device check, stopping and status, solver features (warm start, presolve, crossover, model files, incumbent callbacks, batch solves), and choosing a solver the project already has. |
| `optimize/references/benchmarking.md` | Baselines, fair comparison, seeds and repetitions, measures, statistics, and the results table. |
| `optimize/references/code-conventions.md` | Layout, documentation comments, inline comments, and reproducibility for optimization code in any language. |
| `prompt-engineering/SKILL.md` | The prompt-engineering skill's entry point and procedure. |
| `prompt-engineering/references/agent-team.md` | The design of a small agent team: blueprint, hand-overs, prompts, tests and first week. |
| `prompt-engineering/references/technique-selection.md` | Which technique fits which need, the section template, the long-context layout, structured output, reusable lines, and what an agentic prompt adds. |
| `prompt-engineering/references/failure-modes-and-stress.md` | How a prompt fails, the root cause behind each symptom, its fix, and the nine classes of stress probe. |
| `eval-harness/SKILL.md` | The eval-harness skill's entry point and procedure. |
| `diagram-authoring/SKILL.md` | The diagram-authoring skill's entry point and procedure. |
| `media-authoring/SKILL.md` | The media-authoring skill's entry point and procedure. |
| `media-authoring/references/planning-and-script.md` | The reference study, the script of what is heard and seen, timing from a real reading, the storyboard file, and the rough version. |
| `media-authoring/references/footage.md` | The shot list, filming, screen recordings, existing and generated clips, matching the shots, and text over the picture. |
| `media-authoring/references/animation.md` | Live or rendered playback, frames computed from time, movement that reads and looks real, loops, and animated data. |
| `media-authoring/references/audio.md` | Recording or generating speech, editing without changing the meaning, music and effects, mixing with a measured gap under speech, and loudness targets. |
| `media-authoring/references/editing-and-sync.md` | The edit list, cutting picture, which of sound and picture leads, sync limits, and finding and fixing an offset or a drift. |
| `media-authoring/references/accessibility.md` | Captions, transcripts, description, motion, flashing, sound that starts by itself, text on screen, and other languages. |
| `media-authoring/references/checks-and-delivery.md` | The four kinds of check, the checks per medium, improvement rounds, delivery settings, rights and labels, and the delivery package. |
| `media-authoring/references/ffmpeg-recipes.md` | Tested FFmpeg commands for reading, cutting, mixing, measuring, encoding, and rendering frames from a page. |
| `document-authoring/SKILL.md` | The document-authoring skill's entry point and procedure. |
| `document-authoring/references/quality-dimensions.md` | The shared quality checklist (substance, rigor, formal content, visuals, structure, readability, references, readiness) used by document reviews, `/research-paper`, `/research-review` and `/projectify` conversions. |
| `document-authoring/references/latex-structure.md` | The file layout for a long typeset document: folders, main file, preamble, macros, chapters, appendices, one shared authorship block, building, and publishing. |
| `document-authoring/references/latex-build.md` | Compiled preambles for an article, a thesis and a book, the title and author blocks, cross-references, algorithms, tables, code, bibliography, and the compile audit. |
| `document-authoring/references/authorship-and-declarations.md` | Contribution roles, declarations, tool disclosure, the title and abstract, suggested reviewers, the cover letter and the submission dossier. |
| `document-authoring/references/book-craft.md` | What turns research into a book: the six phases, chapter craft, technical chapters, commercial copy, the project tree, the chapter checklist and production hygiene. |
| `dev-toolkit/SKILL.md` | The dev-toolkit skill's entry point and procedure. |
| `dev-toolkit/references/goal-workflow.md` | The workflow that carries a spec file to a verified finish: read by the `goal` mode and by the `/goal` command, and present on tools whose install leaves the command out. |
| `surgical-guard/SKILL.md` | The surgical-guard skill's entry point and procedure. |
| `knowledge-wiki/SKILL.md` | The knowledge-wiki skill's entry point and procedure. |
| `knowledge-wiki/references/page-templates.md` | Page templates for sources, entities, syntheses, notes, the index and the log. |
| `knowledge-wiki/references/personal-notes.md` | Personal notes: what makes a good one, and the inbox, ask and review modes. |
| `knowledge-wiki/references/lint-catalog.md` | The deterministic lint checks and how each is detected. |
| `knowledge-wiki/references/drift-and-hubs.md` | The drift fingerprint and the hub and bridge analysis. |
| `decision-matrix/SKILL.md` | The decision-matrix skill's entry point and procedure. |
| `decision-matrix/references/scoring-and-sensitivity.md` | Scoring rules, totals and the weight-sensitivity check. |
| `issue-lifecycle/SKILL.md` | The issue-lifecycle skill's entry point and procedure. |
| `issue-lifecycle/references/stage-details.md` | Per-stage detail for create, size, reproduce, fix and publish, plus the reporter request. |
| `paper-toolkit/SKILL.md` | The paper-toolkit skill's entry point and procedure. |
| `paper-toolkit/references/reading-note.md` | The one-paper reading note: claim, method, evidence, limits and what the paper is citable for. |
| `paper-toolkit/references/paper-comparison.md` | The 2 to 5 paper comparison: comparability axes, verdicts and the cite-for table. |
| `paper-toolkit/references/related-section.md` | The related-work draft from supplied sources, with citation-needed markers and a coverage report. |
| `paper-toolkit/references/critique-template.md` | The author-side critique: strengths, reviewer questions, ranked changes and what was not judged. |
| `paper-toolkit/references/reference-style-pass.md` | The reference style pass: duplicates, missing fields, inconsistent form, key collisions, truncated author lists and format well-formedness. |
| `paper-toolkit/references/bibliography-entries.md` | The `entries` guide: reference entries from identifiers with fields taken from an opened record, the entry type chosen from the record, blank-field states and the normalized entry form. |
| `perspectives/SKILL.md` | The perspectives skill's entry point and procedure. |
| `perspectives/references/viewpoint-roster.md` | Viewpoint roster, brief, return template and reconciliation worksheet. |
| `teaching-pack/SKILL.md` | The teaching-pack skill's entry point and procedure. |
| `teaching-pack/references/pack-templates.md` | The source-marker legend and the shape of each pack part. |
| `teaching-pack/references/source-requirements.md` | What each part needs from the source, what each reading basis allows and the signs of padding. |
| `teaching-pack/references/slide-outline.md` | The optional slide-outline shape and the hand-off to a host slide or document skill. |
| `teaching-pack/references/pre-delivery-checks.md` | The checks run before a pack is delivered. |
| `ui-design/SKILL.md` | The ui-design skill's entry point and procedure. |
| `ui-design/references/rule-catalog.md` | The four bands (baseline, habit, polish, bookkeeping), grading, check classes, waivers and acknowledgements, and the rule table. |
| `ui-design/references/build-record.md` | The build record at the top of the stylesheet, the check-only record, self-critique, the decision summary, the build log with rotation, and the handoff material request. |
| `ui-design/references/surface-classes.md` | Scope (component, page, app screen), genre and the dials, and the steps and rules each one sets. |
| `ui-design/references/page-anatomy.md` | The material inventory, the visitor's job, and which sections a page holds and in what order. |
| `ui-design/references/page-shapes.md` | Named page shapes on six axes, used to record a build and to rotate between builds. |
| `ui-design/references/direction-and-themes.md` | What a theme may hold, how candidate directions are proposed and picked, brand capture, and the safe-fetching rules every fetch follows. |
| `ui-design/references/layout-and-composition.md` | Canvas, spacing, section rules, the composition library and responsive behavior. |
| `ui-design/references/hero.md` | The opening screen: posture, fold fit, visual, words and entrance. |
| `ui-design/references/typography.md` | Face count and choice, the type scale, heading, body and label setting, and font loading. |
| `ui-design/references/color-and-surfaces.md` | The palette, contrast, dark mode, depth and texture. |
| `ui-design/references/interaction-and-motion.md` | Control states, forms, overlays, feedback and motion. |
| `ui-design/references/imagery-and-data.md` | Pictures, product captures, icons, logos, video and charts: source, size and framing. |
| `ui-design/references/copy-and-honesty.md` | Page copy, labels, nav and footer, and what a page may claim. |
| `ui-design/references/redesign.md` | Changing an existing page: the preservation contract, depths, the before-record, the regression sweep, several pages, and pages this skill did not build. |
| `ui-design/references/mockups.md` | Mockup mode: when to offer mockups, distinct variants, building and checking them, and turning the pick into the front-end spec. |
| `ui-design/references/design-md-template.md` | The `DESIGN.md` locked-system template, the token and base sheet templates, the framework mapping and the token JSON export. |
| `ui-design/references/pre-delivery-checklist.md` | The sweep, the builder's side of the hero and finish reviews, the manual passes and the polish list. |
| `ui-design/references/review-protocols.md` | The reviewer's side of the hero and finish reviews, loaded by the `design-critic` subagent; the building thread loads it only at the review point, for a small job or on a host that cannot run that subagent. |
| `academic-reviewer/SKILL.md` | The academic-reviewer skill's entry point and procedure. |
| `academic-reviewer/references/contribution-and-verdicts.md` | Evidence labels, severity boundaries, contribution types and ceiling, novelty, repairability, the verdict matrix, the desk screen, reviewer confidence, and the fourteen administrative checks. |
| `academic-reviewer/references/section-diagnostics.md` | Field lenses, venue calibration, where the inferential chain breaks, and what to test in each section of a manuscript. |
| `academic-reviewer/references/report-forms.md` | The values to fix at intake, what each of the eight sections of the full report must hold, and the verdicts on a venue scale. |
| `academic-reviewer/references/revision-rounds.md` | Judging a revision or a rebuttal, templates for other shapes of review, and a phrasebank. |
| `deck-architect/SKILL.md` | The deck-architect skill's entry point and procedure. |
| `deck-architect/references/slide-build.md` | The build loop, the deck repository, the theme and its directives, the layouts, the composition rules and the export commands. |
| `deck-architect/references/deck-types-and-rigor.md` | The spine of each deck type, the severity scale and audits, sourcing, rights and accessibility, and question preparation. |
| `manuscript-architect/SKILL.md` | The manuscript-architect skill's entry point and procedure. |
| `manuscript-architect/references/repository-and-review.md` | The repository tree, the emission order, the methods and statistics standard, the audit chain with its severities, response wording, and partial artifacts. |
| `metaheuristic-architect/SKILL.md` | The metaheuristic-architect skill's entry point and procedure. |
| `metaheuristic-architect/references/deconstruction-and-taxonomy.md` | From a metaphor to a formal process: the translation map, notation, the user triad, canonical families, isomorphism tests, and the closed verdict set. |
| `metaheuristic-architect/references/diagnostics-and-remediation.md` | The seven probes, the remediation contract, and the three families of repaired variants. |
| `metaheuristic-architect/references/implementation-and-benchmarks.md` | Engineering constraints, the reference algorithm and its validation driver, suites, strong baselines, protocol, statistics, and the reproducibility checklist. |
| `monograph-architect/SKILL.md` | The monograph-architect skill's entry point and procedure. |
| `prompt-architect/SKILL.md` | The prompt-architect skill's entry point and procedure. |
| `research-architect/SKILL.md` | The research-architect skill's entry point and procedure. |
| `research-architect/references/calibration-and-blueprint.md` | The five academic tiers, what each blueprint section owes, the hazards to surface early, the feasibility matrix, and the hostile review. |
| `software-architect/SKILL.md` | The software-architect skill's entry point and procedure. |
| `software-architect/references/engineering-doctrine.md` | Topology choice, seam contracts, trade-off records, one-way doors, and data, interface and code design. |
| `software-architect/references/security-and-operations.md` | Security controls, performance, concurrency, resilience, observability, testing and delivery standards. |
| `software-architect/references/review-and-templates.md` | The severity scale, the finding format, the verdicts, the review order, checklists, and the shape of each output. |
| `thesis-architect/SKILL.md` | The thesis-architect skill's entry point and procedure. |

## Operating in this folder

- **One folder per skill; the entry point is always `SKILL.md`,** never a differently-named file. The `description` frontmatter field is the match surface: make it precise enough that the harness selects the skill from the request, touched paths, or task class without pulling unrelated procedures into context. Keep it to 250 characters or fewer. CI runs `scripts/dev/validate_ecosystem.py`, which fails a longer one. `skill.schema.json` allows up to 1,024 characters, the [Agent Skills](https://agentskills.io/specification) limit.
- **Keep supporting files self-loading and beside the entry point;** do not scatter a skill's references across the tree, so they load selectively with the procedure rather than into baseline context.
- **Adding a skill:** create a new kebab-case subfolder, author its `SKILL.md` with valid frontmatter, place supporting files beside it, then register the skill in the index and Folder-contents tables above and in any consuming command — in the same change-set. **Removing or renaming a skill** updates the same tables and every consumer in the same change-set.
- Validate a change with `python -m apothem.conformity.gate --all .`, `python -m pytest`, and `python -m ruff check`.

## Cross-references

- The `/plan` pipeline stages that consume `plan-suite/` are under [`../commands/`](../commands/).
- Convention and gap-detection discipline for skills is in `../rules/persistent-conventions-vigilance.md`.
