### Step 2: Ingest Prose

Lean ingestion (CM-12a, CM-24B): extract requirements into a compact numbered list. For normal runs, externalize to PLAN-NOTES.md; for `--dry-run`, keep the extraction in-memory only (no file writes). Deploy a Research Team (CM-25A) for skills scanning and codebase-pattern discovery. Return contract: structured findings, the `research` entry of the `agents.return_contract_tokens` setting, default 500, per agent (CM-25C), required fields (`status`, `findings`, `evidence`, `gaps`), explicit failure behavior (`status=failed` + reason + partial coverage).

- If resuming interrupted generation: Session Start Protocol (CM-14) — including rules from `rules/*.md`.
- Load rules (`rules/*.md`) and relevant skills.
- Read the suite's spec, or, under `--override`, the prose file. Under `--override` with neither, invoke the structured-inquiry channel to elicit it (delegate to the questions in `/plan-spec`'s Inquiry Cadence and Phase 6; up to the harness's own per-call limit; each option's body carries the three-segment annotation per `rules/interactive-questions.md` §3). Canonical input path: `<project-root>/.apothem/plans/{plan-suite-name}/_spec/spec.md`. Only a suite's own `_spec/spec.md` is authoritative for that suite — an `_inputs/` file (a `forge.md` still in elicitation, or a `review-findings.md` from `/plan-review`) is not a valid input and must be promoted first via `/plan-spec`. The directory boundary is suite-local (every suite has its own `_spec/` and `_inputs/` siblings inside its folder; no root-level `.apothem/plans/_spec/` or `.apothem/plans/_inputs/` exists); purpose vocabularies, promotion lifecycle, pre-suite bootstrap, and invariants are specified in `rules/context-management-scratch.md` §2 "Plan-Workflow Directories". Under `--override`, if no prose is supplied or the prose body is empty, STOP and invoke the structured-inquiry channel: question `No prose input was supplied; how should generation proceed?`; header `Prose input`; options:
  - `Run guided elicitation (Recommended)`:
    rationale: Delegates to the questions `/plan-spec` asks, which settle every gap and produce a spec-grade prose at `_spec/spec.md` ready for generation.
    recommendation: recommended — cites class 5 rule citation: `commands/plan-spec.md` Inquiry Cadence and Phase 6 (the canonical mechanism for transforming raw input into spec-grade prose) and class 6 observed-state: empty prose produces vague plans that fail downstream conformity checks.
    default-pointer: Run guided elicitation — safe because the Forge produces a structurally-decomposed specification that downstream generation consumes without ambiguity.
  - `Type a minimal description now`:
    rationale: User supplies the description via Other-text; generation operates on the user-provided minimal input directly.
    recommendation: acceptable
    default-pointer: Run guided elicitation — minimal-description input may produce vague phase decomposition; the Forge protocol surfaces the gaps the minimal input leaves implicit.
  - `Abort until prose is supplied`:
    rationale: Halts generation; the next invocation waits for the user to supply prose at the canonical path.
    recommendation: acceptable
    default-pointer: Run guided elicitation — aborting forces a re-bootstrap; running the elicitation protocol produces the prose in the same session.
  `multiSelect: false`.
- Identify Mode, Seriousness, Domain from flags / prose / user.
- [OVERHAUL mode]: verify a target project or corpus exists. If no project context is available, invoke the structured-inquiry channel: question `Which target project / corpus should the overhaul plan operate on?`; header `Target repo`; options:
  - `Current working directory (Recommended)`:
    rationale: Uses the CWD as the target repository root, matching the user's invocation context.
    recommendation: recommended — cites class 6 observed-state: the user invoked the command from a specific directory, indicating that directory is the intended target.
    default-pointer: Current working directory — safe because the CWD is the user's explicit invocation context and reflects their immediate intent.
  - `Path I will specify`:
    rationale: User supplies a repository path via Other-text; generation operates on the user-named alternative.
    recommendation: acceptable
    default-pointer: Current working directory — out-of-context paths require additional verification; the CWD is the immediately-verified target.
  - `Abort until a repository is set up`:
    rationale: Halts generation; the next invocation waits for the user to set up a target repository.
    recommendation: acceptable
    default-pointer: Current working directory — aborting forces a re-bootstrap; the CWD path is the immediately-resumable target.
  `multiSelect: false`.
- Parse thoroughly — expand "e.g.", "etc.", "..." to general patterns.
- Maintain ALL original nuances.

### Step 3: Discovery — User Clarification Batches

