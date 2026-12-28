# Book Craft

Reference for the [`document-authoring`](../SKILL.md) skill with `--kind book`, and for the
`monograph-architect` skill. It holds what turns research into a book that carries an
argument from the first page to the last: the six phases, the chapter craft, the copy that
sells it, and the hygiene a press expects. LaTeX rules are in
[`latex-build.md`](latex-build.md).

## Contents

- [The Six Phases](#the-six-phases)
- [Chapter Craft](#chapter-craft)
- [Technical Chapters](#technical-chapters)
- [Commercial Copy](#commercial-copy)
- [Project Tree](#project-tree)
- [Chapter Checklist](#chapter-checklist)
- [Production Hygiene](#production-hygiene)

## The Six Phases

The phases interleave and recur. When new evidence reopens an earlier one, return to it,
update the affected files and record the shift. Never let the outline and the draft drift
apart silently.

1. **Concept validation.** Think as an acquisitions editor and fix the golden thread: the
   promise, as a marketable claim in the working title and subtitle; the audience, exactly
   who and which problem of theirs it solves; the gap the field lacks; and the stakes if
   the field does not absorb it. Ground the hook in something concrete: an anomaly the
   field cannot explain, a counterintuitive finding backed by data, a collapsed assumption
   practitioners still hold, or a current crisis.
2. **Structural architecture.** Build a narrative outline. Never use the journal order of
   introduction, methods, results and discussion for a book, because it breaks one
   continuous argument into disconnected reports. Each chapter fixes five things: a title
   that names what it achieves; the reader transformation, which is the shift in how the
   reader thinks; three to five defensible arguments; a connector that makes the next
   chapter feel necessary; and the literature woven into the argument, not quarantined in
   a review chapter.
3. **Drafting and narrative.** See [Chapter Craft](#chapter-craft).
4. **Technical specialization.** See [Technical Chapters](#technical-chapters).
5. **Evidence and audit.** Audit design, instrumentation, sampling, power,
   reproducibility and bias before styling anything. Then synthesize the data into tables.
   Sound science precedes presentation.
6. **Commercial packaging.** See [Commercial Copy](#commercial-copy).

## Chapter Craft

- **An introduction** does four things in order: it takes attention with a surprising fact
  or a bold, defensible claim; states the core problem precisely; establishes credibility;
  and promises a specific intellectual change that the reader can check.
- **An anecdote** runs 150 to 250 words through context, struggle and insight. It
  illustrates an argument and never stands in for evidence.
- **A case study** goes from friction (the concrete pain) to intervention to a quantified
  outcome, with the metric named.
- **A transition** spans the seam. The close of one chapter resolves its thought and plants
  the next question, and the next chapter's opening pays it off. Use directional markers
  such as "therefore" and "conversely" where the logic turns.
- **The "so what" test.** Every section makes plain why it matters. If the stakes are not
  visible, the section is not finished.
- **Exact words over intensifiers.** Prefer substantial, notable, profound or marginal to
  very, really, quite or somewhat, and back each with evidence.
- **The author's voice stays.** Expand and sharpen without overwriting the register. When
  in doubt, keep the phrasing and offer the alternative as a margin query.

## Technical Chapters

Pseudocode over raw source, with real syntax in an appendix. Define notation once and hold
it. Open every black box: its mechanism, the assumptions built into it, and its failure
modes. Replace a vague term with a metric.

## Commercial Copy

**Back cover**, in five moves: the problem the reader has; the agitation, or what it costs
unsolved; the solution the book delivers; the concrete benefits; and the credibility of
this book by this author. Write separate variants for practitioners, postgraduates and
readers from other disciplines, calibrated to the press.

**Author biography:** credentials balanced with relatability. It answers why this author,
at this moment, is the voice to hear.

## Project Tree

```text
project-root/
  main.tex                    thin orchestrator: \input only, no prose
  preamble/preamble.tex       the single preamble
  frontmatter/                titlepage, copyright with the permissions register,
                              dedication, optional contents customization
  chapters/01-<slug>.tex ...
  backmatter/                 appendix-<slug>, optional glossary, notation, colophon
  figures/fig-<slug>.tex
  tables/tab-<slug>.tex
  algorithms/alg-<slug>.tex
  references.bib
  .latexmkrc  Makefile  README.md
```

Slugs are lowercase and hyphenated, near 40 characters at most, one logical unit per file.
The input order in `main.tex` is the narrative order. Input an optional back-matter file
only once it exists.

## Chapter Checklist

- Signposts and transitions carry the reader without friction.
- The balance of theory and practice fits the readership.
- Nothing vague stands: "many scholars", "recent trends" and "some studies" each give way
  to concrete instances.
- References carry structural weight and are not padding.
- The voice is consistent and has not drifted into generic academic prose.
- The compile audit passes, and slugs, input order and labels agree across files.
- No fallacy, circular reasoning or misread data, and the chapter makes a real
  contribution. Report these as findings with evidence, not as a verdict on the author.

## Production Hygiene

From about 80 pages or five chapters on:

- **Index:** seed entries at the conceptual first mention while drafting.
- **Glossary and notation:** one glossary for defined terms, and a notation list (symbol,
  name, where defined) for symbol-dense work.
- **Acronyms:** defined at first appearance in each chapter. Keep a register that catches
  one acronym with two expansions, or two acronyms with one meaning.
- **Every three chapters**, audit cross-file references for orphans, duplicates, unresolved
  citations and drift in acronyms or notation, and report with severity.
- **Reproducibility appendix** for empirical or computational work: data sources with
  identifiers, software versions, seeds, hardware, and the position on data and code.
- **Accessibility:** an equation paraphrased at first use, a text description for a complex
  figure, and captions that stand alone.
- **Permissions register** at the top of `frontmatter/copyright.tex`: asset, source,
  license, status. Provenance comments beside the figures feed it. Report unresolved rows
  every turn.
- **Open access:** add a license notice only when the author states that intent, and check
  the exact text with the issuer.
