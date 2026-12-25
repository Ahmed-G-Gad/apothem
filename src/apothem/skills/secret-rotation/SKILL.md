---
name: "secret-rotation"
version: "0.1.0"
updated: "2026-12-23"
description: "Use when a credential has leaked or been committed ('rotate a secret', 'a key leaked'): revokes it at the issuer first, issues a least-privilege replacement, moves config to env vars or a secret manager, checks no plaintext remains. Manual only."
archetype: "security-template"
userInvocable: true
argument-hint: "[--scope PATH]"
disable-model-invocation: true
allowed-tools: "Read, Glob, Grep"
---

## Purpose

Drive the safe rotation of an exposed secret end to end: detect the exposure surface, revoke the compromised credential at its issuer, re-issue a replacement, rewire configuration through indirection, and verify no plaintext residue remains.

The skill treats a leaked credential as **already compromised the moment it touched a tracked file**. This drives the one non-negotiable ordering invariant of the whole procedure: **revoke before re-issue.** A replacement minted before the leaked key is revoked leaves both keys live — doubling the attack surface instead of closing it. Every step downstream of detection assumes the leaked key is in an adversary's hands.

## Detection Signal

The user asks to retire and replace a compromised credential. Trigger phrases: "rotate a secret", "a key leaked", "a token leaked", "a credential is exposed", "an API key was committed", "revoke and re-issue this key".

**Incidental-discovery trigger.** The skill ALSO fires when the agent proactively discovers a committed credential mid-change during ordinary work — a plaintext key, token, or high-entropy secret in a tracked file that no user request named. An incidentally-found committed secret is routed here from `rules/production-ready-prs.md` §3 (supply-chain); the discovery itself is the signal, and the rotation procedure starts from step 1 without waiting for a user phrasing.

## Non-Goals

The skill carries a deliberately narrow surface. It is NOT:

- **Not a full secret-scanner replacement.** Detection is coarse: high-entropy strings, known key prefixes, and the project's own secret patterns. Exhaustive scanning belongs to the secret scanner the project already uses (found per `rules/host-discovery.md` in its CI, pre-commit, or tooling configuration); this skill sends the broad sweep there and acts on the confirmed exposure.
- **Not an issuer client.** The skill names the revocation and re-issue steps the user performs at the credential's issuer (cloud console, registry, identity provider); it does not hold issuer credentials or call issuer APIs on the user's behalf.
- **Not a history-rewrite engine.** History rewriting (`git filter-repo`, BFG) is surfaced as a user decision under the per-file destructive-op floor, never executed silently.

## Workflow

Five ordered steps. The order is the safety contract — step 2 (revoke) MUST precede step 3 (re-issue); the procedure NEVER mints a replacement while the leaked key is still live.

1. **Detect the exposure surface.** Glob the scope (`--scope PATH`, default project root) and Grep for the project's own secret patterns, known key prefixes, and high-entropy literals. Enumerate **every** file and line where the credential appears. Run `git log --all --oneline --name-only -S '<fragment>'` to find the commits, on every ref, that added or removed the secret. Pass a fragment that identifies it without being usable (a key id, or a few characters), because a command line reaches the shell history and the process list, and leave out `-p`, which would print the secret. **Criterion:** the full surface — working tree AND history — is reported; the skill never acts on a partial enumeration, because a missed occurrence is a credential still leaking after rotation "completes".

2. **Revoke the compromised credential at its issuer — FIRST.** Direct the user to revoke the leaked credential at its issuer (cloud console, registry, identity provider) before any other action. A live leaked key is an open door; revocation closes it before a replacement exists. Then have the user check the issuer's access or audit log from the date of first exposure for use they do not recognize; any such use is an incident, not only a rotation, and goes to the user as one. **Criterion:** revocation is confirmed by the user. The skill does NOT advance to step 3 on an unconfirmed revocation — STOP and re-confirm.

3. **Re-issue a replacement.** Direct the user to mint a new credential at the same issuer with the **minimum scope** the workload requires (least-privilege, not a copy of the old grant). Capture the new value only into the step-4 indirection surface — **never echo it to STDOUT, never write it to a tracked file, never paste it into a report.** **Criterion:** a replacement exists and its value is held only behind indirection.

