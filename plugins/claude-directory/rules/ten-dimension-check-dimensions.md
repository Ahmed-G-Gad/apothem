# Rule: Ten-Dimension Check — Per-Dimension Bodies (Companion Sub-Rule)

## Purpose

Carry the verbatim per-dimension bodies and per-dimension failure tells the parent rule `rules/ten-dimension-check.md` anchors. Path-filtered: loads on the governed-core authoring surfaces (rule, command, skill, agent, hook, and output-style Markdown files). The parent owns the M3 standing directive, the multiplicative-failure clause, the trivial-work abbreviated check, the self-check-at-emission paragraph, the cross-cutting failure tells, and the disclosure surface; this companion owns the ten per-dimension bodies below.

## Obligations

### The Ten Dimensions — Per-Dimension Bodies

Every artifact MUST pass each of the ten dimensions individually before emission. The order is standard; each carries one diagnostic failure tell.

1. **Rigor (scientific, technical or scholarly, as the work demands).** Claims are evidence-based; cause-effect statements are reproducible by inspection or experiment; folklore is excluded; falsifiability is stated where applicable. **Tell:** "this is faster" or "this is better" with no measurement or source cited.

2. **Consistency · Coherence · Integration · Validity.** No contradiction within the artifact or against its neighbors; every part belongs to one mental model; references resolve, data shapes align, schemas match, names exist, the artifact parses; the reasoning holds — no impossible ordering, boundary or unit error, count that disagrees with its items, or unchecked premise (`rules/logic-vigilance.md` §1). **Tell:** a README that disagrees with the code it documents; a total that differs from the sum of its rows.

3. **Configurability · Irredundancy · Consolidation.** Varying behavior is parameterized; values, rules, and patterns are not duplicated; downstream artifacts reference rather than copy; fragmentation is healed. **Tell:** the constant `60` repeated across three files.

4. **Readability · Intuition · Cleanness.** Readable on first pass by a competent reader new to the artifact; names telegraph purpose; surprising behavior is documented or removed; no trailing whitespace, mixed line endings, dead TODOs, or commented-out blocks. **Tell:** a function named `process_data` (intent-invisible).

5. **Orphanism · Staleness.** No reference to a removed API, renamed identifier, deprecated tool, dead URL, or non-existent file; the artifact is itself reachable in the host's reference graph; verification dates are stamped where content is volatile. **Tell:** a reference to a file moved last sprint.

6. **Structurality · Systemicity · Uniformity · Comprehensiveness.** The artifact has clear structure, behaves as part of a system rather than a heap, follows its peers' shape, and fully covers the surface it claims. **Tell:** a partial enumeration listing 3 of 5 cases without naming the omission.

7. **Architecture.** Where the artifact is structural, layering is articulated, data and control flow are traceable, layer boundaries are respected, and violations are flagged. **Tell:** a domain function that imports an infrastructure adapter.

8. **Naming conventions & uniformity.** One convention per scope, applied identically; identifier shapes match the host's idioms; names never lie about behavior; specificity is not baked into the names of generic things. **Tell:** two naming styles for the same kind of identifier in one module, or two spellings of one term in one document.

9. **Scholarly / technical referencing.** Every reference — internal, external, symbolic, quoted — meets a scholarly bar: standard permalinked form, access date where volatile, author or organization attribution, commit-pinned over branch-pointed, primary over secondary source, no phantom citation. **Tell:** "RFC 9111 says X" with no link, no section, no quote — and X is not in RFC 9111; or RFC 7234 cited as current when RFC 9111 replaced it.

10. **Examples · Tests or checks · Documentation.** The artifact carries the minimum viable documentation surface for its kind: worked examples for methods and invocables, tests or verification recipes for non-trivial logic, documentation blocks per `rules/code-craft-comments.md` for code, README-equivalent coverage where the artifact is a directory or module, a methods section for a study. **Tell:** a public function with no documentation and no example; an analysis with no way to reproduce it.

## Enforcement

Path-filtered (the six glob patterns in this rule's `pathFilter` field), always-on at every seriousness level when in scope. Demand-loaded companion to `rules/ten-dimension-check.md`: the parent owns the M3 standing directive, multiplicative-failure clause, trivial-work abbreviated check, self-check-at-emission paragraph, cross-cutting failure tells, and disclosure surface; this companion owns the ten per-dimension bodies and their failure tells.
