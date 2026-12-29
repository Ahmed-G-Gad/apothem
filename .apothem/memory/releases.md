---
name: releases
description: Release state, publish order and approvals, steps the runbook leaves out, and the next due dates
metadata:
  type: project
---

# Releases

**State on 2026-12-29:** the latest release is v3.0.0 (2026-12-29), on GitHub, npm and the Visual Studio
Marketplace. The npm and Marketplace pages show the README of the release, so only a new release refreshes them.

The runbook is `site/content/docs/runbooks/release-cycle.mdx`. These steps come on top of it.

## Cutting

1. Read the open Dependabot alerts. Run the Harness Convention Monitor and settle what it reports: it has no weekly
   schedule, so nothing else runs it.
2. On a `release/vX.Y.Z` branch, run `scripts/release/bump_version.py X.Y.Z --date YYYY-MM-DD`. It needs
   `npm ci --prefix site`. In `SECURITY.md`, add by hand the tag-table row and the previous minor's support row.
   A release also has a blog post, blog index entries in 12 languages, and updates to `CITATION.cff` and
   `SECURITY-INSIGHTS.yml`.
3. Open a pull request titled `chore(release): cut vX.Y.Z`. Squash it, pinned to the full head commit.
4. Dispatch `codeql.yml` and `conformity.yml` on the squash commit, because path filters skip a release commit.
   A dispatched run cancels the one the push started, and the newest run counts. Merge nothing else until the
   release is out.
5. The maintainer signs the tag with the key `SECURITY.md` names, and the message is `vX.Y.Z`. A cloud session has no
   signing key. Through Remote Control it can prepare the tag on the maintainer's computer, so that they only type
   the passphrase. Remote Control starts from a message they type, not from a tap on a decision card.

## Publishing

The `release` environment holds three jobs. The maintainer approves each one, for each release; no approval stands.

1. When CI, Clean Install Gate, Harness Matrix and Conformity are green and the release job waits, download the run's
   artifacts and compare them with a build of the same commit. The wheel, the sdist, the SBOM and the darwin and linux
   archives come out byte for byte the same. The VS Code package and the Windows archive hold the same files. Check
   the cosign bundles too, which works from the cloud. Then approve the GitHub Release job.
2. Download the SBOM and its bundle into `dist/release-assets/`, with the maintainer's OK.
3. Run `scripts/release/check-release-ready.sh vX.Y.Z`. It calls `gh release view` and `gh run list`, which a cloud
   session is refused, so the maintainer runs it or the session reads the same facts through `gh api`.
4. Approve npm and VS Code.
5. Dispatch `badges.yml`, wait for it, then dispatch `publish-static-site.yml`. The other order leaves the README
   badge one release behind.
6. When npm and the Marketplace serve the version (about six minutes for 2.0.0), dispatch `channel-smoke.yml` and
   expect every channel to pass.

Publishing uses OIDC, so the repository holds no publishing secret. The variable `VSCODE_MARKETPLACE_READY` must
stay `true`, or the Marketplace publish is skipped without an error. Ask the maintainer before publishing an
advisory or requesting a CVE.

## Due dates

- **2027-03-15:** the first harness discovery target (Claude Code, `mcp_servers`) is overdue after this day, and CI
  fails until it is renewed.
- **2027-03-22:** the last day the Claude Code pin, read on 2026-12-22, is within the 90-day limit. The other pins
  follow from 2027-03-27.
- Check any date: `python scripts/dev/validate_harness_convention_pins.py --harnesses-root src/apothem/harnesses
  --today YYYY-MM-DD`.
