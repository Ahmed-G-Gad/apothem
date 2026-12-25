# Apothem for Antigravity

This plugin adds planning, research, review and audit commands, helper agents,
skills and working rules to the Antigravity CLI, App and IDE. They come from
your Apothem profile, so your other AI tools can share the same setup.

## What is inside

| Folder | Holds |
| ------ | ----- |
| `skills/` | Skills, and Apothem's commands as skills |
| `rules/` | Working rules; five are always on, and the others load by file path |
| `agents/` | Helper agents for separate tasks, such as a code review |
| `.apothem/support/` | Templates the skills read, and hook files for reference |

The plugin registers no hooks and no MCP servers.

## Try it

- "Interview me about this project, then write a phased plan."
- "Review my latest changes and list problems by severity."
- "Research this question in depth and cite every source."

## Install, update and remove

You need Python 3.10 or newer with the `click` and `rich` packages. To run
through `npx`, you also need Node.js.

```bash
npx @ahmed-g-gad/apothem install --harness antigravity
npx @ahmed-g-gad/apothem update --harness antigravity
npx @ahmed-g-gad/apothem uninstall --harness antigravity
```

An update replaces the files in this folder. Put your own settings in
`~/.config/apothem/profile.yaml` instead of editing them here.

Documentation: <https://apothem.ahmedgad.com/docs/harnesses/antigravity>
