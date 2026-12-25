---
name: site-score-and-evals
description: How the documentation site is served, how the OpenSSF Scorecard reads this repository, and how paid trigger evals run
metadata:
  type: project
---

# Site, score and evals

## Site

GitHub Pages serves `apothem.ahmedgad.com`. On 2026-12-12 the certificate was valid until 2027-02-01 and the DNS
record went through the Cloudflare proxy. The proxy stops Pages from renewing the certificate. Before the end of
January 2027, the maintainer checks the certificate state in the repository's Pages settings and, if the renewal
fails, sets the record to DNS only. Runbook: `site/content/docs/runbooks/pages-enablement.mdx` §4. Never remove the
custom domain without the maintainer's word.

## Scorecard

Read it with `curl -s https://api.scorecard.dev/projects/github.com/Ahmed-G-Gad/apothem`. It was 8.8 on 2026-12-07.
`scorecard.yml` needs `file_mode: git`, because `.gitattributes` leaves workflows out of the archive. A `pip install`
counts as pinned only with a literal `--require-hashes`, or as `--no-deps -e <path>`. Pinned-Dependencies stays at 9
by design: the SLSA generator must be referenced by tag.

## Paid trigger evals

- The `Evals` workflow needs the variable `RUN_PAID_EVALS` and the secret `ANTHROPIC_API_KEY`. Neither was set on
  2026-12-04. `evals/README.md` has the local route.
- Ask the maintainer for a cost ceiling before every run. In December 2026 a case cost about $0.15.
- Measure `main` first. Single runs are noisy, so repeat a failing case before you act on it. Pass `--scaffold`.
- Shorter descriptions lost triggers. Keep phrases a user would type, and "use proactively" on subagents.
