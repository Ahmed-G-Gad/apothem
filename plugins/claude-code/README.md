# Apothem

Commands, helper agents, skills, output styles and working rules for planning,
research, review and audits.

## Install

```text
/plugin install apothem --marketplace ahmed-g-gad/apothem
```

## Try it

- `/apothem:plan` followed by what you want to build or write
- `/apothem:research` followed by a question you want answered from sources
- `/apothem:code-audit` followed by a folder path

You can also describe the task, and Claude picks a skill that fits.

## What it runs

- **Hooks.** At session start, before and after tool calls, and when a turn
  ends, a shell script runs on your machine and, when there is something to
  check, starts Python 3.10 or later. The hooks give Claude short advice and, at
  session start, a summary of the working rules and a list of the skills. If no
  Python is found, the hook says so and does nothing else.
- **What the hooks read.** The tool call, your Apothem profile, the project's
  plans, notes and memory index, and the end of the session transcript, for the
  context size and the model name.
- **A pause near a usage limit.** If you set up Apothem's status line, a hook
  asks you before work goes on past the percentage in your profile (90 by
  default). A strict check on questions Claude asks is off until you turn it on.
- **Files the hooks write.** Small counters and the path of your Python go in the
  plugin's data folder. The usage pause keeps its record in Apothem's state
  folder in your home folder. In a project that already has an `.apothem/`
  folder, a log there records the session id, tool name, time, duration, result
  and model of each tool call; `orchestration.blender: false` in your profile
  turns it off. With `enforcement.learning_loop` on (it is off by default), a
  background process also notes failed tool calls there.
- **Files the commands write.** Plans, reports and step records go under
  `.apothem/` in your project by default. Commands that change your files or run
  tools do so under your Claude Code permissions.
- **The engine.** The plugin carries the whole Apothem engine in `lib/`. It
  changes the settings of Claude Code or another tool only when one of its own
  commands, such as `apothem install`, is run.

## What it sends

- The hooks send nothing over the network.
- Step records go to an OpenTelemetry collector only if you set
  `orchestration.trace_exporter` to `otlp`. The address comes from your
  OpenTelemetry environment variables, or is this machine if you set none.
- The link checker contacts websites only with `--check-external`.
- Commands look things up with the web tools and connectors Claude has. Audit
  commands can run a package audit tool, such as `npm audit`, which sends
  package names and versions to its service.
- Commands can also use your own tools, such as `git`, under your permissions.
  `/apothem:release` asks you before it merges or publishes anything.

## Turn it off

Set the environment variable `APOTHEM_HOOKS_DISABLE=1` to silence the hooks, or
disable the plugin with `/plugin`.

[Documentation](https://apothem.ahmedgad.com/docs) ·
[Report a problem](https://github.com/ahmed-g-gad/apothem/issues)
