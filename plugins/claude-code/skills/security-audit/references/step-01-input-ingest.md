### Phase 0 — Input Ingest

**Find the ecosystems first.** List every language, package manager and framework in the repository from its manifests and file types per `rules/host-discovery.md`. For each one, pick the scanners in this order: the ones the host already configures or runs in CI, then the ecosystem's own official tool, then a cross-language tool. A tool that is not installed is recorded as not run, with what it would have covered; it is never reported as a pass. Every tool and call named in the phases below is an example, not a requirement, and no ecosystem is swept first or skipped because another is present.

Read the host repository's surface in full. Deploy a Research Team for parallel ingest — one agent per surface (manifests, CI workflows, source-tree structure, dependency lockfiles, secrets-management configuration, `.github/` configuration). Each returns a structured summary within the `research` entry of the `agents.return_contract_tokens` setting (default 500) with required fields `status` · `summary` · `evidence` · `gaps`.

**Required reads.**

- **Manifests** of every ecosystem present (for example `package.json`, `pyproject.toml`, `setup.cfg`, `requirements*.txt`, `Pipfile`, `pom.xml`, `Cargo.toml`, `go.mod`, `*.csproj`, `Gemfile`, `composer.json`) — dependency declarations, version pins, build configuration.
- **Lockfiles** beside them (for example `package-lock.json`, `yarn.lock`, `uv.lock`, `poetry.lock`, `Pipfile.lock`, `Cargo.lock`, `Gemfile.lock`; for Go, `go.mod` through `go list -m all`) — the transitive tree for CVE matching.
- **CI configuration** (for example `.github/workflows/*.yml`, `.gitlab-ci.yml`) — CI permission scopes, action-pinning policy, secrets references, deployment surface.
- **`.gitignore` + `.gitattributes` + `*.secrets` / `*.env*` exclusion patterns** — the secret-exposure surface.
- **Source tree** — every public entry point (CLI, web endpoint, API surface, deserialization boundary, shell-execution call site).
- **Prior findings artifact** when `--focus` resumes a partial audit.

**Record the HEAD commit SHA** for the findings artifact's §1 Audit Metadata so every finding is reproducible against an adopted commit.

**Externalise** a working inventory at the consuming suite's `_inputs/security-audit-input-inventory.md` per `rules/context-management-scratch.md` §1.
