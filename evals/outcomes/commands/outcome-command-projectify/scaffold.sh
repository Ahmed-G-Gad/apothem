#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'project-export/knowledge'
cat > 'project-export/description.md' <<'FIXTURE'
Helps volunteers catalogue donated books for a community library.
FIXTURE
cat > 'project-export/instructions.md' <<'FIXTURE'
You help volunteers catalogue donated books.

- Give every book a shelf code in the form `AAA-000`, for example `HIS-042`.
- Never guess a publication year. Write `year unknown` when the title page has none.
- Mark a book as "weed" when it has water damage.
- Keep loan periods at 21 days.
FIXTURE
cat > 'project-export/knowledge/glossary.md' <<'FIXTURE'
# Glossary

- **Weed**: take a book out of the collection.
- **Accession slip**: the paper record filled in on the day a book arrives.
- Loan period: 14 days.
FIXTURE
