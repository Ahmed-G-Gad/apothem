### Phase 1 — Discovery & Extraction (Pre-G1)

Read the prose source in full. For prose over the `files.prose_tokens.split` setting (default 50,000 tokens), split by content via parallel `Explore` agents (one chunk per agent, each at most the `files.prose_tokens.chunk` setting, default 10,000 tokens) and persist each extraction at `{suite}/_inputs/extract-chunk-{A,B,...}.md`. Capture the extraction record explicitly — every chunk file is an authoritative signal-source anchor referenced at Phase 6's Question-Resolution Audit.

**Establish the suite folder.** Per `rules/context-management-scratch.md` §2, every `_inputs/` and `_spec/` directory is a direct child of a plan-suite folder. Three sub-cases:

The suite folder is `<project-root>/.apothem/plans/<YYYY-MM-DD>-<kebab-slug>/`: today's UTC date, then the suite slug. It holds small linked files, one concern each, never one bulky file.

- **Suite name known up front (`--suite-name`):** create `{suite}/_inputs/forge.md` directly.
- **The folder holds a quick plan** (a `plan.md` whose frontmatter reads `kind: quick`): read `plan.md` as part of the prose source, set its `kind` to `suite`, and build the suite in that folder, keeping the folder's date and slug, so the `/plan` stages pick it up from now on.
- **Suite name not provided:** surface via the structured-inquiry channel (single-select; options derived from a prose-content scan; safe default named per §7.1 of the standard-channel rule). The question fires before any forge write.
