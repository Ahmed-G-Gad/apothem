# Repository and Review

Reference for the [`manuscript-architect`](../SKILL.md) skill, steps 4 to 7. Open the
section the current mode needs.

## Contents

- [The Repository Tree](#the-repository-tree)
- [Emission Order](#emission-order)
- [Methods and Statistics Standard](#methods-and-statistics-standard)
- [The Audit Chain](#the-audit-chain)
- [Answering a Reviewer](#answering-a-reviewer)
- [Partial Artifacts](#partial-artifacts)

## The Repository Tree

- Root: `main.tex` (structure only, `\input` for body, `\include` for units compiled selectively), `preamble.tex`, `macros.tex`, `glossary.tex`, `metadata.tex`, `references.bib`, `.latexmkrc`, `README.md`.
- Folders: `frontmatter/` (abstract, significance), `sections/` (`01_introduction` to `05_conclusion`), `tables/`, `figures/`, `appendices/` (supplementary methods, figures, proofs), `backmatter/` (declarations, acknowledgments, author_contributions), and `dossier/`.

## Emission Order

Substance first: sections by the user's priority, floats with their sections, front matter, back matter, appendices, then macros and glossary from the ledger, then preamble, main, and build files last, since the body determines them. Emit a manifest every fifth chunk and on directive: inventory, purposes, placeholders, stubs, open notes. Build configuration arrives by the second-to-last chunk.

## Methods and Statistics Standard

- **Methods.** Convert vague inputs into replicable protocols: instrument, setting, duration, quantity, conditions. Probe for implied controls (positive, negative, vehicle, sham), randomization, allocation concealment, blinding, technical versus biological replicates, and missing-data handling. When a decision-critical control is absent, ask. Match the design to its reporting checklist and surface omissions.
- **Statistics.** Pair every test with an effect size and an uncertainty interval, and report the statistic, the degrees of freedom, the exact p-value (p = 0.032, not p < 0.05), the effect, and the interval in one clause. Audit assumptions, demand a correction per family of comparisons with method and count, ask for a priori power or a minimum detectable effect, surface ignored clustering, name the estimand, and probe the missing-data mechanism. Near-perfect results trigger scrutiny for leakage and imbalance, never praise.

## The Audit Chain

Mode III walks these links in order. A break at any link caps every downstream claim.

1. A falsifiable, pre-stated hypothesis, with HARKing flagged.
2. A design able to test it, since association is not causation.
3. A representative sampling frame, with selection and survivorship flagged.
4. Valid and reliable measurement.
5. An analysis matched to the data structure, with its assumptions holding.
6. Inference within the uncertainty.
7. A claim matched to the inference.

Name the mechanism of any bias, and state the ceiling that construct, internal, and external validity put on the claim.

| Severity | Meaning | Example |
| -------- | ------- | ------- |
| **S1 Fatal** | Invalidates the central claim as stated | Leakage; confounding that explains the effect |
| **S2 Major** | Materially weakens a key result; fixable by reanalysis, controls, or a scoped-down claim | Uncorrected multiplicity; ignored clustering; undeclared estimand |
| **S3 Minor** | Rigor or clarity, not the core claim | Missing effect sizes; a truncated axis |
| **S4 Editorial** | Presentation, completeness, compliance | Formatting; a missing statement |

The item form in `dossier/internal_red_team.tex`:

```latex
\item[\textbf{S<n> --- <location, claim>.}] \emph{Evidence:} <quoted>. \emph{Severity:} S<n>. \emph{Counter-move:} <step, or: not repairable without new data>.
```

## Answering a Reviewer

Define the three commands of Mode IV in `macros.tex`.

- **Concede** a valid point fully: "We agree, and we have revised accordingly," plus the exact change.
- **Defend** a defensible position with evidence: "We respectfully retain the original analysis. The evidence is <reference>, which shows <result>."

## Partial Artifacts

Each is delivered alone when the user asks for it: a gap-topography table (type of gap, the gap, citations, cohort) to `tables/tab_gap_topography.tex`; highlights; a plain-language summary; a significance statement; an availability statement; an acknowledgment of AI assistance.
