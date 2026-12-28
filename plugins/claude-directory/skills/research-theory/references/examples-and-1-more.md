## Example — Standard theory-building run

```text
$ /research-theory --suite-name sum-free-subsets-study --framework fourier-analytic-additive-combinatorics

[Gate] research-spec.md present; predecessor attestation clean. Proceed.
[Phase 1] Ingested spec: pure mathematics · formal or proof method family · contribution type `proof`. Theory stage kept: the profile records that the conjecture needs a fixed formal setting before sources are screened. Framework: the Fourier-analytic method of additive combinatorics (user-approved via inquiry over 2 candidates).
[Phase 2] Formal model stated: 5 definitions, 3 standing assumptions, the target bound, and the 2 lemmas it reduces to, each with the counterexample that would refute it (R3). 1 lemma of unknown truth surfaced as an open question.
[Phase 3] 6 objects defined, each citing the primary source that introduced the notion (R1); notation table written. 1 notation clash with the target venue's conventions resolved via inquiry.
[Phase 4] Dependency diagram authored (definitions → lemmas → target bound; 8 nodes, 9 edges) with provenance + verified header.
[Phase 5] Fifteen-bar gate PASS; zero phantom citations; visual leverage conceptual model present.
[Phase 5] theory.md emitted; Handoff Manifest updated; downstream: /research-sources.
```

## Decision Tree

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-06-16 %%
%% cross-reference: commands/research-spec.md (predecessor), commands/research-sources.md (successor), skills/research-suite/references/lifecycle.md, rules/visual-leverage.md %%
flowchart TD
    Start[/research-theory invoked] --> Gate0{Sequence Gate: research-spec.md present?}
    Gate0 -->|no| Blocked[Halt: 'Blocked: run /research-spec first']
    Gate0 -->|yes| P1[Phase 1 ingest spec · select framework]
    P1 --> Frame{Framework supplied or approved?}
    Frame -->|no| AskFrame[structured inquiry: approve the theoretical framework]
    AskFrame --> P1
    Frame -->|yes| P2[Phase 2 build theory of change · logic model]
    P2 --> Refute{Every theorized relation refutable?}
    Refute -->|no| AskRefute[structured inquiry: surface the untestable link as an open question]
    AskRefute --> P2
    Refute -->|yes| P3[Phase 3 operationalize constructs]
    P3 --> P4[Phase 4 author conceptual model diagram]
    P4 --> GateN{Phase 5 fifteen-bar gate passes?}
    GateN -->|no| Revise[Revise per failing bar's action]
    Revise --> GateN
    GateN -->|yes| Emit[Emit _inputs/theory.md · update Handoff Manifest]
```
