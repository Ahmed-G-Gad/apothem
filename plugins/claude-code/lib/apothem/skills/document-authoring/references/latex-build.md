# LaTeX Build Canon

Reference for the [`document-authoring`](../SKILL.md) skill, steps 3 to 5, and for the
`manuscript-architect`, `thesis-architect` and `monograph-architect` skills, which emit
LaTeX source by these rules. File layout, label meaning, supplements and publishing are
in [`latex-structure.md`](latex-structure.md); this file holds the preambles, the source
conventions, the build files and the audit. A class or template from the outlet, the
press or the institution wins: keep it, add only the packages it lacks, and disclose each
one.

## Contents

- [Pick the Variant](#pick-the-variant)
- [Load Order](#load-order)
- [Article Preamble](#article-preamble)
- [Thesis Preamble](#thesis-preamble)
- [Book Preamble](#book-preamble)
- [Engine Variants](#engine-variants)
- [Source Conventions](#source-conventions)
- [Label Prefixes](#label-prefixes)
- [Mathematics and Formal Statements](#mathematics-and-formal-statements)
- [Tables and Figures](#tables-and-figures)
- [Algorithms](#algorithms)
- [Bibliography](#bibliography)
- [Citation Style and Locale](#citation-style-and-locale)
- [File Headers](#file-headers)
- [Build Files](#build-files)
- [Markers for What Is Missing](#markers-for-what-is-missing)
- [Compile Audit](#compile-audit)
- [What Changes Between Versions](#what-changes-between-versions)

## Pick the Variant

| | Article | Thesis | Book |
| - | ------- | ------ | ---- |
| Used by | `manuscript-architect` | `thesis-architect` | `monograph-architect` |
| Class | `article`, 11pt, A4 | The institution's, else `report` | `book`; `scrbook` or `memoir` when the press layout needs them |
| Preamble files | One `preamble.tex` | `packages`, `theorems`, `macros`, `cref-names`, optional `glossary` | One `preamble/preamble.tex` |
| Citations | natbib, numeric | natbib, author-year, round | natbib, author-year, round |
| Statements numbered within | section | section | chapter |
| Algorithms | On stated need | `algorithm2e` | A custom `algorithm` float with `algpseudocode` |
| Emitted | Last, before main and the build files | After the bibliography, before `main.tex` | Last among the source files |

The preamble comes late in every variant because the body decides what it needs. Add a
package only on a stated need and disclose it. No silent omission, reordering or
substitution.

## Load Order

Most packages tolerate any order. These do not:

1. `fontenc` before accented text, `microtype` after the text font.
2. `babel` before `csquotes`.
3. `xcolor` with the `table` option before `tikz`. It is the single place colour is
   loaded, so `colortbl` is never loaded on its own.
4. `caption` before `subcaption`. The obsolete `subfigure` is never loaded.
5. `natbib` before `hyperref`, or citation links break.
6. `hyperref` late, with one `\hypersetup`.
7. `cleveref` last of the reference machinery, after `hyperref` and after every package
   that defines a float or a counter. `algorithm2e` after `cleveref` breaks its `\cref`.
8. `\newtheorem` after `cleveref`, so that statements which share one counter still print
   their own names.

## Article Preamble

```latex
\documentclass[11pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage[english]{babel}
\usepackage{csquotes}
\usepackage{mathpazo}
\usepackage{upgreek}
\usepackage{microtype}
\usepackage{geometry}
\geometry{margin=1in}
\usepackage{setspace}
\usepackage{indentfirst}
\usepackage{fancyhdr}
\usepackage{lastpage}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[R]{\thepage\ of \pageref{LastPage}}
\usepackage{amsmath}
\usepackage{amssymb}
\usepackage{amsthm}
\usepackage{mathtools}
\usepackage[table]{xcolor}
\usepackage{graphicx}
\usepackage{float}
\usepackage{caption}
\usepackage{subcaption}
\usepackage{tikz}
\usepackage{booktabs}
\usepackage{array}
\usepackage{tabularx}
\usepackage{longtable}
\usepackage{multirow}
\usepackage{makecell}
\usepackage{pdflscape}
\usepackage{siunitx}
\sisetup{detect-all, separate-uncertainty, round-mode=none}
\usepackage{enumitem}
\usepackage{marginnote}
\usepackage{enotez}
\usepackage{lineno}          % \linenumbers in review copies only
\usepackage{soul}
\usepackage{etoolbox}
\usepackage[numbers,sort&compress]{natbib}
\usepackage{hyperref}
\hypersetup{colorlinks=true, linkcolor=black, citecolor=black, urlcolor=blue, breaklinks=true}
\usepackage{cleveref}

\theoremstyle{plain}
\newtheorem{theorem}{Theorem}[section]
\newtheorem{lemma}[theorem]{Lemma}
\newtheorem{corollary}[theorem]{Corollary}
\newtheorem{proposition}[theorem]{Proposition}
\newtheorem{conjecture}[theorem]{Conjecture}
\theoremstyle{definition}
\newtheorem{definition}[theorem]{Definition}
\newtheorem{assumption}[theorem]{Assumption}
\newtheorem{hypothesis}[theorem]{Hypothesis}
\newtheorem{notation}[theorem]{Notation}
\newtheorem{example}[theorem]{Example}
\newtheorem{construction}[theorem]{Construction}
\theoremstyle{remark}
\newtheorem{remark}[theorem]{Remark}
\newtheorem{claim}[theorem]{Claim}

\crefname{conjecture}{conjecture}{conjectures}
\crefname{assumption}{assumption}{assumptions}
\crefname{hypothesis}{hypothesis}{hypotheses}
\crefname{notation}{notation}{notations}
\crefname{construction}{construction}{constructions}
\crefname{claim}{claim}{claims}

\bibliographystyle{plainnat}
```

Set the babel option, the natbib options and the bibliography style from
[Citation Style and Locale](#citation-style-and-locale). Review tooling stays off in a
submission build: `draftwatermark` commented out, `\linenumbers` in review copies only.
On a stated need: titlesec, algorithm, algpseudocode, listings, minted (needs shell
escape), mhchem, chemfig, seqsplit, glossaries, ragged2e, marginfix, epstopdf.

## Thesis Preamble

`preamble/packages.tex` keeps this order, minimal and justified. The conditional block
stays before `hyperref` and holds only what the discipline needs.

```latex
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage[english]{babel}
\usepackage{csquotes}
\usepackage{lmodern}
\usepackage{microtype}
\usepackage[a4paper,margin=1in]{geometry}
\usepackage{setspace}
\usepackage{amsmath}
\usepackage{amssymb}
\usepackage{amsthm}
\usepackage{mathtools}
\usepackage[table]{xcolor}
\usepackage{graphicx}
\usepackage{float}
\usepackage{caption}
\usepackage{subcaption}
\usepackage{booktabs}
\usepackage{tabularx}
\usepackage{multirow}
\usepackage{enumitem}
\usepackage{seqsplit}
\usepackage[round,authoryear]{natbib}
% Conditional: siunitx, listings or minted, pgfplots, tikz-cd, physics
\usepackage[ruled,vlined]{algorithm2e}
\usepackage[colorlinks=true]{hyperref}
\hypersetup{linkcolor=black, citecolor=black, urlcolor=blue}
\usepackage{cleveref}
```

`preamble/theorems.tex` holds a closed family on one counter. A new kind needs the
author's word and a line here.

```latex
\theoremstyle{plain}
\newtheorem{theorem}{Theorem}[section]
\newtheorem{lemma}[theorem]{Lemma}
\newtheorem{corollary}[theorem]{Corollary}
\newtheorem{proposition}[theorem]{Proposition}
\newtheorem{characterization}[theorem]{Characterization}
\newtheorem{property}[theorem]{Property}
\newtheorem{problem}[theorem]{Problem}
\newtheorem{hypothesis}[theorem]{Hypothesis}
\theoremstyle{definition}
\newtheorem{definition}[theorem]{Definition}
\newtheorem{example}[theorem]{Example}
\newtheorem{examplesanddefinitions}[theorem]{Examples and Definitions}
\newtheorem{notation}[theorem]{Notation}
\newtheorem{assumption}[theorem]{Assumption}
\theoremstyle{remark}
\newtheorem{remark}[theorem]{Remark}
```

`preamble/macros.tex` holds every shorthand, harvested from the body and pruned when a
name falls out of use. Never define one inline.

```latex
\DeclareMathOperator*{\argmin}{arg\,min}
\DeclareMathOperator*{\argmax}{arg\,max}
\DeclareMathOperator{\tr}{tr}
\DeclareMathOperator{\diag}{diag}
\newcommand{\R}{\mathbb{R}}
\newcommand{\N}{\mathbb{N}}
\newcommand{\Z}{\mathbb{Z}}
\newcommand{\E}{\mathbb{E}}
\newcommand{\todo}[1]{\textcolor{red}{[TODO: #1]}}
\newcommand{\refneeded}[1]{\textcolor{red}{[REFERENCE NEEDED: #1]}}
```

`preamble/cref-names.tex` holds the `\crefname` pairs of the types in use, and
`main.tex` inputs it immediately after `\begin{document}`. Above about ten acronyms, load
`glossaries-extra`; below that, define each one in parentheses on first use.

## Book Preamble

```latex
\documentclass[11pt,oneside,openright]{book}

% --- ENCODING ---
\usepackage[T1]{fontenc}     % 8-bit output encoding, correct hyphenation
\usepackage[utf8]{inputenc}  % redundant on current LaTeX, kept for portability

% --- FONTS (pdfLaTeX) ---
\usepackage{mathpazo}        % Palatino text and matching math
\usepackage[scaled=0.95]{helvet}
\usepackage{microtype}       % after the fonts

% --- LANGUAGE ---
\usepackage[english]{babel}

% --- MATHEMATICS ---
\usepackage{amsmath}
\usepackage{amssymb}
\usepackage{mathtools}
\usepackage{amsthm}
\usepackage{thmtools}

% --- LAYOUT ---
\usepackage[a4paper,margin=1in]{geometry} % set the press trim here
\usepackage{setspace}
\usepackage{titlesec}
\usepackage{fancyhdr}

% --- GRAPHICS AND COLOUR ---
\usepackage{graphicx}
\usepackage[table]{xcolor}   % before tikz
\usepackage{tikz}
\usetikzlibrary{positioning,arrows.meta,calc}
\usepackage{pgfplots}
\pgfplotsset{compat=1.18}    % pin to the installed version

% --- TABLES ---
\usepackage{booktabs}
\usepackage{tabularx}

% --- TEXT UTILITIES (optional: prune what the manuscript does not use) ---
\usepackage{csquotes}
\usepackage{ragged2e}
\usepackage{enotez}          % endnotes, if the press wants them
\usepackage{seqsplit}
\usepackage{soul}

% --- INDEX (toggle together with \printindex in main.tex) ---
\usepackage{imakeidx}
\makeindex[intoc]

% --- BIBLIOGRAPHY (before hyperref) ---
\usepackage[round,authoryear]{natbib}

% --- ALGORITHMS (a custom float; never load algorithm or algorithm2e beside it) ---
\usepackage{float}
\usepackage{algpseudocode}
\newfloat{algorithm}{htbp}{loa}[chapter]
\floatname{algorithm}{Algorithm}

% --- CROSS-REFERENCES AND LINKS ---
\usepackage{hyperref}
\hypersetup{colorlinks=true, linkcolor=black, citecolor=black,
  urlcolor=black, pdfborder={0 0 0}}
\usepackage{cleveref}        % last of the reference machinery
\crefname{algorithm}{algorithm}{algorithms}

% --- DRAFT WATERMARK (optional; comment out for the final build) ---
% \usepackage{draftwatermark}
% \SetWatermarkText{DRAFT}\SetWatermarkScale{1}\SetWatermarkColor[gray]{0.92}

% --- FORMAL STATEMENTS: fourteen, one shared counter, numbered within chapter ---
\theoremstyle{plain}
\newtheorem{theorem}{Theorem}[chapter]
\newtheorem{lemma}[theorem]{Lemma}
\newtheorem{corollary}[theorem]{Corollary}
\newtheorem{proposition}[theorem]{Proposition}
\newtheorem{characterization}[theorem]{Characterization}
\newtheorem{property}[theorem]{Property}
\newtheorem{problem}[theorem]{Problem}
\newtheorem{hypothesis}[theorem]{Hypothesis}
\theoremstyle{definition}
\newtheorem{definition}[theorem]{Definition}
\newtheorem{notation}[theorem]{Notation}
\newtheorem{assumption}[theorem]{Assumption}
\newtheorem{example}[theorem]{Example}
\newtheorem{ExamplesandDefinitions}[theorem]{Examples and Definitions}
\theoremstyle{remark}
\newtheorem{remark}[theorem]{Remark}
\crefname{ExamplesandDefinitions}{examples and definitions}{examples and definitions}
```

Place `\printindex` in `main.tex` only together with the index lines above. Toggling one
without the other breaks the build.

## Engine Variants

pdfLaTeX is the default. Use XeLaTeX or LuaLaTeX for non-Latin scripts, OpenType features
or a system font the outlet names, declare the engine, and change these in one pass:

1. Drop `inputenc`, `fontenc` and the pdfLaTeX font packages, and load the text font in
   their place.
2. Drop `amssymb`, which redefines symbols that `unicode-math` already holds, and load the
   math font after `mathtools`.
3. Set the engine in the build file.

```latex
\usepackage{fontspec}                  % in place of the encoding and font blocks
\setmainfont{TeX Gyre Pagella}
\usepackage{microtype}
```

```latex
\usepackage{unicode-math}              % after amsmath and mathtools, without amssymb
\setmathfont{TeX Gyre Pagella Math}
```

Every other block and the load order stay.

## Source Conventions

- **One sentence per source line.** It keeps a diff readable and changes nothing in the
  output. Hard-wrap only at a clause break past 120 characters, with a two-space indent.
- UTF-8, LF line endings, no trailing spaces, and comments only for a decision that is not
  obvious.
- **References to floats, sections and statements go through `\cref`**, or `\Cref` at the
  start of a sentence. Several targets go in one call, `\cref{fig:a,fig:b}`. A number is
  never typed by hand.
- A chapter or section file never loads a package and never opens the document. A
  standalone submission file may carry a minimal preamble, declared.
- Escape the literal specials: `&`, `%`, `$`, `#`, `_`, `{`, `}`, `~`, `^` and the
  backslash. Quotes are `` ` `` and `'` in pairs, ranges use `--`, a parenthetical break
  uses `---`, and `~` ties a structural word to its number and an initial to a surname.
- Addresses go in `\url` and long identifiers in `\seqsplit`.
- **Porting prose, Markdown or a word-processor export** keeps every datum, label and
  footnote. Emphasis becomes `\emph{}`, lists become `itemize` or `enumerate`, headings
  become sectioning commands, and the body is reflowed to one sentence per line. Plant the
  variant's query marker where the source is ambiguous.

## Label Prefixes

A label sits immediately after the `\caption`, or after the opener of its section or
statement. It is unique across files and stable under reordering.

| Object | Prefix | Object | Prefix |
| ------ | ------ | ------ | ------ |
| Chapter, section, subsection | `chap:` `sec:` `subsec:` | Theorem, lemma, corollary | `thm:` `lem:` `cor:` |
| Figure, table, equation | `fig:` `tab:` `eq:` | Proposition; property | `prop:`; `prty:` |
| Algorithm, appendix | `alg:` `app:` | Characterization, problem, hypothesis | `char:` `prob:` `hyp:` |
| Definition | `def:`, or `defn:` in a book | Notation, example, examples and definitions | `notn:` `ex:` `exdef:` |
| Assumption | `assum:`, or `ass:` in a thesis | Remark | `rem:` |

`prty:` differs from `prop:` on purpose. A project that already has a scheme keeps it.

## Mathematics and Formal Statements

- Inline math for a scalar, display math for a derivation. Number what is referenced, and
  only that. Explain an equation in words at first use.
- Define each symbol at first use and keep it for the whole document. `\operatorname{}`
  for an unnamed operator, one alphabet per class of object (`\mathbb`, `\mathcal`,
  `\mathbf`), `\colon` in `f\colon X \to Y`, and `\dots` unless another form is meant.
- Quantities go through siunitx: `\num`, `\qty`, `\unit`. `\SI` and `\si` are the older
  names. A quantity range uses the word "to".
- Use only the environments the variant declares. A field addition enters the preamble and
  the `\crefname` list in one pass, disclosed.
- Proofs use the amsthm `proof` environment. Name a target that is not adjacent,
  `\begin{proof}[Proof of \cref{thm:main}]`, and close a proof that ends in a display with
  `\qedhere`.
- Every formal statement earns its place: an argument uses it, or it teaches something in
  its chapter.
- Species, genes and foreign phrases are italic, proteins upright, and each entity has one
  name.

## Tables and Figures

- **Tables:** `\toprule`, `\midrule`, `\bottomrule` and partial `\cmidrule(lr){2-4}`. No
  vertical rules and no `\hline`. Units go in the header row, numeric columns use
  `S[table-format=...]`, and a wide table is set landscape or across pages.
- **Figures:** a float with `\centering`, `\caption[short]{long}` and a label. The caption
  stands alone: a title or a claim, a description, and a legend that resolves every symbol.
  "The staged filter halves the error rate above the threshold" is a caption; "Results" is
  not. Vector sources, with `.png` for photographs only.
- **Every float is referenced in the text.** An unreferenced float is a defect.
- Draw structural and relational figures in TikZ with relative placement
  (`right=of input`), so that they survive revision. Complex figures carry a text
  description in a comment.
- **Never invent figure content.** An asset not yet supplied becomes a labelled stub
  precise enough to draw from, for example
  `% [INSERT SCHEMATIC: cross-section, three labelled stages, flow left to right; data pending.]`
- An outside asset carries its provenance beside it:
  `% [PERMISSION: source = <work, figure>; licence = <name>; status = <cleared on date>]`.
- Externalize a table, figure or algorithm to `tables/tab-<slug>.tex`,
  `figures/fig-<slug>.tex` or `algorithms/alg-<slug>.tex` when it runs to about a dozen
  source lines, exceeds ten rows, spans pages, is reused, or merits its own review. An
  article uses `tab_<slug>.tex` and `fig_<slug>.tex`.

The integrity floor for charts (truncated axes, missing error bars, unsafe palettes) is in
`skills/research-suite/references/figure-integrity.md`.

## Algorithms

Pseudocode, not raw source. Real code goes to an appendix or a repository. State inputs,
outputs, initialization, invariants and termination, and pair the algorithm with prose on
its mechanism, the assumptions built into it, and where it degrades.

```latex
\begin{algorithm}[!htbp]
  \caption{Staged filtering with early exit.}\label{alg:staged-filter}
  \begin{algorithmic}[1]
    \Require input set $S$, threshold $\tau$
    \Ensure filtered set $S'$
    \State $S' \gets \emptyset$
    \For{each $x \in S$}
      \If{$\mathrm{score}(x) \geq \tau$}
        \State $S' \gets S' \cup \{x\}$
      \EndIf
    \EndFor
    \State \Return $S'$
  \end{algorithmic}
\end{algorithm}
```

This is the book form. A thesis writes the same content in `algorithm2e` syntax.

## Bibliography

- One database: `references.bib` for an article or a book, `bib/references.bib` for a
  thesis. It holds entries only, and every citation resolves to one complete entry.
- natbib with BibTeX is the default: `\citet` in text, `\citep` in parentheses, `\citep[see][p.~12]{key}` with a locator.
- **Entry floor:** the right type with its required fields, a DOI over a URL, proper nouns
  protected with braces, page ranges with `--`. Keys follow `lastnameYYYYkeyword`.
- Remove duplicates before adding. On a key collision, report it and never overwrite
  silently.
- **Switch to biblatex with biber only** when the outlet supplies a biblatex style, the
  author authorizes it, or the work needs several reference lists, multilingual sorting or
  programmable formatting. Change the package, the build program and the print command
  together.

A key, a DOI or an author is never invented. An entry nobody could verify is a stub, per
[Markers for What Is Missing](#markers-for-what-is-missing).

## Citation Style and Locale

Detect the style from a sample of the references or from the outlet. With no signal, ask;
never settle on one silently. The outlet's own instructions win.

| Style | natbib options | Style file |
| ----- | -------------- | ---------- |
| Vancouver, ICMJE | `numbers,sort&compress` | `unsrtnat` or `vancouver` |
| IEEE | `numbers,square,sort&compress` | An IEEE numeric style |
| AMA 11th, Nature | `numbers,super,sort&compress` | The matching numeric style |
| APA 7th, Harvard | `authoryear,round` | The matching author-year style |
| Chicago author-date | `authoryear` | The matching author-year style |

Use `\citep` and `\citet` under an author-year style, and `\citep` and `\cite` under a
numeric one. Set `\bibliographystyle` to match.

Detect the locale from spelling (analyze or analyse), quotes, the serial comma and dates.
Realize it through one babel option with csquotes after it: `american`, `british`,
`australian` or `canadian`. Confirm Canadian house spelling with the outlet.

## File Headers

Every emitted `.tex` file opens with a banner that names its real dependencies. An
article uses the short form, a book the long one, and a thesis states the input order in
the header of `main.tex`.

```latex
% File: <relative/path>   Purpose: <one line>
% Depends on: <preamble.tex, ...>   Last updated: <yyyy-mm-dd>
```

```latex
% ============================================================
% File: <path/from/project-root>
% Role: <one line on what this file contains>
% Depends on: <preamble, other inputs, or "nothing">
% ============================================================
```

## Build Files

Emit them with the first scaffold or by the second-to-last unit, and again on a structural
change.

```perl
# .latexmkrc: $pdf_mode is 1 for pdfLaTeX, 4 for LuaLaTeX, 5 for XeLaTeX
$pdf_mode = 1;
$bibtex_use = 2;             # with biblatex, latexmk runs biber by itself
@default_files = ('main.tex');
$clean_ext = 'bbl idx ind ilg run.xml bcf synctex.gz';
```

```makefile
# Makefile: convenience targets
MAIN = main
.PHONY: all clean watch
all: ; latexmk $(MAIN).tex
watch: ; latexmk -pvc $(MAIN).tex
clean: ; latexmk -C && rm -f $(MAIN).bbl $(MAIN).idx $(MAIN).ind $(MAIN).ilg
```

By hand: pdflatex, bibtex, pdflatex, pdflatex. Shell escape stays off unless a package
needs it, and then the reason is stated. `README.md` records the compile order, the
package needs and a short map of the tree.

## Markers for What Is Missing

A missing fact stays visible in the source. Each skill keeps its own set, and a document
uses one set only.

| Missing | Article | Thesis | Book |
| ------- | ------- | ------ | ---- |
| A number | `\textcolor{red}{\textbf{[VALUE: description, units]}}` | `\todo{...}` with the demand put to the author | `% [STAT: <description>]` |
| A source | A stub entry, below | `\cite{REF-REQUIRED-<descriptor>}`, `% TODO: locate reference`, `\refneeded{...}` | `% [REF: <description>]` and a stub entry marked `% TODO: verify full bibliographic data before press.` |
| A check | `[UNVERIFIED]`, hedged in the prose | "I cannot confirm this." to the author | `% [VERIFY: <claim>]` |
| An answer from the author | The clarification round | The clarification round | `% QUERY: <question>` |

```bibtex
@misc{REF-<bounded-temporal-key>,
  note = {PLACEHOLDER --- <what the source is, time window>, resolve before submission}
}
```

## Compile Audit

Run it silently on every file before it is shown. Repair a failure, or state it with its
severity. Never emit it unremarked.

1. The header banner is present and its dependencies are real.
2. Every `\begin` has its `\end`, and braces balance.
3. Every command traces to a loaded package, and no package sits outside the variant's set
   without a disclosed reason.
4. No preamble fragment in a body file.
5. Every label carries its prefix, every reference resolves, and references go through
   `\cref`.
6. Every citation has an entry or a stub in the same reply.
7. One sentence per line.
8. Only the variant's environments, each statement used.
9. Every missing value is marked, and no number is invented.
10. Every float has a caption, a label and a reference in the text, and larger floats are
    in their own files.
11. The input order of `main.tex` matches the order the text claims.
12. The locale, the citation style, the acronyms and the terms match the ones registered.

In a document above about 80 pages or five chapters, audit labels, citations, acronyms and
notation across files every three chapters.

## What Changes Between Versions

A package interface, a style edition or an outlet rule can change; a definition in
mathematics does not. Check the first kind at its owner: package documentation on CTAN,
core behaviour in the LaTeX Project's documentation, submission rules on the outlet's or
press's current author page, and citation rules with the style's owner. Without web access,
mark the claim and say so. Never write a version-specific claim into a document as
permanent.

Known moving parts: `inputenc` is redundant on current LaTeX and kept for portability;
`pgfplots` pins `compat` to the installed version; `draftwatermark` changed its commands
between major versions. Alternatives to offer on request and never switch to silently:
`zref-clever` for cleveref, `tabularray` for booktabs with tabularx, `newpxtext` with
`newpxmath` for mathpazo, and biblatex with biber for natbib.
