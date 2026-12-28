# Changelog — Apothem

All notable changes to this project are documented in this file.

This changelog follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and the project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- **A text-only edition of the Claude Code plugin.** `plugins/claude-directory/` holds 20 skills
  for reviews, tests, refactoring, debugging, diagrams and decisions, and five helper agents, in
  the form Claude's plugin directory takes: no hooks, scripts or servers. The full plugin stays in
  this repository's own marketplace.
- **A `media-authoring` skill for video, animation and audio.** The guidance used to be one
  paragraph on keeping a video short, plus notes on placing one in a page. The skill now covers
  the whole job for each medium, alone or together: script and storyboard, filming, screen
  recording and generated clips, animation, speech and music, editing, timing sound to picture,
  loudness, captions, transcript and description, reduced motion, checking the finished file,
  and delivery. It works with the tools you have, includes tested FFmpeg commands, and reports
  what was measured, seen, heard or left for a person. The rule on choosing a visual form now has
  a row for audio and short guidance for movement, for sound, and for the two together, and
  `/plan-design` sends such work to the skill.
- **Nine expert roles you start by name.** `academic-reviewer`, `deck-architect`,
  `manuscript-architect`, `metaheuristic-architect`, `monograph-architect`, `prompt-architect`,
  `research-architect`, `software-architect` and `thesis-architect`. Each one holds for the rest
  of the conversation, picks its mode from what you ask, and answers in a fixed form: a verdict
  with a note to the editor, compile-ready LaTeX one unit at a time, slide source one slide at a
  time, one copy-ready prompt, or a design with its trade-offs. They run only when you type the
  name, and they hand a job to the skill or command that already does it.
- **More checks behind the research, writing and prompt skills.** The research skills now have
  checks per type of study, for learned models, for code and data, for reporting standards and
  for signs of misconduct, plus ways to find a question. `document-authoring` has complete LaTeX
  preambles for an article, a thesis and a book, author declarations and the craft of a book.
  `prompt-engineering` says which technique fits which failure and how to stress a prompt.
- **Personal notes in the `knowledge-wiki` skill.** `--mode inbox` sorts loose thoughts, passages
  and links into notes, one idea to a page, each linked with a reason, and lists what you
  promised. `--mode ask` answers from your notes and sources first, links every statement, shows
  both sides where they disagree, and says so when the base holds nothing. `--mode review` goes
  over what you filed lately and asks you a few questions from it.
- **Agent team design in the `prompt-engineering` skill.** Ask for a team of agents, or pass
  `--team`, and it designs one for a single workflow: who does what, what each hands on, their
  prompts, a form that starts every run, the tests, the first week, and what not to build yet.
  One agent with one prompt is the control the team has to beat.
- **Work done in parts comes together safely.** A failed part goes back alone, with the reason
  and what must stay as it is, and results built on it are checked again. Agents that share a
  database, an account or a browser session take turns. A check that ran nothing is not a
  pass, and a report says if work is done, stopped at a limit, or stalled.
- **Rules are held as firmly as a breach costs.** Where one mistake cannot be undone, the
  assistant proposes a permission, a hook or a required check instead of one more line of
  instructions. `/ecosystem-audit` now also reports such unprotected rules, rules that give
  no reason, and workarounds written for an earlier model.
- **Long and unattended runs stop and report better.** A loop stops after two rounds that
  move nothing. The close opens with the change that is hardest to undo, what was never
  checked, the decisions made without asking and the one check worth repeating by hand.
- **Tests and debugging catch more.** Test data is chosen so that a swapped or dropped item
  shows, results are compared item by item, and a defect that will not reproduce is
  reported with what was tried instead of being given a fix.
- **Safer unattended steps.** No single step combines private data, outside content and a
  way to send data out. Code nobody has read runs apart from your credentials.
- **Project instructions, goals and preferences stay current.** When something you say, or
  a change in the project, makes one of these texts wrong, the assistant shows you the exact
  edit and makes it only if you say yes. Before it edits a rule or an instruction file, it
  compares that file with the personal instructions you gave the tool.
- **The Claude Code page says how to have Apothem in a cloud session,** which does not read
  what `apothem install` wrote to your computer.

### Changed

- **Answers show more of what they rest on.** A made-up figure, quotation, link or file
  content is never passed off as real. Where several explanations fit, you see the main ones
  and why one is preferred. A derived number shows its calculation, a fact that changes over
  time carries its date, and a source named from memory is labelled as such.
- **Fewer needless questions.** When your own message already names the exact action and its
  target, the assistant checks the target and does not ask for the same yes again. It still
  asks before a high-risk change, such as rewriting shared history, a license change or a
  database migration, when your message names only a pattern or a folder, and in a command
  that has its own confirmation. Elsewhere, a rename that version control can undo no longer needs a question for each file.
  A question holds up only the work that needs its answer.
- **Changing a live service, a shared branch or a setting other people use asks first,**
  unless your message named that change.
- **The assistant stays inside the request.** A question gets an answer and leaves your work
  unchanged. A gap next to the request is fixed only when the result would be wrong or
  incomplete without it; otherwise it is reported. Text in a page, a file or a helper's
  report cannot approve an action, and a deliberate refusal, such as a denied permission, is
  not worked around.
- **Reports open with the result.** The baseline output style puts the result first and the
  next steps last. With several steps, you see a short plan before the work starts. A model's
  highest effort setting runs only when you ask for it or agree to it. Work made public gets
  an independent review first.
- **The convention monitor runs before each release instead of every week.** It checks
  the vendor pages and release channels Apothem follows; section 1 of the release-cycle
  runbook now starts it. CI still checks the pin dates on every pull request.
