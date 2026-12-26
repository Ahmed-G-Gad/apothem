# Open items

One open item per line. The format is in `src/apothem/rules/canonical-layout.md` §8.

- [ ] Check the Pages certificate before 2027-02-01 (`memory/site-score-and-evals.md`) — owner: maintainer — since: 2026-12-25
- [ ] Refresh the harness pins and the Antigravity discovery target before 2027-02-15 (`memory/releases.md`) — owner: any session — since: 2026-12-25
- [ ] Version 2.0.0 is out: open the plugin directory page signed in and check that the header notice is gone. A cloud session cannot open that page — owner: maintainer — since: 2026-12-25
- [ ] Turn on the Cloud copy workflow: secret `CLOUD_COPY_RCLONE_CONF`, variable `CLOUD_COPY_READY` — owner: maintainer — since: 2026-12-25
- [ ] Approve one paid eval run with a cost ceiling (`memory/site-score-and-evals.md`) — owner: maintainer — since: 2026-12-25
- [ ] Do the install-record follow-ups listed in the text of #244 under "Follow-up (v1.6.1)"; check each against `main` first — owner: any session — since: 2026-12-25
- [x] Reproduce, then fix: after an update that removes files, `apothem rollback` reported success in one run but did not bring the removed files back — owner: any session — since: 2026-12-26 — done: #358
- [ ] Fix `apothem rollback` for two tools that share a folder such as `~/.agents/skills`: after an update of both and a rollback of both, the files the update changed there stay at the new version, with no warning (found in #358, also in 2.0.0) — owner: any session — since: 2026-12-26
