# Suite Resolution

Which plan suite a `/plan` stage works on when the user gives no path. Every
stage that takes an optional suite path reads this file for that case, before
it runs any other check.

## Which suite

Choose the most recently modified suite under the host project's
`<project-root>/.apothem/plans/` directory, skipping quick plans (folders whose
entry file's frontmatter reads `kind: quick`) and research suites (only a folder
holding `MASTER-PLAN.md` or `_spec/spec.md` is a plan suite). State that
resolution explicitly.

## No suite found

When that directory is missing or holds no suite, the project has no plan yet.
Emit this single definitive line and stop, without running the stage's
predecessor check:

`No plan suite found under <project-root>/.apothem/plans/ — run /plan-spec (or /plan <mission>) to start one`

A project with no suite is never sent to a later stage's predecessor. A stage
that names its own answer for a missing suite gives that answer instead.

## Bindings

- **Drives →** ● The default suite of `/plan-review`, `/plan-design`, `/plan-audit`, `/plan-verify`, `/plan-execute`, `/plan-status` and `/plan-amend`.
- **Satisfies →** ● One resolution rule for every stage, so two stages never pick different suites.
- **Established by ↑** ● `skills/plan-suite/SKILL.md` (the skill this file belongs to).
- **Cross-bound with ↔** ↔ `rules/canonical-layout.md` §8 (what a project keeps under `.apothem/`).