Deploy a Research Team (CM-25A) for parallel discovery. Externalize decisions to PLAN-NOTES.md continuously (CM-24B). Apply the thinking steps and ideation techniques per seriousness scaling (cognitive identity rule, Section 2). Apply Preamble §10.2 Strategic Decision-Making for significant architectural decisions. **Every clarification question routes through the structured-inquiry channel** — group related decisions into thematic batches (up to the harness's own per-call limit); the implicit Other option is the free-text escape when the decision space is open-ended (CM-2 + `rules/interactive-questions.md`).

**3.1 — Clarify the Core.** Real problem, context, prior attempts, real users, the one thing that makes everything easier, blind spots, constraints, fears, communication style. Deploy step 1 (**set the obvious answer aside**) on the stated problem — what is the obvious framing everyone would adopt? Discard it. Probe for the deeper structure.

**3.2 — Root Causes and Risks.** [OVERHAUL] diagnose failures. Reusable patterns. Hidden assumptions. Top 3 failure risks. Constraining beliefs. Deploy the **Living Systems Lens** — if this project were a living organism, what evolutionary pressure created it? What would kill it? Deploy the **Historical Saboteur** — how was the same problem solved in a radically different era? What did they understand that we have forgotten? Retrieve that lost knowledge and re-weaponize it. Deploy the **Villain Frame** — who would oppose this idea and why? State the strongest objection as its holder would, then answer it or change the idea; what does it reveal about this project's structural vulnerabilities?

**3.3 — Evaluate Options.** Map all outcomes. Risk-reward lens. The one critical question before committing. Deploy step 2 (**look from another field**) — reframe the core problem through at least one foreign discipline. Apply the **Constraint Paradox** — what extreme constraint would paradoxically produce a superior solution? Apply step 4 (**combine what has not been combined**) — force a synthesis between the core problem and a concept from a distant domain; what emergent framing results?

**3.4 — Separate Scope.** Must-have vs. add-later (YAGNI). Fastest path to first result. Biggest mistake. What is being overthought. Week-by-week roadmap. Deploy the **Second-Order Narrative** — what will this project change about how people think, feel, relate, or organize beyond its first-order utility? Apply step 5 (**ask for elegance**) — does the problem framing itself have conceptual elegance, or is it merely functional? Deploy the **100-Year Zoom** — from a century forward, what would historians say was the obvious scope decision people in this moment were too close to see?

**3.5 — Resolve Ambiguities.** Continue until every ambiguity is settled: ask about the ones that are genuinely uncertain and change the plan, decide the rest from the evidence, and record each of those as an AGENT-INFERRED decision with its reason. When the user declines further questions, decide what is left the same way, except the required categories of `rules/authority-inquiry.md`, which stay open until answered. Apply step 3 (**invert an assumption**) to the core assumptions the design rests on (three is a sound default) — invert each and evaluate whether the inversion reveals a stronger design direction.

### Step 5: Generate Infrastructure Files

Deploy a parallel Generation Team (CM-25A — one agent per file; return contract: confirmation + path, the `generation` entry of the `agents.return_contract_tokens` setting, default 1000). Assess file size before generation (CM-23A) — if any infrastructure file is expected to exceed the `files.large_output_lines` setting (default 500 lines), use the incremental generation protocol (CM-23B). After generation, summarize-and-release (CM-24B).

**Scale-tier classification.** Before laying the infrastructure, classify the suite's scale tier (small / medium / large) by the size bands in `rules/canonical-layout-reporting-tiers.md` §7.1, or by the `plan.phase_tiers` and `plan.spec_tiers` settings when the profile sets them. Where the engine is available, `apothem.lib.plan_tiers.classify_tier(phase_count, spec_count)` does the same. The governing tier is the higher of the phase-dimension and spec-dimension tiers, and it drives the validation cadence, indexing (`MASTER-INDEX.md` at medium+), and decomposition (phase-grouped at medium, sub-suite federation at large) the infrastructure files below must reflect. When either count sits within ±10% of a boundary, route the classification through the structured-inquiry channel per `rules/authority-inquiry.md` rather than silently picking.

- **`PREAMBLE.md`** — context, standards, architecture, naming, workflow mandates (referencing TM-N by number), checklists, session protocols, problem-solving protocol.
- **`MASTER-PLAN.md`** — title, versioning, decisions, phase index, dependency graph, roadmap, risks, future extensions.
- **`PROGRESS.md`** — bounded status ledger: status, counts, review summary with scorecard grades (initialized as pending — populated after Step 7), tracker, Phase Output Registry (initialized empty for all phases), Resumption Contract (initialized with project conventions; next action set to "Complete phase file generation — Step 6"), files, decisions, next steps. After Step 6, update the Resumption Contract with the actual Phase 01 path. Do not paste long audit logs here; link to REPORT.md or `_outputs/`.
- **`PLAN-NOTES.md`** — bounded decision ledger: source prose path, task, decisions (DO NOT RE-ASK), gap analysis, Q&A batches, update tracker, user preferences. Use rolling summaries and backlinks for long evidence or historical detail.
- **`_outputs/` convention** — reserve as the suite-local durable-output surface for future `/plan-audit`, `/plan-review`, `/plan-execute`, and persisted status artifacts. Empty directories need not be force-tracked unless the host convention uses marker files.
