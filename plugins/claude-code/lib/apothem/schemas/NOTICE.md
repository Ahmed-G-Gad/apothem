# schemas/ - provenance notice

The schemas validate frontmatter on `agents/`, `skills/`, `commands/`, and `output-styles/` artifacts inside this ecosystem, and on plan files authored in downstream projects. The Plan schema is consumed by `/plan-spec --quick` at plan-frontmatter authoring time so downstream-project plans can be validated without invoking the full prose-refinement pipeline.

## License coverage

Every file in this directory is licensed under MIT. The license is declared once, in the root `LICENSE`, `LICENSES/`, and `REUSE.toml`; no file here carries its own license line. The authoritative per-file purpose-and-consumer catalog lives in [`README.md`](README.md); when a new schema or fixture is added, it is described there rather than re-enumerated here.
