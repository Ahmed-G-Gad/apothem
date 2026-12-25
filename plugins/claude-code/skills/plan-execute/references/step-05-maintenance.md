### Step 5: Maintenance

Deploy a Documentation Team (CM-25A) for parallel updates — one agent per file, non-overlapping (CM-25E).

**5.1 — Guides.** Update every guide the project keeps that describes what this phase changed, scoped per seriousness level: in software the README, CONTRIBUTING and API docs; elsewhere a style guide, a data dictionary, a protocol, a syllabus, a run sheet or a handover note. When the project keeps none, say so in the report.

**5.2 — Dependency audit.** Check what the deliverable relies on and fix the defects found, committing under CM-13B: in software the packages and their versions; elsewhere the sources and citations, datasets, licenses and permissions, fonts and images, suppliers and dates. Check each is still available, current and allowed. Say so in the report when the deliverable relies on nothing outside itself.

**5.3** CHANGELOG update (at SHARED+) — append a row to the project's `CHANGELOG.md` describing the user-facing changes from this phase. Follow Keep-A-Changelog conventions when the project ships its CHANGELOG in that format. When the project keeps its history somewhere else (a revision table, a protocol amendment log), the row goes there.
