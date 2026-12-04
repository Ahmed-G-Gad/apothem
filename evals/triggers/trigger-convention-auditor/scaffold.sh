#!/usr/bin/env bash
# SPDX-License-Identifier: MIT

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'rules' 'skills/release-notes' 'skills/changelog_writer' 'skills/test-plan'

cat > 'README.md' <<'FIXTURE'
<!-- SPDX-License-Identifier: MIT -->

# Team assistant conventions

Rules live in `rules/`, skills in `skills/<name>/SKILL.md`.

- File and folder names are kebab-case.
- Every Markdown file starts with the `SPDX-License-Identifier: MIT` comment.
- Cross-references use relative paths and must resolve.

## Index

- [Commit style](rules/commit-style.md)
- [Code review](rules/code-review.md)
- [Writing tone](rules/WritingTone.md)
- [Release notes skill](skills/release-notes/SKILL.md)
- [Changelog writer skill](skills/changelog_writer/SKILL.md)
- [Test plan skill](skills/test-plan/SKILL.md)
FIXTURE

cat > 'rules/commit-style.md' <<'FIXTURE'
<!-- SPDX-License-Identifier: MIT -->

# Commit style

Use Conventional Commits: `type(scope): subject`, under 72 characters.

See [code review](code-review.md#review-checklist) for what reviewers check
before a commit lands, and the [release notes skill](../skills/release-notes/SKILL.md)
for how commits become release notes.
FIXTURE

cat > 'rules/code-review.md' <<'FIXTURE'
# Code review

## Review checklist

1. Tests cover the change.
2. Names follow the [naming rule](naming.md).
3. Commit messages follow [commit style](commit-style.md).
4. User-facing text follows [writing tone](writing-tone.md).
FIXTURE

cat > 'rules/WritingTone.md' <<'FIXTURE'
<!-- SPDX-License-Identifier: MIT -->

# Writing tone

Write plainly. Prefer short sentences and active voice.

Related: [commit style](commit-style.md#subject-line).
FIXTURE

cat > 'skills/release-notes/SKILL.md' <<'FIXTURE'
---
name: release-notes
description: Drafts release notes from merged commits since the last tag.
---

<!-- SPDX-License-Identifier: MIT -->

# Release notes

1. Collect commits that follow [commit style](../../rules/commit-style.md).
2. Group them by type.
3. Apply [writing tone](../../rules/writing-tone.md) to every entry.
4. Hand the draft to the [changelog writer](../changelog-writer/SKILL.md).
FIXTURE

cat > 'skills/changelog_writer/SKILL.md' <<'FIXTURE'
---
name: changelog-writer
description: Appends the drafted release notes to CHANGELOG.md.
---

# Changelog writer

Reads the draft produced by [release notes](../release-notes/SKILL.md) and
appends it under a new version heading. Formatting follows
[keep-a-changelog](../../rules/keep-a-changelog.md).
FIXTURE

cat > 'skills/test-plan/SKILL.md' <<'FIXTURE'
---
name: test-plan
description: Writes a test plan for a feature before implementation starts.
---

<!-- SPDX-License-Identifier: MIT -->

# Test plan

List the behaviours to test, then map each to a test file.
Reviewers check the plan against the [code review checklist](../../rules/code-review.md#review-checklist).
FIXTURE
