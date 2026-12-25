### Draft Review (at G4, before promotion)

Runs by default; `--no-draft-review` skips it. Once the G4 checks pass on `{suite}/_inputs/forge.md`, and before promotion to `_spec/spec.md`:

1. **Present the draft.** Tell the user where the draft is and summarize it in a few lines: the goal, the main requirements, the decisions taken, and any `<USER-CONFIRM:...>` placeholders still open.
2. **Ask for review.** Ask the user to read the draft and either approve it or list changes. Do not promote while the user is still reading.
3. **Revise.** Apply each requested change at its source locus, then re-run the Phase 4 preservation checks on the changed loci.
4. **Ratify.** Promote the draft to `_spec/spec.md` only on the user's explicit approval, and record the approval (date and the user's words) in the Question-Resolution Audit.