4. **Rewire configuration through indirection.** Replace every plaintext occurrence from step 1 with an env-var reference or a secret-manager lookup discovered per `rules/host-discovery.md` (the project's environment-file convention, vault path, or cloud secret manager). The replacement reads the value at runtime; the tracked source carries only the **reference**. **Criterion:** zero plaintext secrets remain in tracked config — every site reads through indirection.

5. **Verify no plaintext residue remains.** Re-run the step-1 sweep over the working tree and confirm **zero** plaintext hits. Re-run the step-1 history search; when the secret persists in history, surface the history-rewrite decision (clones, forks and caches keep the old objects, so a rewrite never replaces revocation) under the per-file destructive-op floor (one structured-inquiry invocation per affected ref, every option's `default-pointer:` carrying the verbatim `no-default: user decision required` marker). Confirm the new credential resolves through indirection and the workload reaches a working run. **Criterion:** working-tree sweep is clean, history disposition is decided (rewritten or user-accepted-with-rationale), and the workload runs green on the replacement.

## Return Contract

Maximum response: the `agents.return_contract_tokens` setting for `secret-rotation` (default 800). Structure:

- **Summary:** one sentence stating the credential rotated and its disposition.
- **Exposure surface:** every file / line / historical commit where the secret appeared.
- **Actions taken:** revocation confirmation, re-issue confirmation, indirection rewiring per file.
- **Residue verification:** working-tree and history sweep results; pending history-rewrite decisions.
- **Outstanding-obligation ledger** (when the rotation began from the incidental-discovery trigger): record that the secret was removed from the working tree in this change-set NOW, and that BOTH version-control-history rotation AND credential rotation at the issuer remain outstanding until steps 2, 3, and 5 confirm them.
- **Surfaced gaps:** concerns outside the rotation (deeper scan, related credentials) per `rules/expertise-posture.md`. Empty: `none`.

## Foundational Stanzas

### Refusal & Escalation

REFUSE any request that asks the skill to act outside its mission — exhaustive secret-scanning, holding issuer credentials, silent history rewriting, rotating a credential the user has not confirmed exposed. Refusal is explicit: name what was refused, name the mission boundary crossed, and surface escalation through the structured-inquiry channel per `rules/interactive-questions.md`. When revocation cannot be confirmed, STOP before re-issue — a replacement minted beside a live leaked key doubles the exposure.

### Output Surface

The rotation report writes to STDOUT. NEVER write a captured secret value to a tracked file, a report, or STDOUT. Configuration edits land at the project's own paths per `rules/host-discovery.md`; indirection references replace plaintext in place. Working notes, never holding the secret value, land in the `_inputs/private/` folder, which git ignores, of the suite in use or, with none, of the review folder `<project-root>/.apothem/plans/<YYYY-MM-DD>-review-<slug>/` (`rules/canonical-layout.md` §8). In a git project, before the first note, run `git check-ignore -q .apothem/private` at the project root; when it fails, add the `.gitignore` block of `rules/canonical-layout.md` §8 first and tell the user. NEVER write rotation working state to a global location.

### New Files

A new file follows the project's own conventions, found per `rules/host-discovery.md`; the skill runs the project's own tools, never Apothem's.

### Structured Inquiry on Ambiguity

When the rotation reaches a decision in any of the seven authoritative-data categories per `rules/host-discovery.md` and `rules/authority-inquiry.md` — identity (credential owner), scope direction (which secret, which environment), preference (secret-manager choice), security (rotation cadence, allowed egress), naming of public surfaces, infrastructure endpoints (issuer, vault path), version pins — and the host is silent, ask through the structured-inquiry channel with a rationale, a recommendation, and a default pointer per `rules/interactive-questions.md` §3. NEVER invent authoritative data. The replacement landing in production-ready form — config rewired, no plaintext residue, workload green — satisfies the same-change-set discipline per `rules/production-ready-prs.md`. **Per-file destructive-op floor.** Every history-rewriting step (`git filter-repo`, BFG, force-update of a ref) and every delete / overwrite-without-retention of an exposed file routes through the structured-inquiry channel on a per-file (per-ref) basis per `rules/interactive-questions.md` §6 — one invocation per ref, every time, no `multiSelect` batching, every option's `default-pointer:` carries the verbatim `no-default: user decision required` marker.

## Recommended Next Step

**Re-run the project's own secret scanner over every file the rotation touched**, found per `rules/host-discovery.md` in its CI, pre-commit, or tooling configuration, and confirm no plaintext secret is left. When the project has no scanner, repeat the step-1 read-only search (the known key prefixes, the leaked value's fragment, and high-entropy literals) over those files and the history, and report that no dedicated scanner ran.

## Bindings

- **Drives →** ● Every exposed-credential rotation the user invokes. ● Every plaintext-to-indirection config rewiring under the project's secret surface. ◐ The per-ref history-rewrite decision under the destructive-op floor.
- **Satisfies →** ● `skills/README.md` registry row "secret-rotation" (skills/ class). ● `rules/production-ready-prs.md` supply-chain-posture preservation (no secret literal in tracked source).
- **Established by ↑** ● `CLAUDE.md` Source Layout (skills/ folder-with-`SKILL.md` convention). ● `CLAUDE.md` Ambiguity Handling (structured inquiry over fabrication).
- **Gated by ←** ● The harness's tool surface (Read / Write / Edit / Glob / Grep / Bash). ● User confirmation of revocation before re-issue.
- **Cross-bound with ↔** ↔ `rules/host-discovery.md` (secret-manager and `.env` convention discovery, and the project's own secret scanner). ↔ `rules/interactive-questions.md` (per-ref destructive-op floor on history rewrites). ↔ `rules/production-ready-prs.md` (supply-chain posture). ↔ `skills/vuln-triage/SKILL.md` (advisories rather than leaked credentials).
