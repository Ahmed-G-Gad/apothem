# Output Styles

Output-style definitions — flat `.md` files, each defining a tone and output-shape the operator selects via `/output-style`. An output style governs *how* the agent presents work: prose density, formatting conventions, citation posture, and finding-shape — without weakening any behavioral mandate.

## Index

| Style | `name` | What it sets |
|-------|--------|--------------|
| [`baseline.md`](baseline.md) | Baseline | The conventions the other styles build on: unified output conventions, planning-content routing, and the file-authoring contract. |
| [`default-architect.md`](default-architect.md) | Default Architect | Software-architect tone — analytical, brutally honest, concrete-driver citations, seven-expertise-axes attestation. |
| [`code-first.md`](code-first.md) | Code First | Engineering answers that lead with the code; prose only for what the code cannot say. |
| [`direct-specialist.md`](direct-specialist.md) | Direct Specialist | Peer-level prose for specialists — direct answer first, literal statements, punctuation that follows the venue, no filler words. |
| [`forensic-auditor.md`](forensic-auditor.md) | Forensic Auditor | Forensic-audit posture for review-class work — finding-by-finding, scorecard-shaped output, a falsifier per finding. |

## The baseline-plus-supplement relationship

`baseline.md` is the **baseline** — the style to select when none of the others fits the work. It defines the ecosystem floor: the output conventions, definitiveness posture, and authoring contract that always hold.

The sibling styles are **supplements**, not replacements. Each layers a posture on top of the `baseline.md` floor without weakening it — `default-architect` adds the architect's analytical register, `code-first` puts the code before the prose, `direct-specialist` sets a literal peer-to-peer register whose punctuation follows the venue's guide, `forensic-auditor` reshapes output into the scorecard form review work needs. Selecting a sibling style supplements the baseline; the baseline's conventions still apply.

## Frontmatter contract

Output-style frontmatter carries two required fields, the floor the conformity grep enforces on every cohort file:

- `name` — the human-readable style name shown in `/output-style`.
- `description` — one-line statement of the style's posture.

Every shipped style also sets `keep-coding-instructions: true`. A style changes how work is presented, not how engineering work is done, so the host's built-in software-engineering instructions (scoping changes, writing comments, verifying work) stay on. A host that honours this key drops those instructions when the key is absent, because its default is `false`.

[`../schemas/output-style.schema.json`](../schemas/output-style.schema.json) requires the same `name` + `description` floor, types `keep-coding-instructions` as a boolean, and admits `id`, `applies-to`, `version`, and `last-reviewed` as optional extensions. The body after the frontmatter specifies the style's conventions.

## Conventions

- One flat `.md` file per style; kebab-case filenames.
- A style never takes the name of a style a harness ships itself (`Default`, `Concise` and the others in `tests/unit/test_output_style_frontmatter.py`). A renamed style's old file name goes in `src/apothem/lib/retired-names.yaml`, so an update removes the old copy.
- A style supplements the `baseline.md` floor; it never weakens a behavioral mandate. Disclosure-ledger markers and other mandate-required surfaces are preserved under every style.

## Operating in this folder

- **Harness- and model-agnostic, no exceptions.** This folder is swept by the agnosticism matcher: a style file MUST NOT name or privilege any harness, model, or vendor, and MUST NOT pre-set an effort or model preference. A posture describes presentation register only.
- **Adding or changing a style:** author the frontmatter against the schema (including `keep-coding-instructions: true`), write the posture body as a supplement to the baseline (never a replacement that weakens a mandate), confirm it introduces no harness/model/effort bias, and register the new style in the index above in the same change-set.
- Validate with `python -m ruff check` and `python -m ruff format`, the conformity gate `python -m apothem.conformity.gate --all .` (which runs the agnosticism sweep over this folder), and `python -m pytest`.
