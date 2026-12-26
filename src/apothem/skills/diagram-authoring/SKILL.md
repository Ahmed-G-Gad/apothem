---
name: "diagram-authoring"
version: "0.2.0"
updated: "2026-12-20"
description: "Draws and renders diagrams and charts. Use for 'draw a diagram' or 'chart this'. Research models: research-theory; UI: ui-design."
archetype: "authoring-template"
userInvocable: true
argument-hint: "[diagram subject] [--notation auto|declarative|data-driven] [--format svg|png|pdf]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep, WebSearch"
---

## Purpose

Author a picture that answers a question (a flowchart, sequence, state machine, class or entity model, timeline, mind map, or a data-driven chart such as bar, line, scatter, network, hierarchy, or map) and render it to a shareable image through one pipeline:

**decide whether a picture helps → pick the type from the question → write a typed source → validate → render → look at the result → export.**

A diagram is validated before it renders and checked after, so a broken or unreadable image never replaces a good one, and it is exported in both vector and raster form so it travels into any document.

## Detection Signal

The user asks to draw or author a diagram, names a diagram type (flowchart, sequence, state, class, entity, timeline, mind map, architecture), asks for a chart or graph of a dataset, asks to render diagram source to an image, or asks to export a diagram to a file format. A figure for a document also routes here; `document-authoring` embeds the result.

## Non-Goals

- **Not a bundled renderer.** It drives whatever renderer the host provides (a command-line diagram tool, a headless browser, or a render service), found per `rules/host-discovery.md`; where none exists the gap is reported.
- **Not one notation for everything.** A declarative diagram grammar suits relationships, flows, and states; a data-chart grammar suits quantities.
- **Not a chart style guide when the host has one.** When the host offers a built-in chart or data-visualization skill, hand palette, marks, and layout choices to it and keep the validation, accessibility, and export steps here; otherwise use the style guidance below.
- **Not an unvalidated emitter.** Source that fails validation is reported with the offending construct, never rendered into a broken image.
- **When not to use.** A research conceptual model belongs to research-theory; interface design to ui-design.

## Before Drawing

- **Discover** the host's renderer, its invocation, any built-in chart skill, and the project's figure folder per `rules/host-discovery.md`, recording where each was found.
- **Keep diagrams current.** Each diagram source carries its source of truth and a verification date per `rules/visual-leverage.md`, so the picture reflects the current state, not a planned or stale one.

## Procedure

### 1. Decide Whether a Picture Helps

Ask first whether a table or a sentence would serve better. A comparison of a few items across a few attributes is a table; a single relationship is a sentence. Draw only when the reader needs to see structure, flow, change, or distribution at a glance.

### 2. Pick the Type From the Question

| The question the reader asks | Type |
|------------------------------|------|
| What happens, in what order, and who does it? | Sequence or flowchart |
| What states can it be in, and what moves it between them? | State diagram |
| What parts exist and how do they relate? | Class, entity, or architecture diagram |
| When does each thing happen? | Timeline |
| How do ideas branch from one topic? | Mind map |
| How do values compare, change, or spread? | Bar, line, scatter, or distribution chart |
| How are many items connected or nested? | Network or hierarchy chart |
| Where are things? | Map |

Under `--notation auto` (default) the type follows the question; when two fit, ask. Record the choice and why.

### 3. Write a Typed Source

Write the source in a text notation that can be validated and diffed. For a data chart, bind the supplied or discovered dataset to axes, scales, marks, and colour so the same data always yields the same picture, and meet `skills/research-suite/references/figure-integrity.md` (baselines, named intervals, raw observations, gaps, colour scales, non-colour cues) before rendering. A figure that illustrates rather than measures is labelled as illustrative. Give every figure an accessible title and a one-sentence description of what it shows.

Use one shared style helper per project (fonts, sizes, palette, line weights) so every figure matches; create it once if the project has none.

### 4. Validate, Then Render

Parse the source before any render. On an error, report the offending construct and stop. Render with the discovered renderer. When the render reports a recoverable error (a layout overflow, an unsupported construct), repair and re-render up to the `diagram.repair_rounds` setting (default 1) times, then report the failure. A failed render never overwrites an earlier good image.

### 5. Look at the Result

Open the rendered image in a browser or image viewer and check it at full size and at the small size it will appear in the document: labels readable, nothing clipped or overlapping, colour not the only cue. Fix what the look reveals before export.

### 6. Export and Emit

Export vector (SVG or PDF) and raster (PNG) unless `--format` names one. Run the pre-emission gate per `rules/pre-emission-gate.md` against the source and image. Emit the source, the images, the type choice with its reason, and the recommended next move.

## Arguments

- `[diagram subject]` — the structure or dataset to depict, in plain words.
- `--notation auto|declarative|data-driven` — notation family (default: `auto`, chosen from the question).
- `--format svg|png|pdf` — export format (default: vector plus raster).

## Return Contract

The diagram **source** (text, diffable, with its source of truth and verification date), the rendered **images**, the **type choice and reason**, the **look check** result at both sizes, and a single `## Recommended Next Step`. The same subject, dataset, and notation give the same source per `rules/dynamism.md`; the rendered bytes may vary with the renderer version, which is recorded.

## Foundational Stanzas

### Refusal & Escalation

REFUSE work beyond authoring and rendering a diagram: name what was refused and the boundary crossed, and offer a way forward through the structured-inquiry channel per `rules/interactive-questions.md`. REFUSE to emit an image from source that failed validation. REFUSE to invent the data a chart plots.

### Output Surface

Diagram source and images land where the user names, or in the project's figure folder, or a plan suite's working folder, per `rules/host-discovery.md` and `rules/context-management-scratch.md` §2. The diagram describes its subject in the project's own domain language per `rules/operational-mandates.md` "Coherent Product".

### New Files

A new file follows the project's own conventions, found per `rules/host-discovery.md`; the skill runs the project's own tools, never Apothem's.

### Structured Inquiry on Ambiguity

An unclear diagram type, dataset shape, target format, or rendering surface goes to the structured-inquiry channel with a rationale, a recommendation, and a default pointer per `rules/interactive-questions.md` §3. The dataset is supplied or discovered, never invented.

## Recommended Next Step

**Embed the diagram's source, not only its image,** in the document that uses it, so the picture stays diffable and can be re-rendered when the subject changes.

## Bindings

- **Drives →** ● Every diagram and chart authored and rendered in the project. ● The validate-then-render-then-look contract that gates every image. ◐ The document-authoring skill, which embeds this skill's output.
- **Satisfies →** ● `skills/README.md` registry row "diagram-authoring" (skills/ class). ● `rules/visual-leverage.md` (diagrams carry their source of truth and a verification date).
- **Established by ↑** ● `CLAUDE.md` Source Layout (skills/ folder-with-`SKILL.md` class). ● `CLAUDE.md` Ambiguity Handling (structured inquiry over invention). ● `rules/agnostic-posture.md` (no harness-specific defaults).
- **Gated by ←** ● A discovered renderer (a missing one is reported). ● The host's inquiry, edit, and shell tools. ● A stated subject, and for a chart, a supplied or discovered dataset.
- **Cross-bound with ↔** ↔ `rules/visual-leverage.md` (when a picture helps, and keeping it current). ↔ `rules/dynamism.md` (same input, same source). ↔ `skills/research-suite/references/figure-integrity.md` (the honesty and accessibility floor for data charts). ↔ `skills/document-authoring/SKILL.md` (embeds this skill's output). ↔ `skills/ui-design/SKILL.md` (interface mockups, not diagrams). ↔ `skills/media-authoring/SKILL.md` (pictures that move or have sound, not stills).
