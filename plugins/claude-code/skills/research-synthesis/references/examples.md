## Example — Standard synthesis run

```text
$ /research-synthesis --suite-name shift-work-sleep-review --matrix-dimensions design,population,exposure,outcome

[Gate] source-ledger.md + sources/ present; predecessor attestation clean. Proceed.
[Phase 1] Ingested 40 extractions. Claim inventory: 86 load-bearing claims keyed by source ID; clustered into 9 topics.
[Phase 2] Matrix built: 40 rows × 4 dimensions. 17 cells marked '—' (explicit coverage gaps).
[Phase 3] fact-checker Audit Team (4 agents) over 86 claims: 61 corroborated, 18 contested, 7 unverified.
[Phase 4] The synthesis procedure reconciled the 61 corroborated claims into the SOTA map. Gap statement: "Prior cohort studies link shift work to sleep loss in hospital staff but leave the dose-response with consecutive night shifts unmeasured." Novelty check: no study from the last 5 years closes it; failure class none.
[Phase 5] Fifteen-bar gate PASS; zero phantom citations (86/86 resolve); definitiveness gap statement hedge-free.
[Phase 5] synthesis.md emitted; Handoff Manifest updated; downstream: /research-proposal (or /research-design when the proposal stage is skipped with a recorded reason).
```