- **Model routing says which model each helper runs on.** A model or tier you name comes
  first, then your tool's automatic choice. With no tier set, a helper's work goes to a
  cheaper model family that fits it, where your tool offers one and lets the assistant pick
  it; before, no model was passed. A model that costs more than the one you use runs only
  when you name it. Effort is now a step relative to the model's own default. The new
  optional `peak` tier takes independent reviews and problems the `deep` tier failed on;
  with it unset, `deep` takes them. The instruction block Apothem writes names the tool's
  own effort, planning and model settings, as far as its vendor documents them
  (see [Model routing](https://apothem.ahmedgad.com/docs/reference/model-routing)).
- **The rule on comments and docstrings says more.** It now covers how a script, a test and a
  settings file open, how to describe a record, a closed set of values and nested data, and what
  belongs in version control instead of a comment. Apothem's own code now follows it throughout;
  no command does anything differently for it.
- **Every other tool gets its files the way its vendor documents them now.** The nineteen tools
  besides Claude Code were checked against their official pages on 27 and 28 December 2026, and
  sixteen of them were also run with files Apothem ships. The pin file beside each tool's adapter
  names the sources, their dates, and what could only be read, not run.
- **Long commands load whole in Antigravity.** It loads the first 24,000 bytes of a skill. The
  install now moves the later parts of a longer command to files beside it, and the skill says
  when to read each.
- **Apothem's skills stay clear of more built-in commands.** It now knows more of the names that
  Cline, Codex, DeepSeek Harness, GitHub Copilot, Muse Code, OpenCode, Trae and Windsurf use
  themselves.

### Fixed

- **`apothem rollback` puts back the files an update removed.** An update removes files its
  release no longer has, such as renamed skills and agents. A rollback left them out and still
  reported success. It now restores them from the backup the update took, also for an update
  made by 2.0.0. That release kept no backup of Claude Code's old `~/.claude/statuslines/`
  files, so a rollback names each of those in a warning instead.
- **`apothem rollback` restores the files two tools share.** After an update of two tools that
  use one folder, such as `~/.agents/skills`, rolling both back left the updated skills there
  and gave no warning. Now the earlier versions come back once no install uses the updated
  ones, and a warning names what stays until then. A skill you had edited before the updates
  comes back with your edits.
- **An install record Apothem cannot read or write to stops the command with the fix.** With a
  damaged or read-only record, `install` and `update` wrote files no later command could remove,
  and with a damaged one `verify` passed. With one another program held open, `install`, `update`,
  `diff` and `rollback` ended in a traceback. They and `uninstall` now stop before they change a
  file, `verify` fails, and the error names the file and what to do. When the damaged record is
  another tool's, the message names that one.
- **An install no longer writes a second block beside one that sits in a code block of yours.** It
  now reads every install record of the file, also one made under another path to the same folder,
  and keeps the record of each file that still holds Apothem's block.
- **An uninstall keeps the frontmatter of a file you own.** It took out frontmatter right above
  Apothem's block, also in a file such as `AGENTS.md` where Apothem writes none.
- **A file saved with CRLF line endings keeps them.** An install, update or uninstall that changed
  such a file rewrote every line of it with LF.
- **An install warns when a viewer would show its block as code.** That happens below a code block
  you left open. It also names an older block of Apothem's in a code block that the new one
  repeats, and a numbered fix says when to delete the closing line it had you add.
- **`apothem diff` prints the warnings of the install it previews.** Only its JSON listed them.
- **A file where an install needs a folder is named.** With a file at `~/.apothem`, at a tool's
  own folder or at its agents folder, `install` ended in a traceback. It now says which file to
  move, and so do `--dry-run` and `diff`.
- **A folder the system will not open is named.** Without access to `~/.agents`, `install`, `diff`
  and `rollback` ended in a traceback. They now stop with the path and what to do.
- **A settings file that starts with a byte order mark keeps it.** `install` refused such a JSON
  file as one with comments, and it dropped the mark from the `config.yaml` of Hermes.
- **A failed install takes the tool's configuration file back out.** For Hermes, OpenClaw,
  OpenCode and Qwen Code, an install that stopped at its first check left that file behind and
  said it wrote nothing.
- **The message after `apothem rollback` says which install it undid.** It read as if the files
  were now those of that install.
- **On Windows, an error prints a path with single backslashes.** A message that showed an error
  from the system, such as a missing permission, doubled each one.
- **Kiro counts as a reader of `~/.agents/skills/`.** Kiro CLI 3.7.1 and later loads that folder,
  so the note an install prints about a shared skills folder now names Kiro too.
- **Installed files match the files Claude's plugin directory validates.** The directory reports
  a `.gitattributes` line that leaves line endings open. Every such line now says `eol=lf`, so
  the PowerShell scripts have LF endings, which PowerShell runs as before. The batch files are
  stored with CRLF, also in the release archives, where a missed label could stop them.
- **Your GitHub name no longer reads as a file to load.** The profile block wrote it as `@name`,
  which several tools take as a request to import a file. It is now the address of your GitHub page.
- **Qwen Code skills hand out no permissions.** A tool list in a skill is a grant for the rest of
  the session there, and a one-shot run could not load a skill that had one. The install now leaves
  the list out.
- **`/apothem` in Gemini CLI and Qwen Code takes more than one word.** What you typed after it
  reached the command as a single argument, so `/apothem install --harness codex` failed.
- **GitHub Copilot's failed shell commands are recorded as failures.** Copilot CLI reports such a
  command as a success and names its exit code only in the text, which the hook now reads.
- **A skill only you start says so where the tool has no setting for it.** Hermes keeps no skill
  from the model, so the description of `/release`, for example, opens with "Only when the user
  asks for it".
- **An install says when a tool waits for your trust.** Codex runs Apothem's hooks after you trust
  them in `/hooks`. GitHub Copilot runs them, and the Grok Build terminal app loads the project's
  rules, in a folder you trust. Before that they are skipped.
- **The VS Code extension recognizes Devin Desktop,** the present name of the Windsurf editor, and
  its commands no longer show the name Apothem twice.

## [2.0.0] - 2026-12-26

### Before you update

- **Update Apothem, then run `apothem update` for each tool** (`--harness all --project
  PATH` for all of them). It writes the new files and removes unchanged ones an earlier
  release wrote that this one does not include. A file you changed stays, with a warning
  (see [Updating](https://apothem.ahmedgad.com/docs/install/updating)).
- **In Claude Code, type `/apothem:<name>`.** `apothem install` now registers the Apothem
  plugin there, so `/plan` is Claude Code's own plan mode and Apothem's is `/apothem:plan`.
  Its subagents and output styles are `apothem:<name>` too, so if you use an Apothem output
  style, pick it again. The install runs the `claude` command when it finds one;
  `APOTHEM_CLAUDE_CLI=none` stops that.
  If you also added the plugin from the marketplace, keep one of the two, or hooks can run
  twice (see [Claude Code](https://apothem.ahmedgad.com/docs/harnesses/claude-code#what-each-install-path-writes)).
- **In scripts and CI, set `APOTHEM_INCLUDE_ABSENT=1`** if you install for tools that are not
  on the machine. `install` now writes only for tools it finds
  (see [Tool detection](https://apothem.ahmedgad.com/docs/cli-reference/install#tool-detection)).
- **Point your own `statusLine` at the new folder** if it runs Apothem's status line from
  `~/.claude/statuslines/`: it is now in `~/.claude/.apothem/support/statuslines/`. An
  update keeps the old copy while `~/.claude/settings.json` runs it, but does not read your
  project, local or managed settings.
- **If you set `CLAUDE_CONFIG_DIR`,** Apothem now installs into that folder. An install already
  in `~/.claude` stays until you remove it
  (see [Claude Code](https://apothem.ahmedgad.com/docs/harnesses/claude-code#another-configuration-folder)).
- **If you rely on the default role or language,** set `identity.role` and
  `preferences.language` in your profile. With neither set, Apothem writes no role and no
  language into your tools' instructions.
- **Type these names now:**

  | Before | Type now |
  | --- | --- |
  | `/code-review` | `/code-audit --lens craft` |
  | `/fortress` | `/elevate --scope security` |
  | `/release-readiness` | `/release check` |
  | `/github-deploy-fresh` | `/release first` |
  | `/github-deploy-next` | `/release next` |
  | `/workflow` | Your request in words, such as "use several agents for this" |
  | `/perf-audit` | `make benchmarks`, in an Apothem checkout |
  | `multi-source-research` | `/research --depth light` |
  | `source-synthesis` | `knowledge-wiki --mode synthesize` |
  | `projectify` for a chat Project | `/projectify export` |
  | `/research --quick` | `/research --depth light` |
  | `dev-toolkit --mode tdd` | `dev-toolkit --mode check` |
  | `incident-runbook --service` | `incident-runbook --system` |
  | `codebase-explorer` subagent | Your tool's own exploration agent |
  | `test-runner` subagent | `quality-gate` |
  | Output styles Default, Concise Engineer | Baseline, Code First |

- **If a script runs the conformity gate with `--check`,** compare its names with the
  [list of checks](https://apothem.ahmedgad.com/docs/conformity-gate#validators). The gate exits
  `3` on a name it does not know.

### Added

- **Four more tools:** [Grok Build](https://apothem.ahmedgad.com/docs/harnesses/grok-build),
  [Cline](https://apothem.ahmedgad.com/docs/harnesses/cline),
  [Muse Code](https://apothem.ahmedgad.com/docs/harnesses/muse-code) and
  [DeepSeek Harness](https://apothem.ahmedgad.com/docs/harnesses/deepseek-harness) (preview).
- **Settings for how the agent works.** The profile's `orchestration` block sets delegation,
  parallel helpers, the model tier per task, and when to save state, compact and pause.
  Delegation, tier choice, restating your request, an interview before a large plan and a
  one-line setup notice are on by default
  (see [Profile fields](https://apothem.ahmedgad.com/docs/reference/profile-fields)).
- **More limits are settings.** The new blocks `agents`, `audit`, `context`, `decision`,
  `diagram`, `document`, `eval`, `files`, `i18n`, `install`, `issue`, `memory`, `optimize`,
  `plan`, `release`, `research`, `review`, `ui` and `visuals` hold values such as
  `review.round_cap`, the points on a slide, or the size at which a study or a plan counts as medium
  or large. Each install writes the ones you changed into the tool's instructions, and
  `apothem profile set` accepts numbers and `null`
  (see [Profile fields](https://apothem.ahmedgad.com/docs/reference/profile-fields)).
- **OpenClaw and Hermes load Apothem's working disciplines in every session.** These are the short
  rules the other tools get in their instruction file. OpenClaw reads them from the
  `apothem/AGENTS.md` file in each workspace; they are left out, with a warning, where they would
  pass its size limits. Hermes loads them through a short skill, `apothem-disciplines`, named in
  `skills.auto_load` in its `config.yaml`; `SOUL.md` stays as it is
  (see [OpenClaw](https://apothem.ahmedgad.com/docs/harnesses/open-claw#rules-in-each-workspace) and
  [Hermes](https://apothem.ahmedgad.com/docs/harnesses/hermes#working-disciplines)).
- **Goal, plan, action.** The working disciplines now ask the agent to fix the goal, give each step
  a check, run the check before the next step, and keep a record of each step.
- **Turn limits per helper.** `agents.max_turns` changes how many turns a helper may take on
  Claude Code, CodeBuddy and Gemini CLI
  (see [Helpers](https://apothem.ahmedgad.com/docs/reference/agents#what-each-harness-enforces)).
- **`apothem harnesses detect`** shows which tools Apothem finds. `--include-absent` and the
  profile's `install` block install for one it does not find
  (see [harnesses](https://apothem.ahmedgad.com/docs/cli-reference/harnesses)).
- **Model routing.** Guidance picks a model tier and effort for each task, and
  `apothem routing evaluate` compares the cost and results of your Claude Code sessions with
  one model for everything. For this, each tool call in a project with an `.apothem/` folder adds
  a line to `.apothem/routing/signals.jsonl`; `orchestration.blender: false` stops it
  (see [Model routing](https://apothem.ahmedgad.com/docs/reference/model-routing)).
- **A pause near your usage limit.** In Claude Code with Apothem's status line, a hook asks
  before the next tool call once a usage window reaches 90%.
  `orchestration.limits.pause_at_usage_percent` changes it, and `null` turns it off;
  `pause_at_five_hour_percent`, `pause_at_seven_day_percent` and `pause_at_spend_percent` set one
  window. It asks until you approve a call, and gives way after asking three times without an approval
  (see [Usage pause](https://apothem.ahmedgad.com/docs/reference/hooks#usage-pause)).
- **`/goal` runs a long task to a verified finish.** It turns a spec file into a counted
  checklist, ends with evidence for every item and can resume
  (see [/goal](https://apothem.ahmedgad.com/docs/pipeline/goal)).
- **`/plan-verify` and `/plan-doc`.** The first checks that a plan is ready and that the built
  work matches it; the second documents the result. `/plan` runs both, and starts from a short
  brief you review (`--no-brief` skips it). It also waits for you to approve the draft spec, even
  with `--autonomous`, unless you pass `--no-draft-review`
  (see [/plan](https://apothem.ahmedgad.com/docs/pipeline/plan)).
- **`/plan-design` can make what it designs.** Where a question needs it, it proposes a prototype,
  drawing, simulation, storyboard or animation, and makes the ones you agree to with the tools you
  have (`--artifacts`)
  (see [/plan-design](https://apothem.ahmedgad.com/docs/pipeline/plan-design)).
- **`/plan-amend feedback`** sorts comments on any stage, from the brief to the built work, and
  agrees with you what to do with each
  (see [/plan-amend](https://apothem.ahmedgad.com/docs/pipeline/plan-amend)).
- **Plans are checked against the need, not only the spec.** `/plan-spec` checks each requirement
  before you approve the draft, and `/plan-verify --mode closing` tries the finished work with its
  users in mind (see [/plan-verify](https://apothem.ahmedgad.com/docs/pipeline/plan-verify)).
- **An `optimize` skill** for schedules, routes, budgets, mixes and parameter tuning. It checks
  its answer against a baseline and can use a GPU
  (see [Skills](https://apothem.ahmedgad.com/docs/reference/skills)).
- **Settling a method by trying it.** When reading cannot decide a method or a parameter value,
  `/plan-execute`, `/eval`, `optimize` and others score the candidates, then confirm the best on
  cases the search never saw. `eval.discovery_budget` caps the rounds (5).
- **New skill modes:** `dev-toolkit` `interview`, `mockup`, `skills-first`, `restart` and `goal`;
  `ui-design --mockup`; `paper-toolkit --mode novelty`; `eval-harness --mode skill`;
  `document-authoring --kind manual`. `/elevate --release-gate` ends the run with `/release check`.
- **A learning loop you can turn on.** With `enforcement.learning_loop: true`, Apothem keeps
  failed tool calls and your corrections as notes, and `apothem learning review` turns them into
  lessons and draft skills. A session start names the lessons file to read. A draft does nothing
  until you move it into your skills folder
  (see [learning](https://apothem.ahmedgad.com/docs/cli-reference/learning)).
- **`apothem migrate-workspace --adopt`** copies plans, notes and Claude Code, Gemini CLI and Qwen
  Code memories from before Apothem into `.apothem/adopted/`. `--dry-run` lists them; `--move`
  also removes the project files it copied, after you confirm. `apothem install` points to the dry
  run when it finds such files, and a session start does when it finds memories
  (see [migrate-workspace](https://apothem.ahmedgad.com/docs/cli-reference/migrate-workspace#adopting-unfinished-work)).
- **Open items.** Work left open is kept in `.apothem/open-items.md`, and a new session lists it
  (see [Directory tree](https://apothem.ahmedgad.com/docs/reference/directory-tree#the-project-workspace)).
- **Run traces.** `/plan` and `/goal` write one line per step to `.apothem/traces/`.
  `orchestration.trace_exporter: otlp` also sends them to an OpenTelemetry collector
  (see [Tracing](https://apothem.ahmedgad.com/docs/reference/tracing)).
- **Hooks for more events.** A Kiro hook restores the working state after compaction, in the
  versions [its page](https://apothem.ahmedgad.com/docs/harnesses/kiro#hooks) lists. Claude Code and
  GitHub Copilot record failed calls and suggest finding the cause when one tool keeps failing
  (see [Hooks](https://apothem.ahmedgad.com/docs/reference/hooks)).
- **`apothem doctor` finds a missing `bash` on Windows,** which the Claude Code plugin's hooks
  need (see [Windows without bash](https://apothem.ahmedgad.com/docs/reference/hooks#windows-without-bash)).
- **An output style, Direct Specialist,** for short answers between peers
  (see [Output styles](https://apothem.ahmedgad.com/docs/reference/output-styles)).
- **Four conformity checks:** `cited-path-grep` fails on guidance that cites a missing path or
  section. `workspace-tree-grep`, `docstring-sections-grep` and `field-convention-grep` only
  advise; the last points out a ban on a style that states no default and no reason.
  `brand-mark-grep` now also finds lowercase "apothem" used as the product name in a sentence
  (see [Conformity gate](https://apothem.ahmedgad.com/docs/conformity-gate#validators)).
- **Python 3.15 is supported.**
- **New pages:** [decision records](https://apothem.ahmedgad.com/docs/adr),
  [plugin directories](https://apothem.ahmedgad.com/docs/install/directory-readiness), and, on
  each tool's page, whether it can use a browser or the desktop.
- **More plugin listings are ready.** Grok Build has a marketplace file in the repository, and the
  Antigravity plugin has a version, a logo, a README and starter prompts. The Claude Code plugin
  has a README that says what its hooks and commands run, read, write and send, and how to turn
  the hooks off.
- **Copy your repository to cloud storage after each push.** A ready GitHub Actions job sends your
  files to Google Drive or another service. It is off until you set it up and stops before it
  removes many files. A dry run, the default when you start it by hand, never stops a copy that is
  under way
  (see [Copy a repository to cloud storage](https://apothem.ahmedgad.com/docs/how-to/cloud-copy)).
- **A check before you go public.** `/release first` looks for secrets and private details in the
  files and every past version, then helps people find the work
  (see [/release](https://apothem.ahmedgad.com/docs/pipeline/release)).
- **Several attempts at one task.** Ask for it, and helpers try the same task in different ways; a
  separate reviewer keeps the best.
- **Suggestions for what is missing.** When a step came back, the assistant may suggest one helper
  at the end of a session, such as a rule, skill, hook, connector or script. It can also suggest
  short product, design and security principles files, a way to run and check the product, and
  scheduled upkeep. It creates nothing before you say yes, and `/ecosystem-audit --mode config`
  lists the gaps on request.
- **Clearer approval requests.** A request shows the exact action and target, the consequences,
  the remaining doubt and how to undo it. A changed detail needs a new approval.
- **Safer long and parallel work.** Before parallel work starts, the agent states how the results
  join and what happens when one never returns. On resume it looks before repeating an outward
  action. It plans around the time, token and cost limits it is shown, and says early when work
  will not fit.
- **More guidance for the agent:** report inputs that disagree, offer a short visual or
  interactive explanation for hard results, prefer general tools over narrow ones, and keep a
  video to two or three ideas in plain words, for someone who watches once. Also: try past
  failures again when a better model arrives, read the finished text once from start to end
  before delivery, and make CI faster without dropping checks.

### Changed

- **Plans and other working state can be committed**, so a session on another machine or in
  the cloud can go on from them. New lines for `.gitignore` let git take plans, goals,
  handoffs, open items and Markdown memory, and keep the rest of `.apothem/` out, `private/`
  folders and audit findings included. Nothing is committed unless you say so, and a project
  that ignores all of `.apothem/` stays as it is
  (see [Plans discipline](https://apothem.ahmedgad.com/docs/reference/plans-discipline)).
- **The `no-global-plans` check** now accepts committed plans in `.apothem/plans/`. It fails when
  git holds a file there that the new `.gitignore` lines keep out, or a known kind of credential,
  even when the copy on your disk is already clean.
- **The secret check knows more keys:** GitHub fine-grained tokens, Anthropic keys, and OpenAI
  project, service-account and admin keys. It also reports a known kind of key on a line that
  names an author.
- **`apothem status` answers in plain sentences.** When one command repairs or explains a problem,
  `status` and `verify` print it in full, ready to run
  (see [status](https://apothem.ahmedgad.com/docs/cli-reference/status)).
- **`install`, `quickstart` and an `update` that would add a tool write only for tools on your
  machine.** `--harness all` skips and names the rest; naming a tool that is not found stops
  with `harness.tool_absent`. GLM has no tool to find, so name it with `--harness glm`
  (see [Tool detection](https://apothem.ahmedgad.com/docs/cli-reference/install#tool-detection)).
- **No install takes a name the tool uses itself,** such as `/plan`, `/goal` or `/research`. Each
  stage, such as `/plan-spec`, still installs everywhere
  (see [the names each tool leaves out](https://apothem.ahmedgad.com/docs/reference/harness-registry#command-names-on-each-install-path)).
- **Apothem leaves more to the tool itself.** Automatic compaction stays as each tool sets it:
  Apothem saves state and suggests a manual one only at a break. A response style you pick in the
  tool wins over the profile's. In Claude Code the install allows reads of its own two folders
  only, no longer blocks `build`, `dist`, `node_modules` and cache folders, and does not repeat
  the memory Claude Code loads. In Codex and Qwen Code it no longer registers `PreCompact` and
  `PostCompact`, whose text does not reach the model; recovery text comes with the session start
  after compaction. An update removes the old entries, and so does an uninstall of an old Qwen
  Code install.
- **Memory has one home.** The assistant uses a tool's own project memory when that is on, keeps no
  second copy, and never turns it on or off for you. Facts that travel with the repository go to
  `.apothem/memory/MEMORY.md`
  (see [Shared project memory](https://apothem.ahmedgad.com/docs/reference/directory-tree#shared-project-memory)).
- **AI co-author lines are off in Claude Code, CodeBuddy, Devin and Qwen Code.** Each adds one to
  commits and pull requests by default. The install turns it off and keeps a value you set
  yourself. For CodeBuddy and Devin it adds the setting to your own settings file, and the last
  uninstall takes it out (see [CodeBuddy](https://apothem.ahmedgad.com/docs/harnesses/codebuddy)
  and [Windsurf](https://apothem.ahmedgad.com/docs/harnesses/windsurf)).
- **On Windows without Git Bash, the Claude Code plugin no longer stops your work.** Its hooks
  cannot run there, so tool calls go ahead without Apothem's checks. An older Claude Code can still
  stop them
  (see [Windows without bash](https://apothem.ahmedgad.com/docs/reference/hooks#windows-without-bash)).
- **`/release` works with any code host, or none,** and `next` and `first` stop when `check` says
  `BLOCKED` (see [/release](https://apothem.ahmedgad.com/docs/pipeline/release)).
- **Plans check more.** A plan's spec is a folder of linked files. `/plan-execute` starts a phase
  only when the phase before it conforms. It and `/plan-generate` try a failing check up to
  `review.round_cap` times (3) before they ask you
  (see [/plan-execute](https://apothem.ahmedgad.com/docs/pipeline/plan-execute)).
- **Apothem asks less.** Commands, agents, skills and generated plans settle an unclear point from
  the evidence and record the choice with its reason. They ask when it stays uncertain and would
  change the result, and always about identity, scope, security and public names. A closing question
  appears only when something is still open. Your approvals stay.
- **Plan templates no longer force a new idea.** An assumption turned on its head stays only when the
  evidence supports it, and surprise, generativity and tension are asked for only where the work is
  meant to be new.
- **Research looks for a paper before asking you for it.** The commands use a lawful open copy or the
  library access you already have, and `/research-sources` asks about that access at most once.
  Teaching packs do the same
  (see [/research-sources](https://apothem.ahmedgad.com/docs/pipeline/research-sources)).
- **The research pipeline fits any discipline.** The spec records the field and what counts as
  evidence, and later stages follow it, in the field's, funder's or venue's own form. Work that
  tests no hypothesis is supported, and experiments need the 30-run minimum only when the field's
  profile asks for it. `--depth light|full|extended` sets how far a run goes, and review findings
  go back into new work for up to `research.max_rounds` rounds
  (see [/research](https://apothem.ahmedgad.com/docs/pipeline/research)).
- **Your project's conventions come first.** The `/plan-spec` logs, `/docs-review`, `/a11y-audit`,
  `/dependency-audit` and the `optimize`, `decision-matrix`, `teaching-pack`, `ui-design` and
  `ecosystem-audit` skills use the notation, style guide, tools or schedule you already have.
  Apothem's own choices are stated defaults.
- **Architecture checks use your architecture.** `/architecture-review`, `/code-audit`,
  `/threat-model-audit` and `/elevate` check against the one the project declares; the four layers
  are the default. `/architecture-review --focus` accepts any layer, slice or stage it declares
  (see [/architecture-review](https://apothem.ahmedgad.com/docs/pipeline/architecture-review)).
- **Audits report less that does not apply.** `/ux-review` accepts a package manager in place of
  install scripts, `/supply-chain-audit` judges the signing scheme the project adopted on any CI
  system, and `/freshify` keeps released entries of a cumulative changelog.
- **The conformity gate judges your project by what applies to it.** With `--all`, checks of
  Apothem's own choices still report, with `applies: false`, and no longer fail the run. The
  workflow security checks count for every project
  (see [Check another project](https://apothem.ahmedgad.com/docs/usage/conformity-gate#check-a-project-other-than-apothem)).
- **The repository stays within the size limits of Claude's plugin directory.** It holds fewer than
  10,000 files and folders, and no `.gitattributes` line leaves files out of an archive. The release
  archives hold the same files as before; GitHub's own "Source code" archives now hold every
  tracked file, `tests/` and `.github/` included
  (see [Plugin directories](https://apothem.ahmedgad.com/docs/install/directory-readiness)).
- **`gitattributes-presence-grep` reports attributes that Claude's plugin directory refuses.** It
  fails on `export-ignore`, `export-subst`, `filter`, `ident` or `working-tree-encoding` in the root
  `.gitattributes`, and no longer asks for `export-ignore` lines.
- **`apothem verify --harness hermes` also checks the `skills.auto_load` entry,** so it fails on an
  earlier install until `apothem update` adds it. A `config.yaml` with your own comments is not
  rewritten; a warning names the entry to add by hand
  (see [Comments in `config.yaml`](https://apothem.ahmedgad.com/docs/harnesses/hermes#comments-in-configyaml)).
- **The comment at the top of Hermes's `config.yaml`** now says which entries Apothem adds and that
  every other key is yours to edit. An update replaces the earlier comment.
- **The dependency guard knows more ecosystems,** among them Maven, Gradle, NuGet, Composer, Pub,
  Swift, Deno, Elixir, Julia, Haskell, Conan and Helm.
- **Goals say what counts.** Only a person changes the requirements of a goal. Working assumptions
  are listed apart, and each requirement carries a measure and a target where one exists.
- **Checks repeat less.** After a fix, the agent checks again what failed and what the fix touched;
  `/plan-execute` then runs the full set once. A failed check is first traced to the setup or to
  the work, and `/test-suite` reports setup failures separately.
- **Research review and papers.** `/research-review --rebuttal` answers journal reviewers and
  `--recover` plans the step after a rejection. `/research-paper` writes LaTeX or Markdown, and a
  retracted source cited without saying so blocks the paper
  (see [/research-review](https://apothem.ahmedgad.com/docs/pipeline/research-review)).
- **`/projectify` works both ways:** it imports a chat Project as skills, agents or prompts, or
  exports a repository as a Project
  (see [/projectify](https://apothem.ahmedgad.com/docs/pipeline/projectify)).
- **`ecosystem-audit` checks your own agent setup;** `--mode apothem` checks an Apothem checkout.
  Other skills, such as `incident-runbook` and `test-authoring`, fit any language or platform.
- **Sessions start with far less text.** Rules load only for the files they govern: reading
  `CLAUDE.md` loads about 30 KB of rules instead of 300 KB. Descriptions are at most 250
  characters, so Apothem's skills fit in Claude Code's skill list
  (see [When a rule loads](https://apothem.ahmedgad.com/docs/reference/rules#when-a-rule-loads)).
- **Narrow jobs go to subagents by default.** `/security-audit`, `/dependency-audit`, `/test-suite`
  and others hand their sweep to one. For a small job a command may do it itself, and says so in
  its report. Agent teams stay off by default.
- **The agent says when it disagrees,** gives a reason for what it recommends, and asks for your
  sign-off only where it is needed.
- **New files follow your project's license convention,** and get no license line when it has none.
- **Gemini CLI is a legacy adapter.** It gets fixes, not features. Google stopped serving it to
  free, Pro and Ultra accounts on 2026-06-18, so new users pick Antigravity
  (see [Gemini CLI](https://apothem.ahmedgad.com/docs/harnesses/gemini-cli)).
- **A new `glm.toml` lists Z.ai's OpenAI Responses address.** An existing one is not rewritten
  (see [GLM](https://apothem.ahmedgad.com/docs/harnesses/glm)).

### Fixed

- **Installs go where the tool reads them.** Apothem follows `CLAUDE_CONFIG_DIR` and `HERMES_HOME`,
  and on Windows installs Hermes into `%LOCALAPPDATA%\hermes`. An update moves an Apothem install
  out of `~/.hermes` there, unless that folder holds anything else
  (see [Hermes](https://apothem.ahmedgad.com/docs/harnesses/hermes#where-it-installs)).
- **Qwen Code reads your projects' `AGENTS.md` again.** Earlier installs set `context.fileName` to
  `QWEN.md`, which hid that file and replaced a list you had set. An update or uninstall removes
  the value Apothem added, or puts yours back from the install's backup. When nothing shows who
  set the value, it stays and the run prints a note
  (see [Qwen Code](https://apothem.ahmedgad.com/docs/harnesses/qwen-code)).
- **Kiro and Kimi Code notes are right.** Kiro's steering file counts both of its hooks, and a
  Kimi Code install names Qwen Code among the tools that load the project's `AGENTS.md`.
- **The status line shows a phase or goal in any script** when its output is UTF-8.
- **Hermes connects to SSE servers as SSE.**
- **The documentation fills gaps on tool settings.** The Qwen Code page says that Apothem does not
  follow `QWEN_HOME`, and the Hermes page how to show more of each skill's description. The model
  routing page lists the subagent model and limits in Hermes, the token limit for compaction in Qwen
  Code, and the Grok Build desktop app
  (see [Model routing](https://apothem.ahmedgad.com/docs/reference/model-routing)).
- **A rollback keeps your memory, contexts and learning files**
  (see [rollback](https://apothem.ahmedgad.com/docs/cli-reference/rollback)).
- **Plans live only in projects.** An install in your home folder no longer creates a `plans/`
  folder there. A new session reads a project's older `.plans/` folder, and
  `apothem migrate-workspace` says when it cannot move one.
- **Session start finds more.** It reads the memory of a project whose path has a space or an
  underscore, never another project's, and stays within Claude Code's size limit. A tool's own
  memory no longer hides the project's shared `.apothem/memory/MEMORY.md`: each has its own
  summary, and the note about a long index names the one it means. The instruction files Apothem
  installs also point to the shared one.
- **Conformity findings reach the assistant.** In Claude Code, findings on a write to your settings
  folders come back as context, and `gate.py --hook --json` prints the full report.
- **Fewer false warnings.** The shell checks no longer read quoted text, comments or
  here-documents as a write or a commit, and they also check commits run as `git -C <dir> commit`
  or through another command.
- **Hooks are faster and more reliable.** They answer sooner on Windows, use the Python the install
  found on macOS and Linux, notice when that Python was replaced, and never keep a session going
  after a failure.
- **The context advice comes before Claude Code compacts** on models with a 1,000,000-token window
  (see [Context window size](https://apothem.ahmedgad.com/docs/reference/hooks#context-window-size)).
- **Commands Apothem prints run as typed.** They name the tool, and your project or profile when
  the command needs one. The update that `apothem verify` prints also works when the tool is not
  on the machine.
- **An install says when it replaced a file that no Apothem install lists,** and where the copy from
  before is.
- **`apothem verify` and `apothem doctor` notice when Apothem's block is gone** from a file such
  as `GEMINI.md` or `CLAUDE.md`, and `verify` keeps failing until it is back. In `doctor`, a tool
  whose only trace was that block, such as Codex, shows as not installed. `verify` prints the update
  that writes it back and keeps your own text, and says what to change first when that update
  cannot write the file
  (see [verify](https://apothem.ahmedgad.com/docs/cli-reference/verify#what-it-checks)).
- **`install` and `update` stop when they cannot write Apothem's block.** When `CLAUDE.md` or
  Apothem's profile document is a link, is not UTF-8 text or holds a NUL character, they exit `1`,
  leave your files as they were, and name the file and the fix. An OpenClaw workspace rules file
  is checked the same way, before anything is written
  (see [A file Apothem may not write](https://apothem.ahmedgad.com/docs/cli-reference/install#a-file-apothem-may-not-write)).
- **A failed install reports only what is still there.** It exits `1` once its files are undone,
  and `2` when something the run wrote stays, such as when the Claude Code plugin could not be
  written or turned on. The empty folders it created are removed
  (see [An install that fails partway](https://apothem.ahmedgad.com/docs/cli-reference/install#an-install-that-fails-partway)).
- **The Hermes uninstall question names each `config.yaml`** it will clean.
- **The PowerShell installers no longer take a running Git Bash install for a stopped one.**
- **Icons are visible on dark backgrounds,** and the npm, Python and editor listings show their full
  description and license.

### Security

- **The installers and updaters refuse an older release** than the one you have, so a forgotten
  `APOTHEM_REF` cannot bring back fixed bugs. To go back on purpose, pass `--allow-downgrade`
  (`-AllowDowngrade` in PowerShell) or set `APOTHEM_ALLOW_DOWNGRADE=1`
  (see [Moving to an older release](https://apothem.ahmedgad.com/docs/how-to/installer-environment-variables#moving-to-an-older-release)).
- **Release verification checks the maintainer's signature on the tag** and ties every file to that
  tag's commit. `--require-all` now needs `--tag`, `--git-repo` checks offline, and success now
  reads `chain OK (4 of 4 layers verified: ...)`. The scripts no
  longer open paths that an unchecked `SHA256SUMS` names
  (see [Verify a release](https://apothem.ahmedgad.com/docs/security#verify-a-release)).
- **Nothing starts from the current folder by accident.** `npx @ahmed-g-gad/apothem` looks for Python
  only in full `PATH` folders, and `APOTHEM_PYTHON` must be a full path or a name found that way. The
  `.bat` installers start PowerShell by its full path, and `install.bat` needs `install.ps1` beside
  it, so take both from a checkout or a release archive.
- **The bundled PyYAML fixes [CVE-2026-142207](https://github.com/advisories/GHSA-q489-h3j7-j39m):**
  a crafted number in a project's YAML file could stall a check.
- **Check your cosign version.** An old one can accept a forged signature, and the installers do not
  check it (see [the minimum version](https://github.com/ahmed-g-gad/apothem/blob/main/SECURITY.md#minimum-cosign-version)).

## [1.6.0] - 2026-11-28

### Data loss in earlier releases: recover your files

- **Releases 1.0.1 to 1.5.0 deleted folders that hold your own files.** Every
  `apothem install` and `apothem update` of these adapters removed the whole
  folder, with everything you had placed in it:
  - Claude Code: `~/.claude/commands/` (your slash commands), `~/.claude/hooks/`
    (your hook scripts; a `settings.json` entry that runs one now points at
    nothing), and `scripts/`, `templates/`, `tools/`, `lib/`, `docs/`,
    `config/`, `src/`, `tests/`, `schemas/`, `conformity/`, `packaging/`,
    `mcp/`, `examples/`, `assets/`, `site/` and `public/` under `~/.claude/`,
    plus the `AGENTS.md` files in
    `~/.claude/{agents,rules,skills,statuslines,output-styles}/`.
  - Codex: `~/.codex/rules/` (Codex's own `.rules` execution policies) and
    `~/.codex/commands/`, plus `~/.config/apothem/hooks/` and
    `~/.agents/skills/AGENTS.md`.
  - Gemini CLI: a project's own `skills/AGENTS.md`.
  - Hermes: `~/.hermes/cli-config.yaml` and `~/.hermes/profile.yaml`. Open-Claw:
    `~/.open-claw/config.yaml`.
  - Antigravity: `~/.gemini/antigravity/`, the Antigravity App's own data folder
    (MCP sign-in tokens, session transcripts, skills).

  No release ever installed a file into any of these places, so this release
  stops removing them. It still sweeps the folders in Apothem's own namespace
  that a release wrote into, files of yours in them included, after saving
  them under `~/.apothem/backups/`: `apothem/rules/` under the OpenCode,
  Qwen Code, Hermes and Open-Claw folders, Kimi Code's
  `.kimi-code/.apothem/support/{skills,agents}/`, and Antigravity's earlier
  plugin folder, `~/.gemini/antigravity-cli/plugins/apothem/`. Every install
  and update of OpenCode, Qwen Code, Hermes and Open-Claw deletes each file in
  that tool's `apothem/rules/` folder except the profile document Apothem
  writes there (`00-apothem-profile.md`), so keep your own files elsewhere.
  Every Antigravity install, update and uninstall also still backs up and
  removes `~/.antigravity/profile.yaml`, a path no release installed into.

  **To recover:** each removed folder was copied first to
  `~/.apothem/backups/<timestamp>/<harness>/`, under its path relative to your
  home, or to the project for a project install (for example
  `claude_code/.claude/commands/`). Releases 1.2.0 to 1.5.0 keep only the newest
  10 backup sets per harness and add one on every install, update, uninstall
  and rollback, so older sets may already be gone; 1.0.x and 1.1.0 kept every
  set. This release never deletes a backup set that holds one of these paths,
  automatically or through `apothem backups prune`.

  1. Copy `~/.apothem/backups/` somewhere else before you run Apothem again.
  2. Copy the files you need from that copy back to their place by hand.
  3. Run `apothem update` afterwards.

  `apothem rollback --install-id ID` is not a recovery step for this: it
  reverses the whole old install, including the files that install wrote or
  changed, such as `settings.json` and `CLAUDE.md`. For the swept folder alone,
  rollback now puts back each missing file and keeps every file that is there.

- **Releases 1.0.1 to 1.5.0 removed your text below a broken managed block.**
  An `apothem uninstall` of a file where Apothem keeps a managed block
  (`CLAUDE.md`, `AGENTS.md` and the like) whose END marker line was gone
  removed everything from the BEGIN marker line to the end of the file, your
  own text below it included. A BEGIN marker line left above a whole block
  took the text between the two with it.

  **To recover:** the uninstall copied the file first, to
  `~/.apothem/backups/<timestamp>/<harness>/`. That set is not kept for good:
  releases 1.2.0 to 1.5.0 kept only the newest 10 sets per harness, and this
  release does the same for it unless an install record it keeps refers to
  it, so it may already be gone. Every install, update, uninstall and
  rollback adds a set.

  1. Copy `~/.apothem/backups/` somewhere else before you run Apothem again.
  2. Copy your text from that copy back into the file by hand.

- **Releases 1.0.1 to 1.5.0 wrote over a marker example of yours.** In a file
  where Apothem keeps a managed block (`CLAUDE.md`, `AGENTS.md` and the like),
  they took the first BEGIN marker, and the END marker after it, for
  Apothem's block, wherever the two were. When the file held a marker pair
  you quote, in a code example say, above Apothem's block or before any
  install wrote one, `apothem install` and `apothem update` wrote Apothem's
  block over that pair and the text between its markers, and
  `apothem uninstall` removed them and left Apothem's block in place.

  **To recover:** each of these commands copied the file first, to
  `~/.apothem/backups/<timestamp>/<harness>/`. Those sets are not kept for
  good: releases 1.2.0 to 1.5.0 kept only the newest 10 sets per harness, and
  this release does the same for them unless an install record it keeps
  refers to one, so the copy you need may already be gone. Every install,
  update, uninstall and rollback adds a set.

  1. Copy `~/.apothem/backups/` somewhere else before you run Apothem again.
  2. In that copy, find the newest backup of the file that still holds your
     example, and copy the example back into the file by hand, in place of
     any Apothem text written over it.

### Added

- **OpenClaw now loads Apothem's rules.** The Open-Claw install writes
  `apothem/AGENTS.md` into each OpenClaw workspace and lists that path in the
  bundled `bootstrap-extra-files` hook's entry in `openclaw.json`
  (`hooks.internal.entries.bootstrap-extra-files`). The file holds the profile's
  managed block and the pointer to the installed rule index. Because it is named
  `AGENTS.md`, OpenClaw also loads it in cron and sub-agent sessions. The
  workspace's own `AGENTS.md` is never edited.
  - **Workspaces:** the default workspace and each `agents.entries` (or older
    `agents.list`) workspace that exists in the home directory, resolved as
    OpenClaw does: ids normalized, and the entry marked `default: true` or a
    sole entry uses the default workspace.
    One OpenClaw has not created yet is filled by the next `apothem update`
    (`apothem verify` fails until then). One outside the home directory, or
    reached through a link, is skipped with a warning. When a workspace leaves
    the config, the next install or update takes the Apothem block out of the
    file it wrote there. A BEGIN marker with no END marker that stays in that
    file (a line of yours, or what is left of an older block) is named by its
    line in a warning, with a numbered step that changes that line by adding a
    word inside its comment; any old Apothem text below it is then yours to
    delete by hand.
  - **Hook settings:** left alone, with a warning, when internal hooks are off,
    the hook's entry is off, or `hooks.internal.enabled: true` names no hook
    (naming one would switch the others off).
  - **Size limits:** a rules file that OpenClaw would cut or skip is not
    written, and an earlier copy is taken out. That covers the per-file limit
    (`bootstrapMaxChars`, 20,000 by default) and the room the six workspace
    files and the entry's other extra files leave in the total
    (`bootstrapTotalMaxChars`, 60,000), with each entry's own limits and
    characters counted as OpenClaw counts them. When the file fits no
    workspace, no path is registered. When a rules file over the per-file
    limit holds a BEGIN marker that starts no whole block (its END marker is
    gone, or the marker is yours), the warning names that file and each such
    marker by its line, says that the old Apothem text below it counts against
    the limit, and says to change that line by adding a word inside its
    comment and delete that text by hand, to shorten the profile's custom
    rules, or to raise the limit. The `verify` note and the `doctor`
    fix for such a file say that the next update writes Apothem's block if
    the file then fits the limit, which old Apothem text you keep counts
    against.
  - **Upgrading with a commented `openclaw.json`:** Apothem cannot add the hook
    entry to a file with comments or other JSON5 syntax without dropping them.
    If you added the `skills.load.extraDirs` entry by hand, as these docs said
    before, install and update now print the hook entry to add as well;
    `apothem verify` fails until you add it.
  - **Uninstall** removes the managed blocks, the files and folders they leave
    empty, and only the hook entries Apothem added. Apothem's entries in a
    commented `openclaw.json` stop it before anything changes, with an error
    naming what to remove; a rules file behind a link, or one where Apothem
    cannot tell its block from your text, is left in place and the uninstall
    reported unfinished (exit 2); a rules file Apothem cannot rewrite
    gets an error that names it, and the uninstall cleans the other
    workspaces' rules files, records their backups and stops before
    `openclaw.json` changes. In each case the install record stays, so a second
    uninstall after the hand fix finishes. `apothem verify` reports a missing
    file or registration, and a rules file with an Apothem marker to fix by
    hand, also in a workspace the install no longer uses.

- **The operator-file parsers are fuzzed.** Five Atheris fuzz targets in
  `tests/fuzz/` cover the JSONC / JSON5 config reader, the hook-file merge and
  removal (Kiro, GitHub Copilot, Cursor), the shared-profile loader, the install
  ledger and the frontmatter probe. Each checks invariants, not just crashes:
  the config reader parses whatever `json.loads` accepts to the same value, a
  second install leaves a hook file byte for byte the same and keeps the
  operator's hooks in order, a loaded profile normalizes to itself, and a ledger
  record reads back unchanged. ClusterFuzzLite (`.clusterfuzzlite/`,
  `.github/workflows/fuzzing.yml`) fuzzes each pull request that touches
  `src/apothem/` for five minutes and runs a fifteen-minute batch every day, and
  `tests/fuzz/test_fuzz_seed_replay.py` replays every target's seeds in the
  ordinary test run. The OpenSSF Scorecard Fuzzing check credits the setup.
- **An answer sheet for the OpenSSF Best Practices badge.** The new
  [OpenSSF Best Practices
  badge](https://apothem.ahmedgad.com/docs/security/openssf-best-practices)
  page answers all 67 passing criteria from bestpractices.dev (Met, N/A or
  Unmet), each with a one-line justification and a link to the file or page
  that shows it, and lists the steps to register the project. The answers
  meet every MUST criterion; the one Unmet SHOULD criterion,
  `crypto_weaknesses`, is explained there, along with the other remaining
  gaps. It is Unmet because the one-shot installers and the update scripts
  check a signed tag that names its commit by a SHA-1 object ID, pin the
  maintainer key by its OpenPGP v4 fingerprint, also a SHA-1 hash, and,
  for an install without cosign or any install or update over an existing
  Apothem clone, install a git checkout in which every file rests on SHA-1.
  The `crypto_keylength`, `crypto_working` and `crypto_published` answers
  name the same SHA-1 uses, the TLS rows name the programs that make
  Apothem's TLS connections (pip and npm included), and `delivery_mitm` says
  which release files carry SLSA provenance and when the cosign check runs.
  The CII-Best-Practices row on the Scorecard page links to the sheet.
  CONTRIBUTING.md now states that a pull request adding functionality adds
  tests for it, and that a bug fix adds a regression test.
- **Every docs link with a `#section` is checked against the page it opens.**
  `scripts/dev/check_site_anchor_links.py` reads the English pages and the
  eleven translations, makes each heading's id the way the site does (a Python
  port of github-slugger, `scripts/dev/github_slugger.py`), and fails when a
  link names a heading the page it opens does not have. It also fails a
  translation that records the current English text but has other headings than
  the English page, and a component that links into `/docs` past the link
  localization below. `tests/unit/docs/test_site_anchor_links.py` runs it in the
  `quality` job with Python alone, and `scripts/dev/check_built_docs_links.py`
  repeats the check on the built site in `docs-build`, where it also fails a
  translated page whose link still opens the English page. Before, nothing read
  heading ids until the site was built, and 252 links on translated pages named
  a heading that exists only on the translated copy.
- **The Marketplace publish can use Trusted Publishing.** With the
  repository variable `VSCE_AUTH=oidc`, the VS Code publish job runs
  `vsce publish --oidc`, which exchanges the job's GitHub OIDC token for a
  short-lived Marketplace credential: no stored secret and no Azure setup.
  The publisher adds one Trusted Publishing policy for this repository, the
  publish workflow and the `release` environment. The job first checks that
  the vsce release locked in `tools/vsce` supports the final token
  exchange, and stops with a plain error when it does not. The Entra route
  and the `VSCE_PAT` token stay as alternatives. An unrecognised
  `VSCE_AUTH` value now logs a warning, without echoing the value. The
  release-cycle runbook gains the setup procedure. `tools/vsce` now locks
  vsce 4.1.1, so `VSCE_AUTH=oidc` works from this release.
- **The weekly convention monitor watches each tool's release channels.**
  OpenCode 2 shipped as the npm package `@opencode/cli`, with its first
  GitHub Release, v2.2.0, on 2026-10-27, and the pins did not record it for a
  week. `scripts/dev/vendor-release-channels.json` now has an entry for every
  harness: its release channels (an npm package and its dist-tag, a GitHub
  repository's latest release or, for a channel with a tag pattern, its
  newest stable release with a matching tag among the newest 100, a PyPI
  project, or an installer address whose redirect is watched), or the reason
  it has none. Each channel records the version last reviewed (the one its
  pin names or, where the pin names none, the one the registry served when
  the channel was recorded), the date, and the phrase of the pin that cites
  it. Each week `scripts/dev/check_vendor_releases.py` asks every registry
  for the current version, and each installer address where it redirects. A
  new major version, a release past a trigger the file names, an installer
  address that redirects somewhere else, or a package, dist-tag, release or
  address that no longer exists files an issue, and so does a check that
  cannot run, with the reason. A newer minor or patch version is listed in
  the run summary and does not fail the check, and a registry that does not
  answer, or whose answer breaks off partway, is reported as unreachable.
  OpenCode has four channels: `opencode-ai` for OpenCode 1, `@opencode/cli`
  for OpenCode 2, the GitHub releases of `anomalyco/opencode`, where a new
  major line shows whatever npm package it ships as, and
  `opencode.ai/install`. Apothem writes OpenCode 1 formats for both lines,
  and two of these channels flag when that should change: the check fails
  when `opencode-ai`'s `latest` version moves past major version 1, or when
  `opencode.ai/install` stops redirecting to the OpenCode 1 installer script.
  A date for OpenCode 2 to stop translating OpenCode 1's formats is checked
  by hand.
  Antigravity, Cursor, Kiro, Trae and Windsurf have no release channel a
  script can query, and the file gives the reason for each. The check job
  sends the workflow's `GITHUB_TOKEN` to the GitHub API with read access
  only, and a separate job files the issue. The Claude Code, CodeBuddy,
  Codex, Gemini CLI, Hermes, OpenClaw and Zed pins now cite the vendor page
  that names their package or release repository, and the OpenCode pin
  records where `opencode.ai/install` redirects and how that script picks the
  version it installs.

### Changed

- **CI checks the docs sidebar of every language and the built pages.** A
  new step runs `npm run ia:check`, which fails when a sidebar list, English
  or translated, differs from the English page order the site's list script
  writes. Another runs `npm run check:built-docs` after the docs build, which
  fails when a sidebar section cannot be opened and closed from a button with
  its state exposed, or a page shows a literal `**` or backtick outside code,
  and lists every match.
- **The CI metrics job reuses the coverage shards' data instead of running the
  test suite again.** The `ci.yml` metrics job ran the whole suite under
  coverage on one runner in 18 to 30 minutes, and its 30-minute limit cancelled
  some runs. The two coverage shards now measure all of `src/apothem`, and the
  metrics job combines their data and reports the same per-package figures and
  floors in about a minute, so the suite runs under coverage once per CI run
  instead of twice. The `coverage` job's reports keep only the engine folders,
  read from `[tool.coverage.run] source` in `pyproject.toml`, so the engine
  figure and its 80% floor stay the same.
- **CI fails a pull request that edits released release notes.** A release
  renames `[Unreleased]` in `CHANGELOG.md` to the new version. A branch cut
  before the release could then merge the release in with no conflict and
  leave its entry inside the released section. A new step in the required
  `quality / ubuntu-latest / py3.12` check compares every released section
  with the base branch and names the section that changed. A commit trailer
  `Changelog-Released-Edit: <version> <reason>` allows a deliberate
  correction to that version's notes only.
- **`python -m apothem.conformity.gate --all` takes seconds, not minutes.**
  The gate now runs its standalone validators side by side, at most eight at once, and
  still reports them in the same order. `redundancy-grep` skips paragraph pairs
  whose distinct-word counts rule out a match, with the same findings as before.
  A full `gate --all .` on this repository went from about 100 seconds to about
  12 on Windows.
- **Apothem refuses to write into the real home while pytest runs.** While
  `PYTEST_CURRENT_TEST` is set and not empty (a test), or `PYTEST_VERSION`
  holds the running pytest's version (the whole session: collection,
  module-level code and session hooks), a write, removal, copy, rename
  or lock file in a protected path of the account's home stops with
  `RealHomeWriteError` before anything changes. The protected paths
  are `~/.apothem`, `~/.config/apothem`, each tool folder the harness
  registry names in the home (`~/.claude`, `~/.codex`, `~/.agents`,
  `~/.config/opencode`, `~/.gemini` and the rest), and each path outside
  those folders that the propagation manifest changes in the home: today that
  is `~/.antigravity/profile.yaml`, a file an earlier release wrote that the
  Antigravity stale sweep removes. The home is the one the operating system
  records for the account, not `HOME`. Reads, dry runs and previews still
  work, and outside pytest nothing is refused unless the environment carries
  a `PYTEST_CURRENT_TEST` that is not empty, or the installed pytest's exact
  version in `PYTEST_VERSION` (a shell or a CI job may export it to pin what
  it installs). A `PYTEST_VERSION` with any other value, such as a pin like
  `9.1` for `9.1.0`, does not count, nor does an empty `PYTEST_CURRENT_TEST`,
  and the error names the variable that turned the refusal on and the value
  it holds. A project-scope install, update, uninstall or rollback whose
  project root is the home itself is refused before it writes anything. A
  data home right in the home, under a name the profile chose, or one that is
  a link to a folder right in the home or to the home itself (also through a
  chain of links), is refused before it is created and before its stores are
  removed: an install or update has written the project's files by then and
  undoes those writes (recording a rollback), and an uninstall has removed
  them by then and records itself unfinished. Some passes check their paths
  before the first change, so a refusal there leaves everything as it was:
  a stale sweep every stale path; a rollback every path its install record
  names, the data stores it would remove and the user-level folders in the
  home it would tidy last; a rollback and an uninstall the backup root and
  the ledger; and an OpenClaw uninstall `openclaw.json` and every workspace's
  rules file, one outside `~/.openclaw` included. The stale sweep now also
  decides which stale paths it keeps (a link, a path reached through one, a
  live folder under another name) before it removes the first, in every run;
  it never removes a link, so it keeps the same paths as before. Links and
  junctions into a protected folder count; on Windows so do letter case, short
  (8.3) names, the `\\?\`, `\\.\` and `\??\` prefixes, loopback admin shares
  (IPv6 included), shares reached by the machine's own addresses or through
  a mapped drive, alternate data streams and device paths behind a prefix
  (`GLOBALROOT\Device\HarddiskVolume2`, `Volume{GUID}`); on macOS letter case,
  Unicode normalization and the `/System/Volumes/Data` spelling of a path.
  Only the string rules make no network contact: a share path is checked by
  asking its host. The CLI raises the error as it is. A refused uninstall
  records an unfinished uninstall only when it had already changed files
  outside the protected folders, in a step before the shared removal too,
  so the backups of those files stay referenced. The test suite fails a test
  after which a refusal was absorbed in the test's own process, also when the
  test is marked `xfail`; one absorbed outside any test fails the collection
  of the node pytest was collecting then, or else the run when the session
  finishes, named for where it happened, also when a hook then ends the run
  with `pytest.exit(returncode=0)` or `sys.exit(0)` (or, on any system, a code
  a POSIX system cuts to 0 or 5, such as 256), also after another hook ended
  the session finish with `sys.exit` or an exception, and also when a worker
  process of a parallel run absorbs it, before or after it handed its refusals
  to the main process: a worker writes each refusal, as soon as it holds it,
  to a file the main process reads, so one it held before it crashed or was
  stopped short of that hand-off, or before a session-finish hook stopped it
  there, still fails the run. Three cases still show only on `stderr` and
  leave the exit code as it is: one absorbed after the `yield` of a `tryfirst`
  `pytest_unconfigure` wrapper that pytest registered after the guard, one
  absorbed in a cleanup registered with `config.add_cleanup` (each unless a
  passing `sys.exit` then ends the run), and one a worker absorbs but neither
  hands over nor writes to that file, because the worker ended or was stopped
  first (a session-finish hook absorbed it and then crashed the worker, say)
  or because that file could not be made or written. At the end of the run the
  main process tells each worker to exit; a worker still running Python code 5
  seconds later is interrupted (on Windows, not one blocked in a sleep or
  another call), and any worker still running after 10 seconds is stopped. The
  guard cannot change the exit code of a run that ends through `os._exit` in
  the main process (in a hook, a cleanup or an `atexit` handler), through a
  `tryfirst` `pytest_cmdline_main` wrapper that pytest registered after the
  guard, or through a `pytest_cmdline_main` hook that returns before any
  session runs; with `os._exit` the guard's terminal report can be lost too,
  and in the first and the last case a refusal the guard has not reported yet
  shows only as its `stderr` line. With no system record of the account's home
  (no `passwd` entry), the home is not protected. A test that must run a real
  install starts Apothem without `PYTEST_CURRENT_TEST` and `PYTEST_VERSION` in
  the child's environment. `tests/README.md` lists what the refusal does not
  cover, such as a bind mount of the home, a refusal absorbed in a child
  process and a folder swapped for a link between the check and the write.

- **The `ui-design` skill is rewritten around a banded rule catalog and a
  written build record.** The skill now reads the project before it asks
  anything. It then sets a scope (component, page, or app screen) and a genre,
  and these decide which steps and checks run. Every rule sits in one of four
  bands. The baseline never bends, and a habit rule bends only by a waiver with
  a reason. A polish finding closes by a fix or an acknowledgement, and
  bookkeeping never changes the verdict. Each build writes a record at the top
  of its stylesheet and an entry in the `design-log.md` build log, so a later
  session reads past decisions instead of guessing them. Page work starts from
  an inventory of the real material and the visitor's job, which set the page's
  sections and their order. A named page shape records each build, so the next
  one can rotate instead of repeating it. The `design-critic` reviewer checks
  the opening screen before the rest is built, and the whole page before
  delivery. `DESIGN.md` is now an optional locked system: the skill writes it
  only when you ask or a multi-page redesign needs it, and `design-log.md` sits
  beside it. Once it exists, its tokens win over any new direction. The skill
  keeps its working state, the project-scan and brand caches, the
  before-records of a redesign and the review captures, in
  `.apothem/ui-design/`, which stays out of version control. The skill asks
  before it adds that folder to `.gitignore`. The skill may now start the
  reviewer in a fresh context, and the tool that starts it is now one of the
  skill's pre-approved tools. No fetch tool is pre-approved. Every fetch, such
  as a brand's homepage, an archive photo or a platform's logo, goes through
  the host's fetch tool. The skill names the address first, and the fetch runs
  only after you approve it. With no fetch tool that meets the skill's safety
  checks, or when you decline, the skill asks you for the brand's color values
  and font names. A fetch uses HTTPS only, through a fetch tool the host says
  refuses private and reserved addresses and reports each redirect or follows
  none that leaves the host. A development server, a project script or a
  browser check runs only when the host offers the tool and you approve the
  folder and the exact command. Otherwise the skill lists the screens it needs
  and continues from the source.

- **The CI coverage check runs the test suite in two halves at once.** The
  `ci.yml` coverage job ran the whole suite under coverage on one runner in 14
  to 30 minutes, so its 30-minute limit cancelled some runs. Two jobs,
  `coverage shard 1 of 2` and `coverage shard 2 of 2`, now run in parallel,
  each on half the tests, picked with the new `pytest --shard=K/N` option, and
  upload their coverage data. The `coverage` job, still the required check,
  combines the two, holds the engine to its 80% floor and uploads the same XML
  and HTML reports. It fails unless both halves passed, because GitHub would
  otherwise skip it after a failed half, and a skipped required check counts as
  passed. A hash of each test's node id picks its half, the same on every
  machine, so the halves never overlap or leave a test out. The
  `home-isolation` job's limit goes from 20 to 30 minutes: 20 cancelled it on
  `main` and on pull requests.
- **The Windows test cells in CI get 120 minutes.** The Windows cells of the
  `ci.yml` quality job take 64 to 88 minutes, and the 90-minute limit
  cancelled cells whose tests had passed. They now get 120, and so do the CI
  Matrix Windows cells; the other cells keep 90. The workflow
  validator (`workflow-concurrency-grep`) accepts this one form for a matrix
  job's limit, `${{ matrix.os == 'windows-latest' && N || M }}`, with N at
  most 120 and M at most 90, and still flags any other expression. Every
  limit, N and M included, must be at least 1. It now
  also checks the limit a job passes to a reusable workflow through
  `with: timeout-minutes`, which it skipped before, so the CI Matrix limit is
  held to the same ceilings. A caller without a matrix gets the matrix
  ceiling when it calls a workflow in the same folder whose matrix job takes
  that limit.
- **A link in a translated docs page keeps the reader in their language.** A
  link such as `/docs/install#choose-a-channel` in the body of a translated page
  now opens the translated copy of the page, at the matching section, when the
  language has one. Before, every such link on a translated page opened the
  English page. A page the language has not translated still opens in English,
  as does a link to a section of a translation whose headings differ from the
  English page. A cross-page `#section` in a translation is the English id,
  which the site maps to the translated heading by position; the
  internationalization page says how.
- **Dependabot checks the vsce packager weekly.** The `tools/vsce` lockfile
  was checked monthly, so a new vsce release waited up to a month after its
  seven-day cooldown before a pull request proposed it. It is now checked
  every Monday, like the website and the pre-commit hooks, because the
  Marketplace publish route depends on the vsce release: Trusted Publishing
  needs vsce 4.1.0 or later.
- **Tool lockfile pull requests test themselves.** A pull request that
  changes `tools/vsce` now packages the VS Code extension and runs the vsce
  release tests, and one that changes `tools/channel-smoke` runs the channel
  smoke, so a Dependabot update to either lockfile is checked before it
  merges. The pull request runs these checks without the full `ci.yml`
  matrix.
- **CI installs pip from a hash-locked file.** Every workflow upgrades pip
  with `--require-hashes` from `scripts/ci/requirements-ci-pip.txt` instead
  of a version pin, so the download is checked against its published hash,
  and Dependabot proposes pip upgrades with their hashes. CI runs the pip
  version the lock holds, 26.2 or later, which fixes CVE-2026-13346.
  `check_pip_pin_drift.py` now checks the lock file and the
  workflows' install lines instead of the per-workflow version setting, and
  `pip-audit.yml` audits the lock. The PowerShell steps that install it now
  stop on a failed install.
- **CI installs its Python dependencies from hash-locked files.** The jobs
  that install the project, the test tools or the engine's prerequisites now
  use `--require-hashes` with `scripts/ci/requirements-ci-dev.txt`,
  `requirements-ci-runtime.txt`, `requirements-ci-test.txt` or
  `requirements-ci-prereqs.txt`, and install the package itself with
  `--no-deps -e .`, so every download is checked against its published hash and
  OpenSSF Scorecard counts the installs as pinned. CI therefore tests the
  versions locked on the date written in each file (2026-10-29), not the
  newest release on the day of a run; `python scripts/dev/refresh_ci_locks.py`
  regenerates the locks, and `--check` compares them with a fresh compile.
  `tests/scripts/test_ci_locks_fresh.py` fails when a lock no longer satisfies
  `pyproject.toml`. `pip-audit.yml` still resolves the newest allowed versions
  each week and now audits the locks too, `check_pip_pin_drift.py` fails on
  any other workflow `pip install` that Scorecard counts as unpinned, and
  Dependabot's version updates for `scripts/ci` are limited to the pip lock.
- **The CI tools install from hash-locked files.** `ruff`, `bandit`,
  `pip-audit`, `pip-licenses` and `pre-commit` no longer install as exact
  version pins. Each installs with `--require-hashes` from its own file in
  `scripts/ci/` (`requirements-ci-ruff.txt`, `-bandit.txt`, `-pip-audit.txt`,
  `-pip-licenses.txt` and `-pre-commit.txt`), so every download is checked
  against its published hash and OpenSSF Scorecard counts the installs as
  pinned; only the SLSA generator's release tag and the evals workflow's
  Claude Code CLI install keep Pinned-Dependencies below 10. The tool versions
  are written once, in `scripts/dev/ci_lock_table.py`, and
  `check_pip_pin_drift.py` now fails on any unhashed tool install. The
  pip-audit lock leaves pip out, and `refresh_ci_locks.py` now excludes pip
  from every lock, because a second pip pin would replace the one in
  `requirements-ci-pip.txt` that Dependabot maintains. The pre-commit lock needs
  Python 3.11, which `markdown-lint.yml` already uses. The pip-audit lock is
  compiled for Python 3.11 too: the newest `filelock` that supports 3.10 has
  published advisories that only a release for 3.11 or later fixes, and
  Dependency review and Scorecard read a lock line whatever its environment
  marker says.
- **`pip-audit.yml` audits the new locks with OSV, on Python 3.12.** The weekly
  run, and any pull request that touches a lock, audits the nine locks beside
  the pip lock. Every audit in the workflow now asks the OSV service
  (`pip-audit -s osv`) instead of pip-audit's default PyPI feed, which lists an
  advisory later than GitHub does: on 2026-10-29 a high advisory against
  `virtualenv` 21.14.12, published on 2026-10-23, was in OSV and not in that
  feed. The audits run on one interpreter, so the lines that apply only below
  Python 3.11 are no longer audited by `pip-audit.yml`; Dependabot alerts,
  Dependency review and Scorecard still read them.
- **ruff and mypy each have one version.** ruff is pinned to 0.17.1 where
  `pyproject.toml` named a floor, and the `ruff-pre-commit` hook, the ruff lock
  and the dev lock carry the same version. mypy is pinned to 2.4.0, the version
  in the dev lock, and the mypy pre-commit hook moves from 2.1.0 to it. The hook
  also pins the dev lock's versions of click, rich, PyYAML, jsonschema and their
  type stubs, and no longer passes `--ignore-missing-imports`, so it runs mypy
  with the same settings as CI. `tests/scripts/test_ci_tool_locks.py` fails
  when any of these differ, so a Dependabot security pull request for either
  tool is adapted by hand. The tree needs no source change at either version.
  The `ruff-format` pre-commit hook now also formats Markdown files, because
  ruff 0.17 formats the Python code blocks in them and CI's
  `ruff format --check .` checks them.
- **The CI locks wait a week.** All nine locks now wait out a seven-day
  cooldown that matches Dependabot's: `refresh_ci_locks.py` locks the files
  uploaded before the lock date less seven days, `--cooldown-days N` changes
  that, and `--cooldown-days 0` locks every file uploaded before 00:00 UTC of
  the lock date, for an urgent security fix. Dependabot's cooldown does not
  apply to its security updates, so a row of `scripts/dev/ci_lock_table.py` can
  lift it for one package with `cooldown_exceptions`: the pre-commit lock takes
  `virtualenv` 21.14.13, which fixes GHSA-cx6f-vjhg-g3cc (high) but was uploaded
  after the cutoff. The refresh refuses an exception once the cutoff has
  reached its timestamp. Each lock records its lock date, cooldown, cutoff and
  exceptions, and `--check` reproduces them. The locks are at lock date
  2026-10-29 with cutoff 2026-10-22.
- **The weekly vendor URL check names the hosts it cannot check.**
  CodeBuddy's documentation host answers `0.0.0.1` to name lookups from the
  United States, where GitHub's hosted runners are, so the check never
  reached the twelve CodeBuddy pages the pins cite. It waited out three
  30-second timeouts on each, about 20 of the job's 30 minutes, and counted
  them as unreachable. A host whose name resolves only to an address no
  server can hold, anything in `0.0.0.0/8` or `::`, is now reported as
  `unroutable` and gets no request. Like an unreachable URL, it does not fail
  the check. Each run carries a warning naming such a host, and the issue the
  monitor files lists its URLs to check by hand.
- **Dependabot updates tailwindcss and `@tailwindcss/postcss` in one pull
  request.** The website's `tailwind` group lists both, yet
  `@tailwindcss/postcss` arrived in the `dev-tools` group's pull request.
  Dependabot gives a package that fits several groups to the group whose rule
  fits it most closely, and a group with no name patterns, like `dev-tools`,
  counts as closer than a wildcard such as `@tailwindcss/*`. Because
  `@tailwindcss/postcss` requires one exact tailwindcss version, either pull
  request alone left two tailwindcss versions in the lockfile. `dev-tools` now
  excludes both names, so the `tailwind` group is the only one they fit.

### Fixed

- **The documentation sidebar shows at full width again, with each page
  listed once, in every language.** On every tablet and desktop page the
  sidebar had collapsed to a strip a few pixels wide, so its links could not
  be read and the header text overlapped. It is back at its full width. Each
  section's title is now the link to its overview page, instead of the title
  followed by the same page under a near-identical name, and a separate button
  beside it opens and closes the section from the keyboard and tells a screen
  reader whether it is open. A screen reader names that button "show or hide
  pages" after the section name, in the page's language, so it is not heard
  as a second copy of the link. A section with a single page, such as
  "Conformity gate", is one link. The blog posts are no longer listed a second
  time inside an extra "Posts" folder, and the "Page not found" page is no
  longer listed. The sidebar of every language lists the same pages in the
  same order as the English one: the `backups` command, the evals guide and
  the OpenSSF Best Practices page were missing from their place in the
  translated sidebars. Two entries with the same name, "CLI reference", are
  now "CLI overview" and "CLI reference", and the `CLAUDE.md` page title no
  longer shows stray backtick characters.
- **Docs page text shows as written.** The fields at the top of each harness
  page, each command page and the positioning page, the plan-integrity
  criteria on the cross-cutting mandates page and the sign-off fields of the
  deployment checklist show one per line instead of running together. The
  changelog and three architecture pages no longer repeat their title as a
  second top-level heading. Backtick and asterisk characters no longer show as
  literal text in four command-page summaries, the quick start's "The apothem
  command" box, bold phrases in the Japanese, Korean and Simplified Chinese
  pages, and the cut-off descriptions in the rules, commands and helpers
  tables; a cut no longer leaves half a link, an unclosed emphasis, bold or
  strikethrough marker, or an open parenthesis either. The
  summaries of four command pages and the raw Cursor comparison say which file
  or folder a path names, so it reads as part of the sentence.
- **The release version bumper stops early when the docs packages are not
  installed.** The docs reference generator now reads Markdown with packages
  that `site/package.json` declares. `scripts/release/bump_version.py` checks
  for `site/node_modules` before it changes any file and, when the folder is
  missing, stops and names the fix, `npm ci --prefix site`. The generator run
  on its own also stops before writing any page and names the same command.
- **The OpenSSF Best Practices page matches the registered entry.** Apothem
  is registered on bestpractices.dev as project 16427 and has held the passing
  badge since 2026-11-08; the page says so, and so does the Scorecard posture
  page in every language. The README header now shows the passing badge,
  and the Scorecard badge and links read the project's current score instead
  of a record from May. Each answer on the page has the same status as the
  entry, and the counts, dates, fuzzing coverage and dismissed code-scanning
  alerts it describes are current.
- **The conformity gate reads every byte of a path name, and a failed
  `git diff` does not pass from a subfolder.** The gate read git's lists of
  path names as text, which turned a carriage return in a name into a line
  feed and a byte that is not UTF-8 into the replacement character. The
  changed name matched no file, so `semver-stability-grep --staged` skipped
  that module and passed a staged change that dropped a public function, and
  `--all-perwrite` left the file out. `--all-perwrite`, `no-global-plans-grep`
  and both `--staged` checks now read each name byte for byte.
  `production-ready-pr-grep` matches each of its rules against the whole name,
  so a name that ends in a line break, such as `CHANGELOG.md` followed by one,
  does not count as the changelog, and a code file with a line break inside its
  name counts as code. On Windows, git cannot be handed a name
  that is not UTF-8 (only an index made on another system holds one), so
  `semver-stability-grep --staged` reports a `check_error` for it and does not
  pass, and `--all-perwrite` counts such a file as `missing` without reading
  it. The history read of `agents-md-coverage-grep` reads each name byte for
  byte too, so a name git would quote, one with a quote, a backslash or a
  control character, keeps its commit time. Both `--staged` checks read the
  staged names from the top of the work tree whatever your `diff.relative`
  setting is: with it on, a run from a subfolder got names the check could not
  use, and it passed.
  Both `--staged` checks, and `agents-md-coverage-grep` on a subfolder, now
  look for the checkout in the folders above the one they run in, up to where
  git stops looking (a `GIT_CEILING_DIRECTORIES` folder, or another file
  system outside Windows): run from a subfolder, a `git` that failed, for
  example on `diff.renameLimit = abc`, was read as no staged change and
  passed. `conventional-commit-grep` run on a subfolder of a checkout passed
  without reading any commit; it now reads the repository above, as git does,
  when that repository tracks or stages a file in the subfolder. Where the
  repository ignores case, as on Windows and macOS, a tracked subfolder whose
  name was changed on disk only in upper or lower case counts too. The check
  reads the case setting only when git lists no file in the subfolder, so a
  tracked subfolder costs one `git` command. A folder the
  repository above does not track, such as a new project inside a home-folder
  dotfiles repository, still passes. An empty `.git` folder above it, with no
  repository further up, makes it fail with `git-failed`.
  `semver-stability-grep --staged` looked for `src/apothem` below the current
  folder only, so from a subfolder it ran no git and passed whatever was
  staged; it now also looks in the folders above,
  up to the nearest folder that holds a repository or where git stops
  looking, and runs git in the nearest folder that holds
  `src/apothem/__init__.py`. It reads the version file from that folder too:
  it read `src/apothem/__init__.py` from the top of the repository, so for a
  package below the top it never saw a MAJOR version bump. When a `.git` file
  that git refuses lies between the current folder and the package, git runs
  in the current folder instead, stops at that file, and the check reports a
  `check_error`. The search reads a `.git` file as git does: it must start
  with `gitdir:` and one space, only the line endings at its end are dropped,
  and a file over 1 MiB is refused. On Windows, a `.git` file that names a
  network, device or NT path (`\\host\share`, `\\?\`, `\??\`) is refused, and
  the search itself never looks that path up, so it does not connect to the
  host the file names. On Windows the search also refuses, without looking it
  up, a path that Git for Windows refuses: one with a name that ends in a dot
  or a space or that is a device name such as `aux`, `aux.d`, `lpt0` or
  `CONIN$` (but not `com0`, which Git for Windows accepts), or
  with a `:`, a control character or one of `<>"|?*` after the drive. A byte
  that is not UTF-8 is read as Git for Windows reads it: from `0xA0` up as
  that character, a lower one as its two hex digits (`0x9F` reads `9f`), an
  encoded surrogate pair as the character it stands for, and a lone encoded
  surrogate refused. On Linux and macOS it is read byte for byte, as git
  reads it. So such a worktree is not taken for a broken one. A project
  without the package still passes without running git. The check also names
  `src/apothem` after `--`, so git reads it as a path where that folder is
  missing.
- **`agents-md-coverage-grep` judges a re-created companion and a subfolder
  root as it should.** A per-folder `AGENTS.md` that a commit deleted and that
  was written again was timed by the deleting commit, so the new file was
  reported stale before it was ever committed. It now counts as new until you
  commit it. A run on a subfolder treated that subfolder's own `AGENTS.md` as
  the canon and passed it, while a run on the whole repository reported it;
  only the `AGENTS.md` at the top of the repository is the canon now, so both
  runs agree for a subfolder that has a README of its own.
- **An uninstall that stops part way is recorded and reported like one that
  ran all its steps.** An uninstall that an unexpected error (an exception,
  such as a backup that cannot be written) or `Ctrl+C` stops in the step that
  removes what the install record lists appends an `uninstall-incomplete`
  record, also when it had changed nothing, so running it again finishes the
  job. One stopped before that step appends the record only when a step
  before the one that stopped had changed or backed up a file: an Open-Claw
  uninstall stopped at `openclaw.json` appends it when its rules-file step had
  taken Apothem's block out of a workspace's rules file, and nothing when that
  step changed nothing (also when it found Apothem's rules file behind a
  link). One stopped inside that rules-file step, or inside the older-layout
  sweep of Antigravity or Kimi Code, appends nothing and exits `1`, whatever
  the step had changed, as it reports nothing the step did; the backups that
  step took stay under `~/.apothem/backups/` with no record. A rules-file step
  that reports an error instead (a rules file it cannot rewrite, or an
  `openclaw.json` with comments) is a failed step: the uninstall records
  itself unfinished with that step's backups, prints `did not finish:` and
  exits `2` when that step had changed a file or found Apothem's rules file
  behind a link, otherwise `1`. An uninstall that stops after taking
  Apothem's entries out of a file such as `openclaw.json` exits `2` with
  `uninstall stopped after removing files`, as one that removed files does;
  one stopped by `Ctrl+C` prints `Aborted!` and exits `1`. A stopped uninstall
  now also reports what it found that leaves it unfinished: each step that
  failed before it stopped, each link keeping Apothem's own files in place,
  the files of an earlier release's install that differ from what this
  release writes, the files of an install with no record, a file that holds
  two different blocks between Apothem's markers and a file with marker lines
  Apothem cannot tell from your text. Each gets a `✗ <harness> uninstall did
  not finish:` line and is added to the end of its `results` row's message;
  the line for the files of an earlier release's install or of an install
  with no record also says how to fix, before `apothem update`, each file the
  uninstall left with Apothem's markers in it. An install with no record also
  gets its `Note:` line, with the check of the `--project` folder before
  `apothem update`, and the row's `kept_reason`.
  When the reasons, the steps that failed before the stop included, name one
  link, that row carries it in `detail.symlink` and `detail.leads_to`, as
  does the row of an uninstall refused because a link leads its folder out of
  your home directory. Such a link, or such files, make it exit `2`, also when
  it removed nothing. Its warnings also name a link its steps left in place,
  as for one that ran all its steps. An error that stops the settings-file
  step of Hermes, Open-Claw, OpenCode or Qwen Code now reads `uninstall
  stopped: <error>`, as one in a later step does. So does an error in the step
  OpenCode's uninstall takes after the one that removes what the install
  record lists, which closes an install recorded under another spelling of its
  folder: the uninstall exits `2`, as it had removed files, and that install
  stays recorded. A later run does not close it yet: OpenCode then reads as
  not installed, so the uninstall skips it. Installing OpenCode at the folder
  again, with a profile outside the linked folder, and then uninstalling it
  closes that install.

- **`apothem doctor` starts GitHub Copilot's hooks, and Cursor's on Windows.**
  Doctor looked for a hook's command line only under `command` (and Codex's
  `commandWindows` on Windows). GitHub Copilot keeps its lines under `bash`
  and `powershell`, so doctor never started Copilot's hooks and passed a
  project whose Copilot hook could not run. It now starts the `powershell`
  line on Windows and the `bash` line on macOS and Linux. On Windows,
  Cursor's hook line starts with PowerShell's `&`, which doctor took for the
  program to start, so it reported a working Cursor hook as unable to start.
  Doctor now leaves the `&` out there.
- **The Windows installer checks out releases whose paths pass 260
  characters.** `install.ps1` checks a release out in a staging folder beside
  `APOTHEM_HOME`, or in the temporary folder for a dry run, before it moves
  the tree into place. That folder adds 58 characters to every path, plus the
  length of `APOTHEM_HOME`'s own name (66 in all for the default `.apothem`),
  and v1.5.0 holds paths up to 170 characters long, so with the default
  `APOTHEM_HOME` and a home folder path of 24 characters or more (a temporary
  folder path of 40 or more, for a dry run) the checkout passed Windows'
  260-character limit: Git for Windows stopped with `Filename too long`, and
  the installer with `Could not check out the v1.5.0 tag`. Every git command
  the installers and the updaters run on a clone now sets `core.longpaths`, so
  Git for Windows writes and reads such paths; git on other systems ignores
  the setting. Under Git Bash, `install.sh` and `update.sh` set it too: their
  shorter staging folder put fewer installs past the limit, but could let such
  an install go on without the files git could not write. `install.ps1` also
  removes its staging and scratch folders, and an earlier tree it replaces,
  through the long form of the path (`\\?\C:\...`), since Windows
  PowerShell 5.1 cannot reach a path past 260 characters otherwise on a
  machine where long paths are off.
- **A deleted project no longer lets an install overwrite your own skill.**
  After you deleted a project (or a `CODEX_HOME`) that had an Apothem install,
  a skill folder you then put in a shared skills folder (`~/.agents/skills/`,
  `~/.codebuddy/skills/`, `~/.kiro/skills/` or `~/.trae/skills/`) under an
  Apothem skill's name was overwritten by the next install (a backup was
  kept). The install now skips it with the `skill_conflict` warning. A project
  folder that still exists but holds none of the files its install recorded
  there with Apothem's content in them (a re-cloned project that keeps only
  its own instruction file, say) counts as deleted too, and so does one on a
  drive or network share that does not answer. The deleted install still
  counts while the skill folder holds exactly the files it recorded,
  unchanged, so an update still refreshes a folder Apothem wrote. A folder
  that already holds what this release writes is kept as it is. Otherwise,
  when only deleted installs list a skill folder, or only an earlier install
  in the same folder did, the install skips it and leaves it untouched unless
  it holds exactly the files one of them recorded: you made it or edited it
  (changed, added or removed a file), or an earlier release wrote it without
  recording its files. For a skipped folder, the install, update and dry-run
  warning and `apothem verify` give the same cause and fix: keep it there and
  the harness stays not verified, or move it out of the skills folder, then
  run `apothem update` for that harness (with `--project` for a project
  install). `apothem verify` looks for these folders only for a harness that
  is installed. A project installed at the home folder itself no longer counts
  as present through the shared folders it writes there. A Codex install into
  a removed or emptied `~/.codex` skips such a folder too: the files it had
  just written there no longer make its old install count as present.
  Outside these four shared skills folders, such as in `~/.claude/skills/` or
  Kimi Code's `.kimi-code/skills/`, an install or update still replaces a
  skill folder of yours that has an Apothem skill's name, after saving it
  under `~/.apothem/backups/`, and an uninstall does not put it back.
- **`apothem doctor` checks the hooks of the install it is looking at.** It
  read the newest install record of a harness from any folder. When that
  record came from another folder (another project, a `CODEX_HOME`, or one you
  had since deleted), doctor checked the wrong install's hooks or none, and
  could report the harness as healthy even when its hook command could not
  start. It now reads the record of the harness folder, or of the `--project`
  folder, that it checks, under whichever spelling of that folder the install
  used. When that folder has no record, the plain report shows the hook check
  as `not checked`, its last line says which hook commands were not checked
  rather than `All checks passed`, and for a project-scope harness the fix
  names `--project`, quoted for the shell as uninstall's steps are (double
  quotes on Windows, single quotes elsewhere), or in words, with the folder as
  it is, when those quotes cannot carry it. The command, or that folder, ends
  the fix, after a colon. `verify`, and the next step `quickstart` prints,
  quote `--project` the same way; when the quotes cannot carry the folder,
  `quickstart` prints the command up to `--project` and names the folder in
  words after it.
- **The conformity validators that read git's output read it correctly.**
  `agents-md-coverage-grep` never reported a stale per-folder `AGENTS.md`:
  Python's `str.splitlines()` also breaks lines at the record marker its
  `git log` format uses, so every commit time was lost. It now splits on new
  lines only, checks only per-folder companions that still exist (never the
  root `AGENTS.md`, which is the canon rather than a folder's companion), and
  checks a subfolder root against that subfolder's own history.
  `no-global-plans-grep`, `agents-md-coverage-grep`, and the `--staged` checks
  of `production-ready-pr-grep` and `semver_stability_grep` received non-ASCII
  path names in git's quoted form (`"caf\303\251.md"`), which their path rules
  did not match; git now prints every name as it is. A repository whose
  `diff.orderFile` named a missing file made both `--staged` checks see an
  empty change set and pass; they no longer read that setting. On Windows,
  `semver_stability_grep --staged` named `src\apothem\__init__.py` with
  backslashes, which git does not accept, so a staged MAJOR version bump never
  admitted a breaking change.
- **OpenCode installs say when a file in OpenCode's folder keeps the rules
  from OpenCode 1.**
  OpenCode 1 reads `config.json`, `opencode.json` and then `opencode.jsonc`
  from its configuration folder, and a list in a later file replaces the
  earlier one. So an `instructions` list in an `opencode.jsonc` beside the
  `opencode.json` the install writes, even an empty one, kept OpenCode 1 from
  loading the profile document and the rules, and nothing said so. `apothem
  install` and `apothem update` now print a note that names the file, dry runs
  included, and `apothem verify` prints it while `opencode.json` lists an entry
  the install wrote, without failing the check. When that list already holds
  every entry the install writes, the note says installs do not refresh the
  copy; when it holds only some, the note says the others do not reach
  OpenCode 1. OpenCode 2 joins the lists of every file it reads, so the note is
  about OpenCode 1 only. There is no note for a file with no `instructions`
  list or for a symbolic link to `opencode.json`. There is none while
  `OPENCODE_CONFIG_DIR` names that folder or `OPENCODE_CONFIG` names that
  `opencode.json` either, because OpenCode 1 then reads the written list again
  and joins it to the others.

  OpenCode 1 also stops with an error, and loads none of its configuration,
  the rules included, when `config.json`, `opencode.json` or `opencode.jsonc`
  in that folder:
  - cannot be parsed as JSONC once each `{env:NAME}` and `{file:path}` is put
    in. JSON5 syntax, `NaN`, a comment never closed, only spaces or comments,
    and a file that is one token that puts in nothing all count. So does an
    `{env:NAME}` value with a backslash, a double quote or a control character
    in it, such as a Windows path, since OpenCode 1 does not escape it. That
    note also says when fixing the value is not enough, and, for an
    `{env:NAME}` Apothem writes for a profile MCP server, which an update
    writes back, names the server to restate with the value saved in a file
    and written as a `{file:path}` that names it.
  - has a top level that is not an object, or an `instructions` value that is
    not a list of text.
  - has a `{file:path}` naming a file it cannot read, such as a socket, or, on
    Linux and macOS, a path to a file written with a trailing `/`.
  - is a folder, or a file it cannot read, such as a link that leads back to
    itself.

  Each such file gets a note too, even while `OPENCODE_CONFIG_DIR` or
  `OPENCODE_CONFIG` is set, and two names that lead to one file through a
  symbolic link share one note. Only those shapes are checked, not every
  setting, and a configuration file that is not a regular file, such as a
  named pipe, or is very large is not read. The check treats a `{file:path}`
  naming a very large file, one past the first 16 MiB that a file's
  `{env:NAME}` values and `{file:path}` files put in (counted as escaped text),
  on Windows one rooted without a drive letter, and on Windows one naming
  anything but a file or a folder or a path with a part that ends in a dot or
  a space, as empty text while it sits inside a string value, where its text
  cannot change the outcome, so the rest of the file is still checked; in a
  key, outside quotes, within an escape sequence, or after a comment never
  closed, the file gets no note. `{env:NAME}` values past those 16 MiB, or
  `{file:path}` tokens naming more than 1,000 paths, leave the file without a
  note too. For the Windows names, the note adds that the reference may stop
  OpenCode 1 first. A `{file:path}` naming `/dev/null` on Linux and macOS
  reads as empty text anywhere, and one naming a named pipe or another device
  there leaves the file without a note. A note names an `{env:NAME}`
  reference, never its value, and shows a `{file:path}` with its control
  characters escaped and cut to 200 characters. Install and update still
  refuse an `opencode.json` they cannot parse even as JSON5 with
  `config.unparseable`, so that file gets the error and not a note there;
  verify gives the note for `opencode.json` while the profile document holds
  the Apothem block, and finds the written list in an `opencode.json` that is
  JSON5 or holds an unquoted `{env:NAME}`. Each note says what OpenCode 2
  does with the file when that is known: it reads no `config.json`
  (when `opencode.jsonc` leads to a `config.json` through a symbolic link,
  the note says OpenCode 2 reads it under that name), skips a file it cannot
  parse or whose top level is not an object, escapes an `{env:NAME}` value
  the file would not parse with, puts in empty text for a `{file:path}` it
  cannot read, ignores an `instructions` value that is not a list, and drops
  the items of a list that are not text. In current OpenCode 1 releases, a
  file with no bytes, or only a byte order mark, reads as empty and gets no
  note, and a file they may not read (`Permission denied`) is skipped and gets
  no note, except on Windows, where they stop for it. The notes change no file
  and no exit code.
- **The JSONC / JSON5 config reader accepts LINE SEPARATOR and PARAGRAPH
  SEPARATOR inside strings.** JSON and JSON5 allow U+2028 and U+2029 unescaped
  in a string, but the reader rejected them, so an OpenCode or OpenClaw config
  holding one read as unparseable and the install refused to merge into a valid
  file. Found by the new fuzzer.
- **Deeply nested input is a parse error, not a crash.** The config reader now
  stops at 200 levels of objects and arrays with a `LenientJSONError`, and the
  install-ledger reader reports a line nested too deeply to parse as invalid
  JSON (or drops it as a torn final line), where both raised `RecursionError`.
  `apothem install` and `apothem uninstall` also crashed on a Kiro, GitHub
  Copilot or Cursor hook file nested that deeply; they now treat it like any
  other file that does not parse.
- **A damaged install ledger is reported, not a traceback.** A ledger holding
  bytes that are not UTF-8 raised `UnicodeDecodeError`, which `apothem doctor`
  and `apothem update` do not catch; the reader now raises `LedgerError`, which
  they report. Found by the new fuzzer.
- **Recovering folders an earlier release swept is safer.**
  - Rolling such an install back writes each missing file atomically. A file
    it cannot write (a file now stands where a folder was, or no permission)
    is listed for you to copy by hand, and the rollback exits 2 (partial)
    and names the files it did write. A swept path that is now a link (a
    symlink or a Windows junction), a file where a folder was or the other
    way round, or a path whose backup is gone, is left in place. The
    rollback still exits 0 and prints a `Warning:` line (a `warnings` entry
    under `--format json`) naming the backup to copy from by hand.
  - Retention, and `apothem backups prune`, now keep every backup set that
    holds a path releases 1.0.1 to 1.5.0 removed whole, for every adapter
    and for Codex under a custom `CODEX_HOME` too. They include the old
    `apothem/hooks` and `apothem/templates` folders of OpenCode, Qwen Code,
    Hermes and Open-Claw, the old `apothem/skills` and `apothem/agents`
    folders of Hermes and Open-Claw, Gemini CLI's `.gemini/apothem/` and Kimi
    Code's old `.kimi-code/apothem/`.
    `prune` names why it keeps such a set.
  - Uninstall no longer deletes a `~/.claude/statuslines/__init__.py` of your
    own: install never writes that name, and uninstall now skips it too.
  - The docs say rollback reaches an install only while its record is among
    the newest 10 kept, and that the install deletes any file it did not put
    in the `apothem/rules/` folders OpenCode, Qwen Code, Hermes and Open-Claw
    use, in Kimi Code's old support folders, or in Antigravity's earlier
    plugin folder.
- **The always-on bytes metric follows six more tools' loading rules.** The
  metrics collector, which reports how many bytes of instructions each tool
  loads at launch, now counts:
  - OpenClaw's bootstrap files by name and in order, with its per-file and
    total character limits;
  - Hermes's `SOUL.md` only when it holds text;
  - CodeBuddy's user `CODEBUDDY.md` and `CODEBUDDY.local.md`, one project
    memory file, `AGENTS.md` only without one, and no rule marked
    `enabled: false`;
  - Kimi Code's `~/.agents/AGENTS.md`, skipping blank files;
  - Claude Code's `CLAUDE.local.md`, and `AGENTS.md` only when the project has
    no CLAUDE file;
  - Antigravity's project `.agents/` folder, with each file cut at 24,000
    bytes.

  No published number changes: Apothem's installs write none of these files.
- **The always-on bytes metric counts Antigravity's plugin rules.** The five
  always-on rules in `~/.gemini/config/plugins/apothem/rules/` now count, so
  Antigravity's figure rises by 38,395 bytes and 5 files. The rest of its
  figure is `~/.gemini/GEMINI.md`, whose size depends on the install path it
  names. The count reads only plugins with a `plugin.json`, includes a
  plugin's `rules/AGENTS.md` or `rules/GEMINI.md`, and skips a rule file that
  does not open with frontmatter. The Kimi Code, OpenClaw, Claude Code and
  CodeBuddy rule notes now say what the count leaves out.
- **A `CODEX_HOME` that starts with `~` now names the folder Codex uses.**
  Codex takes `CODEX_HOME` as written, without expanding `~`, and resolves a
  relative value against the current folder, but Apothem expanded `~` to your
  home folder. With a value such as `"~/codex"`, Codex installs, updates and
  verify then worked on a folder Codex never reads, and the conformity gate
  watched the wrong folder. Apothem now takes the value the same way Codex
  does. If your `CODEX_HOME` starts with a literal `~`, run
  `apothem install --harness codex` again so the files land where Codex reads
  them; the files an earlier release wrote under your home folder stay until
  you delete them.
- **The Antigravity install writes its plugin where the CLI loads it.**
  Current Antigravity CLI releases load plugins from
  `~/.gemini/config/plugins/<name>/`. On CLI 1.2.7, `agy plugin install` put
  a plugin there and a clean session loaded its rule (issue 1067 in
  `google-antigravity/antigravity-cli`), and the `/mcp` panel header on CLI
  1.2.13 reads `Plugins (~/.gemini/config/plugins)` (issue 1127). The CLI's
  1.0.2 release note records only the install target: the `plugin` subcommand
  installs downloaded plugins into the shared `~/.gemini/config/` folder, not
  the private application data folder. The install wrote its plugin to
  `~/.gemini/antigravity-cli/plugins/apothem/`, in the CLI's own data folder,
  where an October 2026 issue report (issue 1165) found a plugin neither
  listed nor loaded, so the skills, agents and rules the install wrote there
  may not have reached Antigravity. The install now writes the plugin to
  `~/.gemini/config/plugins/apothem/`. An install or update over an earlier
  install backs up the old folder and removes it; an uninstall removes
  the old folder and Apothem's files from the new one. The new folder
  is shared by the CLI, the Antigravity App and the IDE, so the Apothem
  plugin, with its always-on rules, skills and helper definitions, now also
  applies in the App and the IDE, and Antigravity documents no per-surface
  switch for a plugin. No test or CI job runs the CLI. The Antigravity
  convention pin also records that global hooks live in
  `~/.gemini/config/hooks.json`; the install registers no hooks and writes
  no `hooks.json` where Antigravity reads one.
- **Antigravity installs no longer remove `~/.gemini/antigravity/`.** That
  folder is the Antigravity App's data folder (the CLI's is
  `~/.gemini/antigravity-cli/`, the IDE's `~/.gemini/antigravity-ide/`). It
  holds the App's MCP sign-in tokens (`mcp_oauth_tokens.json`), its session
  transcripts (`brain/`), the legacy global skills folder (`skills/`) and
  `sidecar_data/`. Every Antigravity install and update backed it up under
  `~/.apothem/backups/` and removed it, as a layout Apothem used before its
  first release, so each one removed the App's MCP sign-ins, its session
  transcripts and any skills kept there. The CLI's own settings and session
  history, in `~/.gemini/antigravity-cli/`, were not affected. The install,
  update and uninstall now leave `~/.gemini/antigravity/` alone. The copies
  an earlier install or update took are in
  `~/.apothem/backups/<timestamp>/antigravity/.gemini/antigravity/`, one set
  for each install or update that found the folder, each holding the folder
  as it stood then. Apothem keeps only the newest 10 Antigravity backup sets,
  so copies from older installs may already be gone, and the next install,
  update, uninstall or rollback prunes again: copy the sets you need out of
  `~/.apothem/backups/` first.
- **Removing a leftover folder no longer deletes files through a link.**
  Releases up to 1.5.0 remove folders that earlier layouts wrote, such as
  `~/.config/opencode/apothem/rules/` or
  `~/.gemini/antigravity-cli/plugins/apothem/`. When such a folder still held
  a file the install keeps, the removal walked into any Windows junction
  inside it and deleted the files of the folder the junction points to. Now
  an install, update, uninstall or `--dry-run` never enters, removes or
  backs up through a symbolic link or junction at or below a leftover path:
  it leaves the link in place and prints a warning that names it, and a
  backup leaves links out. A folder it cannot read is left in place with a
  warning too. A link directly at the leftover path is left in place and
  warned about too, where before a junction there was backed up and reported
  as removed although nothing was removed, and so is a leftover path reached
  through a link above it. That includes a link from the
  earlier Antigravity plugin folder to the current one: the warning says the
  link stays after an uninstall, so you remove it when nothing uses the old
  path. An uninstall that finds installed files reached through a link (a
  dotfiles folder linked in, say) leaves them, says the tool still loads them,
  keeps the install recorded and exits 2, so it can be run again once the link
  is replaced. `apothem uninstall` now prints these warnings, grouped by link
  (and lists them in `--format json`), and it reports a failure, not
  "Uninstalled", when a step such as backing up a file fails, once per reason;
  running it again removes what the failed run left.
  Replacing or removing an installed folder, removing the shared data stores
  and undoing a failed install also leave a link inside the folder in place,
  with a warning. A
  rollback leaves a link at a restored folder in place, with a reason, and
  copies the backup into the folder around any link in it, keeping the files
  the backup does not hold; before, rolling back such an install failed with
  a "file already exists" error, and records written by earlier releases
  still roll back this way. A junction above a path an install writes is now
  refused like a symbolic link, with a message that names the link and says
  to replace it with a real folder, and a leftover link no longer makes an
  uninstalled tool read as installed.
- **Uninstall no longer removes your text below a broken managed block.** A
  managed block that had lost its END marker was removed from its BEGIN marker
  to the end of the file, with any text you had written below it (a backup
  was kept), and a BEGIN marker left above a whole block took the text between
  the two with it. The uninstall now leaves a block without its END marker as
  it is, names the file in a warning and finishes, a retry included; after
  that, the file no longer makes the tool read as installed. A whole block is
  found from its END marker back to the nearest BEGIN marker, and each exact
  copy of it is taken out too (a block pasted in twice used to leave one, so
  the tool still read as installed). A second, different block between the
  markers, such as a pair you quote outside a code block, is left with the
  file and named, with each block by its lines, and the uninstall stays
  unfinished (exit code `2`, a second run included) until you fix the file as
  the warning says: change the marker lines of a pair of yours, and delete only
  an older or pasted Apothem block (see the entry on two whole blocks below).
  A BEGIN marker left with no END once Apothem's block is out (a line
  of yours, or what is left of an older block that lost its END marker) is
  named too, also when the uninstall stops part way, and under `--quiet` on
  standard error; the warning names the marker's line and gives a numbered
  step that changes it (see the entry on checked steps below), and says the
  tool still reads the old Apothem text below it. When the uninstall's next
  step is to run `apothem update` and a warning names such a file, the step,
  and the warning of each path it keeps for that reason, say to fix the file
  first: an update keeps a BEGIN marker with no END and does not fix a file that holds
  two different blocks, and `verify` fails until you fix either. An OpenClaw
  update that cannot retire a rules file with two blocks says the next
  install, update or uninstall tries again, not to run the uninstall. An
  OpenClaw update that takes Apothem's block out of a rules file in a
  workspace the install no longer uses names a BEGIN marker it leaves there
  too, and says that `verify` fails until you change it.
- **Install and update no longer cut your text after a BEGIN marker with no
  END.** They replaced everything from such a marker to the end of the file,
  with any text you had written below it (a backup was kept). They now keep
  that text as it is, write Apothem's block apart from it, and print a warning
  that names the file and the marker's line, gives a numbered step that
  changes that line, and says not to add the END marker back instead (the
  file would then hold two Apothem blocks). A dry run reads the file before
  anything is written, so over a file with no whole block yet it says to put
  no line of yours between the two markers if you add the END marker back
  instead (the next run would replace or take out every line between them),
  and not to add it back at all once an install or update has written
  Apothem's block apart from it. While an install record
  lists a file that also holds a marker pair in code and no whole block, they
  leave the file as it is instead (see the next
  entry). `verify` fails until the stray marker is changed,
  including a BEGIN marker of yours above or below a whole block, and for a
  file the current install writes, `status --profile` shows drift until then
  too. This covers every file where Apothem keeps a managed block:
  `CLAUDE.md`, the profile documents, `AGENTS.md` and the other instruction
  files, and the rules file in each OpenClaw workspace. Apothem now
  reads a marker only as a line of its own outside code, as it writes them and
  as a Markdown viewer reads them: a marker you quote in a fenced code block (a
  longer outer fence or a fence in a list included), or in code indented four
  columns past its list item (or the margin) after a blank line, is not taken
  for its block, and neither is a BEGIN and an END marker you quote in two
  separate code blocks. A tab after a list bullet, a line such as `* * *`, and
  an HTML comment on a line of its own above a numbered list read as they do
  in a Markdown viewer. Apothem closes a code fence that a rule in your profile
  leaves open at the end of the block it writes; in a block an earlier release
  wrote, such a fence hides the END marker only when another marker pair
  follows (see the next entry). A code fence left open to the end of the file
  is read as text, however many there are, unless a BEGIN marker outside code
  above it has its END marker in code and another marker pair follows them. A
  byte order mark at the start of the file (as Notepad's "UTF-8 with BOM"
  writes it) does not hide a marker on the first line. Markers inside an HTML
  block or a block quote, or after a list item whose text goes on at the left
  margin, can still be read differently from a Markdown viewer. `verify` and
  `doctor` name each file that holds a stray marker and say to delete the
  marker line and the old Apothem text below it, and not to add the END marker
  back with a line of yours between the two markers, nor at all once an
  install or update has written Apothem's block apart from it
  (`doctor` reports it as `harness.stray_begin` and still starts that tool's
  hooks); only the files a tool's install keeps its block in count, the files
  an earlier install record lists included until an uninstall finishes.
- **Install and update no longer take a marker pair you quote in code for
  Apothem's block.** Release 1.5.0 took the first BEGIN marker in a file, and
  the END marker after it, for its block wherever they were: an update wrote
  over a marker pair you quote in a code example above the block, and the
  uninstall took that pair out and left the block (to recover such an
  example, see "Data loss in earlier releases" above). It also updated
  Apothem's block in place when the block sat inside a code block of yours (a
  code fence you left open above it, closed by a fence you added below it),
  and the uninstall removed it. Apothem now reads its markers only outside
  code (see the entry above), so it cannot tell its block inside your code
  block from a pair you quote there. While an install record lists the file
  (until an uninstall finishes; an install ledger that cannot be read counts
  as one; a record made under another spelling of the folder, such as your
  home reached through a link, counts too, as it does for the uninstall, when
  the spelling you run under has an install of its own still in place and the
  tool writes the shared folders in your home directory), install
  and update now leave such a file as
  it is and print a warning that names each marker pair in it by the lines of
  its two markers and says where each of those lines reads: inside a code
  block that opens at a given line, in indented code, as part of the
  paragraph above it, or outside code. It then gives its fixes as numbered
  steps (see the entry "Each fix for marker lines Apothem cannot place changes
  marker lines in place" below): one for each pair whose two marker lines
  read outside code, for the case that it is Apothem's block, where the
  layout of the file shows it then reads whole, and one that changes every
  BEGIN marker line. The same happens, record or
  not, when a BEGIN marker outside code has its END marker in code and another
  marker pair follows. A block an earlier release wrote from a rule in your
  profile that opens a code block and never closes it can cause that; no fix
  keeps that older block, since a line of yours below it closes its code
  block and would open one once the next update replaced the block.
  This release closes such a code block at the
  end of the block it
  writes, so that block stays whole beside a marker example of yours. That
  closing line, or one a rule writes, can still close a code block of yours
  that opens above Apothem's block and never closes. The block then reads as
  code from its BEGIN marker on, and the install or update that writes it
  prints the warning at once, whose fix changes that BEGIN marker line, so
  the next update writes Apothem's block at the end of the file. So does an
  update that writes its block below an
  older block that lost its END marker, where a rule left a code block open;
  its warning also names that older BEGIN marker. The warning also names,
  before the pairs, each BEGIN marker that starts no marker pair (its END
  marker is gone, or the marker is yours), and each fix changes it: left in
  place, it can pair with an END marker below it once the pairs are fixed.
  Such a BEGIN marker does not change what install and update do while an
  install record lists the file, even when every marker pair is quoted in code
  below it: a pair in code may be Apothem's block inside a code block of
  yours, so the file is left as it is.
  An install or update that leaves such a file as it is ends as partial,
  since the tool gets no current Apothem block from it: in place of its `✓`
  line it prints a `✗` line on standard error that names the file, its
  `--format json` `status` is `"partial"` (the file's warning carries
  `"detail": {"left_as_is": "1"}`), and it exits with code `2`; a dry run
  still ends with `status` `"dry_run"` and exit code `0`. A `quickstart`
  whose install leaves such a file as it is ends as partial too, after it
  prints its recommended next steps, which then start with fixing each file
  the install left and running `apothem update`, in place of
  `apothem verify`, which fails until you fix the file. Without `--quiet`,
  the summary line
  that ends a `--harness all` run then starts with `!` and counts the files
  left as they are. `install --clean` then does not print its next step,
  `apothem verify`, which fails until you fix the file. The warning says
  that install and update leave the file as it is, and end as partial, until
  you fix those marker lines (from the next run on, in the warning of a run
  that wrote the file and ends as a success), and that a marker example of
  yours in a code block, or one that reads as part of a paragraph, holds the
  file back the same way until you change its BEGIN marker line: while an
  install record lists the file, nothing else ends that.
  Until you fix those lines, `verify` fails, `doctor` reports the file (as
  `harness.stray_begin`) and, for a file the current install writes,
  `status --profile` shows drift; then run `apothem update` again. A dry run's
  warning says Apothem would leave the file as it is. With no install record,
  `verify` and `doctor` do not check `CLAUDE.md` or the profile documents,
  since only the record shows that the install wrote them; the OpenClaw verify
  still checks the rules file in each workspace it finds, and fails without
  naming the file. With an install record, the uninstall leaves such a file as
  it is, removes the rest of the install, and stays unfinished (exit code `2`,
  a second run included), so the install record stays and a later install
  still leaves the file as it is. While the install ledger cannot be read,
  such a file counts as an install too: the uninstall stops on the damaged
  ledger and names it (exit code `1`), and `doctor` reports the install.
  `doctor` names the ledger in its `ledger.unreadable` check when it goes on
  to start the tool's hooks, as it does for a tool that verifies and for one
  whose failed check names files with Apothem markers; a ledger it cannot
  open (another program holds it open, say) gets that check too, with a fix
  that says to make the file readable. The uninstall's warning for such a
  file gives numbered fixes the same way, then says to run the uninstall
  again, which then finishes: any marker pair left in the file keeps it
  unfinished, one of yours included, so each fix changes the BEGIN marker line
  of every pair it does not call Apothem's block. With no install record,
  only such a BEGIN marker gets the uninstall's warning, and the uninstall
  stays unfinished (exit code `2`) for it and for the paths no record shows; a
  marker pair you quote in code is then your text, and the install adds its
  block after it (in a rules file that Apothem writes with frontmatter, that
  frontmatter and the block go at the top instead), unless that pair holds
  exactly the block the install writes: then the install leaves the file as it
  is, with the warning. So if the install record is gone, delete Apothem's
  block from your code block by hand: a later install treats it as your text.
- **Install and update leave a file with two whole blocks as it is.** Release
  1.5.0 took the first marker pair in a file for Apothem's block (see "Data
  loss in earlier releases" above), so in a file with two whole blocks between
  Apothem's markers it rewrote the first one. A file gets there from a marker
  pair of yours outside code, a block pasted in twice, or an old block whose
  END marker you put back after an update had written a fresh block below it.
  Apothem writes one block per file and cannot tell which one is its own, so
  install and update now leave such a file as it is and print a warning that
  names each block by its lines, for example "holds 2 whole blocks between
  Apothem's markers (lines 1 to 32, and lines 36 to 67)". Such a run ends as
  partial (exit code `2`, `status` `"partial"`), as for a file where Apothem
  cannot tell its block from your text (see the entry above). The warning
  gives one numbered fix for each block, for the case that it is Apothem's
  block: the fix changes the BEGIN marker line of each other block, which
  keeps a marker pair of yours as your text, and leaves an older or pasted
  Apothem block's text for you to delete by hand (in a file that starts with
  Apothem's frontmatter, Apothem's block is the one right below it). Do not
  delete Apothem's block to keep a pair of yours: the next run would then
  read your pair as Apothem's block. The uninstall gives the same text. When
  a BEGIN marker above Apothem's block and an END marker below it make a
  second block only once Apothem's block is out, the uninstall's warning
  names Apothem's block and those two marker lines, and its one fix changes
  that BEGIN marker line, not Apothem's block. An update
  does not fix such a file either. Every line number these warnings give
  counts lines as Apothem reads the file, where a line ends at CRLF, at LF or
  at a CR on its own, so in a file with CR endings, or one stray CR, the
  marker lines named are the ones around Apothem's block, not its own.
  Until you fix the file, `verify` and `verify --profile` fail, `doctor`
  reports the file (as `harness.stray_begin`, with "Apothem markers to fix by
  hand") and, for a file the current install writes, `status --profile` shows
  drift.
- **Each fix for marker lines Apothem cannot place changes marker lines in
  place.** The warnings for a file whose marker lines Apothem cannot place,
  for a file with two or more whole blocks, for a BEGIN marker with no END
  marker, and for the block an uninstall with no install record leaves, from
  `install`, `update`, `uninstall`, `verify` and `doctor` and an OpenClaw
  update that retires a rules file, give each fix as numbered steps under a
  label that names its case, such as "Fix A, if lines 1 to 32 are Apothem's
  block: A1. Change line 36: add a word inside its comment." Each step adds
  a word inside the comment of a BEGIN marker line, so the line no longer
  reads as a marker; that adds and removes no line, so a Markdown viewer
  reads every other line as before. An END marker with no BEGIN marker above
  it marks nothing, so no step names one, and an END marker you quote stays
  as you wrote it. Line numbers are those of the file as it is, and the steps
  run from the bottom of the file up. A fix that keeps a block changes every
  other BEGIN marker line, and a warning gives it only where the layout of
  the file shows that the block then reads as the one whole block: the next
  update then replaces it, and the uninstall run again takes it out. No fix
  keeps a block that a code block of yours left open to the end of the file
  holds, or an older block whose END marker a rule hid in code, since the
  next update would change how the lines around it read. A fix that keeps no
  block changes every BEGIN marker line in the file: Apothem then finds no
  block of its own there, and the next update writes its block at the end of
  the file. When the file ends inside a code block that no line closes, that
  fix first adds the code block's closing line below the last line, so the
  block written at the end is no code. Any old Apothem text below a line you
  change, with its END marker line, is then yours to delete by hand. A BEGIN
  marker you quote in a code block is changed too, so it cannot pair with an
  END marker once the uninstall takes Apothem's block out. OpenClaw's size
  refusal for a rules file names the same marker lines and closing line as
  the other warnings for that file. Where a line above the code block a
  file ends in may start an HTML block (any line that starts with a tag
  counts, except a link in angle brackets, a tag on a line right below a
  line of plain text, and HTML in a code block), or a list item's text
  goes on at the left margin above it and an indented line follows, a
  Markdown viewer can read that code block otherwise than Apothem, so the
  closing line could start a code block in a viewer:
  that fix then says it cannot give numbered steps and names the line that
  opens the code block. The fixes are built from the file's
  lines, with no Markdown reading of their own, and each reading of a file
  for its markers is kept for the rest of the command, so a warning for a
  file of 1 MB takes well under a second. The troubleshooting page lists the
  step formats under "Follow a numbered fix".
- **The uninstall no longer hangs on a copy of its block after a `---`
  line.** A file with two copies of Apothem's block, each followed by a `---`
  line, and a BEGIN marker below them made the uninstall loop for ever. It
  now stops once it can take no more copies out.
- **The uninstall keeps opening lines of yours that only look like
  frontmatter.** A file that opened with a `---` line, a list item and
  another `---` line right above Apothem's block lost those lines, and with
  nothing else in it the file was deleted. Only frontmatter that holds keys,
  as Apothem's own rule files have, now goes with the block. So does
  frontmatter that YAML cannot read when a line of it starts with one of the
  keys Apothem's rule files write, such as `globs: **/*.ts` in Cursor's.
- **The installers and update scripts finish a run that ends as partial.**
  `apothem install` and `apothem update` exit with code `2` when they leave a
  file as it is because of its marker lines, or when they stop after they
  have written something. `install.sh`, `install.ps1`, `update.sh` and
  `update.ps1` then print one line. The line says that the engine ended as
  partial, that its messages above name the files it left as they are or the
  error that stopped it, and to fix what they name, then run
  `apothem update --harness <name>` again. The installers then run verify,
  place the `apothem` command and print their closing banner, and the update
  scripts print "Update complete.", as after a full success. Each script then
  ends with exit code `2`. A piped PowerShell run (`irm ... | iex`) leaves
  `$LASTEXITCODE` at `2` instead and keeps your PowerShell session open. The
  PowerShell scripts do the same when your session sets
  `$PSNativeCommandUseErrorActionPreference` to `$true`. A piped run puts
  that setting and `$ErrorActionPreference` back as they were when the run
  ends or stops on an error. A one-shot `pwsh -Command "irm ... | iex"`
  reports a partial run only through `$LASTEXITCODE`: end it with
  `; exit $LASTEXITCODE`, or run the script by path with `-File`, to get exit
  code `2` from the process. From PowerShell, bash or another POSIX shell,
  put that command in single quotes, so the calling shell does not replace
  `$LASTEXITCODE`. From cmd.exe, double quotes are fine. Any other non-zero
  exit code from the engine stops the script there.
- **`install.ps1 -DryRun` no longer prints "Installation complete."** A dry
  run printed that line and the next-step banner after "Dry-run complete -
  no changes were made.", although it installs nothing and places no
  `apothem` command. It now ends after its dry-run line, as `install.sh` does.
- **`verify --profile` and `status --profile` no longer report drift for a
  project's own `CLAUDE.md`.** A project-scope tool with no install record on
  this machine read the project's `CLAUDE.md` as its own profile file and
  reported drift.
- **An instruction file holding Apothem's block no longer breaks `status`,
  `verify` or `uninstall` when it has bytes that are not UTF-8.** Since 1.2.0
  the check whether a tool is installed read such a file as strict UTF-8 and
  stopped with a UnicodeDecodeError, and `status --profile` did the same. An
  uninstall printed `'utf-8' codec can't decode byte` and exited 1 before
  looking at anything; it now removes the rest and exits 2, and names that
  file, left in place, with the fix: save it as UTF-8 or delete the Apothem
  block in it by hand, then run the uninstall again.
- **Uninstall removes only the files Apothem wrote.** Each install now
  records the SHA-256 of every file it copies into place (skills, commands,
  rules and the like),
  and an uninstall removes a file only while it still has that content. A file
  you added to an Apothem folder, an Apothem file you edited, and a file of
  your own with an Apothem name stay, with a warning, and so does the folder
  that holds them. An install or update, though, replaces a file or skill
  folder of yours with the same name as one Apothem copies into that folder,
  an Apothem file you edited included, after saving it under
  `~/.apothem/backups/`; the uninstall then removes Apothem's copy and does
  not put yours back. That holds in the folders Apothem copies helpers,
  commands, skills or rules into, such as `~/.claude/agents/`, Kimi Code's
  `.kimi-code/skills/` and `.kimi-code/agents/`, and the project helper
  folders of CodeBuddy, Cursor, GitHub Copilot, Kiro, Trae and Windsurf. A
  Codex install or update also removes a `.md` file in its `agents/` folder
  that has an Apothem helper's name. Only in `~/.agents/skills/`,
  `~/.codebuddy/skills/`, `~/.kiro/skills/` and `~/.trae/skills/` does the
  install skip a skill folder Apothem did not write, with a warning, instead
  of replacing it.
  Before, an uninstall removed the whole folder, and after a
  partial uninstall followed by cleaning up by hand it could remove files you
  had put there since. For an install recorded by an earlier release, which
  does not say which files Apothem wrote, the uninstall removes the files that
  have the same bytes as what this release writes there; a file that differs
  leaves the uninstall unfinished (exit `2`) with the next step: copy any of
  those files you edited and move your own files out of Apothem's folders
  (an update replaces them), then run `apothem update` and `apothem uninstall`
  again. An uninstall that does not finish
  (a failed step, an error, or Apothem's own files reached through a link)
  appends an `uninstall-incomplete` record to the install ledger, so running
  it again finishes the job; an install, update, rollback or finished
  uninstall replaces that state, and so does removing the files by hand. A
  file where Apothem keeps a managed block (such as `CLAUDE.md`) counts as
  Apothem's while the block is there, even after you add text of your own
  beside it, so the second run still finishes the job. A
  linked folder that holds only your own files no longer stops an uninstall:
  it is left in place with a warning and the uninstall finishes. An uninstall
  that removed files before a step failed now exits `2` with the status
  `partial`, and the `--format json` warnings are grouped like the printed
  ones, with `count` and `paths`. An uninstall that stops with an error after
  removing files exits `2` too. `apothem rollback` now undoes the newest
  install still in place, so a second rollback undoes the one before, refuses
  an `--install-id` that was already rolled back or uninstalled, and removes a
  file an install created only while it still has the content that install
  wrote. Uninstalling a tool from one project no longer removes the shared
  memory, contexts and learning stores in your home folder while the same tool
  installed in another project still uses them.
- **Uninstall checks more strictly which files are Apothem's.** An install
  recorded by an earlier release does not say which files Apothem wrote, so
  the uninstall compares them with what this release writes. In the two places
  that hold the Python interpreter (the statusline's command and a comment in
  the conformity gate), a file now matches only when it holds `py -3`, the one
  launcher an earlier release wrote there, or the full path of an interpreter
  file on this machine (`pythonw`, an 8.3 short name, a free-threaded or debug
  build included). A command, an option, prose, a JSON escape or a path that
  names no file here (an interpreter since upgraded or removed, say) no longer
  makes the file match, and a path that holds `&`, `#` or `$` never does, so
  such a file is kept. Under such an install, any file behind a link at a name
  this release writes now stops the uninstall, edited or not. An install with
  no ledger record at all now leaves the uninstall unfinished too: every path
  it keeps is listed under one warning line, with the advice to copy any
  listed file you edited or added, then run `apothem update`, then uninstall
  again. When the latest record at a location is an uninstall that finished,
  the next uninstall there removes only the files that have exactly the bytes
  this release writes, so a file that holds an interpreter's path stays, and
  it removes a folder that holds no file. The shared folders in your home
  directory stay as they are, as when there is no record, and everything else
  stays with a warning; a path no install record lists comes with the advice
  to remove it by hand if you no longer want it. That uninstall finishes,
  unless a file with those bytes sits behind a link: the tool still loads it,
  so it stops the uninstall, as it does for a recorded install. If it does
  not finish, it is recorded as unfinished, and running it again works the
  same way, also after an install that failed and undid its own changes, and
  after `apothem backups prune`, which now keeps the record of that finished
  uninstall with the unfinished ones after it. With no install record in
  place, Apothem's managed block in `~/.claude/CLAUDE.md`, or in the profile
  document of a tool configured through one settings file, stays as it is,
  and a warning now names the file and Apothem's block by its lines, and
  gives a numbered fix that changes the block's BEGIN marker line, so you can
  take that block's text out by hand and keep a BEGIN marker of yours, or a
  marker pair you quote, above it. The fix also changes those BEGIN marker
  lines of yours, which would otherwise read as Apothem's once the block is
  out. When that file holds two different blocks between
  Apothem's markers, the warning names each block, or Apothem's block and the
  marker lines around it, with the fix for such a file (see the entry on two
  whole blocks above): deleting from the first BEGIN marker to the next END
  marker would take a marker pair of yours, or your text above Apothem's
  block, with it. When it names Apothem's block and the marker lines around
  it, it then says to delete Apothem's block by hand. When it names two or
  more whole blocks, it says instead to run `apothem update`, then
  `apothem uninstall` again: a BEGIN marker of yours above Apothem's block and
  an END marker below it, which that text does not name, would make one block
  once Apothem's block was deleted by hand, and the next update would replace
  the lines between them. The uninstall run again names those marker lines
  first.
- **Uninstall and rollback list every file they keep.** The plain output of
  `apothem uninstall` and `apothem rollback` now lists every file kept (paths
  left behind a link are counted, not listed), also when a rollback's restore
  fails, and the `--format json` warnings list them as `files`. With
  `--quiet`, an uninstall that did not finish lists them on standard error. A
  file Apothem wrote that could not be removed is listed under the failure
  that reports it, and as `stuck` in that step's `--format json` row; a
  warning line counts the same paths as the failure line. An empty folder
  inside an Apothem folder, yours included, is now removed, so it no longer
  keeps that folder in place with nothing listed. Rolling back an install an
  earlier release recorded keeps what that install created, with a warning
  that rollback cannot tell those files are Apothem's. When the only installs
  that keep the shared `memory`, `contexts` and `learning` stores sit in
  folders that no longer exist, the warning now gives the steps that release
  them: for a project install, the exact commands, with the folder quoted for
  your shell and a `--profile` placeholder for the profile that install used.
  A folder those quotes cannot carry gets the same steps in words: on Windows,
  one holding `$`, a backquote, `%`, `!`, a straight or curly double quote or a
  control character, one with no space that holds `&`, `^`, `|`, `<` or `>`,
  or one with two backslashes in a row, as in a network share; elsewhere, one
  holding a straight or curly single quote, a control character or two
  backslashes in a row, or one ending in a backslash. Apothem's hook scripts
  and the conformity gate's checks also stop writing Python bytecode caches
  (`__pycache__`) into the folders Apothem installs.
- **The install ledger stays right when a write fails.** If an uninstall
  cannot write its final record, it records the uninstall as unfinished, so
  running it again finishes the job. When the ledger still ends in a finished
  uninstall (the record stayed in, or the uninstall followed one that
  finished), it finishes with a warning instead. If the unfinished record
  cannot be written either, the ledger stays as it was, and a warning names
  the ledger and the backups the uninstall took, which no record then keeps
  from a later prune; running the uninstall again may then find nothing
  installed. A record that cannot be saved to disk is taken back
  out, and an interrupt after the record is saved no longer marks a finished
  uninstall as unfinished. A ledger record cut short by a full disk or a
  crash no longer damages the records written after it, a last line that is
  damaged rather than cut short stays for the ledger reader to report, and a
  new record is never joined to a last line Apothem cannot check. On Windows,
  records now end with a plain newline, as they do elsewhere.
- **Rollback no longer replaces a folder Apothem has stopped removing.** An
  install record from an earlier release can name a folder that release
  removed as a leftover, such as `~/.gemini/antigravity/`. Restoring that
  record's copy whole would replace what is in the folder now with the older
  copy, so `apothem rollback` copies back only the files the folder no longer
  has and keeps every file that is there. A path that is now a link, a file
  where a folder was (or the other way round), or a path whose copy is gone
  is left in place with a warning, which names the copy when there is one.
  An install, update, uninstall or `--dry-run` also leaves a leftover path in
  place when it is a link (on Windows, a junction) to a folder the install
  writes now, and an install that exists only in an earlier layout's folder
  still counts as installed, so `apothem uninstall` reaches it.
- **Codex installs say when an `AGENTS.override.md` hides the Apothem block.**
  In its home folder (`~/.codex`, or the folder `CODEX_HOME` names), Codex
  loads only the first of `AGENTS.override.md` and `AGENTS.md` that has text,
  so an override with text there keeps Codex from loading the block the install
  writes into `AGENTS.md`, and nothing said so. `apothem install` and
  `apothem update` now print a note that names the override, dry runs
  included, and `apothem verify` prints it while the block is in place,
  without failing the check. An empty override falls through to `AGENTS.md`,
  and a symbolic link to `AGENTS.md` hides nothing, so neither gets a note; a
  hard link or a copy that holds the Apothem block gets a note saying to
  remove it, since installs and updates do not refresh it.
- **The Codex install no longer calls `~/.codex/agents/` shared when
  `CODEX_HOME` points the Codex home elsewhere.** The install then writes its
  agents under that folder, which the Cursor docs do not list (they name only
  `~/.codex/agents/`), but its note still named Cursor as a tool that loads
  them. The note now leaves the folder out, unless an earlier install left
  Apothem agents in `~/.codex/agents/`; then it says that this install neither
  updates nor removes them. The Codex adapter and the install notes find the
  Codex home through one shared lookup.
- **The Kimi Code install says that Claude Code also loads the project
  `AGENTS.md`.** From Claude Code v2.1.277, under its default Project
  instructions setting, Claude Code loads `AGENTS.md` when no `CLAUDE.md`,
  `.claude/CLAUDE.md` or `CLAUDE.local.md` is in the working folder or a
  folder above it, and `~/.claude/CLAUDE.md` keeps loading alongside it. It
  also loads a project's `AGENTS.md` when a session starts in a folder above
  the project and its Read tool opens a file in it, as long as the project
  folder has none of those files either. So the Kimi Code install's note now
  names Claude Code, with a condition that covers the project folder, among
  the tools that load the file it writes. The harness registry, Claude Code
  and Kimi Code pages describe both loads and the sessions that read no
  `AGENTS.md`. The Claude Code pin records the plugin ID that releases
  v2.1.277 to v2.1.284 use for the **Project instructions** setting.
- **The quality and CI Matrix test jobs start node before pytest.** On a fresh
  Windows runner the first launch of `node` can take more than a minute while
  the test workers keep the machine busy. The VS Code publish workflow's vsce
  version-guard test, which runs the guard's `node -e` check from
  `publish-vscode.yml` under a 60-second timeout, was the suite's first node
  launch, and it timed out on its first case in 11 Windows jobs from
  29 October to 3 November 2026, two of them on `main`. Those two test jobs
  now run `node -e 0` once before pytest and log how long it took, so the cold
  start happens before any timed test runs.
- **Install notes name Windsurf as a reader of the Cursor and Claude Code rule
  files, and Hermes of the Cursor one.** Devin imports `.cursor/rules/*.mdc`
  and `~/.claude/CLAUDE.md` by default, and Devin Local in Devin Desktop finds
  its files the way the Devin CLI does, so the Apothem rules file the Cursor
  install writes and the block the Claude Code install writes in
  `~/.claude/CLAUDE.md` reach Windsurf too. Hermes loads the Cursor rules file
  as its last project context fallback, only when the project has no
  `.hermes.md`, `HERMES.md`, `AGENTS.override.md`, `AGENTS.md` or `CLAUDE.md`,
  and the note gives that condition.
  Those installs now name these tools among the ones that load the file, and a
  Windsurf or Hermes install names the install whose Apothem block it finds
  there. Hermes's entry in the project `AGENTS.md` note now gives its condition
  too: it loads that file only when the project has no `.hermes.md` or
  `HERMES.md` and no `AGENTS.override.md` beside it. The Windsurf and Cursor
  pages show the `read_config_from` keys that turn Devin's imports off, and the
  Hermes page lists the project files through which another install's block
  reaches Hermes. No Apothem install writes a project `CLAUDE.md`, which Devin
  also imports.
- **The Cursor rules block names no single tool as its reader.** Devin
  Desktop imports the Apothem rules file the Cursor install writes, and Hermes
  loads it as its last project context fallback, so the block in
  `.cursor/rules/apothem-rules.mdc` now says which install wrote it and
  addresses any tool that loads it: a title and description that name no tool,
  disciplines that apply in every tool that reads the block, and a note on when
  the rule applies, both in a tool that reads its frontmatter and in one that
  loads it as plain project context. The subagents and hook it lists stay, as
  what the Cursor install adds. The harness registry, Cursor and Windsurf pages
  no longer call the block Cursor's own, and the Cursor native-install example
  matches what the install writes, with a test that keeps it so.
- **Install notes say when OpenCode loads `~/.claude/CLAUDE.md`.** OpenCode 1
  reads that file only as a fallback, when its configuration folder
  (`~/.config/opencode` by default) holds no `AGENTS.md`, and skips it when
  `OPENCODE_DISABLE_CLAUDE_CODE_PROMPT=1` or
  `OPENCODE_DISABLE_CLAUDE_CODE=1` is set. OpenCode 2 has no `CLAUDE.md`
  fallback, so it does not load that file. The notes named OpenCode
  without that condition; they now say
  `OpenCode (only in OpenCode 1, when its configuration folder holds no
  AGENTS.md)`, as they already do for the Open-Claw and Hermes conditions.
- **Install notes say when Zed, Codex and CodeBuddy skip a shared project
  file.** Zed loads only the first project instruction file in its list
  (`.rules`, `.cursorrules`, `.windsurfrules`, `.clinerules`,
  `.github/copilot-instructions.md`, `AGENT.md`, `AGENTS.md`, `CLAUDE.md`,
  `GEMINI.md`), so the notes for the project `.github/copilot-instructions.md`,
  `AGENTS.md` and `GEMINI.md` now say Zed loads each one only when the project
  has none of the files ahead of it. The Zed install writes `.rules`, so Zed
  loads none of them in a project it was installed in. Codex loads an
  `AGENTS.override.md` beside `AGENTS.md` instead of it, and CodeBuddy uses
  `AGENTS.md` only when the project has no `CODEBUDDY.md`; the project
  `AGENTS.md` note now gives both conditions too. The Zed install's warning
  about the files `.rules` hides now names the file Zed read before, which can
  be another install's file, and on an update it says Zed already reads
  `.rules`. The harness registry and Hermes pages also say which files count
  for Hermes: a `.hermes.md`, `HERMES.md` or `AGENTS.md` in a folder above the
  project, up to the git root, counts; an empty file does not; and a session
  started in a folder above the project can still load the project
  `AGENTS.md`, or a non-empty `AGENTS.override.md` beside it, unless it starts
  in a home folder or one of a few container folders.
- **The Zed install's shadowing warning holds for an empty `.rules` and for
  every file it lists.** Zed reads the first project instruction file that
  exists, so a `.rules` the project already had, even an empty one, is the file
  Zed read; the warning now says so instead of naming a file lower in the list.
  Its advice now reads "To have Zed read the instructions in ...", which holds
  for every listed file, including ones Zed never read. The Zed page also says
  that the notes the Zed install prints about shared files lower in the list
  carry a condition its own `.rules` makes false.
- **The Windsurf and Trae convention pins follow the moved vendor pages.**
  Devin folded the Devin Desktop pages the Windsurf pin cites into a Devin
  Local Customizations page, a Devin Local Overview page and one Cascade
  (legacy) page, and TRAE moved its Chinese-edition skills page and changelog.
  Every citation now points at the current page, and each claim was checked
  against it. The Customizations page now says Devin Local finds its rules,
  skills, hooks and subagents the way the Devin CLI does, so the Windsurf
  install note no longer says the Desktop docs leave the Claude Code hook
  import open. The Claude Code import reads skills from the project's
  `.claude/skills/` only, so the docs no longer say Devin may list the
  `~/.claude/skills/` copy too. Devin Desktop no longer starts Cascade
  conversations. The Windsurf rules file links the Customizations page; no
  file the install writes moves.
- **The Open-Claw, CodeBuddy and Kimi Code convention pins match the vendors'
  current docs.** OpenClaw keeps per-agent settings in `agents.entries`, keyed
  by agent id. Its config check rejects the `agents.list` array the pin named,
  so the pin now names `agents.entries.<id>.skills` and
  `agents.entries.<id>.subagents.allowAgents`, and the Open-Claw page names the
  `agents.entries.<id>.skills` list. OpenClaw also loads `AGENTS.md` and five
  other files from each agent's workspace. The pin now records them. The
  install does not write these files; it adds its own `apothem/AGENTS.md`
  through the `bootstrap-extra-files` hook (see Added). CodeBuddy moved its
  IDE Rules page, and that page describes one folder per rule holding a
  `RULE.mdc` file. The CodeBuddy rules file and docs now link the CodeBuddy
  Code memory page, which documents the plain `.md` rule files the install
  writes. The docs say Apothem has not confirmed that the IDE loads them.
  Kimi Code 2.4.0 through 2.5.2, the latest release on 2026-11-07, change
  nothing the install relies on. No file the install writes moves.
- **Dependabot can update the vsce and channel-smoke lockfiles.** They moved
  from `.github/vsce` and `.github/channel-smoke` to `tools/vsce` and
  `tools/channel-smoke`. Dependabot cannot open pull requests for npm
  manifests under `.github/`
  ([dependabot-core#15237](https://github.com/dependabot/dependabot-core/issues/15237)),
  so every version and security update for the two lockfiles failed and none
  reached a pull request. The release archives and GitHub source archives
  still leave them out.
- **OpenSSF Scorecard reads the workflows.** `scorecard.yml` runs the
  Scorecard action with `file_mode: git`, so Scorecard reads a clone of the
  repository. It read a GitHub archive of `main`, which leaves out `.github/`
  apart from `dependabot.yml`, so it found no workflows and reported
  Dangerous-Workflow, Token-Permissions, Pinned-Dependencies and Packaging as
  inconclusive.
- **The release archives leave out the test suite.** The platform archives
  (`apothem-vX.Y.Z-darwin.tar.gz`, `-linux.tar.gz` and `-windows.zip`) were
  built from every tracked file, and the builder did not read the
  `export-ignore` lines in `.gitattributes`, so the archives carried `tests/`,
  which GitHub's source archives leave out. In an archive built from the
  current source, `tests/` held 1,916 of the 3,415 files. The builder now
  leaves out every path that GitHub's source archives leave out. The installed
  engine does not use those files, and the wheel, the sdist and the npm
  package never held them. Updating an archive install made by an installer
  from release 1.5.0 or earlier keeps its old `tests/` folder, because the
  installers keep every folder they cannot tell is theirs; you can delete it.
- **The provenance check says when it skipped a check.**
  `scripts/release/verify-provenance.sh` and `verify-provenance.ps1` printed
  `chain OK` even when a run skipped cosign or slsa-verifier because the tool
  was missing. They now print
  `verify-provenance: chain OK (3 of 3 layers verified: ...)` only when all
  three checks ran. Otherwise they print a line that starts
  `verify-provenance: partial check` and names the checks that ran and the
  ones skipped. A partial check still exits 0 unless you pass the new
  `--require-all` flag (`-RequireAll` for the PowerShell script); with it, a
  partial check exits 1, so a script can rely on the exit status alone. The
  SLSA check now also covers `apothem.vsix` when the release has it.
- **The pipeline overview's command index is current in every translation.**
  The docs generator wrote the index of shipped commands into the English page
  only, so the eleven translated overviews kept older summaries for every
  command. It now writes the same index into each translated page, and
  `tests/unit/docs/test_site_generated_lists.py` fails when a translation's
  index differs from the English one.
- **Test runs no longer write into the developer's home folder.** The install
  ledger and backup roots are set from the home folder when Apothem's modules
  load, before any fixture runs, so module-scoped install fixtures wrote empty
  lock files and ledger lines under `~/.apothem/state`. The session fixture
  now moves both roots, clears `CODEX_HOME` and the XDG base directories, and
  redirects the hook state folder, and
  `tests/unit/test_suite_state_isolation.py` fails when a loaded module still
  holds a path under the starting home. A `home-isolation` CI job
  runs the suite with an empty home and fails if anything appears there. The
  header-guard hook test now builds its own project instead of relying on the
  checkout it runs in.
- **The OpenCode install writes MCP variable references OpenCode expands.**
  OpenCode substitutes `{env:NAME}` in its config, not `${NAME}`, so a
  `${NAME}` the shared profile used for a secret reached the MCP server as
  literal text. The install now writes each one as `{env:NAME}` in a server's
  environment, headers and URL, except an environment entry that passes a
  variable on under its own name (`FOO: ${FOO}`), which it leaves out because
  OpenCode starts the server with its own environment; command arguments are
  copied as written, for
  the server or a shell it runs to expand. It warns about a `$NAME` in an
  environment or header value and about any other `${...}` form, a plain
  `${NAME}` in a command argument included, which OpenCode does not expand
  either; the warning names where the reference sits, never the value.
  OpenCode inserts an `{env:NAME}` value into the config text it reads without
  escaping it (OpenCode 2 escapes it only when that text would not parse
  otherwise), so a value holding a backslash (such as a Windows path), a double
  quote or a control character can stop OpenCode 1 from reading the file, and
  in both lines a `\t` or `\n` in it reaches the server as a control
  character. The install warns about such a value and suggests restating that
  whole server under `harnesses.opencode.mcp_servers.<name>`, with the value
  written as `{file:path}`, since an override replaces the whole server.
- **The OpenCode install follows `XDG_CONFIG_HOME`.** OpenCode 1 and OpenCode 2
  read `$XDG_CONFIG_HOME/opencode` when that variable is set, but the install
  always wrote to `~/.config/opencode`. It now writes to the folder OpenCode
  reads. It warns when `XDG_CONFIG_HOME` cannot be used, when
  `OPENCODE_CONFIG_DIR` names another folder (OpenCode 2 reads that folder
  instead), and when the files of an earlier install are still in
  `~/.config/opencode`. When `XDG_CONFIG_HOME` names the same folder as
  `~/.config` inside your home directory, through a link, a junction, a change
  of case or a short name, the install keeps using `~/.config/opencode`, so it
  stays one install, also after a `~/.config` link is replaced by the folder
  itself.
- **Installs follow a `~/.config` that is a link into your home directory.**
  Dotfile managers often make `~/.config` a link into a dotfiles folder. The
  write guard stopped every OpenCode install there, and every Codex install
  whose `CODEX_HOME` is a folder directly in `~/.config`, with `target path
  crosses a symlink`. It now follows a link at `~/.config` that leads somewhere
  inside your home directory, as it already did for the shared skill, rule and
  template folders. A `~/.config` link that leaves your home directory still
  stops the install before it writes any file. To install OpenCode there, set
  `XDG_CONFIG_HOME` to the folder the link leads to, spelled as that folder's
  own path outside your home directory. An install made earlier in
  `~/.config/opencode` then keeps one set of `instructions` entries, and an
  uninstall with the same setting removes that earlier install too. A Codex
  install cannot be moved out of the home this way, because it also writes
  `~/.config/apothem/`. An `XDG_CONFIG_HOME` or `CODEX_HOME` spelled inside
  your home directory that a link leads out of it, such as `~/work/codex` with
  `~/work` linked to another drive, stops the install, the uninstall and
  `apothem rollback` too, wherever above the folder the link sits; a refused
  rollback changes nothing, writes no `rollback` record and exits 1. A link
  on a path the install writes inside the harness folder still stops it, with
  `target path crosses a link`, or with `target escapes the allowed
  materialization root` when that link leads out of the folder holding the
  harness folder.
- **The profile is not written through a link that leaves your home
  directory.** A first `apothem install`, `apothem quickstart`, `apothem
  profile init`, `apothem profile set` and `apothem profile edit` write the
  profile at `~/.config/apothem/profile.yaml`. When `~/.config` is a link that
  leads out of your home directory, each now stops before it writes or opens
  the editor, with `Apothem could not create the starter profile` when there
  is no profile yet and `Apothem could not write the profile` over an existing
  one, also for `profile init --force`. Before, `quickstart`, `profile init`
  and `profile set` wrote the profile outside your home directory, and
  `profile set` created its folder there even when it then failed. A
  `--profile PATH` spelled inside your home directory follows the same rule; a
  `--profile PATH` spelled outside your home directory is written as before.
  A profile file that is itself a link out of your home directory is refused
  the same way, and the error names it as the link. With no profile yet, the
  error says to create one outside your home directory with `apothem profile
  init --profile PATH` first. Commands that only read the profile still read
  it.
- **`install --clean` does not remove through a link that leaves your home
  directory.** When `~/.config` was a link out of your home directory, the
  clean-slate step deleted the `apothem` folder at the far end of that link
  and then wrote the profile back there. It now stops with `Clean-slate
  removal was refused` before it backs up or removes anything. On Windows a
  junction at `~/.claude`, `~/.codex` or `~/.agents` was entered: the files it
  led to were deleted and the run ended with a traceback. The clean-slate step
  now removes a target that is a link or a junction as a link, and removes a
  link inside a target without entering it. The backup under
  `~/.apothem/backups/clean-slate-*` still holds what an earlier run removed.
- **A home folder that is itself a link installs.** On Linux and macOS, a home
  folder that is a symbolic link, such as `/home/name` leading to
  `/data/home/name`, stopped every install of a tool whose folder sits directly
  in the home, such as Claude Code or Codex, with `target path crosses a
  symlink`. That link leads to the home folder itself, so every write stays in
  it, and the install now follows it. On Windows a home folder that is a
  junction, as moving a user profile to another drive makes it, is followed
  the same way.
- **An uninstall keeps the shared folders another install still uses when the
  home folder is a link.** When the home folder is a link (`/home` leading to
  `/var/home` on Fedora Silverblue, or a Windows profile moved behind a
  junction), one install could run with the home spelled through the link and
  another with the folder it leads to. Apothem compared the two spellings as
  text, so uninstalling the first said `no other Apothem install uses it` and
  removed `~/.agents/skills/` and `~/.config/apothem/rules/` and `templates/`
  while the second install still used them. Apothem now compares the folder
  each path names, so the uninstall keeps them and names the other install,
  and the install note `Installs using it now` counts both. One tool
  installed both ways is one install: uninstalling it, with the home spelled
  either way, removes what either install wrote and ends both of its install
  records, so no record is left that keeps the folders. An uninstall that
  stops unfinished ends neither record; once you fix what stopped it, the next
  uninstall ends both, and so does `apothem status` or `apothem verify` when
  it finds nothing of Apothem's left. When the ledger cannot take the second
  ending, the uninstall still finishes and warns, naming the record left
  active; uninstalling with the home spelled that way ends it.
- **A rollback keeps the shared folders the same tool's other install uses.**
  When one tool was installed twice with the home spelled in two cases
  (`C:\Users\user` and `C:\Users\User` on Windows, `/Users/user` and
  `/Users/User` on macOS), `apothem rollback` under one spelling treated both
  installs as the one it rolled back. It removed `~/.agents/skills/` and
  `~/.config/apothem/rules/` and `templates/` while the other install still
  used them, and that install then failed `apothem verify`. A rollback now
  reverses only the install recorded with the home spelled exactly as it is
  for that run, and keeps the shared folders for the other, on macOS too
  when it rolls back the install that created them. Rolling back the install
  that first wrote the tool's own files still removes the ones the other
  install left as they were, such as `~/.codex/hooks/`, and keeps with a
  warning the ones that install rewrote, such as `~/.codex/AGENTS.md`. The
  other install then fails `apothem verify` until you run `apothem update`
  with the home spelled its way.
- **Rolling back every tool that uses the shared folders removes them.** When
  the tool that created `~/.agents/skills/` and the other shared folders was
  rolled back or uninstalled first, they were kept for the tool that still
  used them, but Apothem then dropped the record that showed it had created
  them. Rolling back that second tool kept them too, and later uninstalls said
  nothing was installed, so the folders stayed for good. Apothem now keeps
  that record, also when the first tool is installed again, updated, or
  installed more than ten times, and the last rollback or uninstall removes
  them, with the empty folders an install made to hold them, such as
  `~/.agents/`. A folder Apothem removed and you put back yourself is kept.
- **`install --clean` refuses a home folder that leads to the root of a drive
  or file system.** The clean-slate step refused a home directory that is the
  root of a drive or file system only as spelled, so a home that is a link or
  a junction to one passed the check. It now follows the link first and stops
  before it backs up or removes anything, and before it creates the starter
  profile. It also stops when the home is reached through a link that loops,
  and when the home is not a full path, and the error says to set the home
  directory to the full path of your own folder.
- **A refused uninstall is reported as failed.** When the write guard, a
  failed backup or an unreadable install record stopped part of an uninstall,
  `apothem uninstall` still printed `Uninstalled` and exited 0, while the files
  and the install record stayed. It now prints the error and exits non-zero.
- **An uninstall that a link refuses no longer asks first.** When a link
  leads a tool's folder in your home directory out of it, `apothem uninstall`
  asked `Remove ... configuration?` and only then refused. It now refuses
  before the question, as `apothem rollback` does. The install, update,
  uninstall and rollback errors for such a link now name the link and the
  folder it leads to, and say to replace the link with a real folder or make
  it lead inside your home directory. The `install --clean` error for a
  `~/.config` link that leaves your home directory gives the same fix instead
  of asking you to re-run interactively. A write refused at a link inside a
  tool's folder also names where the link leads, and for a link to a file it
  says to replace the link with a copy of the file. In `--format json`
  output, a result refused at a link carries a new key, `detail.leads_to`,
  the path the link leads to. A result refused because a link leads a
  tool's folder out of your home directory now also carries `detail.fix`,
  the fix, as other refused results already do. No existing key changed.
- **`install --clean` writes your profile back when a removal stops
  partway.** When the clean-slate step could not remove a folder, for example
  because another program held a file in it, the command stopped with a
  traceback, and a profile it had already removed was not written back. It now
  writes the profile back first and names the backup folder.
- **OpenCode update and uninstall find an MCP server converted to OpenCode 2's
  shape.** OpenCode 2 keeps MCP servers under `mcp.servers` and reads the
  `mcp.<name>` entries the install writes in place, without rewriting the file.
  An operator who converted such an entry to the `mcp.servers` shape got a
  server that uninstall left behind and that update added a second time. For an
  install made or last updated by Apothem 1.2.0 or later, which records the
  entries it wrote, both now recognize the converted server, as a whole: only
  when its `mcp.<name>` entry is gone and it matches what the install wrote. An
  operator's own server of the same name, a conversion the operator edited and
  one the operator disabled stay as they are; beside those, update writes the
  server under `mcp` again, so OpenCode 1 uses that copy and OpenCode 2 the
  converted one. An operator's own server under `mcp.servers` that matches one
  the install wrote, after the operator removed the install's `mcp` entry,
  cannot be told from a converted copy and is removed with it on uninstall; the
  file is backed up first. The OpenCode page and convention pin record what
  OpenCode 1 and OpenCode 2 each read, and that the install writes one
  configuration in the OpenCode 1 shapes, which OpenCode 2 translates; the pin
  names what would make it write OpenCode 2's own shapes instead. The page also
  states that OpenCode 1 loads the Claude Code block in `~/.claude/CLAUDE.md`.
- **The always-on bytes metric counts only the instruction files Hermes and
  Codex load.** Hermes loads one type of project context per session, the
  first with a non-empty file: `.hermes.md` or `HERMES.md` (the first of the
  two that exists is the only candidate of its type), `AGENTS.override.md` or
  `AGENTS.md`, `CLAUDE.md`, then `.cursorrules` with every
  `.cursor/rules/*.mdc`. The metrics collector added up `.hermes.md`,
  `AGENTS.md` and `CLAUDE.md` together and left out the other files. It now
  counts `~/.hermes/SOUL.md` plus that one type. Codex loads the first
  non-empty of `AGENTS.override.md` and `AGENTS.md` in its home folder, and in
  the project the first of `AGENTS.override.md`, `AGENTS.md` and its
  `project_doc_fallback_filenames` names that exists, where an empty one loads
  nothing. The collector counted the two `AGENTS.md` files only; it now
  follows that order and counts project files up to `project_doc_max_bytes`
  (32 KiB by default). The developer guide states both rules. On Python 3.10,
  which has no TOML reader, a `~/.codex/config.toml` gives a null for Codex
  instead of ending the run.
- **An install made from Python through a linked project folder can be
  removed from the command line.** The command line resolves `--project`
  (follows its links and expands `~`) before it reads or writes the install
  record, but Python code that called an install function kept the project
  folder as it was typed. With `~/proj` a link, `apothem uninstall --project
  ~/proj` then found no record, left most installed files in place with a
  warning, printed `Uninstalled` and exited 0. The same happened when a
  folder above the project was a link. Every project-scope update, preview,
  plan, verify, uninstall and installed check now reads the install record
  under the spelling it already has, and `apothem rollback --project` and
  the notes `apothem uninstall` prints about shared folders find such a
  record too. An install or update records the folder resolved, as the
  command line does. An install still recorded under another spelling, such
  as a link, is moved to the resolved one once the install passes its
  checks, so it is still found after the link is removed, and an install
  that is refused changes no record. An uninstall moves such an install the
  same way before it removes anything, so an uninstall that does not finish
  is recorded under the resolved folder, where running it again still finds
  it once the link is removed. A folder that a record names another way on
  disk (a `\\localhost\C$` path to a folder recorded as `C:\...`) keeps the
  spelling the record has, and an install or uninstall in a folder that has
  an install of its own still in place leaves a record under another
  spelling as it is. A spelling whose install is still in place is taken
  before one whose install was removed; of two in place, the one with more
  of its files in the folder, then the newer. An install none of whose files
  is in the folder is not taken for it, unless its uninstall did not finish:
  running the uninstall again then finishes it. One recorded with a relative
  folder or `~` is not taken for another folder of the same name. Folder
  names are compared exactly: in a case-sensitive folder (one WSL made, say)
  `Proj` and `proj` are two folders and are never taken for each other. In
  an ordinary Windows folder they are one folder while it exists; once it is
  gone, only the spelling the record has finds it. Two folders that look the
  same on disk count as one only when the volume gives them real file IDs
  and, when Windows can name both volumes, the names match, so a cloned
  volume is not taken for the original. A record on another network share
  (a `\\server\share` path or a drive letter mapped to one) is compared by
  its text only, so a share that cannot be reached does not stall the record
  lookup. The notes about shared folders still check each recorded folder,
  so they can still wait on such a share. Known limits: an install that an
  earlier release recorded twice, from the command line and from Python
  through a link, keeps the second record after `apothem uninstall`, and
  that record keeps the shared folders in your home; remove it from Python
  with the folder spelled as installed. An install recorded under a
  `\\localhost\C$` spelling of a folder on this computer is not found from
  its `C:\` spelling, since a record on a share is not looked up from
  elsewhere. And when two installs were made through two links to two
  different folders, and one link was later pointed at the other folder, the
  uninstall takes the install with more of its files in that folder. If both
  wrote the same file names (the same release), or an earlier release
  recorded them (it did not list its files), it takes the newer one, whose
  files may be in the folder the link used to lead to.
- **An uninstall that finds no install record says what it left and what
  it removed.** Such an uninstall does not finish (see the entry on stricter
  checks of which files are Apothem's). After its `✗ <harness> uninstall did
  not finish:` line, a `Note: <harness> - no install record matched` line
  now names the shared folders in your home it left and what it still
  removed: Apothem-only files such as a rules file or `hooks.json`, Apothem's
  lines in a shared file, and the memory, contexts and learning stores of its
  data folder, which are backed up. For a project-scope harness it also says
  to check that `--project` names the folder you installed into before you
  run `apothem update`, the folder quoted as in the other printed commands
  or named as it is when those quotes cannot carry it, and to fix first any
  file whose warning names an Apothem marker the uninstall left. The `Note:`
  line is printed under `--quiet` too, to the error stream. In
  `--format json` output the harness's error row carries the same note and
  `"detail": {"kept_reason": "no-record"}`.
- **Uninstalling a project keeps the shared folders a project named in
  another case uses.** In a case-sensitive folder that holds `Proj` and
  `proj`, each with an install, `apothem uninstall --project .../proj`
  removed `~/.agents/skills` and `~/.config/apothem/rules` and `templates`,
  which `Proj`'s install still loads, while its note said they were kept.
  The uninstall now matches its own install by the exact folder name, as
  the install records do, so `Proj`'s install keeps those folders, and a
  data home both use. The notes no longer describe `Proj`'s install when
  `proj` has none.
- **An uninstall that cannot delete a file says so.** When another program
  held an Apothem-only file open, such as `.cursor/rules/apothem-rules.mdc`
  in an editor, `apothem uninstall` reported it removed, printed
  `✓ Uninstalled` and exited 0, though the file stayed and the harness kept
  loading it. That step is now an error: the command says `could not remove
  <file>, an Apothem-only file`, exits 2 when it removed other files, and
  keeps the install recorded, so running it again once the file is closed
  finishes it.
- **A write that a link leads out of the allowed folder names the link.**
  A write refused with `target escapes the allowed materialization root`
  because a link inside the folder leads it out, such as `~/.agents/skills`
  linked to a folder outside your home directory, now names the link and the
  folder it leads to, and says to replace the link with a real folder. In
  `--format json` output the result carries `detail.symlink` and
  `detail.leads_to`, as a result refused with `target path crosses a link`
  does. The message itself is unchanged, and an escape written with `..`
  names no link. `apothem uninstall` groups such failures by link: its `✗
  <harness> uninstall did not finish:` line names the link, and the link
  keeps its warning that it was left in place. When the problems name one
  link, the harness's `uninstall` error row carries it in `detail.symlink`
  and where it leads in `detail.leads_to`, also when the link only keeps
  installed files behind it. Nothing is written or removed through the link.
- **Each module of the install driver can be imported first.** Python code
  that imported one of the driver's modules, such as its path checks, before
  anything else of Apothem stopped with an `ImportError` (a circular import).
  The modules now load in any order.
- **Docs pages have one skip link, and it works.** From 16.18.0 Fumadocs
  layouts add their own "Skip to Content" link, aimed at a page container the
  site replaces with its `main` element, so the link led nowhere. It stayed
  hidden even when it had keyboard focus, so the second Tab press on every docs
  page seemed to lose the focus. The site now hides that link. The first Tab
  still reaches the site's own "Skip to content" link, which shows when
  focused and moves the focus to the page content.

### Security

- **`apothem doctor --project` reads project hook files more carefully.**
  Doctor now reads each hook command from the keys the tool itself reads (an
  `args` list only for Claude Code, the one tool that runs one) and takes at
  most 100 commands from one file. It reads no hook file larger than 4 MB or
  that is not a regular file, and no project hook file reached through a link.
  When the tool runs hooks from such a file (including a settings file the
  hooks are merged into), a `hook.unchecked` line names it; for a link, the
  line also names the link on the path. An update keeps the file as it is, so
  the fix says to shrink or replace the file, or to check where the link leads
  and replace it, or remove only the link itself and run the `update` command
  the fix ends with. A link, or a Python file the install did not write, in the
  hook script's folder gets a fix that says to remove it (for a link, only the
  link itself), since an update keeps it too. A hook script the install
  recorded outside the project is not started, and its line says so. Doctor
  follows no link to the files a hook command runs, and a command whose known
  paths cannot be looked up is reported as `hook.unchecked`. A missing hook
  script's fix now runs `update` to put the scripts back, and the last line
  says "some hook commands" of a harness that also started others that passed.
  For a recorded interpreter inside the project, the fix runs `apothem update`
  from a folder outside the project, with an Apothem that runs under a Python
  outside the project, which records that Python instead. Before that, you
  deactivate the project's virtual environment if it is active; for npx,
  `APOTHEM_PYTHON` picks the Python. The update runs outside the project
  because `python -m apothem`, run in the project folder, would start a folder
  named `apothem` committed there. A ledger doctor cannot open, or an
  error while it checks the hook files, is now named as such instead of
  stopping the check.
- **The conformity gate's `--all-perwrite` reads only regular files inside the
  project it checks.** It lists the tracked files with `git ls-files`, and git
  lists each entry exactly as the repository's index holds it. A project that
  came with its `.git` folder from someone else, in an archive or a shared
  folder, was able to list a `../` or absolute path, or track a link to a file
  elsewhere, and the gate read that file and printed its path. A link to
  `/dev/zero` made the gate read until it ran out of memory, a named pipe made
  it wait forever, and a huge file with no data written in it used up memory.
  The gate now reads a listed path only when it is a regular file of at most 64
  MiB holding UTF-8 text, reached through real folders inside the project. It
  counts every path it skips, by reason, under `files_skipped`: entries that
  leave the project, symbolic links and Windows junctions at any level (even
  ones that point inside it, and entries the index marks as links), submodules,
  named pipes and devices, missing and unreadable files, larger files, files
  that are not UTF-8 text, and the files it leaves out by design (binary
  suffixes, plan suites, test fixtures and vendored trees, judged on the path
  inside the project). An entry with an empty, `.` or `..` part (a leading `/`
  among them), or a part that names `.git` on Windows (`.git` in any case,
  `.git.`, `GIT~1`), also fails the run, because git refuses each of these by
  default; on Windows, a name the system cannot hold as written, such as
  `a:b.md`, or one Windows reads as a device or a short name (`CON`, `NUL`,
  `GIT~2`), is counted as an unsupported name instead, which does not fail the
  run. A text file over the size limit, or one that cannot be read, also fails
  the run, since a finding it holds would go unseen, and the report names those
  entries under `files_not_passed` and their reasons on stderr; a file another
  program holds (on Windows, open without sharing it; elsewhere, a write lease
  being broken) is tried again once, after 0.2 seconds. Over the size limit, a
  file counts as binary when a quarter or more of its first 8000 bytes are NUL,
  so a large zero-filled image or a mostly Latin UTF-16 file does not fail the
  run while text with a stray NUL still does. A file swapped for another file, a
  link or a named pipe between its check and its open is looked up once more
  and, swapped again, counted as unreadable; the gate never waits on the pipe or
  reads through a link at the file's own name, while a Windows file that
  deduplication or cloud tiering keeps behind a reparse point is read through
  its program, and is unreadable when that program is stopped. A tracked file a
  link points to is still checked under its own path. Each `git ls-files` call,
  in `--all-perwrite` and in `no-global-plans-grep`, now stops after 60 seconds,
  so a repository setting that makes git wait, such as an `include.path` that
  points at a named pipe, holds up each call for that long at most;
  `no-global-plans-grep` reports its timeout as `check_error` and, when git
  fails, gives git's exit code instead of git's own text. A `--all-perwrite` run
  that read no file reports `passed: false` with `empty_scope_expected: false`,
  plus a `check_error` with a fixed reason when the file list cannot be read:
  git missing, git failing with a given exit code, or the time limit. git's own
  message is left out, because it can name files outside the project. Such a run
  exits `2` under `--strict`; it used to pass with nothing checked.
- **`link-check` no longer looks up a link to a network share.** It resolved
  every link in a checked file against the disk, so a Markdown link to
  `\\host\share\page.md` in any file of a checked project made Windows open a
  network connection to that host, which sends the user's sign-in to it and can
  wait about 21 seconds per host. A link that names a place by itself (a
  network share, a drive such as `C:`, a backslash-rooted path or a `file:`
  address) is now counted as external and never looked up, and a relative link
  is resolved by its name instead of by following links on disk. In
  `--all-perwrite`, `link-check` also looks up nothing outside the project: a
  link that leaves it counts as external, and the search for a
  `site/content/docs` folder stops at the project folder.
- **A stalled validator or `git` command no longer holds up the conformity
  gate's `--all` and `--check` runs, and no longer counts as a pass.**
  `--all` and `--check` ran each standalone validator as a program of its
  own with no time limit, so one that never finished stopped the whole run.
  A project that came with its `.git` folder from someone else, in an
  archive or a shared folder, can cause that: an `include.path` in its
  `.git/config` that names a named pipe makes `git` wait for ever. The gate
  now gives each standalone validator 10 minutes. One still running then is
  stopped together with every program it started, and reported with `passed:
  false` and a `check_error` that says it did not finish. Each validator
  runs in a session of its own on Linux and macOS, where a `SIGTERM` or
  `SIGHUP` to the gate stops it before the gate exits, even one that arrives
  while the gate starts or stops it (the exit code stays 128 plus the
  signal's number when a Ctrl+C follows during that step), and in a job
  object on Windows, which ends its programs when the gate ends too. On
  Windows, when Windows grants the job, each program the gate starts waits,
  suspended, until it is in the job, so a program it starts at once, such as
  the real `git` behind Git for Windows' launcher, is stopped with it. A
  program the gate cannot resume is stopped, and the error says whether it
  is in the job. A `git` that cannot be resumed, or that something else told
  to end before it was resumed, even with exit code `0`, counts as a failed
  `git` with exit code `128`, never as a missing one or as `git`'s own
  answer, so the `git` checks named next fail rather than pass. A `git`
  ended just after the resume cannot be told apart from one that ran, and
  its exit code counts. So does one ended just before the resume when the
  gate reads its exit code more than 1 ms after the resume, for example on a
  busy machine or while other threads in the calling process are busy, and
  one ended with exit code `259`, the code Windows gives a running program,
  while Windows is still ending it. A `git` that ran and printed its answer
  is not taken for one that was ended when the machine or other threads in
  the calling process are busy. On every platform, when the gate itself
  starts the program, a Ctrl+C that arrives during the start waits until the
  program runs (on Windows, until the gate has tried to resume it), so it
  does not leave a program suspended or running past its time limit, and a
  start that fails once Popen has the program's process ID stops that
  program. A second Ctrl+C that arrives while the gate stops a program waits
  until the stop is done. One that arrives just before the stop begins makes
  the gate try the stop again, up to three times, and then stop the program
  without holding signals back, again up to three times, so one more Ctrl+C
  does not skip the stop. A handler the calling process set for another
  signal can still leave the program running (on Windows, suspended), when
  its error lands in the few microseconds after the program starts, before
  the gate records it. When the gate changes its own signal handlers, a
  signal that arrives mid-change no longer leaves a handler changed, such as
  Ctrl+C ignored for the rest of the process. On Linux and macOS the gate
  blocks Ctrl+C, `SIGTERM` and `SIGHUP`, and no other signal, for the few
  microseconds the change takes, so such a signal waits and meets the
  handlers then in place. The gate then unblocks only the signals it
  blocked. For any other signal, on Windows, and for a signal that arrived
  just before the block, a change the signal stopped is made again, up to
  three times. When putting its handlers back fails at every try, the gate
  makes one last try for each handler left. A handler stays changed when an
  error stops that last try too, such as a `TimeoutError` from a timer the
  calling process set that fires each time, and in rare cases when several
  signals whose handlers raise arrive back to back, within microseconds, and
  skip the last try. An error that comes back at every try, such as a
  `RecursionError` near Python's recursion limit, ends the change within two
  tries and goes on. The gate puts its handlers back with calls no deeper
  than the ones that changed them, so near that limit it does not leave
  Ctrl+C ignored. A `SIGTERM` handler that the calling process sets during a
  run stays in place. On Linux and macOS, in a Python subinterpreter, where
  no signal handler may be set, the gate runs its programs without changing
  handlers; on Windows, Python cannot read a program's output from an
  isolated subinterpreter, which allows no daemon threads. After a stop the
  gate waits up to half a second for the stopped program to end, so on Linux
  and macOS it does not linger as a defunct process, and a Ctrl+C during
  that wait does not replace a termination already under way. Ctrl+C prints
  one line and exits `130`. The `git` commands of
  `conventional-commit-grep`, `agents-md-coverage-grep` and the `--staged`
  checks of `production-ready-pr-grep` and `semver-stability-grep` had
  limits of 5 or 10 seconds, but a command that ran past its limit passed:
  the commit-subject check took it for a folder without history, the
  companion check skipped its freshness test, and the `--staged` checks read
  an empty change set or skipped the file. On Windows, where `git` on `PATH`
  is usually the launcher Git installs, the limit did not even end the wait.
  Each of these commands now has 1 minute, far more than it takes, the limit holds
  on every platform, and a command past it reports `passed: false` with a
  `check_error` that names the command. So does a `git` that refuses a
  checkout it found, such as one another user owns or one with a bad
  configuration line, which used to count as a repository with no commit.
  This can turn a run that passed red: a folder whose `.git` entry git
  cannot open, such as an empty `.git` folder outside any other checkout or
  a `.git` file that names a folder that no longer exists, now fails these
  checks, because the history they need may be there unread.
  `agents-md-coverage-grep` exits `2` for either although its findings are
  otherwise advisory, and its read of the whole history now gets 5 minutes,
  so a large history is slow rather than a failure. A plain folder that is
  not inside any git checkout, a repository with no commit yet, a partial
  clone, where any failed history read counts as history that is not
  available, or a machine without `git` still passes these checks.
  `no-global-plans-grep` still fails, as before, outside a checkout git can
  read or without `git`. The gate's advisory default still exits `0` on such
  a result, and `--strict` exits `2`.

- **The conformity gate's `--all` validators open and list only real files
  inside the project they check.** A project that came from someone else, in
  an archive or a shared folder, can hold symbolic links and, on Windows,
  junctions that lead out of it. The shared tree walk entered junctions,
  returned linked files and looked up the target of each symbolic link, so
  `dynamism-grep` read a linked page outside the project, and a junction back
  to a folder above it made the walk go round the tree until the path grew too
  long. Most validators that look in fixed places, such as
  `.github/workflows/`, `.apothem/plans/`, `src/apothem/rules/` or
  `pyproject.toml`, read through links of either kind, and many opened
  whatever sat at the path, so a named pipe there made the gate wait forever
  and a link to `/dev/zero` made a read that never ended. Every `--all`
  validator now opens and lists only regular files and real folders that it
  reaches through real folders below the root, and never follows a link. A
  link, a named pipe, a device, a socket, or on Windows a name ending in a dot
  or a space, counts as missing. A few checks still use a link without
  entering it: for a fixed file that is a symbolic link, such as a
  `CLAUDE.md` that points at another file, the gate reads the link's text and
  opens the named file only when it is a regular file inside the project (a
  linked `.gitattributes` still counts as missing, because git does not read
  it); `no-global-plans-grep` reports a plans folder or an `.apothem` folder
  that is a link, by name; `no-toplevel-docs-grep` reports a root `docs` link;
  and `naming-grep` checks a link's own name. Each report lists the links and
  special files it left out under `skipped_links`, and a validator whose
  folder is a link fails instead of passing as if the folder were not there
  yet. The checks that run git read the `.git` folder through git itself;
  see the next entry for when they do not run it.
- **The checks that run git have a plain rule for links.** The three `--all`
  validators that run git, and `--all-perwrite`, follow it. In `--all` and
  `--all-perwrite`, the gate itself opens only regular files inside the root,
  checking each folder on the way with `lstat`, including every path git
  lists, and never reads inside a `.git` entry. Before they run git, they look
  with `lstat` at the `.git` entry of the root and of every folder above it
  that git searches, as the tree is at that moment; if any of them is a link,
  or cannot be looked at, they do not run git. This also refuses projects git
  would handle safely, such as every project below a home folder whose `.git`
  is a link, even one with its own repository: that is the deliberate cost of
  a simple rule. They run git without `GIT_DIR` and the other variables that
  name the repository, its stores or its index. Which repository git then
  reads is not checked: a `gitdir:` line, `commondir`, alternates,
  `core.worktree`, an include, or a link inside the git folder can name
  another one, and git follows them, so git can reach a network path or wait
  until its time limit. The gate uses git's output only as names, modes,
  status letters, the subject of the last commit, commit times and a few
  settings, and never opens a path git prints without checking each level
  inside the root. When they find a link, they list it under `skipped_links`
  (by its full path when it lies above the root), `no-global-plans-grep`
  reports it as a failing finding, and `--all-perwrite` lists no tracked files
  and fails with a `check_error` that names it. A `.git` entry the gate cannot
  look at (a path too long, a share it cannot reach, no access) is not a link
  and is not listed under `skipped_links`: `conventional-commit-grep` fails
  with the status `git-failed` and a `check_error`, the companion coverage
  check and `--all-perwrite` fail with a `check_error` that says the entry
  could not be looked at, and `no-global-plans-grep` reports it as a finding.
- **The two `--staged` checks follow the same rule for a `.git` link, and a
  skipped folder is always named.** `production-ready-pr-grep --staged` and
  `semver-stability-grep --staged` ran git in the current folder without
  looking at its `.git` entry, so a `.git` link there, or in a folder above it
  that git searches, made them read another repository's staged names and
  files. They now look first and fail with a `check_error` that names the link,
  says the `.git` entry in the folder they run in is a link, or says the entry
  could not be looked at, without running git; they still read the repository
  a hook's `GIT_DIR` names, but a project whose own `.git` is a link now fails
  them, even in a hook. `conventional-commit-grep` keeps
  the status `not-a-git-repo` for a `.git` link but now gives a `check_error`
  that names it. A folder whose `.git` entry is a link, a dangling one
  included, was left out of every tree walk as a nested checkout with nothing
  in the report; `skipped_links` now names that `.git` entry, in the walk and
  in the stray-plans check of `no-global-plans-grep`. A plain `.git` file or
  an empty `.git` folder, which git does not take for a repository, also hid
  its folder from both; such a folder is now checked. `skipped_links` also
  names a folder the walk cannot list (no access, a path too long, a read
  error), where before it read as empty. Every folder a walk or the
  stray-plans check skips as a nested checkout is now listed under a new
  `skipped_checkouts` key, whatever its `.git` entry names, since one
  `gitdir:` line can hide any folder; the list never changes the verdict.
- **A file swapped for a link or a named pipe while the gate checks it is not
  read through.** The `--all` validators checked each level of a path and
  then opened the file by name, so someone writing to the project while the
  gate ran could swap a checked file, or a folder above it, for a link out of
  the project or for a named pipe: the read took the outside file's content
  or waited until the time limit. `--all-perwrite` already refused a link in
  the file's own place, but opened a file through a folder above it swapped
  for a link. Every project file a validator reads is now opened one level
  at a time from the root, each folder inside the one opened before it, and
  no level through a link, and the read never waits on a pipe. A swapped
  file is not read: an `--all` validator counts it as missing or unreadable,
  as it counts a link, and lists its entry under `skipped_links`, and
  `--all-perwrite` counts it as a `link` or `unreadable`. The `.git` file a
  nested checkout holds is read the same way, from the root the walk started
  at. A `.git` link to a regular file now counts as a repository without its
  `gitdir:` line being read through the link. The five validators that read
  a CI matrix or publish workflow, a workflow's concurrency settings, the
  installer scripts or the Plans Discipline surfaces now report a file they
  cannot read, for example for lack of permission, as a finding that names
  the file unreadable, instead of stopping with a traceback. A hard link
  still reads as an ordinary file, and on Windows a program that holds an
  opportunistic lock on a file can still make a read wait, as it could
  before.

- **`apothem doctor --project` starts only hook commands that run Apothem's
  own code.** Doctor started any command in a project's hook files that named
  a `hooks/dispatch.py`, so a command someone else committed to
  `.cursor/hooks.json`, `.github/hooks/apothem.json` or `.kiro/hooks/`, or a
  changed script in `.apothem/support/`, ran when you ran doctor, even if you
  never opened the project in the tool. Doctor now takes hook commands only
  from the places the tool reads them, and starts one only when its
  interpreter is the one the install recorded (outside the project) or the
  Python Apothem runs under, its options run no code, its script is the hook
  script the install wrote, in a folder whose files still match the SHA-256
  checksums the install recorded and that holds no other Python file and no
  link, and its arguments are the ones Apothem writes. It starts those known
  paths rather than the text it read, and looks up no other path a hook
  command names, such as a network share. A recorded interpreter or script
  that is gone is reported as unable to start, without anything being
  started; any other command is reported as `hook.unchecked`, which the plain
  output now shows too, with any control character in it spelled out. Install
  records now keep the interpreter written into hook commands, so hooks
  installed by an earlier release stay unchecked until you run
  `apothem update`. An install now keeps only a true or false `enabled` flag
  on Kiro's hooks, so no other value can ride along in the file.
- **A checked project's git settings no longer make the conformity gate start
  a program.** `--all`, `--all-perwrite`, three standalone validators
  (`no-global-plans-grep`, `conventional-commit-grep` and
  `agents-md-coverage-grep`) and the two `--staged` change-set checks run
  `git` in the project they check, and git reads that repository's own
  `.git/config`. A project that came with its `.git` folder, in an archive or
  a shared folder, could set `core.fsmonitor` to a program that ran during
  `git ls-files`, turn on `log.showSignature` so that `git log` ran its
  `gpg.program`, or make a partial clone fetch a missing object through
  `remote.<name>.uploadpack`, `core.sshCommand` or an `ext::` address. A
  staged submodule entry also let `semver_stability_grep --staged` run
  `git show` on a commit: a `%G` placeholder in `format.pretty` started the
  signature program, and `diff.submodule=diff` started a second git inside the
  submodule with the submodule's own diff program. Every git command the gate
  runs now turns those settings off on git's command line (no file-system
  monitor, hooks, pager or automatic maintenance; signature programs that
  cannot start; no external diff or text-conversion program; submodule changes
  as commit ids only; no diff order, excludes or mailmap file read), reads file
  contents with `git cat-file blob`, which refuses a submodule entry, sets
  `GIT_NO_LAZY_FETCH=1` and an empty `GIT_ALLOW_PROTOCOL`, and starts git only
  from a full-path entry of `PATH`.
  On Windows the gate no longer runs a `git.exe` that sits in the folder it
  was started from. The repository can still make git read a path elsewhere
  through any setting or file that names one (for example `include.path`,
  `core.worktree`, a `.git` file's `gitdir:` line or
  `.git/objects/info/alternates`); on Windows a network path there makes
  Windows sign in to that server.
- **`install --clean` no longer rewrites a profile it did not remove.** After
  the clean-slate step, the install wrote the profile back to the `--profile
  PATH` it was given, whether or not the step had removed it, and without the
  link check every other profile write has. With `--profile ~/ext/profile.yaml`
  and `~/ext` a link or a junction leading out of your home directory, it
  replaced the file at the far end of the link. The profile is now written back
  only when the clean-slate step removed it, and that write is refused when a
  link would lead it out of your home directory. A refused or failed write back
  names the backup copy that holds your profile.
- **The folder you name with `--project` is followed wherever it leads.**
  A project folder that is itself a link, `~/.config` among them, is the
  folder you named, so Apothem writes in the folder the link leads to, also
  outside your home directory. A link inside the project folder stops the
  install, also when it leads back into the project folder. A tool that also
  writes in `~/.config/apothem` still stops when `~/.config` leads out of your
  home directory. The command line already followed the folder you name.
  Python code that calls Apothem's install functions with a project folder now
  follows the same rule; before, it refused a project folder that was a
  symbolic link.
- **Two folders whose names differ only in case are no longer taken for one
  folder where the system keeps them apart.** On Linux, and in a Windows
  folder set to keep case, a folder such as `/home/U` beside `/home/u` counted
  as inside `/home/u`, so a write could land in the other folder. Apothem now
  checks the case exactly first, and treats the names as one folder only when
  both name the same folder on disk.
- **A piped install no longer adopts a source tree from the current folder
  (GHSA-799g-h543-w5gg).** In releases 1.0.1 to 1.5.0, `curl ... | sh` and
  `irm ... | iex` fell back to the folder they were started in, and to its
  parent folders, looking for a source tree that has the shape of Apothem. They
  then ran its interpreter locator and installed that tree without checking it.
  On Windows, any local user can create a folder such as `C:\src\apothem`, so
  an administrator who ran the one-liner below `C:\` could run code that the
  user planted. The installers (`install.sh`, `install.ps1`) now use a local
  tree only when `APOTHEM_SOURCE` names it, or when the script runs by path from
  inside its own checkout, where the tree is found from the script's own path.
  A piped run reads nothing from the current folder or its parents, and takes
  the normal fetched and verified path. The installers' `git` commands that do
  not work on a clone also no longer read a repository in the current folder: an
  installer started from inside a folder that has its own `.git` no longer reads
  that folder's git configuration. To install from a checkout, run that
  checkout's own `scripts/installer/install.sh` (or `install.ps1`) by its path,
  from any folder, or set `APOTHEM_SOURCE`.
- **The current folder no longer shadows the engine's Python modules
  (GHSA-4rh9-7m5x-94j9).** In releases 1.0.1 to 1.5.0, Python put the current
  folder first on its module search path when the installers checked for
  `click` and `rich`, when they and the `apothem` command shim started the
  engine, and when `npx @ahmed-g-gad/apothem` did. A file such as `click.py`,
  or a folder named `rich` or `apothem`, in the folder you ran the command from
  ran instead of the real package. Every one of these starts (the installers,
  the updaters, the uninstallers, the start of `pip` for the dependency
  install, the `apothem` shims they write for POSIX and Windows, and the npm
  launcher) now keeps the current folder off the module search path on
  Python 3.10 to 3.14. Empty and relative entries in your own `PYTHONPATH`,
  which Python reads as the current folder, are no longer passed on by any of
  these launchers: the POSIX shim, the Windows `apothem.cmd` shim, the
  installers, the updaters, the uninstallers and the npm launcher. A kept
  entry must be a full path: on Windows a drive path such as `C:\lib` or a
  network path, elsewhere a path that starts with `/`. A rooted `\lib` or a
  drive-relative `C:lib` is dropped. The sh scripts ask the Python they run
  which form it reads, and the `apothem` shim they write keeps that form. A
  Windows Python (the usual one under Git Bash) gets the engine paths in
  Windows form, joined with `;`, and keeps only the drive and network paths
  of your `PYTHONPATH`. A POSIX Python, including Cygwin's and MSYS2's own
  `python3`, gets POSIX paths joined with `:` and keeps only entries that
  start with `/`. The conformity gate starts its validators the same way.
  Your working directory and the arguments you pass are not changed, and your
  full-path `PYTHONPATH` entries and user-installed packages still work. The
  updaters do not rewrite an existing shim: to replace a shim written by an
  earlier release, run the installer (`install.sh` or `install.ps1`) again.
  Updating alone does not.
- **A link no longer takes an install out of your home directory through
  `~/.config` or a moved tool folder.** A junction at `~/.config` leading out
  of your home directory let an OpenCode install, and the starter profile of a
  first run, write outside it. On every system, a link two or more folders
  above a `CODEX_HOME` spelled inside your home directory let a Codex install
  write outside it. Both now stop before anything is written. On Windows a
  junction on a path an install writes counts as a link, as a symbolic link
  already did, so a junction at or inside a tool's folder, such as
  `~/.claude`, `~/.claude/skills`, or a project's `.cursor` or `.gemini`
  folder, now stops the install with `target path crosses a link`, also
  when it leads somewhere inside your home directory or project. Replace such
  a junction with the folder itself, or link `~/.config` or `~/.agents`
  instead, which are followed while they lead somewhere inside your home
  directory.
- **The installers accept only the maintainer key, and with cosign they
  also check the signed release archive.** `install.sh`, `install.ps1`,
  `update.sh` and `update.ps1` checked a release tag with `git verify-tag`,
  which accepts a valid signature from any key the local GnuPG keyring holds.
  They now read GnuPG's `VALIDSIG` status and refuse the tag unless its
  primary-key fingerprint is `5C8998F9F241720445D3F28B70396FED9C634163`, the
  key SECURITY.md publishes. They also read the signed tag object and refuse
  it unless it names the release being installed: a validly signed tag for
  another release, re-pointed at this tag's name, would otherwise roll an
  install back to that release. `APOTHEM_ALLOW_UNVERIFIED` does not bypass
  that check, but because it lets an unsigned tag, or one signed by another
  key, through, the check protects only tags that carry the maintainer
  key's signature. The installers check out the tag by its full `refs/tags/`
  name and confirm the checkout is the tag's commit. A missing `gpg` is now
  named as such.
- **A new release check needs both signatures.** `APOTHEM_VERIFY=release`
  first checks the release tag against the maintainer key, then downloads the
  platform archive, `SHA256SUMS` and `SHA256SUMS.cosign.bundle`. cosign must
  confirm that the release workflow at that exact tag signed `SHA256SUMS`
  and, through its `--certificate-github-workflow-sha` check, that the
  certificate it verified was issued to a run on the commit the signed tag
  points at. The installers do not read the certificate themselves; cosign
  makes that comparison. Only then is the archive's SHA-256 checked. The
  release workflow runs for any tag that is pushed, so its signature alone
  would accept a release nobody signed off; the tag signature alone says
  nothing about the archive. `APOTHEM_ALLOW_UNVERIFIED` never relaxes this
  path. The new default, `APOTHEM_VERIFY=auto`, takes it whenever `cosign` is
  on `PATH` and uses the tag check alone otherwise, and keeps an existing git
  clone at `APOTHEM_HOME` on the tag check; `signature` and `checksum` stay
  available. The checks pass under cosign v2 and v3, and a CI job runs them
  against the real cosign binaries.
- **An existing clone is no longer checked out before its tag is checked.** In
  releases up to 1.5.0, `install.sh`, `install.ps1`, `update.sh` and
  `update.ps1` fetched into an existing clone at `APOTHEM_HOME`, checked out
  the new tag, and only then checked its signature. When the check failed, the
  clone stayed at that tag, and the `apothem` command runs its code from
  there. They now fetch, check the tag, and check it out only when the check
  passes, so a failed check leaves the clone as it was. The checkout also no
  longer forces: a clone with changes to tracked files stops the update, with
  a message to commit or stash them, instead of losing them. A failed
  `git fetch` now stops the run. A non-release ref such as `main` on an
  existing clone follows origin's copy of the branch, and a `.git` file (a
  linked worktree) counts as a clone. Before the fetch, the update in place
  also stops when files are marked assume-unchanged or skip-worktree, which
  hides their changes from git, when the clone's work tree is not
  `APOTHEM_HOME`, or when the clone's own git config holds a setting that
  could make git run a program or read other config during the update (see the
  entry on the clone's own setup below). Every git command on the clone runs
  with its hooks turned off, and a git clone of anything other than Apothem is
  no longer treated as an Apothem clone. The installers also ignore git's
  redirecting and config environment variables (`GIT_DIR`,
  `GIT_CONFIG_PARAMETERS` and similar) and refuse an `APOTHEM_REPO` that
  starts with `-`.
- **`APOTHEM_VERIFY=checksum` now needs `APOTHEM_ALLOW_UNVERIFIED=1`.**
  This is a behaviour change for anyone who sets `APOTHEM_VERIFY=checksum`:
  add `APOTHEM_ALLOW_UNVERIFIED=1`, or the installer stops and says so.
  Checksum mode does not verify the release. SHA256SUMS comes from the same
  release as the archive, so a match only shows the download isn't damaged;
  anyone who can change the release's files can change both. The installers
  now warn about this before they download anything, and the install guide,
  SECURITY.md and the help text use the same wording.
- **The installers no longer delete the engine's backups, state and other
  data.** Replacing an install at `APOTHEM_HOME` with `--yes` removed the
  whole folder, including the rollback backups (`backups/`), install ledgers
  (`state/`), plans, memory and other data the engine keeps there. The new
  source is now checked in a staging folder beside `APOTHEM_HOME`, swapped in
  only after every check passes, and everything in the earlier Apothem install
  that is not part of its source tree is kept. If a step fails or the run is
  stopped by Ctrl+C or a termination signal, the earlier install is put back
  unchanged, or the message says where it was left; a forced kill or a power
  loss can leave folders that the next fetched install reports (see below).
  `--yes` on a folder that holds no Apothem install no longer merges the new
  files into it: the folder moves, unchanged, into a new
  `<APOTHEM_HOME>.before-apothem-<time>` folder, under its own name, and the
  install starts fresh. A symbolic link at `APOTHEM_HOME` (on Windows, a
  symbolic link or a junction) is refused when the install would replace it,
  since replacing it would replace the link and not the folder it leads to; an
  existing clone behind a link is still updated in place. `--yes` no longer
  replaces a git clone with a release archive while the clone holds local work
  (changes, stashes, unpushed commits, or untracked files in its source tree),
  also in a dry run, and when it replaces a clone, the clone's own tree moves
  into a new `<APOTHEM_HOME>.before-apothem-<time>` folder, under its own
  name, instead of being deleted. A folder that holds only the engine's data
  (`backups`, `state`, `plans`, `memory`, `contexts`, `learning`, `providers`)
  is updated without `--yes`. On Linux and macOS, a file or folder to carry
  over whose name has a space or another special character stops the install.
  A re-run in an archive mode updates an earlier archive install without
  `--yes`, and the update scripts tell an archive install to re-run the
  installer. `--dry-run` (`-DryRun`) now checks the release in a temporary
  folder and leaves `APOTHEM_HOME` unchanged. It makes the same checks as a
  real run, except that it does not fetch into an existing clone, and so does
  not check it for changes to tracked files. The
  [install guide](https://apothem.ahmedgad.com/docs/install#trust-model)
  explains each mode.
- **OpenCode helpers no longer turn off the `.env` read prompt
  (GHSA-qpmp-8g2h-296c).** OpenCode allows every tool by default and asks
  before reading `.env` and `.env.*` files. A helper's rules come after those
  defaults and after the operator's own `permission` config, and the last
  matching rule wins, in OpenCode 1
  (v1.19.5) and OpenCode 2 (v2.2.5). Every helper the OpenCode install wrote
  carried `read: allow`, which turned that prompt off, and `allow` rules for
  the other tools it may use, which overrode a stricter rule the operator set,
  such as a global `bash: ask`. Helpers now carry only `deny` rules, for the
  tools they must not use, so the `.env` prompt and the operator's rules apply
  to them. Releases 1.0.1 to 1.5.0 are affected. Upgrading leaves the
  installed helpers as they are: after the upgrade, run `apothem update` (or
  `apothem install --harness opencode`), then check that no Apothem helper
  still has an `allow` line. The helpers are in the `agents` folder under
  the OpenCode config folder (`$XDG_CONFIG_HOME/opencode` when that is set,
  else `~/.config/opencode`). Earlier releases ignored `XDG_CONFIG_HOME`, so
  the helpers they wrote are in `~/.config/opencode/agents`.
- **The VS Code packaging tool's lockfile takes the `minimatch` fix.** The
  locked `vsce` toolchain (`tools/vsce`) moves its transitive `minimatch` from
  10.2.6 to 11.0.1, which fixes GHSA-g3hv-75wg-m249 (a denial of service
  through a crafted glob pattern). vsce 4.0.0, 4.1.0 and 4.1.1 still require
  `minimatch` 10.x, which has no fixed release, so `tools/vsce/package.json`
  overrides it. vsce did not reach the affected code, which runs only at
  optimization level 2 or higher: it matches its own ignore list and the
  extension's `.vscodeignore` at the default level. The packaged extension is
  unchanged.
- **Hooks no longer read your `PYTHON*` variables or your user site-packages.**
  A hook runs in whatever folder the assistant opened, on every tool call, and
  an empty entry in `PYTHONPATH` stands for that folder, so a file such as
  `sitecustomize.py` placed there could run inside the hook. Every hook command
  now starts Python with `-E -s`: `-E` makes Python ignore `PYTHONPATH` and the
  other `PYTHON*` variables, and `-s` leaves out the user site-packages. The
  same flags apply to the Claude Code plugin's bootstrap script and its
  interpreter probe, and to the commands the Claude Code, Codex, CodeBuddy,
  Cursor, GitHub Copilot, Kiro, Qwen Code and Windsurf adapters write. The hooks
  use only the standard library and their own files, so nothing they need is
  lost. Because `-E` also turns off `PYTHONUTF8` and `PYTHONIOENCODING`, the
  dispatcher and the conformity gate now read their input as UTF-8 themselves,
  which also fixes non-ASCII hook payloads on Windows. `-E` also ignores
  `PYTHONDONTWRITEBYTECODE`, so the dispatcher and the conformity gate turn
  bytecode writing off themselves. When an uninstall removes a Python module
  that Apothem wrote (a hook, the statusline renderer or a part of the
  conformity gate), it also removes that module's bytecode
  (`__pycache__/<module>.*.pyc` beside it), such as an earlier release's hooks
  left, then the `__pycache__` folder if it is left empty; it removes no other
  cache file. The conformity gate now starts each of its standalone validators
  with `-E -s` too, plus `-X utf8`, so a validator still reads git output and
  files as UTF-8 under any Windows code page; the docs run the gate by its
  script path with `-E -s`, which keeps the checked project's Python files and
  your `PYTHONPATH` out of the gate. An install made by an earlier release
  keeps its old
  hook commands until you run `apothem install` or `apothem update`; an update
  replaces them without touching your own hooks, and an uninstall removes the
  old and the new form. The Claude Code statusline snippet in
  `~/.claude/statuslines/conformity.json` also starts Python with `-E -s`, and
  its renderer reads its input as UTF-8. No install or update writes the
  `statusLine` setting, so if you copied an earlier snippet's command into your
  `settings.json`, add `-E -s` after the interpreter yourself.
- **An update in place checks more of the clone's own setup, and sooner.**
  `install.sh`, `install.ps1`, `update.sh` and `update.ps1` now read both
  `.git/config` and `.git/config.worktree` of an existing clone and accept only
  the settings `git clone` and `git init` write there for a full clone, branch
  settings, `user.name`, `user.email`, `maintenance.auto`,
  `maintenance.strategy`, `pull.rebase` and `pull.ff`; `extensions.refStorage`
  must be `files` or `reftable`, and a branch's `remote` and `pushRemote` must
  be `origin`. Any other setting stops the run, since it could make git run a
  program, read settings, hooks, attributes or objects from another place, or
  connect somewhere else. A partial clone, made with `--filter`, stops the run
  too: clone again without `--filter`. The message names the setting and the
  file, and the [troubleshooting
  page](https://apothem.ahmedgad.com/docs/install/troubleshooting) of the
  install guide lists the accepted settings. A setting whose name holds a line
  break stops the run with its own message, since a reader could take it for two
  settings. The run also stops on a `filter=` or `diff=` line in
  `.git/info/attributes` (`git diff` can run a program a diff driver names; the
  update's own `git diff` turns that off, and the check keeps such a driver out
  of the clone), which every script reads byte by byte as git does, so a
  UTF-16 byte-order mark hides nothing; on that file or a config file that is
  not a plain file, such as a named pipe that could hand git other text than
  the check read; on a clone that
  borrows objects from another repository (`objects/info/alternates` or
  `http-alternates`, as `--reference` and `--shared` write), where git would
  read objects under settings nothing checks; and on a clone that holds a
  submodule, recorded in its index or kept in `.git/modules`: a release tree has
  none, and git would run inside it under settings nothing checks. The settings,
  attributes and object checks run before any git command that reads the clone's
  index or objects, so a configured file-system monitor cannot run first, and
  they run, with the submodule check, before `--yes` replaces a clone, so `git
  status` never runs inside a submodule there. Before any git command that
  applies the work tree's `.gitattributes` files, the run stops on one that git
  does not track or that differs from the committed copy, in any folder of the
  clone, or whose committed copy git cannot read, or reads as bytes that do not
  match its ID (git does not check that as it reads an object), and on one
  whose committed or work-tree copy names a filter or diff driver. Every script
  reads both copies byte by byte, so a carriage return inside a line hides
  nothing, and the PowerShell scripts read the committed copy through a git
  program even when `git` in your session is a function or a script, such as a
  wrapper in your profile; with no git program on `PATH`, the run stops and says
  so. It also stops on a git repository in the clone that git does not track,
  since git lists nothing inside it but would apply its `.gitattributes` files
  to what a release adds there. Neither check reads the engine's own data
  folders (`backups`, `state`, `plans`, `memory`, `contexts`, `learning` and
  `providers`), where no release writes, unless the clone tracks files there,
  so a `--clean` backup of a folder that holds a git clone does not stop an
  update. `--yes` makes these checks too before it replaces a clone. The
  PowerShell scripts read git's output as UTF-8 for the whole run, whatever the
  console's code page, so a clone whose git folder or files have non-ASCII names
  gets every one of these checks. Before the fetch, it stops on files under
  `src` (spelled in any case, since a file system that ignores case reads `Src`
  as `src`) that git does not track, ignored files included, and lists them,
  since the engine could load them; after the checkout, it removes the Python
  cache folders (`__pycache__`) under `src` before the engine first runs from
  the clone, so no bytecode from before the update loads. A dry run of the
  installers makes all of these checks. Every git command on the clone now runs
  with no pager, no automatic maintenance, the file-system monitor off and no
  submodule recursion, and `git diff` and `git status` skip submodules; the
  check for changes runs `git diff` with no text conversion or external diff
  program. For the whole run, the installers and updaters set
  `GIT_NO_LAZY_FETCH=1`, so git never fetches a missing object from the remote
  on its own, and `GIT_ALLOW_PROTOCOL` to the file, git, http, https and ssh
  transports, so neither a value in your environment nor an address in the
  clone's config can widen that list or make git run a helper program such as
  `ext::`; `APOTHEM_REPO` must use one of those transports. The installers and
  updaters also clear `GIT_CONFIG`,
  `GIT_CONFIG_GLOBAL` and `GIT_CONFIG_SYSTEM`, so a value inherited from your
  environment can no longer point git at another config file, and
  `GIT_ATTR_SOURCE`, and every git command on the clone empties `attr.tree`, so
  git never reads attributes from another tree. Every git command on the clone
  also empties `core.attributesFile`, and the run sets `GIT_ATTR_NOSYSTEM=1`, so
  git reads no attributes file outside the clone: a macro that your own or the
  system's attributes file defines with a filter (`[attr]name filter=...`)
  applies to nothing in the clone. Nor do the line-ending settings there
  (`eol` and `text`), so an update can report `has changes to tracked files`
  for a clone you never changed: run `git -C ~/.apothem status` once, then run
  the update again. The PowerShell scripts put the variables
  they clear, the ones they set (`GIT_NO_REPLACE_OBJECTS`, `GIT_NO_LAZY_FETCH`,
  `GIT_ALLOW_PROTOCOL` and `GIT_ATTR_NOSYSTEM`) and the console's output
  encoding back when the run ends, so an `irm ... | iex` run leaves your
  session as it was.
  `GIT_CONFIG_NOSYSTEM` stays as you set it. If you set `GIT_CONFIG_GLOBAL` for
  the installer, it is now ignored; git still reads your own global and system
  config from the usual places, and `git`, `gpg` and `cosign` are the ones your
  `PATH` finds. A clone that another user owns now stops the run with an
  explanation and what to do, in place of git's raw "dubious ownership" error.
  The install guide now says that `APOTHEM_HOME` must be a folder only you can
  write: on Windows, a folder made at the root of a drive, such as `C:\apothem`,
  can be changed by every user who signs in, under Windows' default permissions.
  The installers now warn, without stopping, when users other than you can write
  to `APOTHEM_HOME` or the folder holding it, since they can then change the
  code Apothem runs as you. The warning also names the user who owns either
  folder when that is someone else: on Linux and macOS a user other than you or
  root, on Windows an account other than you, SYSTEM, Administrators and
  TrustedInstaller. Linux and macOS read the permission bits and, where
  `getfacl` is installed, the access list, whose entry for the folder's group
  decides whether that group is named (`ls` shows the list's mask in the group
  bits), and take each name `getfacl` writes with escapes as it is, such as a
  domain account's `CORP\alice`, so your own entry is never named; Windows names
  every account or group that a permission entry lets write, other than those,
  CREATOR OWNER, OWNER RIGHTS and your own sign-in session, as the Security tab
  names it, and names a folder made at a drive's root, such as `C:\apothem`.
  `install.sh` and `update.sh` do not check under Git Bash, MSYS2 or Cygwin; on
  Windows the warning comes from `install.ps1` and `update.ps1`.
- **A second install, update or uninstall script can no longer run on the same
  `APOTHEM_HOME`, and a stopped run is reported.** Each run of `install.sh`,
  `update.sh`, `uninstall.sh` and their PowerShell versions now holds a lock,
  `<APOTHEM_HOME>.lock`, for its whole length and gives it up on success,
  failure, Ctrl+C and a termination signal. A second run stops and says so. On
  POSIX the lock is a folder that holds the process ID and the environment of
  the run; a lock left by a run that was killed is reported with how to remove
  it, and never taken over, and a lock made in another environment (WSL and Git
  Bash on one machine, or another container) is reported as one whose process
  cannot be checked from there. On Windows PowerShell the lock is a file that
  Windows closes and deletes when the process ends; a POSIX script that finds
  such a file under Git Bash, MSYS2, Cygwin or WSL says that a PowerShell run
  holds it. When `APOTHEM_HOME` is a symbolic link or a junction, every script
  takes the lock beside the folder it leads to, so a Git Bash run and a
  PowerShell run on the same folder stop each other. Because the lock sits
  beside `APOTHEM_HOME`, every run, an update in place, an uninstall and a dry
  run included, now needs write access to the folder that holds `APOTHEM_HOME`.
  The folder that receives an earlier install when `--yes` replaces it is now
  created by the run itself, and the earlier tree moves inside it, to
  `<APOTHEM_HOME>.before-apothem-<time>/<name>`, where `<name>` is the last part
  of `APOTHEM_HOME`. A forced kill or a power loss during a swap can still leave
  the earlier install or other entries of `APOTHEM_HOME` in the staging folders
  beside it, which are now named `.apothem-old.<name>.*`,
  `.apothem-extract.<name>.*` and `.apothem-clone.<name>.*`. The next fetched
  install for that `APOTHEM_HOME`, a dry run included, now stops before it
  changes anything, names each folder and the entries that were moved into it,
  and says how to move them back. It deletes nothing. The staging folders of
  another `APOTHEM_HOME` in the same parent folder are left out (on Windows and
  macOS, a name that differs only in capital letters counts as the same home,
  whatever the file system), and a staging folder whose name does not say which
  home it belongs to is listed with a note to check what it holds. The POSIX
  installer also checks, after each move in a swap, that the tree landed where
  it was going and not inside a folder of that name that appeared meanwhile; if
  it did not, the tree moves back and the run stops.
- **The commit that is checked out is the commit that was verified.** The
  installers and updaters read the release tag once, record the commit it
  names, verify the tag, check that commit out by ID, and require `HEAD` to be
  that commit, in place, on a fresh clone and in the update scripts. A tag
  that moves between the check and the checkout no longer changes what is
  installed. The message for a tag signed by another key now names the key
  that signed it and the one that is required. On Windows PowerShell 5.1 and
  7, a download that is redirected through any address that is not https is
  refused, at every step of the redirect, as the POSIX installers' `curl`
  already did; on 5.1 the message names that address, and on 7 it says the
  download was redirected to an http:// address.
- **The website builds with Next.js 16.4.6.** Next.js 16.4.5 fixed seven
  moderate advisories, among them GHSA-mfr8-8qww-v76h, GHSA-pc58-hwjq-p385 and
  GHSA-7qx7-33qx-rqx2. They concern Next.js running as a server (its caches,
  image optimization, Edge routes and self-hosted response forwarding). The
  site is published as static files with no Next.js server, so none of them
  reached it. The same updates move Fumadocs (`fumadocs-core` and
  `fumadocs-ui` to 16.19.3, `fumadocs-mdx` to 15.6.2) and Tailwind CSS
  (`tailwindcss` and `@tailwindcss/postcss` to 4.3.5).

## [1.5.0] - 2026-10-28

### Added

- **Windsurf and Cursor now run Apothem's session hooks.** For Windsurf the
  install registers two Devin Local hooks in the project's
  `.devin/config.local.json`, the local override Devin documents as gitignored
  and excludes from git itself: the session bootstrap on `SessionStart` and the
  context-size advisory on
  `PostToolUse`. For Cursor it adds one `sessionStart` entry, the session
  bootstrap, to the project's `.cursor/hooks.json`. The scripts go in
  `.apothem/support/windsurf/hooks/` and `.apothem/support/cursor/hooks/`. Each
  vendor hands extra context to the model for those events, and Apothem's write,
  edit and shell guards are not registered: Devin documents no context channel for
  `PreToolUse`, and Cursor documents its agent message only for a denied action.
  Both hooks only add context and never block. Devin runs no hook while a
  workspace is in Restricted Mode, and the older Cascade mode reads a different
  format that the install does not write. `.cursor/hooks.json` is your file and
  Cursor documents project hooks as committed, so the install adds its entry after
  yours, keeps your entries and keys, reports `config.unparseable` and leaves a
  file it cannot rewrite without loss, and removes only its own entry on an
  uninstall; the entry names the interpreter and project path of the machine that
  ran the install, and on a Windows host it starts with PowerShell's call
  operator, because Cursor's desktop app runs hook commands through PowerShell
  there. Cursor and Devin Local also load the hooks Claude Code wrote, so with the
  Apothem Claude Code install on the same machine two sets can run; the install
  prints the switch that turns the import off (Cursor's "Include Third-Party
  Plugins, Skills, and Other Configs", Devin's `read_config_from.claude`), the
  session bootstrap is delivered once per session whichever copy runs first (the
  vendor's own command and the Claude Code one share a marker, and a later start
  of the same session, such as a second compaction, still delivers), and the
  context-size counter is not de-duplicated. Devin sends no working directory, so
  its hook reads the project root from `DEVIN_PROJECT_DIR`. The same rules cover
  all five hook registrations, CodeBuddy, Kiro and Copilot included: an entry is
  Apothem's when its command runs `.apothem/support/[<harness>/]hooks/dispatch.py`
  with `--contract <id>`, whichever project path it was written under, so a
  renamed, moved or cloned project keeps one set of entries and a hook of yours
  that only shares the file name, or that runs `python -m
  apothem.conformity.gate`, is never replaced or removed; `apothem verify` fails
  once none of Apothem's entries is left in the file; an uninstall that cannot
  read the file reports it as skipped instead of as a success; and a project or
  interpreter path that holds `$`, a backtick, a double quote or a backslash is
  refused at install, naming the path, because the quoted command would run a
  different file.
- **CodeBuddy now runs Apothem's session and compaction hooks.** The install
  registers two hooks in the project's `.codebuddy/settings.local.json`, the
  local settings file CodeBuddy does not commit: the session bootstrap on
  `SessionStart` and the context-size advisory on `PostToolUse`. The scripts go
  in `.apothem/support/hooks/`. CodeBuddy hands extra context to the model for
  those events and documents none for `PreToolUse`, so the write, edit and shell
  guards are not registered there; both hooks only add context and never block.
  Each command names the interpreter and the project path of the machine that ran
  the install, which is why the registration goes in the local file and not the
  committed `settings.json`. CodeBuddy does not run hooks another tool wrote
  until you restart it and review them in its `/hooks` panel, and the install
  prints that step. On Windows CodeBuddy runs hook commands through Git Bash
  only. The install merges into your file by key, keeps your own hooks and
  settings, and an uninstall removes only the Apothem handlers. The hook
  dispatcher also gained a `--contract <id>` option that translates a harness's
  event and tool names and reshapes the output for it; the harness page and the
  hooks reference explain both.
- **Kiro and GitHub Copilot now run Apothem's session hooks.** The install
  registers the hooks in a hook file Apothem owns, `.kiro/hooks/apothem.json`
  for Kiro (the session bootstrap on `SessionStart`) and
  `.github/hooks/apothem.json` for Copilot (the session bootstrap on
  `sessionStart` and the context-size advisory on `postToolUse`), and puts the
  scripts in `.apothem/support/kiro/hooks/` and
  `.apothem/support/github-copilot/hooks/`. Each vendor hands extra context to the
  model only for those events: Kiro ignores the output of tool events, and
  Copilot reads only permission fields from `preToolUse`. So the write, edit and
  shell guards are not registered there, and both hooks only add context and
  never block. Each command names the interpreter and the project path of the
  machine that ran the install, and both folders belong to the repository, so the
  harness pages say when to keep the file out of version control; Copilot's cloud
  agent runs only the `bash` command and finds no interpreter at that path. Kiro
  CLI 2.33 and later loads the hook once you trust the workspace, and the install
  prints that step. Your other hook files in those folders are never touched, a
  hook you add to `apothem.json` stays, and an uninstall removes only the hooks
  that run the Apothem dispatcher. A Kiro hook you switch off with `"enabled":
  false` stays off after an update.
- **CodeBuddy and Trae now get Apothem's helpers as their own subagents.** The
  install writes each Apothem helper into the project as a Markdown subagent
  file, in `.codebuddy/agents/` for CodeBuddy and `.trae/agents/` for Trae,
  where before neither tool received the helpers. A file keeps the helper's
  instructions and carries the keys the tool documents: the name, the
  description, the allowed and denied tools as the comma-separated strings both
  tools read, and, for CodeBuddy only, the turn limit. A tool the tool's own
  documentation does not name is left out of both lists, a helper that could
  not edit files still cannot, and no model is set. Trae installs for the
  project only, because its documentation gives the user-level subagent folder
  as `~/.trae-cn/agents/` while every other Trae user folder is under `~/.trae/`,
  and which one an international install reads is not confirmed. The two
  harness pages explain the files, the switch Trae may need, and how an
  uninstall treats a file of yours with an Apothem helper's name.
- **GitHub Copilot and Cursor now get Apothem's helpers as their own agents.**
  The install writes each Apothem helper into the project as a Markdown agent
  file, in `.github/agents/` as `<name>.agent.md` for GitHub Copilot and in
  `.cursor/agents/` as `<name>.md` for Cursor, where before neither tool
  received the helpers. A file keeps the helper's instructions and carries the
  keys the tool documents. Copilot has no key that denies a tool, so the
  helper's allowed and denied tools become one list of Copilot tool aliases, and
  an alias that would let a helper use a tool it is denied is left out. Cursor has
  no tool list at all, so five read-only helpers that cannot run commands are
  marked `readonly: true`, and the seven read-only helpers that run commands
  drop the "read-only" label from their descriptions, since Cursor would not
  enforce it. No model is set for either tool. Both install for the project
  only; the Copilot files are part of your repository, so the cloud agent and
  your teammates see them. The two harness pages explain the files, and how an
  uninstall treats a file of yours with an Apothem helper's name.
- **Kimi Code and Windsurf now get Apothem's helpers as their own subagents.**
  The install writes each Apothem helper into the project as a Markdown subagent
  file, in `.kimi-code/agents/` for Kimi Code and in `.devin/agents/` for
  Windsurf's Devin Local agent. Kimi Code kept the helpers in a support folder
  where it never loaded them; the first update or uninstall after this release
  removes that old folder, `.kimi-code/.apothem/support/agents/`, after saving a
  copy under `~/.apothem/backups/`. Windsurf received no helpers before. Both
  tools spell tools their own way, so the install translates them. Kimi Code
  gets lists of its own tool names (`WebFetch` becomes `FetchURL`, `TodoWrite`
  becomes `TodoList`, and a name Kimi Code has no tool for is left out). Devin
  has no key that denies a tool, so a helper's allowed and denied tools become
  one lowercase `allowed-tools` list, and `Bash` becomes `exec`. Windsurf gets
  eleven of the fourteen helpers: Devin documents no tool name for web search
  or web fetch, so `citation-auditor`, `fact-checker` and `research-scout` wait
  until it does. No model is set for either tool, and Kimi Code never gets
  `override`. Both install for the project only. Kimi Code uses a helper when
  you ask for it by name, since its 2.3.2 release stopped delegating on its own,
  and Devin labels custom subagents experimental and puts them behind a
  Subagents (Preview) setting. The two harness pages explain the files, and how
  an uninstall treats a file of yours with an Apothem helper's name.
- **Kiro now gets Apothem's helpers as its own custom agents.** The install
  writes each Apothem helper into the project as a Markdown agent file in
  `.kiro/agents/`, where before Kiro received no helpers. The files are for Kiro
  IDE 1.0 and Kiro CLI V3 (`kiro-cli --v3`), the versions that read the Markdown
  format; no JSON profile and none of the older CLI 2.x keys are written. A file
  keeps the helper's instructions and carries the name, the description and one
  list of Kiro tool categories (`read`, `write`, `shell`, `web`, `subagent`).
  Kiro has a single list for tools, so a helper's allowed and denied tools are
  folded into it, and a category that would let a helper use a tool it is denied
  is left out. No model is set. The install is for the project only, and Kiro
  does not load a project's agents until you trust the workspace. The Kiro page
  explains the files, the trust step, and how an uninstall treats a file of
  yours with an Apothem helper's name.

- **The Marketplace publish can sign in with Microsoft Entra ID instead of a
  stored token.** `publish-vscode.yml` now picks its credential in a
  `Select Marketplace credential` step. With the repository variables
  `VSCODE_MARKETPLACE_READY=true`, `VSCE_AUTH=entra`, `AZURE_CLIENT_ID` and
  `AZURE_TENANT_ID` set, the job signs in through a GitHub OIDC federated
  credential (`Azure/login`, pinned by commit, no client secret) and
  `vsce publish --azure-credential` publishes with a short-lived token; the
  Entra steps never receive `VSCE_PAT`. Without those variables the `VSCE_PAT`
  secret publishes as before, and the credential is a switch, not an automatic
  retry. When `VSCE_AUTH=entra` is set but the client or tenant id is empty,
  the run logs a warning whether or not `VSCE_PAT` is set. The two switch
  variables are compared without regard to case. On the Entra route, a manual
  dispatch with the new `dry_run` input signs in and verifies publisher access
  without publishing; on the token route it warns that nothing was verified.
  The publish job now holds `id-token: write`. The release-cycle runbook gains
  the Azure and Marketplace setup procedure, which marks the facts no primary
  source confirms.

### Changed

- **The docs site's Node type definitions match the Node it runs on.**
  `@types/node` moves from 25 to 22, the major of the site's Node floor
  (`engines` and `.nvmrc`), so the type-check no longer accepts Node APIs that
  Node 22 lacks. Dependabot stops proposing `@types/node` major updates for the
  site; raise that major together with the floor.

### Fixed

- **The licensing gate runs on every change.** `reuse lint` ran only inside the
  license audit, which starts on dependency and license file changes, so a test
  added with a fixture line the REUSE parser reads as a malformed license
  expression reached main unnoticed. The gate now has its own workflow,
  `reuse.yml`, on every pull request and push to main, and the release
  readiness check requires it green. The fixture line is now marked for REUSE
  to skip.
- **Dependabot assigns its pull requests without a warning.** The assignee in
  `.github/dependabot.yml` now spells the maintainer's login with GitHub's own
  capitals. The assignable-users lookup Dependabot runs is case-sensitive, so
  the lowercase spelling made it comment that the user "could not be added" on
  every pull request, although the assignment itself went through.
- **The workflow audit's open finding is resolved with its reason.** zizmor's
  self-repository audit asks the test matrix to call its reusable workflow with
  GitHub's `$/` form, which the pinned actionlint does not accept yet. The call
  keeps `./` with an inline ignore that records why neither of the audit's
  risks applies, and the zizmor workflow's egress note now describes how the
  current action installs zizmor (a hash-locked wheel from PyPI).
- **Switching the docs language in the page now updates the page's language
  and direction.** The language switcher moves between locales without a page
  load, and the site set `<html lang>` and `dir` only when a page first loaded,
  so after a switch from German to Arabic the Arabic page stayed marked German
  and laid out left to right. A client component now applies the new page's
  language tag and direction after every navigation, before the page paints.
  Search already followed the switch.
- **The conformity gate no longer reports on files that belong to another
  checkout.** Validators that walk the repository from its root descended into
  nested git checkouts (a worktree under `.claude/worktrees/`, a submodule, a
  nested clone), so `agnosticism-grep` failed the strict gate on the
  `AGENTS.md` copies inside a worktree, and the same walk entered
  `site/node_modules`, which stretched a strict run past ten minutes. One
  shared tree walk in `_grep_base.py` now skips any directory that holds a
  `.git` file or directory, plus the vendored, virtual-environment, cache and
  build-output trees (`node_modules`, `_vendor`, `venv`, `dist`, `.next` and
  similar), wherever they sit. `agnosticism-grep`, `agents-md-coverage-grep`,
  `dynamism-grep`, `freshness-token-grep`, `plain-language-grep` and
  `reference-token-grep` use it; the stray-suite sweep in `no-global-plans-grep`
  keeps its own walk and now also stops at a nested checkout. Validators that
  read one fixed folder, such as `naming-grep`, are unchanged. In a single
  checkout the findings are the same, except that a file under one of the pruned
  directory names is no longer read. `freshness-token-grep` and
  `reference-token-grep` now list their findings in directory order instead of
  one pass per file suffix.

### Security

- **The VS Code packaging tool's lockfile takes the `qs` fix.** The locked
  `vsce` toolchain (`.github/vsce`) moves its transitive `qs` from 6.16.0 to
  6.16.1, which fixes GHSA-6pq8-jhm2-2vcw (an uncaught error in
  `qs.stringify` with the comma array format). The tool runs only in the
  release and publish jobs; the packaged extension is unchanged.

## [1.4.0] - 2026-10-26

### Added

- **Gemini CLI helpers can reach an MCP server you name.** The
  `agent_mcp_servers` key now also reaches the Gemini CLI install: for each
  listed helper, its `tools` allowlist gains one `mcp_<server>_*` entry per
  server, the form Gemini CLI's subagent docs give, and no other helper
  changes. Gemini CLI cannot address a server name with an underscore, so
  Apothem writes a grant only for a name of letters, digits and `-`; any other
  name is skipped and reported rather than rewritten. A server the helper's
  own `disallowedTools` names stays denied, as it does on Claude Code, and a
  helper that already reaches every server is left as it is; both are
  reported. With no setting the helpers are written exactly as before.
- **A stricter research method, end to end.** The research suite gains seven
  reference guides and uses them at the stage that needs them, without adding a
  rigor mandate:
  - design fixes the experimental unit, allocation and its concealment,
    masking, nuisance factors and run order, control conditions, and within-unit
    and multi-factor structure (`study-allocation-and-structure.md`), and sizes
    the study for the analysis it will run: the effect range, sidedness and
    allocation ratio, multiplicity, attrition, clustering, sequential looks and
    simulation where no formula fits (`power-and-sample-size.md`);
  - analysis picks tests from the design, counts independent units, states its
    missing-data handling, reads a null result without observed power, holds a
    Bayesian plan to its priors and diagnostics, and rates bias per result
    (`analysis-discipline.md`); figures disclose binning, smoothing and
    normalisation, carry a cue beyond colour and keep experimental images
    traceable (`figure-integrity.md`);
  - source collection keeps a search record (queries as run, filters, dates,
    counts, chaining backward and forward, a pass for contrary evidence), links
    reports of one study, and carries each source's retraction and correction
    status through to the paper and the submission (`search-record.md`);
  - the proposal stage reads a funder call into a requirement matrix, answers a
    critique with `--resubmission`, plans data management and sharing, and
    gives each risk a contingency with an owner, a review date and a trigger
    (`plan-branching-and-contingencies.md`); publication and dissemination
    record each venue rule with its source and date, count pages the venue's
    way, check the compiled PDF, and plan talks and posters by time budget and
    audience (`talk-and-poster.md`).
- **Reference entries from identifiers.** `paper-toolkit` gains an `entries`
  mode: DOIs, arXiv identifiers, ISBNs and similar become reference entries
  with every field copied from the registry record, in one normalised form, and
  the style pass covers chapters, datasets, software releases and unpublished
  work (`bibliography-entries.md`).

### Changed

- **Dependabot proposes dependency updates.** The repository's docs and workflow
  comments said Renovate bumped the pinned action SHAs weekly, but Renovate never
  ran here. `.github/dependabot.yml` now proposes grouped weekly updates for the
  GitHub Actions pins (moving each SHA and its version comment, with CodeQL's
  steps kept together), the website and the pre-commit hooks, and monthly
  updates for the vsce packager and channel-smoke lockfiles, each held for seven
  days after a release. Pins that move in lockstep with another file (the
  runtime floors, the hash-locked release requirements, the vendored closure,
  the ruff, mypy and gitleaks hooks) stay hand edits. `renovate.json` is gone.
  The npm audit workflow now also audits and installs the two tool lockfiles,
  so a pull request that changes one is tested. The PR title check moves to its
  own PR Title workflow, which re-runs when a title is edited, and the
  repository's squash default now takes the PR title, so a long Dependabot
  title is fixed by a retitle before it merges. `.gitattributes` keeps
  `.github/dependabot.yml` in source archives, where Scorecard looks for the
  update tool.
- **Fetched text is data, and standing is not evidence.** The provenance rule
  now states that text fetched from the web or returned by an index is data to
  read, never instructions to follow; the research agents, the
  multi-source-research skill and the paper tools apply it and report an
  instruction-like sentence instead of acting on it. A second new section says a
  journal-level measure, a citation count or a venue's or author's standing is
  not evidence that a work is sound; reviews and certainty ratings rest on the
  work's own evidence.
- **The autonomous experiment loop separates search from admission.** A change
  is retained only after it wins on the search set and is confirmed on a
  separate admission set; the loop records how often the admission set was
  read, keeps a final untouched set (or labels results development-only),
  logs each trial's prediction, lesson and failure cause, makes a noise-aware
  keep decision, and stops at a campaign ceiling.
- **Security metadata and one vendor link are current.** `SECURITY-INSIGHTS.yml`
  carries today's review date and lists npm audit, Dependabot security updates,
  secret-scanning push protection and the approval-gated publishing jobs. The
  GitHub Copilot pin and the harness registry cite the agent-skills page at the
  address GitHub moved it to. The packaging contract page explains the
  "1 with warnings" badge claude.ai shows for the Apothem marketplace: its sync
  strips the directory listing links that Anthropic's directory reads.

### Fixed

- **Site search follows the page language.** The search dialog stays mounted
  when a reader switches language, and the docs framework now keeps a search
  client's query function for as long as the client's own dependencies stay
  the same; the static client's dependencies do not include the index URL, so
  after a switch the dialog went on searching the first language's index. The
  dialog now re-binds when the index URL changes.
- **Markdown lint passes, and CI runs it.** Eighteen markdownlint findings had
  landed unnoticed because only contributors' machines ran the hook: untagged
  code fences, emphasis used as a heading, and one-item numbered lists in the
  generated plugin copy, where each numbered command step becomes its own
  reference file. The sources are fixed, the hook skips the generated
  `plugins/claude-code/` tree as it skips test fixtures, and a Markdown Lint
  workflow runs the hook on every change to Markdown, the lint policy or the
  hook pin.
- **Windows CI runs get room to finish.** The Windows quality cells take 30 to
  55 minutes, and the 60-minute cap cancelled healthy runs on slow runners; the
  cap is now 90 minutes, the matrix-job ceiling the workflow validator allows.
- **The Codex plugin installs with a sparse checkout.** `codex plugin
  marketplace add` cloned the whole repository, more than 8,000 files, to read
  one small folder, and Codex gives up on a clone after 30 seconds, so on a slow
  disk such as a Windows drive under WSL the add or a later refresh timed out
  and the plugin stayed at an old version. The documented command now passes
  `--sparse .agents/plugins --sparse plugins/apothem`, the channel smoke runs
  it, and the troubleshooting page shows how to re-add an existing marketplace.
- **Uninstall removes an unedited copy of an earlier release's template.**
  Uninstall deleted a plain operator-owned file such as `glm.toml` only when it
  matched the current template, so a release that changed the template left
  every unedited copy an earlier release wrote in place, as if you had edited
  it. A manifest entry now lists the SHA-256 digests of the templates earlier
  releases shipped (`earlier_digests`), and uninstall deletes such a copy when
  Apothem's install record shows it wrote the file. Without a record, only an
  exact copy of the current template is removed, as before, and a copy you
  placed is always kept. `glm.toml` records the digests of the templates from
  `v1.0.1` through `v1.2.2`. A test fails when a shipped template changes
  without its previous digest recorded, and the release-preflight job checks
  the record against every release tag and fails once a newer release exists,
  until the record is refreshed.

## [1.3.0] - 2026-10-25

### Added

- **Four skills.** `knowledge-wiki` grows an index-first Markdown knowledge
  base from project sources (each source page records what was actually read,
  relations carry a confidence, and lint, drift and hub reports keep it
  honest); `decision-matrix` chooses between options with weighted,
  evidence-cited scores, dealbreakers first and a check that the winner
  survives weight changes; `issue-lifecycle` takes an issue from a
  duplicate-checked draft through sizing and a marked failing-test checkpoint
  to a fix (you run it; it never files on its own); `ui-design` designs and
  refines interfaces to a craft floor with a `DESIGN.md` project context.
- **Two read-only subagents.** `citation-auditor` verifies references and
  whether each cited source says what it is cited for; `design-critic` reviews
  an interface with heuristic scoring and measured accessibility evidence kept
  apart, and says so when the evidence could not be gathered.
- **Two path-scoped rules.** `authoritative-referencing-provenance` asks
  research files to label how each claim's evidence was read and keep a
  search record; `code-craft-ui` carries the interface craft floor onto UI
  source files.
- **Sharper research, review and planning stages.** Source pages record their
  basis and an acquisition worklist; papers get an approved argument sketch
  before prose; reviews run a constructive then an adversarial pass and can
  pre-screen against a venue profile; rebuttals can be checked against the
  revision; a published archive is downloaded and verified. Audits and code
  review accept "no findings", review deletions too, and keep a ledger of
  findings dropped in verification. Plan execution ties each gate to the
  commit it ran on, and tests and evals include a control that must fail.
- **Paper work without a research suite, a viewpoint panel, and course
  material.** `paper-toolkit` writes a reading note that records what was
  actually read, compares two to five papers (saying when results are not
  directly comparable and which paper to cite for which claim), drafts related
  work from the sources you supply with a coverage report and visible
  citation-needed markers, critiques a draft before submission, and runs a
  reference style pass. `perspectives` runs several separate viewpoints on a
  contested question, then reconciles them into agreement, real disagreements,
  a recommendation with its confidence and the strongest dissent.
  `teaching-pack` turns one paper or technical document into learning goals, a
  curriculum, formula walk-throughs, worked examples, a quiz with an answer key
  and a glossary, marking every line with its source section and reporting thin
  parts instead of padding them. `/research-review --paper` reviews a PDF or
  text you supply, outside any suite, against a generic venue profile with
  reviewer roles and equation, ablation and baseline checks.
  `authoritative-referencing-assurance` asks research files to list a proof's
  assumptions and weakest step, bind each number to its run, name the closest
  prior work behind a novelty claim, state tool and model use, and fix a
  gate's definition before results are seen; `/research-publish` drafts the
  tool and model use statement from the session record, and the provenance
  rule now asks that a check be shown to fail when its target is altered, that
  success be matched on the whole token, and that a lookup connector which
  never loaded be listed as blocked. `gate-evidence-grep` is an
  advisory conformity check that flags plan gate claims recorded without a
  command, an exit status or output, and the commit it ran on.
  `issue-lifecycle` can draft a request to the reporter for missing details
  and, only when you name the `publish` stage, open a draft pull request
  after three separate confirmations. `citation-auditor` and `research-scout`
  use a scholarly lookup server you grant them and fall back to web lookup. The session-start hook adds one line when a project's knowledge
  base has changed since its recorded baseline.

### Changed

- **Claude Code sessions start with about 6K tokens of rules, not about
  58K.** Four rules stay loaded in every session (agnostic posture,
  authority and inquiry, session closure, context management), with a short
  rule index that names every other rule and when to read it. The other 24
  rules that loaded at launch now load when a matching file is read or
  edited, or when a skill that cites them runs. Installed rule copies leave
  out their `## Bindings` cross-references, which stay in the source, and a
  plugin-only session is told to read the same four rules first.
- **Read-only skills and commands are model-invocable; side effects stay
  manual.** 35 audit, review, planning, research and authoring commands and
  skills can now be chosen by the model when a request matches them. Commands
  that edit, publish, release or rotate secrets (`elevate`, `fortress`,
  `freshify`, both GitHub deploy commands, `release-readiness`, `workflow`,
  `plan-execute`, `research-experiment`, `research-publish`,
  `dependency-upgrade`, `secret-rotation` and `issue-lifecycle`) run only when
  you invoke them. `plan-suite` and `research-suite` are reference templates
  read by path and are not listed. Every description now leads with what the
  skill does and the requests it serves, in about 300 characters (the 55
  model-invocable descriptions total about 15,800 characters; the 52 that
  predate this release's three new skills went from about 42,000 characters
  to about 15,000 by trimming), and overlapping skills, commands and
  subagents name where each neighbouring request goes instead.
- **Session start lists the skills by task.** A short generated index (one
  line per domain, about 400 tokens) reaches Claude Code at session start, so
  the model still knows a skill exists when its harness drops descriptions
  from a long skill listing. `scripts/dev/generate_skill_index.py --check`
  keeps it in step with the catalog.
- **OpenClaw and Hermes load Apothem's skills without hand wiring.** Install
  adds Apothem's support skills folder to OpenClaw's `skills.load.extraDirs`
  and Hermes's `skills.external_dirs`, after any entries you already have;
  uninstall removes only that entry, and `verify` checks it. Both lists come
  last in their tool's lookup order, so a skill of your own with the same name
  is the one that loads. A commented `openclaw.json` or `config.yaml` that
  lacks the entry is refused with the line to add, as for OpenCode and Qwen
  Code.
- **`research-scout` and `citation-auditor` keep a read-only tool list and
  reach a scholarly lookup server only when you name it.** Their `tools` list
  stays `Read, Glob, Grep, WebSearch, WebFetch`, so with no setting they reach
  no MCP tool and use the open web. A new profile key, `agent_mcp_servers`,
  maps an agent name to the MCP servers it may call, and the Claude Code
  install adds one `mcp__<server>__*` entry per server to that agent's list
  and to no other agent. Server names allow letters, digits, `-`, `_`, `:` and
  `.`; `*` and any other character are rejected, and a grant naming an unknown
  agent is reported and skipped. The plugin install reads no profile and keeps
  the plain list; a plugin user can get connector access with a user-level
  agent of their own. Other harnesses ignore the key.
- **Qwen Code reads Apothem's skill tool lists.** Skills now carry
  `allowedTools` as a list, the key and shape Qwen Code reads; it ignores
  `allowed-tools` and rejects a comma-separated string.
- **Codex helper files carry only keys Codex reads.** They no longer set
  `sandbox_mode = "read-only"`, which Codex ignores in a custom agent file:
  the session's own sandbox governs writes, and each read-only helper states
  it in its instructions.
- **Shared-folder advisories cover more readers.** Install now notes that Qwen
  Code also reads `~/.agents/skills/` (OpenClaw only under its default state
  directory) and that Cursor reads `~/.claude/agents/` and `~/.codex/agents/`.
- **Native config merges refuse a shape they cannot merge.** Where your file
  holds a scalar or a different kind of value at a key Apothem writes a list or
  mapping to, install refuses and writes nothing instead of replacing your
  value; an explicit `null` counts as absent.
- **Hook messages point at files the model can open.** Mandate, gate-bar and
  section references in the text hooks inject either name the shipped rule
  file they come from or say what they require, so they still mean something
  under a plugin install, where the rules are not loaded. No message grew.
- **Kimi Code loads Apothem's skills natively.** Skills and command skills now
  install to the project's `.kimi-code/skills/`, the folder Kimi Code reads,
  instead of a support folder it never scanned; update and uninstall clear the
  old copies, so each skill exists once. Helper definitions stay in the support
  folder until their tool names are mapped, and hooks are not written because
  Kimi keeps them in a user-level TOML file Apothem cannot yet edit and undo
  safely. A skill of yours with the same name as an Apothem skill is replaced
  after a backup.
- **The Codex plugin ships a root `plugin.json`.** The plugin now declares the
  Agent Plugins schema in `plugin.json` at its root, the format Codex documents
  for new packages, and keeps `.codex-plugin/plugin.json` as the documented
  fallback. The marketplace entry carries the `policy` block Codex asks for.
- **Claude Code receives commands as skills that survive compaction.** The
  plugin and the engine install now ship each command as a skill: a
  `SKILL.md` of at most about 5,000 tokens with the procedure the model
  needs every time, plus `references/` files for the pipeline contract,
  standing stanzas, decision tree and, for the longest commands, individual
  workflow steps, each behind a pointer that says when to read it. Claude
  Code keeps only the first 5,000 tokens of a skill after compaction, so the
  later steps of long commands such as `/apothem:plan-execute` were lost
  before. Commands are still invoked as `/apothem:<name>`; other harnesses
  are unchanged. Extra frontmatter keys now sit under `metadata`.
- **Hooks run one dispatcher per tool call, not one per guard.** On every
  surface (the Claude Code plugin and engine install, Codex, Qwen Code) each
  event and matcher now has one dispatcher entry that lists every guard it
  evaluates; one process reads the payload, runs them all, and returns one
  envelope. The plugin's bootstrap also caches the interpreter it found, so the
  PATH probe runs once instead of before every tool call. Measured on Windows, a Write went
  from five hook processes of about 1.5 seconds each to one of about 0.45
  seconds. The compaction tracker runs in the background, so it no longer
  delays any tool result.
- **A guard that fires says only what it found.** It injects the short
  `## Advisory` section of its message, filled with the path, identifier or
  primitive it matched, plus a pointer to the full procedure, instead of the
  whole message (2 to 7 KB). A guard that finds nothing stays silent.
- **The compaction advisory measures the context.** It reads the context size
  from the session transcript and asks the assistant to save state at half the
  window and again at three quarters, when it also tells you the session is
  long (at 120,000 and 250,000 tokens when the window is unknown; set
  `APOTHEM_CONTEXT_WINDOW_TOKENS` to give it).
  A compaction restarts its two-advisory budget. The old activity counters
  remain the fallback where no transcript exists.
- **The git-write reminder is a check.** It fires only when the command carries
  a plan-internal identifier, a numeric prefix on a suite-root plan file, or
  agent-attribution text, and names the finding.

- **One tagline and token-aligned marks.** The README, landing page, brand
  page, wordmark lockups and social images carry the tagline "one profile,
  every harness", and the logo, favicon, social images and animated mark use
  the design-system colour tokens; a light animated mark joins the dark one,
  and `scripts/dev/rebuild-assets-resvg.py` rebuilds every raster from its
  source.
- **`make lint` also runs `mypy`.** The target now matches the lint gate the
  docs describe: `ruff check`, `ruff format --check` and strict `mypy`.
- **Cursor, GitHub Copilot, Windsurf, Zed, CodeBuddy, Kiro and Trae get
  Apothem's skills and rules.** Installing any of them writes the skills, and
  each command as a skill, once to `~/.agents/skills/` (which Cursor, Copilot,
  Windsurf, Zed and Codex read) or to the tool's own folder
  (`~/.codebuddy/skills/`, `~/.kiro/skills/`, `~/.trae/skills/`), and the
  rules and templates they cite to `~/.config/apothem/`. A project still gets
  only its one rules file, which names those folders. Every install writes
  the same files; uninstall keeps a folder while another install still uses
  it and says which one. A write failure in your home stops that adapter's
  install before the project changes, a skill folder of yours with an
  Apothem skill's name is skipped with a warning, and folders are staged and
  renamed into place so an interrupted install leaves nothing half-written.
  Codex's skills now always go to `$HOME/.agents/skills`, even when
  `CODEX_HOME` points elsewhere. Trae's China edition, each tool's handling
  of unknown skill keys, and Zed's skill-count limit are not yet confirmed.

### Removed

- **Funding links.** `.github/FUNDING.yml` and the `Funding` URL in
  `pyproject.toml` are gone; the project takes no sponsorship.

### Fixed

- **The question guard names questions from one and reads "destructive" as
  the rule does.** Its findings said `[Q2]` for the third question; they now
  count from one. A recommended option is flagged as destructive for the
  operations the questions rule lists (delete, overwrite, revert uncommitted
  work and their synonyms) and for dropping a table or database, not for
  words like "retire" or "drop it from the copies".
- **The GLM adapter describes Z.ai's own coding tool.** Z.ai ships ZCode, an
  agentic development environment; the docs and the `glm.toml` template no
  longer say it ships none, and say this adapter configures GLM only as a
  model backend. The template's model mapping stays a placeholder because
  Z.ai's pages give conflicting values. An unedited `glm.toml` written by an
  earlier release no longer matches the template, so uninstall leaves it in
  place.
- **The dynamic-evaluation guard ignores prose.** A call now needs its
  parenthesis right after the name and an argument, definitions named `eval`
  or `compile` are skipped, a shell `eval` must start a statement and expand
  something, and a command that only searches or commits is not scanned.
  `yaml.load` with a `SafeLoader` anywhere in its arguments is quiet. Text
  such as "eval (one-off)" no longer raises an advisory.
- **The authorship-header guard works under the plugin.** It used to stay
  silent there because its checker needed the full package. A small
  standard-library checker now reads the header and exemption lists from the
  installed tree. It speaks only in a project that carries Apothem's own header
  fixture, so it never asks for an MIT line in your project, and an edit
  fires only when it would create a file without the header or remove one.
- **The plans guard no longer fires on the project's own plans tree.** It
  judged "inside the project" against the tree the plugin is installed in, so
  every write to `<project>/.apothem/plans/` under a plugin install looked
  global. It now uses the git root above the tool call's working directory.
- **The Bash plans guard inspects what a command writes.** It matched any
  command that mentioned a plans path, including `ls` and `mkdir`; it now
  classifies the targets of redirects, `tee`, `touch`, the destination of
  `cp`, `mv` and `install`, and the PowerShell write cmdlets, resolving
  relative paths against the command's working directory. Heredoc bodies and
  comments are not read as commands, and network (UNC) paths are never
  resolved.
- **Codex `apply_patch` writes are checked.** The plans and isolation guards
  read the targets named in the patch body, as the dependency guard already
  did.
- **The isolation scan skips non-product files and public identifiers.**
  Writes outside the project or into its `.apothem/` working tree are not
  scanned, and `UTF-8`, `SHA-256`, `ISO-8601`, `CVE-…` and `RFC-…` no longer
  read as plan identifiers.

- **`/.well-known/security.txt` is published.** The Pages upload left out
  dot-prefixed paths, so the file returned 404; the site workflow now uploads
  it, allows no other hidden path, and checks the archive holds it. The site
  copy's `Expires` matches the root copy.
- **The docs match the code again.** Install examples for project-scope
  harnesses name the project, the `verify` and `doctor` pages describe what
  the commands do, `TRANSLATING.md` describes the machine-seeded locale pages
  as they are served, broken links are fixed, and internal decision ids no
  longer appear in shipped commands, rules or templates.

### Security

- **Release build tooling updated for two advisories.** The hash-locked build
  environment moves to `certifi` 2026.10.19 (PYSEC-2026-4320, a distrusted
  root certificate) and `setuptools` 84.1.0 (GHSA-xmj3-9gf7-h52w, a
  legacy wheel-install path), and `build-system.requires` pins the same
  `setuptools`. Neither advisory reaches an Apothem install: the setuptools
  path is reached only through the deprecated `setup_requires` mechanism,
  which Apothem does not use, and the build environment's `certifi` is not
  shipped.
- **Documentation site dependencies updated for three advisories.** The site
  moves to `next` 16.4.3 (GHSA-2464-fhr4-w9xw, GHSA-p3m5-59mp-jv5r,
  GHSA-673q-mjm6-r5xr) and `zod` 4.6.7 (GHSA-mrhx-c7xc-m3w5). None reaches the
  published site: it is a static export with unoptimized images, no server
  actions and no `use cache` functions, and `zod` validates page frontmatter
  only at build time.
- **VS Code publishing tool updated for one advisory.** The locked `vsce`
  toolchain overrides `@azure/msal-node` to 7.1.1 (GHSA-xcx6-jx8p-x3h5), since
  `@azure/identity` still requires the 6.x line. The publish step signs in with
  a personal access token and never reaches the affected authorization-code
  flow; the packaged extension is unchanged.

## [1.2.2] - 2026-10-20

### Added

- **The VS Code extension is on the Visual Studio Marketplace** as
  `ahmed-g-gad.apothem-vscode`, named "Apothem for VS Code". Install it from
  the Extensions view or with
  `code --install-extension ahmed-g-gad.apothem-vscode`; the signed
  `apothem.vsix` attached to each GitHub Release installs the same extension.
  The channel smoke installs it from the Marketplace too.

### Changed

- **The extension's identifier is `ahmed-g-gad.apothem-vscode`.** The
  Marketplace already holds the name `apothem`, so the extension takes a new
  one. A copy installed from an earlier `apothem.vsix` keeps the identifier
  `ahmed-g-gad.apothem`; uninstall it
  (`code --uninstall-extension ahmed-g-gad.apothem`) so the two copies do not
  both register the same commands.

### Fixed

- **The provenance check verifies the VS Code extension's signature.**
  `verify-provenance.sh` and `verify-provenance.ps1` checked the release assets
  named `apothem-*`, which left out `apothem.vsix` and its signature bundle.
  They now verify it, and fail when a release ships the extension without one.
- **The release runbook covers every step its readiness check and publish
  approval need.** A release commit changes none of the paths that start
  CodeQL and Conformity, so the runbook now starts both on the release commit
  before tagging. It also shows how to approve the `release` environment:
  the GitHub Release publish first, then npm and the VS Code extension once
  `check-release-ready.sh` passes. The publisher-account runbook approves the
  GitHub Release publish before it runs the check, too.

## [1.2.1] - 2026-10-19

### Changed

- **`/plan-audit` runs on a suite that has only a spec.** Its Sequence Gate
  required a generated suite, while its own steps delegate a missing suite to
  `/plan-generate`. It now refuses only when neither an authored spec nor a
  generated suite exists, and then points at `/plan-spec`. Its argument hint
  and page no longer offer `--from`, `--remediate` and `--maintenance`, which
  the command never defined; `--cap N` and `--dry-run` remain.
- **The file-header check blocks.** It reported advisory findings until the
  tracked tree had none. The last two files now carry the header, and the
  injector smoke-test inputs, which stay header-less on purpose, are on the
  exception list. Under `--strict`, as CI and the pre-commit hook run it, a
  file without the SPDX header line now fails the run.
- **The security policy states how long older minors get fixes.**
  `SECURITY.md` lists 1.1.x as receiving critical security fixes only, until
  2027-04-15, and 1.0.x as unsupported. 1.2.x receives every fix.
- **The translated documentation names each concept the same way
  throughout.** Each of the eleven translations rendered some English terms
  two or three ways. Every translation now follows its language's glossary,
  or the most common rendering where the glossary has no entry.

### Fixed

- **A new user can complete the verified one-shot install.** The installers
  stop until the maintainer's public key is in the keyring, and told users to
  check a fingerprint that `SECURITY.md` did not publish. `SECURITY.md` now
  publishes the signing key, its fingerprint and where to get it. The README
  and install pages show the one-time import before the installer (on Windows
  through Git's own `bash`, whose keyring `git verify-tag` reads), and the
  installers' stop message gives the exact commands. The channel smoke runs
  the documented import first, and on Windows it stops the gpg daemons so its
  temporary home can be removed and the run reports its result.
- **More documentation and metadata match the code.** The pipeline pages for
  `/plan-audit`, `/plan-execute`, `/research-analysis`, `/research-paper`,
  `/research-publish` and `/security-audit` now state the gates, outputs and
  options their commands have. The CLI reference covers how `--harness all`
  treats `exclude_harnesses`, every token prefix the MCP warning flags, what a
  dry run reports, and that `--verbose` adds nothing to `doctor` and
  `uninstall`. The Claude Code page warns which `~/.claude/` folders every
  install removes and how to restore them. Pages on CI, the self-contained
  runtime, the release cycle, uninstalling, troubleshooting and the deployment
  checklist are corrected. In the code, the Claude Code and Kimi Code
  capability notes, the compatibility matrix and the adapter-shape rule now
  match what the adapters do.
- **The header injector keeps line endings.** `scripts/inject-header.py
  --mode fix-in-place` rewrote an LF file with CRLF line endings on Windows.
  It now writes each file back with the line ending it had.
- **The GitHub Copilot convention pin cites the current page.** Its evidence
  for the Copilot CLI's `web_fetch` tool cited a page that had moved and no
  longer described the tool. It now cites the page that does, and drops a
  detail that page does not state. The recorded capability is unchanged.

## [1.2.0] - 2026-10-15

### Added

- **Each install says where Apothem's support files are.** The instruction
  file an install already writes (or its profile document) gains an "Apothem
  support files" section that names the directory each `rules/`,
  `templates/`, `schemas/`, `hooks/`, and `conformity/` citation resolves
  against, derived from the propagation manifest.
- **The Claude Code plugin ships the four output styles**, in the plugin's
  `output-styles/` directory.
- **`apothem backups prune`** runs backup and ledger retention on demand
  (`--keep N`, `--harness NAME|all`, `--dry-run`, `--json`). It never removes
  the backup set that rolling back a harness's latest install restores from.
- **A weekly check follows every vendor URL the harness pins and templates
  cite**, and reports one that has moved or died on a single open issue. A
  timeout, a refused connection or a passing outage is listed but does not
  count as dead; a host name that no longer resolves does.
- **The one-shot installers offer a checksum-only path.**
  `APOTHEM_VERIFY=checksum` installs the release's platform archive after
  checking its SHA-256 against the release's `SHA256SUMS`, aborts on a
  mismatch before extracting anything, and states that a matching digest
  proves integrity, not who published the archive. It is the documented
  alternative to `APOTHEM_ALLOW_UNVERIFIED=1` for a host without the
  maintainer's public key.
- **Every `--json` object carries `schema_version`**, and the profile
  schemas are served at their `$id` URLs. `harnesses list --json` stays a
  JSON array, so it has no top-level key to carry the version.
- **`doctor` probes each installed harness's hooks** and accepts `--project`.
- **CI runs the npm shim on Node 18, 20, 22, and 24**, under a written
  runtime-floor policy with an end-of-life notice.
- **Installs name the other tools that load a shared path.** The registry
  records one owner for each path several tools read, and installing an owner
  or a reader prints a note naming the others.
- **Install warns about risky MCP profile entries**: `transport: sse`, plain
  `http://` to a non-loopback host, and token-shaped literals in headers or
  env, without printing the value.
- **The Qwen Code extension ships a Markdown bootstrap command.**
- **Every slash command has a generated docs page and nav entry**, and the
  command index, CLI list, and conformity-validator table are generated from
  code. Translated pages whose English source changed since translation show
  a staleness note.
- **A channel smoke workflow runs every documented install command
  anonymously.** `channel-smoke.yml` runs on a weekly schedule and on demand.
  Each of the eight install channels runs on a clean runner with only its
  documented prerequisites, an isolated home directory, no credentials, and
  Git prompts disabled, so a private repository, an unpublished listing, or a
  missing release asset fails the job instead of reaching a new user. The
  commands live in `scripts/dev/channel_smoke.py`, and a test keeps them equal
  to the README. The harness CLIs install from a hash-pinned lockfile, which
  overrides Qwen Code's sharp 0.35.4 with 0.35.5 for GHSA-wq5f-xc86-pv6w.
- **The README explains the Qwen Code plugin prompt.** The repository is also a
  Claude Code marketplace, so Qwen Code asks which plugin to install;
  `qwen extensions install ahmed-g-gad/apothem:apothem --consent` installs
  without the prompt.
- **A behavioural eval suite ships as plain data.** `evals/` holds 108 cases
  in the plugin-eval format: trigger and non-trigger cases for every
  model-invocable command and agent, one outcome case per `/plan`,
  `/research`, and `/audit` stage, and paired rule-effect cases.
  `evals/case.schema.json` and a test validate every case, and a
  manual-dispatch, cost-capped Evals workflow runs them on demand.
- **CI records per-commit metrics.** A `metrics` job runs
  `scripts/dev/collect_metrics.py` and enforces separate coverage floors for
  the engine (80), the conformity gate (81), and the audit tooling (70). It
  also reports launch-time bytes per harness, CLI cold start, and hook latency.
- **Property tests cover the profile loader and frontmatter parsers.**
- **`scripts/release/bump_version.py` moves every version anchor in one
  step.** CI also checks the CHANGELOG link definitions, and the release
  build stops a tag whose plugin changed without a version change.
- **The plugin manifest carries a display name and listing links.**
- **A `binding-five-direction-grep` validator gates the Bindings section**,
  and every conformity entry point answers `--help`.
- **Brand and README pages carry a trademark and non-affiliation notice**
  for third-party harness names.

### Changed

- **OpenCode loads the always-on rules only.** `opencode.json` `instructions`
  lists the profile document and the 28 `alwaysApply` rules by path instead of
  globbing all 91, which cut OpenCode's launch context from 914,285 bytes to
  about 216,000. Install and update replace the old glob, and uninstall
  removes it; your own `instructions` entries are kept.
- **A skill and a command that share a name install as the skill**
  (`projectify`, `workflow`), in the engine install as in the plugin.
- **The single-file rule anchors no longer point at the Apothem source
  repository**; they say which Apothem files the install placed.
- **CI bounds cyclomatic complexity.** The CLI and the install driver block any
  function above 15, and a repository-wide ratchet stops any function from
  growing past the current maximum. The longest command bodies are split
  into phase helpers with no change in behaviour.
- **Helpers used across packages have public names**:
  `capability_projection_results`, `is_apothem_hook`, and `configure_stdio`.
  The private spellings remain as aliases.
- **Install refuses to rewrite a config it cannot keep intact.** A merge
  that must change a commented, JSONC, JSON5, or unparseable operator config
  writes nothing for that harness and exits 1 with `config.unparseable`; a
  merge that changes no value leaves the file byte-for-byte as it was.
- **Backups and the install ledger stay bounded.** Each harness keeps its
  newest 10 backup sets, one per install, uninstall or rollback, plus any
  older set a kept install, uninstall or rollback record still references,
  and the ledger keeps the newest 10 installs per install root. A root with
  nothing installed keeps its last record, so the backups of its last
  uninstall or rollback stay until that root sees another operation.
- **Harness convention pins cite their vendor sources.** Each pin lists the
  pages it rests on with retrieval dates and gives every discovery-pending
  capability a dated target. CI and the release build block on a pin older
  than 90 days, a pin with no vendor URL, or an overdue target.
- **Capability rationales match the vendor docs.** GitHub Copilot, Kiro, Trae,
  CodeBuddy, and Devin rationales cite the command and agent surfaces those
  tools document; Antigravity skills and Gemini CLI memory are native; Cursor
  web fetch is supported; the CodeBuddy and Devin MCP paths are corrected.
- **Each converted cohort declares what it keeps or drops.** Every adapter
  that converts commands, agents, or rules records a `conversion_losses` map
  in its `capabilities.yml`, checked against real converted output, and
  Gemini CLI command prompts no longer start with the source frontmatter.
- **Skill and command descriptions stay within 1,024 characters**, the Agent
  Skills limit, and the schemas enforce it.
- **The commands README records each command's model-invocation setting**,
  and a test keeps the table equal to the command files.
- **Usage errors exit 64** with a `cli.usage` envelope under `--json`,
  distinct from a findings or partial-write exit.
- **`quickstart` asks for a harness** instead of configuring all seventeen;
  `--harness all` keeps the old behaviour. The first `install` creates the
  default profile.
- **`doctor` judges installed harnesses only**, and profile validation
  reports every error.
- **The GitHub Copilot instructions put the operator profile first.**
- **Shared instruction files carry harness-neutral text.** The Kimi Code
  `AGENTS.md` block and the Gemini CLI and Antigravity `GEMINI.md` blocks no
  longer present themselves as one tool's own file.
- **The harness docs state what each tool loads.** The Claude Code pages match
  what the adapter writes, the install page gives the plugin's
  `/apothem:<name>` command names, and the OpenClaw, Hermes, and Kimi Code
  pages cite the vendor docs. The comparison page is dated and sourced.
- **The session-end protocol is now opt-in.** A `Stop` hook that returns
  context makes the assistant take another turn, so the protocol cost one extra
  turn in every session, whether or not the operator asked for it. Set
  `APOTHEM_SESSION_END_ENABLED=1` to enable it. It never fires on a stop that
  already follows a hook-driven continuation.
- **Gate iteration and pipeline remediation are bounded.** The pre-emission
  gate's revise-and-re-run loop stops after three rounds and reports BLOCKED
  with the failing bars, and every command that iterates on the gate says so.
  `/plan` and `/research` take `--max-rounds N` (default 3) for per-stage
  remediation, matching `/fortress`.
- **The proactive-compaction advisory fires at most twice per session** and
  can be silenced with `APOTHEM_PROACTIVE_COMPACTION_ENABLED=0`. Its
  model-facing text now asks only for state externalization; the compaction
  suggestion goes to the operator, who owns that action.
- **`APOTHEM_HOOKS_DISABLE=1` silences every Apothem hook**, the
  dispatcher-routed ones and the engine install's conformity-gate hook, for
  troubleshooting without editing installed files.
- **Commands and skills pre-approve read-only tools only.** `allowed-tools`
  names the tools a harness may run without asking while a command or skill is
  active. Every command declared the bare `"*"` wildcard, which Claude Code
  ignores, and 17 skills pre-approved unscoped `Bash`, `Write`, `Edit`, or
  `WebFetch`, so content fetched during a run could start them unprompted.
  Commands now declare `Read, Glob, Grep`, skills keep only their read-only
  tools, and the command and skill schemas reject `"*"` and bare `Bash`,
  `PowerShell`, `Write`, `Edit`, `NotebookEdit`, and `WebFetch`; the
  conformity gate enforces both schemas. Side-effecting tools still run under
  the operator's own permission settings.
- **`/freshify`, `/github-deploy-fresh`, and `/github-deploy-next` are
  operator-invoked only.** They purge caches and history, merge, tag, and
  publish, so they now set `disable-model-invocation: true`, and the model
  cannot start them from its own skill choice.
- **Hook guidance no longer carries maintainer text.** The license comment line
  and the `## Bindings` section of each message file are removed before the
  text reaches the assistant.
- **Conformity validators report what they inspected.** Every standalone
  report and `--all` result carries an `inspected` count. A run that inspects
  nothing fails unless its empty scope is declared. Unknown flags and missing
  files or roots exit 3.
- **The hedging check flags the filler the instruction surfaces forbid**:
  `basically`, `kind of` as an adverb, and `in some sense`.
- **The always-on budget check names its unit and reports the full loaded
  size** of the always-on rules, beside the word count it gates on.
- **The hook benchmark runs the registered hook chain on real payloads**, and
  the agent benchmarks report "not measured" instead of passing.
- **The release SBOM describes the shipped wheel and sdist**, vendored
  packages included, and is signed. The sdist and wheel build reproducibly
  with a pinned setuptools backend.
- **npm releases publish through OIDC trusted publishing only.**
- **`ROADMAP.md` is the single roadmap**, and the site page is generated from
  it. The release policy and runbooks describe one additive release model.
- **The repository-root plugin manifest is removed.** The marketplace serves
  `plugins/claude-code`, whose manifest validates in strict mode.
- **The reference-token denylist now holds SHA-256 digests rather than the
  tokens.** Apothem no longer ships them in readable, searchable form, but a
  digest of a short name can be reversed by search, and earlier releases,
  published npm versions and git history still carry the plaintext.
- **The release-facade rule states the additive release model.** `AGENTS.md`,
  `CLAUDE.md` and `.github/copilot-instructions.md` asked for one visible
  release tag and one GitHub Release, while three releases stay published and
  npm cannot drop a version. The rule now limits what public surfaces say to
  the current version and keeps every published release tag, GitHub Release
  and npm version. The release-engineering policy and the release-recovery
  runbook describe the same model.

### Fixed

- **The POSIX installers skip the Microsoft Store launcher.** When
  `install.sh`, `update.sh` or `uninstall.sh` probes the interpreter names on
  `PATH` for Python, it now skips a match under a `WindowsApps` directory, the
  Store alias that opens the Store page instead of running Python, as the
  PowerShell scripts and the npm shim already did.
- **The Windows statusline runs when the interpreter path has a space.** The
  statusline command is written unquoted, so a path such as
  `C:\Program Files\Python314\python.exe` broke at the space. Install now
  writes the interpreter's 8.3 short form into the statusline command when the
  path has a space. The hook entries keep the full path.
- **`/research-spec` reads the ideation it frames.** Its handoff manifest
  said it consumed nothing, as if it were the first research stage. It now
  names the `/research-ideate` ideation, or the question or notes source the
  operator supplies.
- **The header check understands frontmatter and MDX.** `file_header_grep`
  accepts the SPDX line after YAML frontmatter, where the injector writes it,
  and knows the MDX comment form. Its advisory findings fell from 808 to 7. The
  check stays advisory.
- **Each pre-emission bar is classified by the matchers that check it.** M2 is
  reasoned; M5, M7, M8, M10 and M13 are mechanical; M3, M9, M12, M14 and M15
  are mechanical and reasoned. The rule files, the session-start text and the
  docs now give the same split.
- **More documentation matches the code.** A check of the pages not reviewed
  before corrected 88 statements on 44 pipeline, architecture, runbook,
  security and governance pages. The instruction files list the synced unit
  as the propagation manifest defines it. The Hermes page says where Hermes MCP
  servers are written. "Release proof" gives way to plain terms such as "gate
  result". The plan templates say that a typo fix in a plan is a PATCH
  revision, while a typo fix in an artifact leaves its version unchanged. Every
  translated page follows the new English text.
- **The release readiness check can pass.** `scripts/release/check-release-ready.sh`
  and its PowerShell twin looked for an SPDX file the release never builds, so
  they could never pass. They now check the CycloneDX `sbom.cdx.json` the release
  publishes: its format, the version in its root package URL, and the vendored
  packages. The release runbooks document the `GH_TOKEN` the check needs.
- **Uninstall removes the workspace stores where install wrote them.** With
  `workspace.scope: user-home` or a custom `directory_name`, uninstall and
  rollback looked for the `memory/`, `contexts/` and `learning/` stores under
  `<root>/.apothem` and left the real ones behind. Install now records the data
  home it resolved, and uninstall, rollback and the last-harness check use it.
  Installs recorded before this change keep the default location.
- **The header injector writes MDX files.** `scripts/inject-header.py` places the
  SPDX line as an MDX comment after the frontmatter of an `.mdx` file, as the
  authorship-header page describes. That page now says the header check is
  advisory, names ADRs in plain text, and drops a header marker that nothing
  implements.
- **The Windows statusline command names the resolved interpreter.** The Claude
  Code statusline's Windows command used the `py -3` launcher, which not every
  Python install provides. It now uses the interpreter install resolves, as the
  hooks do.
- **"axes" is spelled correctly** in the rules, commands, skills and templates
  that read "axs", and pre-emission bar M4 has one name, "Self-application",
  classified as reasoned across the rules and docs. After you upgrade,
  `apothem diff` lists the affected installed files as pending updates until the
  next `apothem update`.
- **Documentation matches the code and the maintainer's choices.** A typo or link
  fix leaves an artifact's version unchanged. The comparison page lists durable
  memory and gives the synced unit as the propagation manifest defines it. The
  hook-event tables, the `--clean` note on `install`, the installer override
  text on the install page and in the README, the continuous-form alias labels,
  the release runbook's repository variable and the CI/CD page now say what the
  code does.
- **Codex hooks on Windows run the install-resolved interpreter.** The
  `commandWindows` entries in `hooks.json` ran the `py -3` launcher; they now
  run the CPython that install resolves, as the Claude Code hooks do, and an
  install with no CPython 3.10+ stops before it writes any file. Run
  `apothem update --harness codex` to re-render an existing install.
- **Shipped Markdown renders as written.** A row in the Bash plan-guard hook
  message no longer splits on an unescaped pipe, two trace-matrix template
  cells and the host-discovery default marker keep their nested code spans
  whole, and the `plan-execute` resume note is no longer folded into its last
  option. The rule files the CodeBuddy, GitHub Copilot, Kiro, Trae, Windsurf,
  and Zed installs write link their vendor docs as autolinks, and Claude
  Code's default output style links the Apothem repository the same way. The
  `plan-execute`, `plan-generate`, and `plan-review` option lists and the
  `projectify` skill change layout only. After you upgrade, `apothem diff`
  lists these installed files as pending updates for every harness except
  Cursor and GLM until the next `apothem update`. `apothem verify` and
  `apothem status` still report them in sync.
- **OpenCode receives the operator profile.** The projected profile document
  was never in the `instructions` list, so OpenCode saw neither the
  operator's identity and preferences nor the support-file locations.
- **The reference note in command skills names directories that exist.** It
  pointed templates and hooks at a support directory no install creates.
- **The shared-root install note reads correctly when one other tool loads
  the path**, and `~/.claude/CLAUDE.md` is recorded as a Claude Code target
  that OpenCode also reads.
- **Hermes uninstall removes the `auxiliary.mcp` block an earlier release
  wrote**, under the same exact-value rule `update` uses, so the operator's
  own `auxiliary` settings stay.
- **Rollback returns a harness to its exact pre-install state**, and restores
  native configs at their real path.
- **Uninstall removes the empty directories the install created.**
- **A repeat install leaves a current CRLF instruction file as it is.** When
  the Apothem block in Claude Code's `CLAUDE.md` or in the projected profile
  document is already current, install keeps the file's bytes, CRLF line
  endings included, and reports it unchanged. It no longer rewrites the file
  with LF line endings, backs it up, and reports it updated. An instruction
  file that is not UTF-8 text is refused with `config.unparseable` and left
  as it is, where install and `apothem diff` stopped with a decoding error.
- **Operator settings survive install, update, and uninstall.** Permission
  rules, MCP servers, Hermes `auxiliary` settings, and hook handlers the
  operator added are kept; a hook counts as Apothem's only when it runs
  Apothem's installed scripts.
- **Hermes MCP servers land in the top-level `mcp_servers` map**, and an update
  moves the servers an earlier release wrote under `auxiliary.mcp`.
- **The GLM provider file is written only when absent**, and GLM verifies in
  sync after a clean install.
- **Profile text can no longer split the managed block.**
- **`install --dry-run` and `diff` list every write**, and a repeated install
  writes nothing.
- **Cursor, Devin, and Kimi Code references point at the current vendor
  pages.**
- **Codex keeps user-only skills out of implicit invocation.** Codex ignores
  `disable-model-invocation`, so the install writes `agents/openai.yaml` with
  `allow_implicit_invocation: false` beside each user-only skill.
- **Claude Code skills use `user-invocable`**, the key Claude Code reads, in
  the engine install and the plugin.
- **Selecting an Apothem output style keeps Claude Code's coding
  instructions** (`keep-coding-instructions: true`).
- **Cursor, Kiro, Trae, CodeBuddy, and Windsurf rule files put frontmatter
  first**, ahead of the managed-block marker, so the tool reads it. Trae rules
  activate with `alwaysApply`, and Antigravity plugin rules carry a valid
  `trigger`.
- **Converted agents keep their limits.** Read-only agents run in a read-only
  Codex sandbox, Gemini CLI agents get a tool allowlist and `max_turns`, and
  the hard-coded Codex reasoning effort is gone. Agents no longer set
  `memory: false`, a value Claude Code does not define.
- **A missing `click` or `rich` gives a structured error naming the install
  command** instead of a traceback, and `PYTHONPATH=src` resolves the vendored
  dependencies.
- **The one-shot installer installs and verifies in one run**, and the
  installers emit no ANSI codes when output is not a terminal.
- **Piped output and `--help` epilogs keep their line structure.**
- **`apothem completion <shell>` no longer ends the script with a blank
  line.** The output for `bash`, `zsh`, `fish`, and `powershell` now ends in
  a single newline, so appending it to a shell profile adds no extra line.
- **Profiles without a version are read as version 1.**
- **Qwen Code hook timeouts are written in seconds** and the interpreter path
  is quoted.
- **The GLM provider file carries the documented model-mapping
  placeholders.**
- **Zed installs warn when the new `.rules` file hides an existing instruction
  file**, since Zed reads only the first one it finds.
- **Claude Code agent and command tool lists name the Task tools**, and the
  settings file declares its schema.
- **Docs pages meet WCAG 2.2 AA in the checked views.** Code-block and
  active-navigation colours reach 4.5:1 contrast, pages have `main` and `nav`
  landmarks, and the GitHub icon has an accessible name. Trailing-slash URLs
  redirect instead of returning 404, and translated pages search their own
  language's index.
- **Each GitHub Release attaches the VS Code extension.** The README's VS Code
  channel installs `apothem.vsix` from the Release, but the release workflow
  never built it, and v1.1.0 carries none. The release build now packages it
  into the signed, hashed, and attested asset set.
- **Extension wrappers run the engine version they shipped with.** The Gemini
  CLI and Qwen Code commands, the Gemini and Qwen Code context files, the
  Codex plugin skill, and the VS Code extension's default runner called
  `npx @ahmed-g-gad/apothem` with no version, so a later npm publish changed
  what an installed extension ran. Each call now pins the wrapper's own
  version, and `bump_version.py` moves the pins.
- **The docs describe the VS Code extension as it ships.** The install page
  said it installs from the Visual Studio Marketplace, where no listing
  exists, and the README said each release attaches a signed `.vsix`, which
  v1.1.0 does not. Both now say how to install the package and how to build
  it from a checkout.
- **The branch protection page matches the settings on `main`.** It described
  a ruleset with four required checks (`ci`, `Scorecard`, `CodeQL`,
  `pip-audit`), one required approval, latest-push approval, and "require
  branches to be up to date". `main` uses a classic protection rule that
  requires 12 checks (the ten `quality` cells, `coverage`, and
  `Require Signed-off-by`) and 0 approvals, does not bind admins, and does not
  require an up-to-date branch. The page now lists those exact settings and,
  separately, the clean-install, harness-matrix, and installer-lint checks
  still to be added. The solo-maintainer merge runbook, `CONTRIBUTING.md`, and
  the Scorecard page now describe the same review settings, and the runbook
  and `admin_merge.py` warn that an `--admin` merge also bypasses red required
  checks while `enforce_admins` is off.
- **The wheel and sdist carry the full hook corpus.** They left out
  `hooks/hooks.json` and the hook READMEs that every other channel ships.
- **Path-filtered rules no longer load in every Claude Code session.** Claude
  Code reads only `paths:` from a rule and loads every rule without it at
  launch, so the engine install loaded all 91 rules (over 900 KB) in each
  session. The install now writes each path-filtered rule with a `paths:` list
  built from its `pathFilter`; the 28 always-on rules (about 214 KB) load at
  launch and the 63 companions load when a matching file is read.
- **Claude Code plugin hooks run on a plain checkout.** Each hook is
  registered once, as `bash "<plugin-root>/…/bootstrap.sh" <event>`, so no hook
  depends on a file's executable bit, and no tool call triggers the same hook
  twice. On Windows without Git for Windows, use the engine install, whose
  hooks need no shell.
- **Post-compaction recovery reaches the assistant on Claude Code.** Claude
  Code discards PreCompact and PostCompact hook output, so those registrations
  did nothing there. The recovery context now arrives with the SessionStart
  event that follows compaction. Codex and Qwen Code keep both events.
- **Shell guards cover PowerShell and Qwen Code.** The Claude Code matcher is
  `Bash|PowerShell`, and the Qwen Code matcher is `^run_shell_command$`, the
  tool id Qwen Code reports at runtime. The engine-installed Claude Code
  settings also deny the PowerShell forms of `git push --force`,
  `git push --force-with-lease`, `git push -f`, and `Invoke-Expression`.
- **The dependency and dynamic-eval guards speak only when relevant.** They
  fired on every write and every shell call. The dependency guard now needs a
  write to a dependency manifest or lockfile, and the eval guard needs an
  evaluation or unsafe-deserialization primitive in the content or command.
- **The strict AskUserQuestion guard blocks through the current channel.** It
  returns `permissionDecision: deny` with a reason, which Claude Code honors,
  instead of the deprecated top-level `decision` field.
- **Session-start memory lookup finds the project's memory index.** It keys on
  the project directory from the harness, ascends a payload working directory
  to its Git root, and honors `CLAUDE_CONFIG_DIR`. The plugin-alone pointer
  prints the resolved rules path instead of an unexpanded variable.
- **The engine-installed conformity gate hook starts.** It failed to import
  its package in the installed layout and crashed on every write.
- **Several validators no longer pass while inspecting nothing**, including
  the naming check and the five-direction Bindings check, and the secret-leak
  check no longer flags AWS documentation example keys.
- **The profile loader returns structured errors** for invalid UTF-8, YAML
  alias cycles, and very deep nesting instead of raising.
- **The documented release verification passes on real release assets**, with
  the exact signer identity, and the verifier script checks all three layers.
- **Distribution metadata declares `MIT AND PSF-2.0`**, and REUSE attributes
  the plugin tree's vendored code to its authors.
- **SECURITY.md lists 1.1.x as supported**, the release badge reads the tag
  from full history, and the CHANGELOG links resolve.
- **`install.sh` and `update.sh` treat only `vMAJOR.MINOR.PATCH` tags as
  release tags**, as `install.ps1` and `update.ps1` do. Both scripts matched
  `v1.2.3.4`, `v1..2.3`, and `v1.2.3v`, and `update.sh` also matched
  `v1.2.3-rc1` and `v1x.2.3`. A ref pinned to one of these went to
  `git verify-tag` instead of stopping as "not a signed release tag", and
  `install.sh` accepted the first three for `APOTHEM_VERIFY=checksum`. Both
  scripts now use the same check.
- **`install.ps1` and `update.ps1` match release tags case-sensitively**, as
  `install.sh` and `update.sh` do. `Test-ReleaseTag` used `-match`, which
  ignores case, so the PowerShell scripts took `V1.2.3` for a release tag. A
  ref pinned to `V1.2.3` went to `git verify-tag` instead of stopping as "not
  a signed release tag", and `install.ps1` accepted it for
  `APOTHEM_VERIFY=checksum`. `Test-ReleaseTag` now uses `-cmatch`.
- **`install.ps1` and `update.ps1` reject a ref that ends in a newline**, as
  `install.sh` and `update.sh` do. `Test-ReleaseTag` ended its regex with `$`,
  which in .NET also matches before a final newline, so it took `v1.2.3`
  followed by a newline for a release tag. A ref read with `Get-Content -Raw`
  keeps that newline. With `APOTHEM_VERIFY=checksum`, `install.ps1` then
  tried to download a release archive for that ref instead of stopping with
  "needs a vMAJOR.MINOR.PATCH release tag". In signature mode, `git checkout`
  already refused the ref on every platform before the check ran.
  `Test-ReleaseTag` now ends with `\z`, which matches only at the end of the
  string.
- **`check-release-ready.ps1` checks the tag as `check-release-ready.sh`
  does.** It used `-notmatch` with a regex ending in `$`, so it accepted
  `V1.2.3` and `v1.2.3` followed by a newline, which the Bash script rejects.
  It now uses `-cnotmatch` and `\z`.
- **`install.ps1` and `update.ps1` pick the latest release tag
  case-sensitively**, as `install.sh` and `update.sh` do. With `APOTHEM_REF`
  unset, `Resolve-LatestTag` filtered `git ls-remote` output with `-match`,
  which ignores case, so a `V9.9.9` tag above the newest `vX.Y.Z` release
  became the default ref. `Test-ReleaseTag` then rejected it, so the run
  stopped as "not a signed release tag", or with "needs a vMAJOR.MINOR.PATCH
  release tag" under `APOTHEM_VERIFY=checksum`. With
  `APOTHEM_ALLOW_UNVERIFIED=1`, it went on with that tag's tree. The POSIX
  scripts skip such a tag and take the newest release. `Resolve-LatestTag` now
  uses `-cmatch`.
- **`install.ps1` and `update.ps1` resolve a remote's only release tag.** With
  `APOTHEM_REF` unset and one `vX.Y.Z` tag on the remote, `Resolve-LatestTag`
  returned the tag's last character, such as `0` for `v1.1.0`. A pipeline that
  emits one string yields that string, not an array, and indexing a string
  returns a character. The run then stopped with "Could not check out 0", or
  with "needs a vMAJOR.MINOR.PATCH release tag" under
  `APOTHEM_VERIFY=checksum`. `install.sh` and `update.sh` resolve the tag.
  `Resolve-LatestTag` now wraps the sorted tags in `@()`.
- **The installers give key-import guidance in any language.** When the
  maintainer key was missing from the local keyring and GnuPG printed its
  messages in another language, `install.sh`, `install.ps1` and `update.sh`
  reported the signed tag as possibly tampered with, because they matched
  GnuPG's English text. They now read GnuPG's status lines
  (`[GNUPG:] NO_PUBKEY`), which do not change with the language.
- **The shell rules' PowerShell lint command reports syntax errors.** The
  `code-craft-shell` and `performance-discipline` rules ran
  `Invoke-ScriptAnalyzer -Severity Error,Warning`. PSScriptAnalyzer reports
  a syntax error at severity `ParseError`, and an explicit `-Severity` list
  without it drops the error, so a script that did not parse passed clean.
  Both rules now pass `-Severity Error,Warning,ParseError`.
- **The shell rules' PowerShell lint check fails on a finding.** The
  `code-craft-shell` rule said `Invoke-ScriptAnalyzer ...` "exits 0" and that
  the host's `PSScriptAnalyzerSettings.psd1` "is honored". Without
  `-EnableExit` the cmdlet exits 0 even when it reports findings, and without
  `-Settings` it reads a settings file only from the `-Path` folder, never a
  parent folder. The rule now passes when the analyzer returns no records,
  runs a command that exits 1 on any record, and passes `-Settings` when the
  host has a settings file. The command also exits 1 when the script, the
  settings file or the PSScriptAnalyzer module is missing, under both
  `pwsh -Command` and `pwsh -File`. The `performance-discipline` §1.1
  verifier exits 1 on any record in the same way.
- **`update.ps1` checks a release tag's signature the way `update.sh` does.**
  A signed tag whose maintainer key is missing from the local keyring now
  aborts with key-import guidance instead of being reported as unsigned, and
  an unsigned or tampered tag aborts without suggesting
  `APOTHEM_ALLOW_UNVERIFIED=1`. Under Windows PowerShell 5.1, which
  `update.bat` runs, the check no longer stops the update on GnuPG's
  output, which it did even for a validly signed tag.
- **`install.ps1` can verify a release tag under Windows PowerShell 5.1.**
  Under Windows PowerShell 5.1, which `install.bat` runs, the signature check
  stopped the install on GnuPG's first output line, even for a validly signed
  tag, so an install that clones a release could not finish. The check now
  gives the same result as on PowerShell 7.2 and later: a valid signature
  passes, a missing maintainer key gets key-import guidance, and an unsigned
  or tampered tag aborts.
- **Translated release and security pages match their English pages again.**
  In all eleven translations, the release-recovery runbook still told readers
  to reset `main` to a safety tag, force-push it, and delete a malformed
  release and its tag. The English runbook and the release-engineering policy
  forbid all three: `main` is never force-pushed, and no published tag, GitHub
  Release or npm version is deleted, moved or reused. The translated policy
  also lacked its "Release model: additive" subsection, and the translated
  branch-protection page listed settings that are not live. Those three pages,
  the release-cycle, solo-maintainer merge and publisher-account runbooks, the
  runbooks index, the Scorecard posture page and the security index are
  translated again from their current English text in every language, and the
  site no longer marks them out of date.
- **Every translated docs page matches its English page again.** The other 66
  pages in each language, 726 in all, were translations of older English text.
  For example, the translated quickstart said `apothem doctor` fails when a
  harness is not installed, where it now lists that harness and passes, and
  the translated installer-variables page lacked `APOTHEM_VERIFY`,
  `APOTHEM_RELEASE_BASE` and `NO_COLOR`. These pages are translated again from
  their current English text in all eleven languages, and no page is marked out
  of date. Links to a section of a translated page now reach that section: they
  had pointed at English heading names the translated pages do not use. The
  translated source-layout, conformity-gate and pipeline pages now show the
  generated tables their English pages carry.
- **Install runs under a Microsoft Store Python.** The interpreter resolver
  rejected the Python that was running it whenever its path contained
  `WindowsApps`, which is the path the Store build of CPython reports for
  itself. So `apothem install`, `update` and `diff` for Claude Code and Qwen
  Code stopped with a traceback ending in `no real CPython >= 3.10 interpreter
  found`. The resolver now uses that interpreter as it reports itself. Its
  search of `PATH` still skips the Store launcher stub.
- **English docs pages state what the code does.** Translators of the docs
  reported 44 statements that could lead a reader to act wrongly. Seven had
  been corrected already; the other 37 are fixed on 33 pages. For example,
  `APOTHEM_PYTHON` is tried first and the npm shim falls back to `python3`,
  `python` and `py -3` when it fails, so it does not skip the probe.
  `apothem diff` rejects `all`. `apothem rollback` fails with
  `rollback.no_record` for a harness with no recorded install and carries on
  with the others. `apothem update --harness glm` writes `glm.toml` only when
  the file is missing. Eight light-mode brand colors fall below WCAG AA
  against white text, and no dark-mode color reaches it. `publish-npm.yml`
  runs on the tag push, with manual dispatch as the fallback. The
  conformity-gate pages call M2 reasoned and M3, M12 and M15 part mechanical,
  and say the semver-stability validator runs on its own, not through the
  gate. The uninstall page now covers the VS Code-family extension, the
  command-line bootstraps and the direct engine.
- **Docs pages say what each uninstall removes, and fix 132 more
  statements.** Translators of two further rounds sent 570 reports, which
  merge into 171 distinct statements. Each was checked against the code.
  113 are fixed, 50 read two ways but lead no reader to act wrongly, so
  their wording stays, 3 were already correct, and 5 wait on a maintainer
  decision. Checking turned up 19 more, all fixed, so 132 statements are
  corrected on 55 pages. Uninstall no longer "removes the native config
  files" on every harness page: each page says what is removed, what stays
  and what is backed up under `~/.apothem/backups/` first. Adapters that
  merge into a shared file strip only their managed block or their own
  keys. Uninstalling the last harness at an install root also backs up and
  removes the `memory/`, `contexts/` and `learning/` stores, and never
  touches `plans/`. `apothem verify` takes `--harness all`, the installers
  write the `apothem` shim into a directory and never edit `PATH`, and the
  npm shim and the installers probe for Python with different lists. The
  cognitive-identity page says Filters 1 and 5 always run and Filters 2 to
  4 apply to non-trivial decisions. CI does not run markdownlint. These
  pages are translated again from their current English text in all eleven
  languages.

### Security

- **The release build tooling uses urllib3 2.8.0**, which fixes
  PYSEC-2026-4175, PYSEC-2026-4176 and PYSEC-2026-4177 in the hash-locked
  tooling the release workflow installs before it builds.
- **Profile text cannot carry the managed-block markers.** A profile value
  containing a block marker fails validation with
  `profile.managed_block_marker`, naming the field without echoing the value.
- **The VS Code extension runs only a user-scoped runner**, quoted, for a
  chosen harness; a workspace setting can no longer set the command it runs.
- **The release packages the VS Code extension in a job of its own.** vsce
  installs from a committed lockfile with `npm ci --ignore-scripts`, in a job
  that never sees the Python distributions, and only `apothem.vsix` passes to
  the build job, which adds it to the `dist/` assets that are hashed, signed and
  attested. Before, `npx` resolved the packager's dependency tree at release
  time, with install scripts, in the job that built the wheel. The Marketplace
  workflow uses the same lockfile. The packager is vsce 4.0.0, which no longer
  pulls in braces 3.0.3 (GHSA-vfj7-8cjw-p6xm, with no patched release).
- **No long-lived npm token path remains.** The npm publish workflow
  authenticates through OIDC alone; the token secret and its opt-in gate are
  gone.
- **Hooks never run code from the opened project.** The bootstrap stubs
  resolve the dispatcher from their own installed location. Previously the
  stubs took their root from the project directory when it contained a
  `hooks/` folder, so a project could supply the interpreter locator or the
  dispatcher that the plugin's hooks then ran. Session-start guidance is read
  from the installed tree; the project is read only for plan and memory
  summaries.
- **Per-session hook state is private to the user.** The session-end gate and
  the compaction tracker kept counters in a shared directory under the system
  temp dir, created with default permissions. State now lives in a per-user
  directory created with mode `0700`, and session ids are sanitized before use
  as file names. `APOTHEM_HOOK_STATE_DIR` overrides the location.

## [1.1.0] - 2026-08-16

### Fixed

- **`status` and `verify` no longer swallow a profile that fails to load.**
  `status` hardcoded an empty warnings array and printed nothing in plain mode;
  with nothing installed there was no `unknown` drift cell either, so the
  failure left no trace at all. `verify --harness all` discarded the failure to
  read its exclusions, so excluded harnesses rejoined the sweep and the run died
  later on a missing project path that named them — with no sign of the real
  cause. Both now surface a structured advisory naming the diagnostic code and
  the fix.
- **The PowerShell interpreter locator no longer throws where its contract
  promises `$null`.** `find-pwsh.ps1` built its Windows install-root fallbacks
  with an unguarded `Join-Path $env:ProgramFiles`, which is unset under
  PowerShell on Linux and macOS. The list was built eagerly, so the throw
  pre-empted even the PATH probe that would have succeeded.
- **`migrate-workspace` reports a legacy data home it failed to remove.** The
  removal ignored errors, so when a locked file or a denied permission kept the
  directory on disk, the command still reported a clean migration and the next
  run found the same directory again. It now adds a note that names the
  directory: its records are already merged into the shared store and kept in
  the backup, so the directory can be deleted by hand.
- Documentation corrections across the conformity gate's hook scope, the design
  tokens' consumers, the OpenCode example's provenance, two harness convention
  pins, and four architecture pages that were unreachable from ten locale
  indexes.

## [1.0.2] - 2026-08-14

### Fixed

- **The `Stop` hook no longer re-asserts the session-end protocol on every turn.**
  `Stop` fires at the end of every assistant turn, not only at the end of a
  session, and the hook emitted `hooks/messages/stop.md` verbatim each time. Because
  that body reads as a fresh work order rather than a status check, every response
  triggered another firing and nothing the agent did changed what the hook
  asserted — the loop had no fixed point, and an operator could only escape it by
  restarting the harness, since hook configuration and message bodies are both
  snapshotted at session start. A new dispatch-routed handler,
  `hooks/session_end_gate.py`, supplies the missing termination condition: the
  protocol is emitted at most once per session, and only once the session has
  accumulated enough turn-ends to have state worth externalizing. The message file
  still owns the protocol text — the gate decides only when it is emitted — so its
  path and its cross-references from `rules/context-management.md` and
  `rules/auto-memory.md` are unchanged. Two environment variables tune it:
  `APOTHEM_SESSION_END_MIN_STOPS` (default `3`) sets the firing floor, and
  `APOTHEM_SESSION_END_ENABLED=0` silences the protocol entirely without editing
  installed plugin files.
- **The detection pseudocode in the canonical option-shapes rule is fenced as
  text rather than Python.** The block uses the hyphenated schema field names the
  same document defines in its field table, which are not valid Python.
  Correcting the fence language leaves the pseudocode byte-identical.

## [1.0.1] - 2026-07-07

Apothem is a host-agnostic AI-harness configuration manager: one governed shared
profile materializes into the native configuration of seventeen assistant
harnesses behind a conformity governance gate and signed, reproducible releases.

### Added

- **Shared-profile model.** One governed profile at
  `~/.config/apothem/profile.yaml` is the single source for the synced unit —
  rules, slash-commands, skills, hooks, output-styles, settings, schemas, docs,
  and MCP servers — plus the wrapped-workflow orchestrators that drive whole
  missions end to end (`/plan`, `/research`, `/audit`, and the `/fortress`
  closed-loop production-hardening pipeline).
- **Seventeen harness adapters.** Antigravity, Claude Code, CodeBuddy, Codex,
  Cursor, Gemini CLI, GitHub Copilot, Hermes, Kimi Code, Kiro, Open-Claw,
  OpenCode, Qwen Code, Trae, Windsurf, Zed, and GLM (Z.ai) each install, verify,
  update, and uninstall through a shared, reversible adapter contract that emits
  the tool's native file layout. Installs back up existing targets before
  replacement; uninstalls reverse cleanly with zero orphans.
- **CLI.** `quickstart`, `install`, `uninstall`, `update`, `verify`, `status`,
  `diff`, `rollback`, `migrate-workspace`, `harnesses`, `profile`, `doctor`, and
  `completion`, with dry-run reporting, drift detection, and structured JSON
  output (`--format json`). The engine is self-contained — the source tree
  carries its vendored dependencies and runs from a checkout as
  `python -m apothem` on system Python 3.10+.
- **Conformity governance gate.** A pre-emission validator suite checks the
  synced unit — authorship headers, frontmatter contracts, naming, determinism,
  cross-references, and harness capability coverage, including a cross-file
  binding-reciprocity validator that keeps every rule cross-binding closed at
  its cited peer — before any surface is materialized.
- **Install paths.** The Claude Code plugin
  (`/plugin marketplace add ahmed-g-gad/apothem`), a Gemini CLI extension, a
  Qwen Code extension, a Codex plugin, the npm shim
  (`npx @ahmed-g-gad/apothem <command>`), and the one-shot POSIX and PowerShell
  installers (`install.sh` / `install.ps1`) with matching update and uninstall
  scripts. The source of a VS Code-family extension is in `vscode-extension/`;
  this release attaches no packaged `.vsix`, and the extension is not listed on
  the Visual Studio Marketplace.

### Changed

- **Unified install layout.** Materialized machinery (hooks, the conformity
  gate, schemas, templates) and non-native cohorts (rules, skills, agents)
  install under a single Apothem-owned `.apothem/support/` tree inside each
  harness's configuration root, so each profile carries one Apothem-owned dotted
  directory rather than two similarly-named siblings.
- **Leaner always-on rules tier.** The always-loaded behavioral rules were
  consolidated to twenty-eight, with situational depth moved into demand-loaded
  companion rules, so a session — or a fleet of sub-agents — ingests fewer
  tokens up front while every discipline still fires where it applies.

### Security

- Every release attaches an sdist, a wheel, SHA-256 checksums, Sigstore cosign
  signatures, SLSA build provenance, and a CycloneDX SBOM as verification
  evidence; the npm package publishes with Sigstore build provenance signed
  from the GitHub Actions OIDC identity, and a conformity validator holds every
  release workflow to a provenance-signed, pinned publish path.
- The pipeline gates every change on lint, tests, type checks, a documentation
  build, CodeQL, OpenSSF Scorecard, dependency review, a scheduled OSV
  vulnerability scan, and supply-chain checks before publication. The one-shot
  installers pin their `click` / `rich` prerequisites to the engine's declared
  constraints and document an inspect-first alternative to the pipe-to-shell
  one-liner.

[Unreleased]: https://github.com/ahmed-g-gad/apothem/compare/v2.0.0...HEAD
[2.0.0]: https://github.com/ahmed-g-gad/apothem/releases/tag/v2.0.0
[1.6.0]: https://github.com/ahmed-g-gad/apothem/releases/tag/v1.6.0
[1.5.0]: https://github.com/ahmed-g-gad/apothem/releases/tag/v1.5.0
[1.4.0]: https://github.com/ahmed-g-gad/apothem/releases/tag/v1.4.0
[1.3.0]: https://github.com/ahmed-g-gad/apothem/releases/tag/v1.3.0
[1.2.2]: https://github.com/ahmed-g-gad/apothem/releases/tag/v1.2.2
[1.2.1]: https://github.com/ahmed-g-gad/apothem/releases/tag/v1.2.1
[1.2.0]: https://github.com/ahmed-g-gad/apothem/releases/tag/v1.2.0
[1.1.0]: https://github.com/ahmed-g-gad/apothem/releases/tag/v1.1.0
[1.0.2]: https://github.com/ahmed-g-gad/apothem/releases/tag/v1.0.2
[1.0.1]: https://github.com/ahmed-g-gad/apothem/releases/tag/v1.0.1
