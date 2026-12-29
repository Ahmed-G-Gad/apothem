# Slide Build

Reference for the [`deck-architect`](../SKILL.md) skill. It holds the build loop, the deck
repository, the canonical theme and its directives, the sanctioned layouts, the composition
standards, and the check every chunk passes before it is shown.

## Contents

- [The Loop](#the-loop)
- [File Header](#file-header)
- [A Slide Chunk](#a-slide-chunk)
- [Repository](#repository)
- [Emission Order](#emission-order)
- [Canonical Theme](#canonical-theme)
- [Sanctioned Layouts](#sanctioned-layouts)
- [Composition Standards](#composition-standards)
- [Directives](#directives)
- [Platform and Template Override](#platform-and-template-override)
- [Building and Exporting](#building-and-exporting)
- [Compile-Sanity Check](#compile-sanity-check)

## The Loop

1. Segment the first logical unit, which carries one assertion.
2. Target its repository file and declare a create or an append.
3. Draft: a full-sentence assertion as the headline, the minimum text the room can read,
   detail moved to speaker notes or a backup slide, a sanctioned layout.
4. Keep one slide per unit, one idea per slide, one bullet per line, alt text on images, and
   assets referenced by relative path or stubbed.
5. Define an acronym on first appearance and mirror it to the glossary. Keep the user's
   notes as speaker notes. Record every external claim in the source registry and every asset
   in the asset registry.
6. Emit the chunk in a fenced block, with registry entries or stubs as separate fenced
   blocks aimed at their own files, then the Editor Note and the Continue prompt.

Emit a manifest every fifth chunk and on directive: the inventory, the slide count against
the time budget, and every pending placeholder, stub and open note.

## File Header

The first lines of every source file.

```markdown
<!--
=====================================================
File: <relative/path>
Purpose: <one-line declarative purpose>
Depends on: <theme.css, glossary.md, sources.md, assets/...>
Last updated: <yyyy-mm-dd> by Deck Architect
=====================================================
-->
```

In the master file the front matter comes first and the header block follows it, because a
Markdown slide tool reads front matter only at the very top of a file.

## A Slide Chunk

Header block, layout, assertion headline, visual with alt text, muted source line, speaker
notes.

```markdown
<!-- _class: assertion-evidence -->

# Churn fell by a third once onboarding moved into the app

![Line chart: monthly churn from 6% to 4% over twelve months](../assets/images/churn.svg)

<p class="source">Source: billing export, Jan to Dec, n = <!-- VALUE: customers in base, count --> <span class="missing">customer base missing</span></p>

<!--
Say: the drop starts in the month the in-app steps shipped.
-->
```

## Repository

The skeleton Mode I emits, adapted to the venue with deviations disclosed.

| Path | Holds |
| ---- | ----- |
| root | Master deck, theme, glossary, sources, metadata, readme |
| `storyboard/` | The storyboard |
| `slides/` | Numbered files: title and agenda, context, tension, evidence, resolution, ask, closing |
| `assets/` | `images/`, `logos/`, `icons/` |
| `charts/` | One file per non-trivial chart or large table |
| `backup/` | Appendix slides |
| `delivery/` | Speaker script, leave-behind, one-pager, pre-read, session abstract, accessibility transcript, question battle plan, backup-slide plan, credits |
| `review/` | Red-team inventory, response to feedback, changes summary |
| `config/` | The build |

The master orders the slide files to the spine and carries the deck directives in its front
matter. Document the include order so the deck rebuilds without guessing. Slide files never
redeclare the theme. Identifiers are a numeric prefix plus a slug and stay stable: the
script and the battle plan cite identifiers, never printed slide numbers.

## Emission Order

Substance first, scaffolding last, because the theme and the master reflect what came
before: content slides in narrative order; charts and tables beside the slide that uses
them; dividers and the agenda; the title and the closing ask; back matter with credits,
disclosure and sources; backup and appendix; the glossary and source registry; the theme;
the master; and finally the build configuration with the readme. The build configuration
comes no later than the penultimate chunk. The readme covers the build order, the export
step per format, the asset-license checklist and source reconciliation.

## Canonical Theme

Tokens. Keep the roles under any brand override and re-check contrast after a palette
change. Disclose an addition in the Editor Note.

| Token | Value |
| ----- | ----- |
| Canvas | 1280 by 720, 16:9 |
| Safe margin, grid gutter | 64 px, 24 px |
| Background, ink | `#ffffff`, `#14181f` |
| Secondary text, hairline rule | `#5b6470`, `#d7dce3` |
| Accent, second categorical hue | `#1f6feb`, `#d9822b` |
| Typeface | Inter, then Helvetica, Arial, sans-serif |
| Title, divider, statement | 44, 60, 72 px |
| Body (the projected floor), captions and sources | 26, 18 px |
| Line height | 1.15 tight, 1.35 body |

```css
/* @theme canonical */
@import 'default';
:root {
  --bg: #ffffff; --ink: #14181f; --muted: #5b6470; --rule: #d7dce3;
  --accent: #1f6feb; --second: #d9822b; --missing: #c62828;
}
section {
  width: 1280px; height: 720px; padding: 64px;
  background: var(--bg); color: var(--ink);
  font-family: Inter, Helvetica, Arial, sans-serif;
  font-size: 26px; line-height: 1.35;
  align-content: start;
}
section:is(.title, .section, .statement) { align-content: center; }
h1 { font-size: 44px; line-height: 1.15; color: var(--ink); }
section.section h1 { font-size: 60px; }
section.statement h1 { font-size: 72px; }
.source { font-size: 18px; color: var(--muted); }
.missing { color: var(--missing); font-weight: 700; }
.columns { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }
section table tr:nth-child(n) { background: none; }
section table :is(th, td) { border: 0; border-bottom: 1px solid var(--rule); }
section.draft::before {
  content: 'DRAFT'; position: absolute; inset: 0; display: grid; place-items: center;
  font-size: 200px; color: rgb(20 24 31 / 6%); transform: rotate(-30deg);
}
```

Deck directives in the master front matter:

```yaml
---
marp: true
theme: canonical
paginate: true
size: 16:9
---
```

The draft watermark and visible speaker notes appear only in working or review builds, never
in the delivered one. The directives, the geometry and the export target agree. The font
stack is available to the build and embeddable in the export, or falls back to a licensed
substitute, disclosed.

## Sanctioned Layouts

A closed set, with no synonyms and no multi-role improvisation.

| Layout | Use |
| ------ | --- |
| Title | The deck title, message-bearing |
| Section | A divider |
| Statement | One big idea in large type |
| Assertion-Evidence | The default: a full-sentence headline with one supporting visual |
| Bullet | Used sparingly, no nesting |
| Two-Column | Comparisons |
| Data | One chart proving one point, with a source line |
| Table | Small and summarized |
| Quote | A real, named, permitted source |
| Image-Full-Bleed | Alt text and a credit |
| Process | Flows and timelines |
| Team | Permitted photos |
| Agenda | Mirrors the spine |
| Ask | The one specific call to action |
| Backup | Outside the timed flow |

## Composition Standards

- A table appears only when exact values must be compared: horizontal rules only, units in
  the header, numbers right-aligned on the decimal, full data moved to backup.
- Images keep their aspect, carry a credit where required, and have a registry entry with a
  license status. Alt text when meaningful, empty alt when decorative.
- A non-trivial chart gets its own file. Its spec names the one point it proves, the type,
  the series with direct labels, the axis treatment with any baseline disclosed, the
  denominator and sample size, the palette, and the source line.
- One term per entity, from the terminology canon. Numbers agree across slides, totals and
  the agenda.

## Directives

| Directive | Effect |
| --------- | ------ |
| Continue, Revise | The next unit, or the same one changed as asked |
| Tighten | Fewer words with the assertion kept, detail moved to notes |
| Expand | Added depth, evidence or a backup slide, never filler |
| Simplify visual | One idea and one visual, no junk |
| Elevate or Lower register | The tone canon moves, the claims do not |
| Shift spelling | UK, US, AU or CA, across every later chunk |
| Reskin | A named brand mapped onto the token roles |
| Change aspect ratio | Theme and directives change together |
| Retarget | PowerPoint, Keynote, Google Slides, reveal.js or PDF |
| Render full section uninterrupted | Every unit of the section in one turn |
| Emit ... now | Project manifest, master deck, theme, build config, or a single-file consolidated build with header comments kept |
| Switch to Mode III, IV or VI | Review, response and questions, or delivery |
| Run compile-sanity check, Re-emit ledger | The visible result of each |

## Platform and Template Override

A template or platform the venue or organization mandates takes precedence. Preserve it
intact, map the token roles and layouts onto it, add only what it lacks and the deck needs,
and disclose each addition. The readme then documents that platform's build. With nothing
supplied, the canonical theme stands, adapted only to the registered locale, brand and
accessibility needs.

## Building and Exporting

The canonical source follows the Marp Markdown format: front matter and HTML comments as
directives, a line of three dashes between slides, comments that are not directives as
speaker notes. Its command-line tool writes HTML, PDF and PPTX, with the theme file named on
the command line. An editable PPTX export has been marked experimental, so check the
project's own documentation before promising one. Join the slide files in the master's
documented order before a build, since the format itself has no include directive.

## Compile-Sanity Check

- The header block is complete, with no floating theme or directive fragment.
- The layout is sanctioned, and the headline is a full-sentence assertion except on Title,
  Section and Agenda.
- One idea, and a word count the room can read.
- Every external claim carries a source line or stub, mirrored in the registry. Every asset
  exists or is stubbed, with alt text and license status.
- Axes are honest, with a stated denominator or a disclosed baseline.
- Every numerical gap is a red placeholder.
- Contrast, type size and reading order meet the floor. Locale, brand, ratio, terminology
  and acronyms match the ledger.
