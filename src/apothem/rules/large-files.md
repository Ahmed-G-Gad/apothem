---
name: "large-files"
description: "Size-aware reading and writing: locate before reading and read targeted segments; write a large file section by section with appends, never in one call; and deliver a set of small linked files, one job each, rather than one bulky file, at every seriousness level. Size bands come from a setting."
pathFilter: "**/.apothem/**, **/.plans/**, **/docs/**"
alwaysApply: false
---

# Rule: Large Files — Read in Segments, Write in Sections, Prefer Small Linked Parts

## Purpose

Keep reading and writing proportional to the work. A large file read whole crowds the context; a large file written in one call risks silent truncation; one bulky artifact is hard to review, resume and reuse. This rule sets one size scale for both directions and makes small linked parts the default shape of any deliverable.

## Obligations

### 1. Size bands

The bands come from the `files.size_tiers` setting (default: small under 200 lines, medium 200–500, large 500–1,500, massive over 1,500). Assess the size before reading or writing:

| Band | Reading | Writing |
|---|---|---|
| **Small** | A full read MAY proceed. | One write; no special handling. |
| **Medium** | Prefer segment reads for scoped tasks. | One write, checked for truncation; on a cut-off, switch to section appends. |
| **Large** | Locate first; read only the cited ranges. | Plan the sections first; write section by section. |
| **Massive** | Map the structure first; a full read only when every section is needed, recorded per §2.3. | Section plan, progress tracking and coherence checks between sections are mandatory — and first ask whether it should be several files (§4). |

### 2. Reading

**2.1 — Locate before reading.** When the task names an identifier, heading or symbol, search for it first and read the cited range with a small buffer; search again before widening. A named target MUST NOT trigger a full read.

**2.2 — Map structure first.** List sibling files and search for headings, signatures and frontmatter fields; descend into a body only when the mapped structure shows it is needed.

**2.3 — Segment discipline.** Size each segment to the question, track which ranges are covered, and do not re-read an overlapping range without reason. Record every full read of a large or massive file in the disclosure ledger per `rules/disclosure-ledger.md` (path, band, reason).

### 3. Writing

**3.1 — Plan the sections.** Before writing, list every section with an estimated length, the cross-reference points between sections, and the heading, voice and formatting conventions that hold throughout. Externalize the plan to a scratch note or state it.

**3.2 — First write, then appends.** The first write carries the header or metadata, the outline where one applies, and the first section in full. Each later section is appended after the last line of existing content, keeping the same conventions. Never regenerate content already written; append only.

**3.3 — Transition integrity.** At each boundary, check that the previous section's end and the new section's start read as one document, that numbering (sections, lists, figures, tables) stays continuous, and that every forward reference made earlier is satisfied.

**3.4 — Completion check.** After the final append, read the whole file (for a file too large for one pass, read in overlapping segments so each transition is seen), confirm a proper ending, and confirm the section count matches the plan. The result is coherent in structure, narrative, references and format.

**3.5 — Recovery.** If writing is interrupted, record where (which section, what remains). On resuming, read the tail of the file, continue from the exact point without restarting or duplicating, and run the §3.3 check at the recovery boundary.

### 4. Small linked artifacts, never one bulky file

At every seriousness level, a deliverable of any kind — code, a document, a plan, a study, a dataset description, a design — is a set of small files with one job each, joined by an index, rather than one bulky file:

- **An index file** names each part, its job, and the order to read it.
- **Each part** does one job, stands on its own, and links back to the index and to the parts it depends on.
- **Split by job, not by length.** A part that does two jobs splits; two parts that are always read together merge.
- **No orphans.** Every part is reachable from the index; a part nothing reaches is linked or removed (`rules/systemic-participation.md`).

A single file is right when the content is one job and fits the medium band. The host project's existing layout wins over this default; follow it per `rules/host-discovery.md`.

## Seriousness Scaling

| Level | Behavior |
| ----- | -------- |
| EXPLORING | Size awareness; segment reads encouraged on large files; basic section appends for large writes. |
| PERSONAL_USE | Size assessment and locate-before-read from medium up; section plan recommended for large writes. |
| SHARED | Segment-only reads on large files, with full reads recorded; mandatory section plan and transition checks for large writes. |
| PUBLIC_LAUNCH | All of the above, plus the completion check (§3.4) with overlapping reads for massive files; coherence failures block completion. |

The levels scale how files are read and written (§1–§3). §4, small linked artifacts, applies at every level unchanged.

## Anti-Patterns

- **DON'T** read a whole file when a search plus one segment answers the question.
- **DON'T** write a massive file in one call — **BECAUSE** it risks silent truncation with no recovery path.
- **DON'T** regenerate earlier sections when appending — **BECAUSE** it wastes context and drifts from the content already written.
- **DON'T** append without reading the tail of the existing content — **BECAUSE** transitions jar and numbering breaks.
- **DON'T** grow one bulky file when the content has several jobs — **BECAUSE** small linked parts are easier to review, resume and reuse.

## Bindings

- **Drives →** ● Every read of a non-trivial file (the §1 assessment and the §2 locate-before-read protocol). ● Every large write (section plan, appends, transition and completion checks). ● The small-linked-parts shape of every deliverable (§4).
- **Satisfies →** ● The read side and the write side of context-budget discipline at `rules/context-management.md` §7.
- **Established by ↑** ● `rules/context-management.md` §7 (demand loading and pressure signals). ● The user's direction that no deliverable be one bulky file.
- **Gated by ←** ● The `pathFilter` (workspace, plan and docs trees) and `rules/apothem-rule-index.md` (the loading surfaces). ● The `files.size_tiers` setting. ● `rules/clean-room-generation.md` §2 (what to write is settled before how to write it safely).
- **Cross-bound with ↔** ↔ `rules/context-management.md` (the compaction triggers at the large-output line count; demand loading). ↔ `rules/context-management-protocol.md` (the budget, pressure-signal and tool-call calibration this rule operationalizes). ↔ `rules/clean-room-generation.md` (what to write, before this rule's how). ↔ `rules/token-efficiency-rewrite.md` (the read-side and always-on rewrite tier this rule complements). ↔ `rules/token-budget-discipline.md` (the same budget gradient on rule bodies). ↔ `rules/code-craft-markdown.md` (long Markdown follows the §3 append protocol). ↔ `rules/operational-mandates.md` (the large-file mandate points here). ↔ `rules/tool-use-discipline.md` (locate-before-read is the observe step at the file tier). ↔ `rules/tool-use-discipline-failure-tells.md` (the act-without-observe tell is a skipped §2.1). ↔ `rules/stage-files.md` (each stage writes one small file in the chain). ↔ `rules/systemic-participation.md` (no orphan part).
