## Pipeline Contract

**Pipeline position.** Documentation stage, second to last. Canonical sequence: `/plan-spec → /plan-generate → /plan-review → /plan-design (CONDITIONAL) → /plan-verify (readiness) → /plan-execute → /plan-verify (conformance) → /plan-doc → /plan-verify (closing)`. Inside the pipeline, `/plan-doc` runs once `/plan-verify --mode conformance` reports `CONFORMS` for every executed phase, and hands off to `/plan-verify --mode closing`, the final gate, which checks the documentation against the built work. Outside it, `/plan-doc` runs on its own on any project.

**Stage files.** Inside the pipeline this is the documentation part of the Build stage of `rules/stage-files.md` §1: it reads the spec and the conformance verdict, and writes the coverage map the closing check reads.
