### Phase C — Per-File Craft Walk (`craft` lens)

Apply the code-craft floor to each file, then the ten-dimension check across all. The floor is language-neutral; a per-language binding adds detail where the host uses that language.

| File class | Rule | Checks |
| ---------- | ---- | ------ |
| Source code, any language | `rules/code-craft-conventions.md`, plus the language's own binding where one exists (`rules/code-craft-python.md`, `rules/code-craft-shell.md`) | Single responsibility · types as strong as the language allows · comments and docstrings per the universal floor of `rules/code-craft-conventions.md` §5 · specific error handling, no swallowed errors · no hardcoded secrets, injection or unsafe deserialization · named constants for magic numbers · the host's formatter, linter and type-checker clean |
| Scripts (any shell) | the same floor plus the shell binding | Strict mode on · variables quoted · no evaluation of untrusted input · deterministic error handling · the host's script analyzer clean |
| Prose and markup | `rules/code-craft-markdown.md` | Purpose-driven structure · each sentence earns its place · precise and unhedged · voice by the project's style guide, active by default · heading hierarchy · language tags on code blocks |
| Configuration and data | `rules/code-craft-conventions.md` | Host discovery · sibling convergence · the universal floor |

Review removals as closely as additions. When `--focus` narrows the walk to a change set, read what was removed (dropped validations, deleted tests, widened error handling, retired files and their callers); a removal that orphans a caller, doc or test is a finding. Zero findings for a file, or for the tree, is a valid result; record the file as walked and never stretch a LOW to fill a quiet file.

**Guard-class taxonomy.** The clean-code, test and docs failure classes (swallowed or catch-all errors, hardcoded success returns, invented APIs, premature abstraction, silent contract changes; mock-boundary violations, duplicate test bodies, hollow assertions, untested changed behavior; invented symbols, broken samples, docs-versus-code drift) are owned by `skills/surgical-guard` Stage 2 and applied here as the finding lens. `surgical-guard` guards a change before it lands; this lens audits the deployed tree.

**Externalize** per-file drafts at `_inputs/code-audit-per-file/` with `file:line` citations before triage.
