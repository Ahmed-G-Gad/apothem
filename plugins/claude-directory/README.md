# Apothem

Skills, helper agents and working rules for planning, research, review, audits,
tests, writing and design.

## Try it

- `/apothem:plan` followed by what you want to build or write
- `/apothem:research` followed by a question you want answered from sources
- `/apothem:code-audit` followed by a folder path
- `/apothem:decision-matrix` followed by the choice you face

You can also describe the task, and Claude picks a skill that fits.

## What it holds

- **Planning.** Turn notes into a spec, a phased plan, a reviewed design and
  finished work, one phase at a time.
- **Research.** From a question to sources, analysis, a paper and its review,
  with every citation checked.
- **Reviews.** Code, architecture, security, dependencies, supply chain, threat
  model, documentation, accessibility and developer experience. Each one writes a
  report with the evidence for every finding.
- **Engineering, writing and design.** Tests, refactoring, debugging, releases,
  long documents, diagrams and interfaces.
- **Helper agents, output styles and working rules** that the skills use. You
  choose an output style with `/output-style`.

## What it runs

- **Session start.** A shell script gives Claude a summary of the working rules
  and a list of the skills. After a compaction, a second one says which project
  files to read again.
- **Before a file write or edit.** A check gives Claude short advice when the
  text holds an identifier from a plan, when a plan would land outside your
  project, when a dependency file changes, or when code evaluates text that it
  may not control.
- **Before a shell command.** The same checks for the files the command writes
  and the code it runs.
- **Before a question to you.** A check on how the options are labeled.

The checks need Python 3.10 or newer. Without it they do nothing. They give
advice and never approve a tool call. Only the check on questions can stop one,
and only after you set `APOTHEM_CONFORMITY_STRICT=1`.

## What it reads, writes and sends

- **The hooks** read the tool call they check and which folder is your project.
  They write no file, keep no log and send nothing.
- **The skills** work with Claude's own tools, under your permissions. They
  pre-approve reading and searching files, and some of them searching the web.
  Plans, reports and step records go in your project's `.apothem/` folder. In a
  git project a skill can add a block to `.gitignore` that keeps private files
  there out of commits, and it tells you.
- **Your own tools.** A skill can run your project's linters, tests, `git` or a
  package audit tool. An audit tool such as `npm audit` sends package names and
  versions to its service.
- **The plugin** has no server and no account, and collects no data.

## What it leaves out

Four parts are only in
[the full version](https://apothem.ahmedgad.com/docs/install/): the skill that
makes video and audio, the skill that moves chat Projects in and out, the checks
of Claude's saved memory, and the program that sets up other coding tools.

## Turn it off

Set the environment variable `APOTHEM_HOOKS_DISABLE=1` to stop the checks, or
disable the plugin with `/plugin`.

## If something does not work

- **No advice appears.** Run `python3 --version` or, on Windows, `py -3
  --version`. The checks need 3.10 or newer.
- **Anything else.** [Report a problem](https://github.com/ahmed-g-gad/apothem/issues).

[Documentation](https://apothem.ahmedgad.com/docs) ·
[Source](https://github.com/ahmed-g-gad/apothem)
