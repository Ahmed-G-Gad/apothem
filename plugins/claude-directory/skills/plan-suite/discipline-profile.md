# Plan Suite Discipline Profile

Part of the plan-suite template; [`master-template.md`](master-template.md) is the entry index. A plan suite serves any kind of work: software, writing, research, design, data, operations, teaching material. Apothem ships no fixed per-field bundles of tools and standards. Each suite records its own profile at `{suite}/_inputs/discipline-profile.md`, and every stage reads that profile instead of assuming one field's habits.

`/plan-spec` writes the profile while it frames the work; `/plan-generate` copies its standards into `PREAMBLE.md` §3 and §5; `/plan-verify` and `/plan-execute` take their checks and reviewer from it. For research work, the research pipeline's own profile at `skills/research-suite/references/discipline-profile.md` holds the extra fields a study needs (method family, evidence norms, venue); a plan suite that plans a study links to that profile rather than copying it.

## Fields

| Field | What it records | Where it comes from |
|---|---|---|
| Field and kind of work | The discipline and what the deliverable is | The mission, then the host project's own files, then a question to the user |
| Toolchain | The languages, formats, build and check tools the host already uses | The host's config and manifest files, found per `rules/host-discovery.md`; never a default list |
| Standards | The conventions and quality bar the deliverable follows: style guides, reporting checklists, accessibility or regulatory norms | The host's guides, the field's current published guidance (cited and dated), the user |
| Checks | How each kind of output is shown to work: tests, builds, proofs, readings, measurements, reviews | The toolchain and standards above |
| Reviewer | Who approves the work: the senior practitioner of this field whose approval defines done, and any human sign-off the work needs (`rules/human-sign-off.md`) | The user and the stakes of the work |
| Run-for-real form | How the built thing is exercised the way its user will meet it: launched, opened in a browser or desktop session, read aloud, piloted | The kind of work and what the harness can drive |
| Skipped stages | Each stage of `rules/stage-files.md` §1 the work does not need, with its reason | The mission; the user confirms |

A field the host, the sources and the user cannot settle stays open as a `TODO(clarify)` line and goes to the user through the structured-inquiry channel per `rules/authority-inquiry.md`. Nothing in the profile is guessed.

## Checks

- Every field is filled or carries a `TODO(clarify)` line with the question asked.
- The toolchain names only tools the host uses or the user chose.
- The reviewer is a role in the task's field, not a fixed job title from another field.
