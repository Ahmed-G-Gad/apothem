# Apothem

Review commands for a whole codebase, and skills for tests, refactoring,
debugging, diagrams and decisions.

## Try it

- `/apothem:code-audit` followed by a folder path
- `/apothem:security-audit` followed by a folder path
- `/apothem:audit` for all nine reviews in one run
- `/apothem:test-suite` to build and run a project's tests
- `/apothem:decision-matrix` followed by the choice you face

You can also describe the task, and Claude picks a skill that fits.

## What it holds

- **Reviews.** Code, architecture, security, dependencies, supply chain, threat
  model, documentation, accessibility and developer experience. Each one writes a
  report with the evidence for every finding and leaves your code as it is.
- **Engineering.** Tests, refactoring, small exact edits, debugging, incident
  runbooks and the triage of one security advisory.
- **Thinking.** A weighted decision matrix, a question argued from several
  sides, and diagrams.
- **Five helper agents** that these skills start for long searches and checks.

## What it runs

The plugin is text. It has no hook, script or server, and it changes no setting.
Claude does the work with its own tools, under your Claude Code permissions. The
skills pre-approve only reading and searching files.

- **Your project's own tools.** A review can run the linters, type checkers,
  tests and audit tools your project uses.
- **Files it writes.** Reports and working files go in the project's `.apothem/`
  folder. In a git project it can add a block to `.gitignore` that keeps private
  files there out of commits, and it tells you.
- **Files it changes.** Only the skills for tests, refactoring, debugging and
  small edits change your code, for the change you ask for.

## What it sends

The plugin sends nothing by itself.

- A package audit tool, such as `npm audit`, sends package names and versions to
  its service.
- Claude can look up standards and advisories on the web, with the search terms
  it needs for that.

## The full plugin

The full version adds planning, research, writing and design skills, all the
rules, hooks, and an engine that sets up the same profile in 20 AI coding tools.
Install it from its own marketplace:

```text
/plugin install apothem --marketplace ahmed-g-gad/apothem
```

[Documentation](https://apothem.ahmedgad.com/docs) ·
[Report a problem](https://github.com/ahmed-g-gad/apothem/issues)
