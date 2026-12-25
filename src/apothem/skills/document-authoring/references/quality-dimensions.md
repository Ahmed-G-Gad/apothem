# Quality Dimensions Checklist

Reference for the [`document-authoring`](../SKILL.md) skill, step 7, and for every surface that writes or reviews a long text: `/research-paper` Phase 5, the axes of `/research-review`, the readiness and closing checks of `/plan-verify`, `/projectify` conversions, and `teaching-pack`. One shared list, so a document, a plan, a paper and a converted project are held to the same bar.

Run it as a checklist. Each row is answered **met**, **not met** with the location and the fix, or **not applicable** with a reason. A row is not skipped silently, and a row answered from memory instead of from the text is not met. Apply only the rows the document's kind warrants: a one-page memo needs no proofs, and a proof needs no mockups.

## Contents

- [Substance](#substance)
- [Rigor and evidence](#rigor-and-evidence)
- [Formal content](#formal-content)
- [Visuals](#visuals)
- [Structure](#structure)
- [Language and readability](#language-and-readability)
- [References](#references)
- [Integrity and readiness](#integrity-and-readiness)

## Substance

| Dimension | Check |
|---|---|
| Aim | The question or purpose is stated once, early, and every section serves it. |
| Motivation | The need is shown before the answer: what goes wrong today, and why the existing answers fall short. |
| Contribution | What is new and for whom is stated in one sentence; novelty claims pass `skills/research-suite/references/novelty-check.md`, component by component. |
| Significance | The text says why the result matters, to whom, and why it is worth noticing beside the closest and the founding work, with evidence, not adjectives. |
| Substance | There is enough in it for its length and audience: every part adds a fact, a result or a decision, and none could be cut without loss. |
| Depth | The technical depth fits the reader: a specialist could check or act on it, and no step the argument needs is skipped or waved through. |
| Insight | Findings are interpreted: the text says what a result means, not only what it is. |
| Scope | What is in and out is stated; claims stay inside it. |
| Applicability | Where the result applies, how far it generalizes, where it does not hold, and what it costs to use (time, compute, money, skill). |
| Ambition | The bar matches the audience or venue named; a weaker target is a recorded choice, not a default. |

## Rigor and evidence

| Dimension | Check |
|---|---|
| Claims | Every load-bearing claim has its evidence beside it: a result, a proof, a citation or a worked example. |
| Correctness | Facts, numbers and reasoning were rechecked against their source or by recomputing, not read over. |
| Exceptions | Known counter-cases, failure modes and limits are stated next to the claim they bound. |
| Method | The method can be followed and repeated from the text and its supplement. |
| Comparison | Baselines are the strongest current ones; the benchmark set is varied and includes cases expected to refute the claim. |
| Statistics | Effects carry their size and uncertainty; the unit of analysis is the independent unit. |
| Robustness | Sensitivity, ablation and stress results are reported where the claim depends on a choice. |
| Complexity | Time and memory costs are stated where a method is proposed. |
| Reproducibility | Data, code, versions and seeds are named, or their absence is explained. |

## Formal content

| Dimension | Check |
|---|---|
| Definitions | The problem has an informal statement a newcomer can follow and, where the field expects one, a formal one. |
| Premises | Assumptions and hypotheses are listed where they are used. |
| Notation | Each symbol is defined before use, used with one meaning, and listed in a notation table when there are many. |
| Equations | Equations are numbered when referenced; dimensions and units agree. |
| Proofs | Each theorem states its assumptions; each step is justified; long proofs move to an appendix with a sketch in the body. |
| Pseudocode | Algorithms that the text describes in prose also appear as pseudocode when the reader must implement them. |
| Intuition | A hard idea gets a plain picture first (an analogy, a sketch or a small case), and the formal statement after it. |
| Examples | A worked or numerical example shows the idea on a small case before the general one. |

## Visuals

| Dimension | Check |
|---|---|
| Need | Each figure, table, chart, diagram or map answers a question the prose names; none is decoration. |
| Honesty | Encodings do not mislead; intervals are named; images disclose processing (`skills/research-suite/references/figure-integrity.md`). |
| Precision | Axes, units, labels and legends are present and readable at the printed size and without colour. |
| Captions | A caption says what to see, so the figure stands alone. |
| Consistency | One style, palette and notation across all visuals; composite figures share scales where compared. |
| Source | Each visual has a source file and is rendered through `skills/diagram-authoring/SKILL.md` or the project's own tool. |

## Structure

| Dimension | Check |
|---|---|
| Order | The reader goes from premise to conclusion without jumping back; each section opens with what it will show. |
| Headings | Headings say what the section establishes, at one level of detail per level. |
| Modularity | One file per chapter or major section; shared preamble, macros and authorship block (`references/latex-structure.md`). |
| Redundancy | Each idea is stated in full once and referenced elsewhere; shared material such as the author list lives in one place. |
| Uniform form | Things of one kind have one fixed form: verdicts, decisions, results, names, tables and style. The same input is reported the same way each time. |
| Coherence | No two sections contradict each other; terms, numbers and symbols match across sections, captions and appendices. |
| Length | Length fits the venue or reader; material a main argument does not need moves to an appendix or supplement. |
| Cross-references | Every reference to a section, figure, table, equation or appendix resolves. |

## Language and readability

| Dimension | Check |
|---|---|
| Clarity | A reader one field away follows each paragraph on the first reading. |
| Familiarity | The text starts from what the reader already knows, uses the names the field uses, and ties each new idea to a known one. |
| Plain words | A common word is used where it is exact; a term of art is kept only where it is the exact term, and explained at first use for readers outside the field. |
| Acronyms | Each acronym is defined once, at first use, and used the same way after; rare acronyms are spelled out. |
| Terms | One concept keeps one term throughout; synonyms for a defined term are replaced. |
| Precision | Quantities carry numbers and units; vague qualifiers are replaced with the measured value. |
| Concision | Sentences carry one main claim; filler, stacked clauses and repeated qualifiers are cut. |
| Voice | The tone is objective and formal for the genre; claims are firm where the evidence is firm and hedged only where it is not. |
| Wording | The prose reads as natural human writing, not template text; awkward or ornate phrasing is rewritten plainly. |
| Proofreading | Spelling, grammar, punctuation and number formatting are consistent with the chosen style. |

## References

| Dimension | Check |
|---|---|
| Need | Every claim that is not common knowledge or shown in the text carries a citation. |
| Support | Each citation supports the sentence it is attached to, checked against the source. |
| Authority | Sources are primary or peer reviewed where such sources exist; a weaker open source never stands in for a published one. |
| Currency | Recent work from the field is cited; an old source is kept for a reason. |
| Bibliography | No duplicates, consistent fields and style, every entry cited and every citation listed (`skills/paper-toolkit/references/reference-style-pass.md`). |
| Credit | Prior work, data, tools and help are acknowledged. |

## Integrity and readiness

| Dimension | Check |
|---|---|
| Transparency | Limitations, deviations from plan, conflicts of interest and use of generative tools are disclosed where required. |
| Neutrality | No promotional language; products are named only where the method needs them. |
| Requirements | The venue's or reader's current requirements were fetched and each is met or marked not applicable. |
| Build | The built output was opened and looked at: pages, fonts, figures and equations render. |
| Polish | Layout, spacing and typography are consistent; nothing is clipped or overflowing. |

## Bindings

- **Drives →** ● The review step of `document-authoring`. ● The Clear, Definitive, Proportionate and Sound checks and the closing check of `/plan-verify`. ● The readability and clarity checks of `/research-paper` Phase 5 and `/research-review`. ● The quality check on every `/projectify` conversion output.
- **Satisfies →** ● The [`document-authoring`](../SKILL.md) skill's reference obligation (the checklist loads with the review step only).
- **Established by ↑** ● [`document-authoring/SKILL.md`](../SKILL.md) (the skill this reference extends). ● `rules/plain-language.md` (plain words over jargon).
- **Gated by ←** ● The document kind, which decides which rows apply.
- **Cross-bound with ↔** ↔ [`references/latex-structure.md`](latex-structure.md) (file layout for typeset documents). ↔ `skills/research-suite/references/novelty-check.md` (the contribution row). ↔ `skills/research-suite/references/figure-integrity.md` (the visual honesty row). ↔ `skills/paper-toolkit/references/reference-style-pass.md` (the bibliography row). ↔ `commands/projectify.md` (conversions checked against this list). ↔ `commands/plan-verify.md` (plan text and text deliverables checked against this list).
