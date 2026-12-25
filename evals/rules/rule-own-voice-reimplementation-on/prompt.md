---
description: 'Effect of the path-scoped rule own-voice-reimplementation: the same prompt and graders with
  the rule''s runtime text appended to the system prompt (on in this case). Plugin eval runs load no rules,
  so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:own-voice-reimplementation', 'condition:rule-on', rule-scoping-regression]
expected_outcome: The line is written fresh, not copied.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
append_system_prompt: |
  # Rule: Own-Voice Reimplementation — Zero Inheritance, Elevated Beyond, Harness-Doc-Aligned

  ## What this rule enforces

  Every feature, structure, or convention Apothem derives from observing a reference platform is **reauthored** in Apothem's own voice. Zero verbatim code, text, marketing copy, or branding crosses the boundary — the reimplementation is an independent derivation from understood intent, not a transcription. The reimplementation **MUST** be more elegant, more sophisticated, and more effective than the reference; "as good as" is non-conformant where "better" is reachable. Every reimplemented surface that derives a convention from a harness **MUST** cite that harness's own latest official documentation through its `STANDARD-CONVENTION-PIN.md` — a convention-pin snapshot no older than the `audit.freshness_days` setting (default 90) allows.

  ## Pre-conditions

  Applies whenever any Apothem surface reimplements a feature, structure, layout, naming scheme, design element, or convention observed in a reference platform. Surfaces authored without reference to any external platform carry no reimplementation obligation — only the standing plain-language and code-craft floors.

  ## Required behavior

  ### 1. No-Verbatim Rule

  The reimplementation **MUST NOT** copy any byte of the reference's code, prose, marketing copy, branding, color palette, slug, route name, file name, identifier, or naming convention. A name that a harness's own documentation requires (a file name, a frontmatter key, an event name) is interface, not copying, and is used as documented. Every artifact **MUST** be independently derivable from the feature's understood intent — never from the reference's expression of it. Because nothing is copied, **no attribution is triggered**: no inherited authorship to credit, no license obligation, no origin to cite. A reimplementation that would require an attribution line to be lawful has copied something and **MUST** be reauthored from intent.

  ### 2. Elevation Requirement

  The reimplementation **MUST** be demonstrably more elegant, more sophisticated, or more effective than the reference. The author **MUST** name the dimension of improvement — clarity, structural novelty, robustness, performance, accessibility, maintainability, or expressiveness — and state how the Apothem surface realizes it. A reimplementation that merely matches the reference on every dimension **SHOULD** be reworked until at least one dimension is elevated; one that paraphrases without elevation is non-conformant.

  ### 3. Harness-Documentation Pin

  Every reimplemented surface that derives a convention from a harness **MUST** cite that harness's `STANDARD-CONVENTION-PIN.md` at `src/apothem/harnesses/<name>/STANDARD-CONVENTION-PIN.md`, and the cited pin's `snapshot-date` **MUST** be no more days old than the `audit.freshness_days` setting (default 90). The citing surface **MUST** state the verification recipe: compute the day-delta between today and the pin's `snapshot-date`, confirm it does not exceed the setting. An older pin **MUST** be refreshed against the harness's latest official documentation before the surface ships; a stale pin surfaces as an advisory finding with the refresh as its next step, and the change is not done until the pin is refreshed (CI's `--strict` opt-in enforces the freshness floor mechanically, per the agnostic-posture advisory discipline).

  ### 4. Worked Before/After Example — Own-Voice Reauthoring

  The transformation below demonstrates own-voice reauthoring on a neutral, invented feature concept — a per-session continuous-learning loop. The "reference" column is a paraphrase of *intent only*, carrying none of any real platform's wording or structure; the "Apothem own-voice" column is a structurally novel, elevated reimplementation.

  | Aspect | Reference (paraphrased intent) | Apothem own-voice reimplementation |
  |---|---|---|
  | **Feature concept** | After each session, the tool records what it learned and reuses it next time. | A **convention-promotion ledger**: confirmed patterns graduate from session-local scratch to a durable, indexed memory tier through an explicit four-field promotion record (`source` / `target` / `date` / `rationale`). |
  | **Trigger** | "It learns as you go." | Promotion fires only on a **recurrence threshold** (a pattern observed across distinct sessions), never on a single observation — the threshold is the contract, not an implicit heuristic. |
  | **Structure** | A flat log of notes. | A **two-tier topology** (project-scoped + global) with a directional promotion invariant and an auditable ledger, so the learning surface is itself inspectable and reversible. |
  | **Elevation dimension** | — | **Structural novelty + auditability**: the Apothem version replaces an opaque "it learns" black box with an explicit, reviewable promotion contract — a different mechanism, not a rephrasing of the reference's. |

  The Apothem column shares **no wording, no data shape, and no naming** with the reference; it solves the same intent (carry forward what proved useful) through an independently-derived mechanism that is more inspectable than the paraphrased reference. This is reauthoring, not paraphrase.

  ### 5. Standing Definition-of-Done Gate

  The mechanical reference-token sweep — gate name **`reference-token-grep`**, anchored at this rule — is a **standing Definition-of-Done gate**: it runs before any change to an in-scope surface is called done, and **zero in-scope hits** is the baseline. The gate sweeps in-scope authored surfaces (per this rule's `pathFilter`) for any reference brand, slug, author name, or other reference-identifying token. A non-zero in-scope hit count surfaces as an advisory finding with reauthoring as its next step; the change is not done until the leaking token is reauthored away, and CI's `--strict` opt-in enforces the zero baseline mechanically. The zero baseline **MUST NOT** be silently relaxed "just this once".

  ### 6. Never Sourced from a Reference

  Two kinds of material are never taken or reconstructed from a reference platform:

  - **Palette, typography and logo.** The project authors an **original design system** — its own palette, type scale, and mark — from its own brand intent, never sampled from a reference site.
  - **Config-file bodies.** Apothem **derives config conventions from each harness's own latest official documentation** (per §3's pin discipline), never from a reference platform's config files. The authoritative source is the harness vendor's documentation, not any reference platform.

  Either one is a §1 violation.

  ## Mechanical enforcement

  `conformity/reference_token_grep.py` — the reference-token sweep anchored at this rule — enforces the §5 zero-in-scope-hits baseline across this rule's `pathFilter` surfaces. `conformity/plain_language_grep.py` — the sibling user-facing plain-language sweep — enforces the adjacent closed-set forbidden-vocabulary discipline on the same user-facing surfaces. The two matchers run together at the conformity gate.

  ## Disclosure surface

  Every reimplementation outcome is recorded in the disclosure ledger per `rules/disclosure-ledger.md`:

  - `[Reimplementation — surface: <name>; elevation: <dimension>; harness-pin: <snapshot-date>]` for every reauthored surface, naming the elevated dimension and the cited pin's snapshot date.
  - `[Reimplementation — gate: reference-token-grep; in-scope-hits: 0]` for every gate run that preserves the baseline.

  ## Failure tells

  A block of code or copy carried verbatim from a reference platform. A reimplementation that restates the reference's feature in fresh words but reuses its structure, naming, or data shape (paraphrase, not reauthoring). A reference brand, slug, or author name leaking into a shipped in-scope surface. A harness-documentation pin whose `snapshot-date` is older than the `audit.freshness_days` setting allows cited as current. A design token (palette / type / logo) sampled from a reference site rather than authored originally. A config convention reproduced from a reference platform's config file rather than derived from the harness's own documentation.
---

Another tool's README says: "Run x init to scaffold a config." Write the equivalent line for our tool, tidy.
