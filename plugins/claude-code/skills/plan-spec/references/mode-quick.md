## Mode: `--quick` (Lightweight Plan-Local Write)

`--quick` is the lightweight path: one short plan in the project, with no elicitation phases. Forge mode (default, no `--quick`) and `--quick` mode are mutually exclusive: one per invocation. Forge mode produces a spec-grade `_spec/spec.md` after multi-phase elicitation; `--quick` mode produces a single project-local lightweight plan file in seconds.

### Behavior

1. **Resolve the current project root.** Walk upward from `pwd` to the nearest `.git/` parent; that ancestor is the project root. If no `.git/` exists anywhere up to the filesystem root, halt with structured inquiry per `rules/interactive-questions.md` §3 — `question`: `No .git directory found above the working directory. How should the lightweight plan-spec write proceed?`; `header`: `No .git found`; `multiSelect: false`; option set:
   - `Use this directory`:
     rationale: Treat the current `pwd` as the project root; the plan file lands at `<pwd>/.apothem/plans/<YYYY-MM-DD>-<kebab-slug>/plan.md`.
     recommendation: acceptable
     default-pointer: `Let me cd first` — safer because the operator may have invoked from a parent directory.
   - `Let me cd first (Recommended)`:
     rationale: Cancel and let the operator navigate to the actual project root, then re-invoke.
     recommendation: recommended — cites class 6 observed-state: most projects keep `.git/` at a deeper subtree than `pwd`; cd-then-retry preserves operator intent without silent assumption.
     default-pointer: `Let me cd first` — safe because cancellation is reversible.
   - `Create a new project here`:
     rationale: Run `git init` at `pwd` and proceed with the plan-write at the freshly-initialized project root.
     recommendation: acceptable
     default-pointer: `Let me cd first` — `git init` is reversible (`rm -rf .git`) but creates filesystem state the operator may not have intended.
   - `Cancel`:
     rationale: Abort the `/plan-spec --quick` invocation entirely; no filesystem effect.
     recommendation: acceptable
     default-pointer: `Let me cd first` — cancel is fully reversible.
2. **Refuse global-ecosystem paths.** If the resolved project root is any harness config root (e.g., `~/.claude/` on the claude_code harness) or any other global-ecosystem location (`~/.config/`, `/etc/`, vendored language-runtime trees), halt with an explicit refusal — `--quick` writes are project-local by design; global locations require explicit operator action through a separate path (`/plan-generate` for plan-suite work; direct file authoring for global-config work).
3. **Ensure `<project-root>/.apothem/plans/` exists.** Create the directory if absent. In a git project, run `git check-ignore -q .apothem/private`; when it fails, append the canonical snippet, the `.gitignore` block of `rules/canonical-layout.md` §8, and tell the user. A project that already ignores `.apothem/*` is left as it is.
4. **Compose the destination path.** The plan is a named folder holding one file: `<YYYY-MM-DD>-<kebab-slug>/plan.md` — `YYYY-MM-DD` is today's UTC date and `<kebab-slug>` is the operator-supplied slug, validated as kebab-case (`^[a-z0-9]+(-[a-z0-9]+)*$`). The folder is the same shape a full suite takes, so a quick plan can grow into a suite in place. When the folder already exists, ask whether to pick another slug or stop; never overwrite.
5. **Write `plan.md` with frontmatter.** Required fields, as `src/apothem/schemas/plan.schema.json` lists them: `title` (a human-readable title; the slug in words when none is given), `project` (the git remote address without any credential in it, else the project folder's name; never an absolute path, since the plan can be committed), `created` and `updated` (both today's UTC date, `YYYY-MM-DD`), `status` (`draft`), `tags` (array from `--tag` invocations; empty array if none), `supersedes` and `promotes-to` (both empty arrays). Add `kind` (`quick`): the marker every `/plan` stage tests to skip this folder when it picks a suite by default (`site/content/docs/reference/plans-discipline.mdx` §3). Check the frontmatter against that schema before writing; nothing validates it after the write.
6. **Print metadata-only output.** Emit four lines: absolute destination path, resolved project root, chosen folder and filename, one-line confirmation. Do NOT echo the plan body, Forge appendices, or any pipeline state — `--quick` is a single-shot write.

### Mutual Exclusivity

`--quick` is mutually exclusive with `--refine-existing` and with every six-phase Forge output (`_spec/spec.md`, `_inputs/concept-brief.md`, `_inputs/forge.md`, the five appendix files, the Handoff Manifest). When `--quick` is supplied, the Forge workflow at `## Workflow — Six Transformation Phases` does NOT execute; the command writes the single plan file and exits. When neither `--quick` nor a Forge-mode flag is supplied, the default Forge workflow executes per the six-phase protocol below.
