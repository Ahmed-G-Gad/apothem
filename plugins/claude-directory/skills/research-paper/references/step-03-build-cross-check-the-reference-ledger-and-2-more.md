### Phase 3 — Build & Cross-Check the Reference Ledger

Assemble every in-text citation into the reference ledger at `{suite}/_inputs/reference-ledger.md`. Each entry carries: the source's authoritative locator (DOI for peer-reviewed work, permalink for official documentation, commit pin for code or archival snapshots); the bibliographic fields the venue style requires; and the back-link to the `/research-sources` source-ledger entry it derives from (R1, R4).

**Cross-check bidirectionally.** Every in-text citation has a reference-ledger entry, and every reference-ledger entry is cited at least once in the manuscript. An **orphan reference** (listed, never cited) and a **dangling citation** (cited, never listed) are both findings resolved here, before Phase 4. A citation the synthesis carried but whose source the ledger cannot locate routes through the structured-inquiry channel — it never lands as an unresolvable reference (R4). Format the list in the discovered or `--venue` citation style.

### Phase 4 — Adversarial Reference & Claim Verification

**Resolve every reference refute-by-default.** Route each through `agents/fact-checker.md`, which treats each citation as a phantom until the source resolves: it retrieves the reference at its recorded locator, confirms the locator returns a real source (a DOI that resolves, a permalink that loads, a commit pin that exists), and confirms the cited claim is actually supported by the retrieved source, not misattributed (R1). It records each source's integrity status with the index and the date, and a retracted or withdrawn source never lands as support (`skills/research-suite/references/search-record.md` §11). It assigns a cited verdict per reference:

- **`resolved`** — the locator returns a real source and the cited claim is supported. Only `resolved` references appear in the final list.
- **`misattributed`** — the source resolves but does not support the cited claim. Corrected to a supporting source, or the claim is removed (R4).
- **`phantom`** — the locator resolves to no retrievable source. Corrected to a resolvable source, or removed (R4).

When a cited reference is paywalled, login-gated, purchase-only, or otherwise unreachable after the retrieval attempt — distinct from a `phantom` whose locator resolves to nothing — do NOT silently swap it for a lower-trust accessible substitute or drop the claim it carries; trust outranks reachability. Instead, follow the order of `rules/authoritative-referencing-access.md` §2: the most direct tool, a lawful open copy, access already set up (a library proxy, link resolver, VPN, campus network, signed-in session or licensed connector), and only then ask the user for the full text through the structured-inquiry channel, so the reference's support for the cited claim can be confirmed. Record the source-trust decision (which reference, its trust tier, whether the trusted source was reachable, why a substitute was used) in the paper's disclosure ledger per `rules/disclosure-ledger.md`.

**Then trace every results claim to the analysis.** Each reported effect, interval, and corrected outcome traces to its entry in `_outputs/analysis.md` and keeps the verdict recorded there; each claim traces to a `confirmed` one, and no `fragile` or `unverified` result is claimed as confirmed.

Dispatch the verification as an **Audit Team** per `rules/agent-orchestration.md` when 3+ independent references justify parallel fan-out; each agent returns a pass/fail verdict plus resolution evidence under the audit return contract sized by the `audit` entry of the `agents.return_contract_tokens` setting (default 200 tokens).

### Phase 5 — Validation Gate

Run the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the assembled manuscript; the bars that bite hardest at this stage:

- **Authority** — zero invented citations, authors, or affiliations; every reference resolves to a real source and every author traces to user-supplied identity (R4, R6).
- **Definitiveness** — no unearned hedging in the manuscript prose; the contribution is a definitive claim the confirmed results support, and a limitation is stated as a limitation, not softened.
- **Visual leverage** — the method's design diagram and the results' effect-with-CI figure carry the metadata header per `rules/visual-leverage.md`.
- **Code craft** — any manuscript-build or figure-embed code passes the host's lint / format / type-check; the prose passes the host's prose-lint per `rules/code-craft-markdown.md`.
- **Systemicity** — the manuscript declares its upstream (synthesis + study design + analysis), downstream (`/research-review`), peers (sibling research-suite artifacts), and enforcers (the `fact-checker` pass + the reference ledger).

Confirm the recorded reporting standard is **complete** — every item satisfied or marked not-applicable with a reason — and ships with the manuscript where the venue asks for it (R9). Confirm the abstract follows the recorded form, confirm equations are numbered and referenced as the venue does it, every symbol is defined before use and listed in the notation table, and every theorem states its assumptions, and confirm the author block carries the identifiers and contribution roles the venue asks for (R6). Confirm the ethics, conflict-of-interest, and data/code-availability declarations are present (R6).

**Check readability as a reader one field away would.** Each acronym is defined once, at first use, and used the same way after; a term of art the venue's readers may not share is explained at first use or replaced with a plain word; one concept keeps one term and one symbol across the text, captions, tables and appendices; no two sections contradict each other on a number, definition or claim; and long or wordy sentences that hide their claim are rewritten. Then run the rows of `skills/document-authoring/references/quality-dimensions.md` that the paper's type warrants and record each row's outcome in `{suite}/_outputs/paper-attestation.md`. A row not met is fixed, and every place that depends on the fix is revised per `rules/propagation.md`; then recheck that row and any gate bar the fix touched.

**Run the anonymization-completeness check when `--anonymized` is set (R6).** When `--anonymized` is active, run a gated double-blind-readiness check per `skills/research-suite/references/blinding-and-disclosure.md` that clears only when every bar holds: no residual author, institution, funding, or system/tool identifier leaks into the manuscript body — not in prose, captions, acknowledgements, metadata, or repository/artifact handles that reconstruct identity; every self-citation is phrased de-anonymization-safe (a neutral third-person reference to a prior contribution, never a first-person one that reveals authorship); and the held-out identity is recorded as the designated de-anonymization payload in the attestation so the publish stage restores it exactly. A manuscript that does not clear every bar is not double-blind-ready and does not advance until the leak is remediated and the check is re-run.

Iterate on failure per the gate rule's §3 until every bar passes or its round cap (the `review.round_cap` setting, default 3) returns BLOCKED; record the attestation block in `{suite}/_outputs/paper-attestation.md` and update the Handoff Manifest.
