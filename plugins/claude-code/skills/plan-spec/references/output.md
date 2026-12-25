## Output

| Artifact | Path | Purpose |
| -------- | ---- | ------- |
| Spec entry | `{suite}/_spec/spec.md` | The promoted spec ready for `/plan-generate`: requirements, acceptance criteria, and a table naming every other `_spec/` file with one line on what it holds. |
| Mission | `{suite}/_spec/mission.md` | The user's mission, verbatim, re-read by every later stage. |
| Appendix files | `{suite}/_spec/consideration-log.md`, `potency-map.md`, `preservation-audit.md`, `expertise-gap-log.md`, `question-resolution-audit.md` | The five appendices, one file each, from the templates of the same name under `templates/`. |
| Topic files and mockups | `{suite}/_spec/<topic>.md`, `{suite}/_spec/mockups/` | Optional: a section that outgrows `spec.md` (interfaces, data model, flows), and the chosen mockups. |
| Discipline profile | `{suite}/_inputs/discipline-profile.md` | The field, toolchain, standards, checks, reviewer and run-for-real form (`skills/plan-suite/discipline-profile.md`). |
| Concept brief | `{suite}/_inputs/concept-brief.md` | The interview answers, the two or three approaches explored, the chosen one and why. Absent under `--no-brief`, `--refine-existing` and `--quick`. |
| Forge scratch | `{suite}/_inputs/forge.md` | Pre-promotion draft (deleted at G4 after promotion per the forge → spec lifecycle in `rules/context-management-scratch.md` §2). |
| Extraction record | `{suite}/_inputs/extract-chunk-*.md` | Per-chunk extraction files for prose split in Phase 1; preserved as authoritative signal-source anchors. |
| Handoff Manifest | `{suite}/_inputs/handoff-manifest.yml` | Emitted unconditionally at G5 with `p0-unresolved: 0` and `p1-unresolved: 0` attestations. |

**Five appendix files** beside `{suite}/_spec/spec.md`, each named in its file table: Consideration Log (A) · Potency Map (B) · Preservation Audit (C) · Expertise-Gap Log (D) · Question-Resolution Audit (E). The Handoff Manifest's `appendices` block records each file's path. Appendices are proportionate — enough evidence to verify preservation and downstream generation, never repeated full-source transcripts or duplicate review reports.
