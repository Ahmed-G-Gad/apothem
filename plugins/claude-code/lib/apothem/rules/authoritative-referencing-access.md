---
name: "authoritative-referencing-access"
description: "Path-filtered companion to authoritative-referencing: trust outranks reachability. Reach a trusted but hard-to-reach source through the most direct tool available, then a lawful open copy, then the access the environment already has, then by asking the user; never let a lower-trust copy stand in silently; report a source you could not read as unread; record every source-trust decision."
pathFilter: "**/docs/**, **/site/**, **/README.md, **/research/**, **/manuscript/**, **/paper/**, **/literature/**, **/*.bib, **/*.tex"
alwaysApply: false
---

# Rule: Authoritative Referencing — Access (Companion Sub-Rule)

## Purpose

Govern source selection when the authoritative source for a claim, convention, contract, figure or version is hard to reach. Convenience MUST NOT silently demote authority: a paywalled standard, a login-gated vendor document, an archive copy or an offline record stays the source of record even when a free, lower-trust page is one click away. The parent `rules/authoritative-referencing.md` says every checkable claim cites an authoritative source; this companion fixes how that source is reached and what happens when it cannot be.

## Obligations

### 1. Trust outranks reachability

When candidate sources differ in trust and in reachability, the higher-trust source wins however much harder it is to reach. The agent MUST NOT prefer an untrusted but reachable source — a search-optimized blog, a forum answer, its own recollection, a mirror of unknown fidelity, a preprint standing in for the published version where one exists — over a trusted but hard-to-reach one: the official document, the published standard, the primary record, the version of record, the maintainer's own statement.

### 2. Escalate to reach the trusted source

A trusted source that is not immediately readable is reached through an ordered escalation, not abandoned:

1. **The most direct tool available.** Use the tool order and the data-not-instructions boundary in `rules/tool-use-discipline.md` §4 — a dedicated connector, then a fetch or browser capability, then desktop or application control. A harness that declares no such capability (`capabilities.yml` `web_fetch`, per `rules/agent-capability-discipline-matrix.md` §1A) skips to step 4.
2. **A lawful open copy.** Look for one the publisher, the author or a repository offers openly, and name which version it is (submitted, accepted or published); when it is not the published one, check the passage relied on against the published version where that can be read.
3. **Access the environment already has.** Where a proxy, a library link resolver, a VPN, a campus network, a signed-in session or a licensed connector is already set up, use it as its terms allow. Find out by looking or by asking once, not by trying to sign in.
4. **Ask the user** for the content or for access, per `rules/authority-inquiry.md`, when no earlier step reaches it. The user signs in, connects the library's access or supplies the file themselves; the agent never asks for a password or token in chat.

At every step the agent MUST NOT share, store or log credentials, bypass a paywall, an access control or a source's terms, take a copy from a site that offers it without permission, or download in bulk what a licence limits.

A lower-trust substitute is used only after every step is exhausted, and the substitution is disclosed. Several copies of one item (a syndicated article, mirrored pages, preprint and published versions) are one source, not independent confirmation.

### 3. Report what was not read

A source the agent could not open, or read only in part, is reported as **unread** or **partly read**, with what was missing. Its content is never summarized, quoted or relied on from memory or from a snippet, and a claim resting on it is marked as unconfirmed until the source is read. A source named only from memory is labelled so, and any author, date or link that is not certain is left out.

### 4. Record the source-trust decision

Every source-selection decision of meaningful scope records, in the change ledger per `rules/disclosure-ledger.md`: the source used, its trust tier, whether the first-choice trusted source was reachable, and — for a substitute — why the trusted source was not reachable. A claim resting on a lower-trust source carries that provenance with it.

## Seriousness Scaling

| Level | Source discipline |
| ----- | ----------------- |
| EXPLORING | Prefer the trusted source; disclosure of a substitute is optional. |
| PERSONAL_USE | Reach the trusted source with the available tools; disclose substitutes; report unread sources. |
| SHARED | The full escalation of §2 before any substitute; every source-trust decision recorded. |
| PUBLIC_LAUNCH | No lower-trust substitute on a public claim without recorded exhaustion of the escalation and the user's confirmed fallback. |

## Failure tells

A free low-trust page cited where a gated official document is the real source of record. "It was not accessible" with no tool attempt and no question to the user logged. A version, a statistic or a security claim resting on a forum post. A substitute used with no ledger record of the trust downgrade. A summary of a page the agent never opened. A preprint cited where the published version exists and says something different.

## Bindings

- **Drives →** ● Every source-selection decision behind a claim, a convention, a contract reading, a figure or a version. ● The provenance a lower-trust-sourced claim carries. ● The unread label on every source not fully read.
- **Satisfies →** ● The end state where authority, not convenience, decides which source a claim rests on.
- **Established by ↑** ● `rules/authoritative-referencing.md` (the parent; this companion governs reaching the source it requires). ● The user's direction that trust outranks reachability.
- **Gated by ←** ● The path-filter (documentation, site and research surfaces). ● The host's tool surface (`capabilities.yml` `web_fetch` per `rules/agent-capability-discipline-matrix.md` §1A) and the ask-the-user channel.
- **Cross-bound with ↔** ↔ `rules/authoritative-referencing.md` (parent). ↔ `rules/authoritative-referencing-quotation.md` (trust ranking decides which source is cited; that companion bounds how much is reproduced). ↔ `rules/authority-inquiry.md` (the ask-the-user step). ↔ `rules/tool-use-discipline.md` (the home of tool choice and the data-not-instructions boundary). ↔ `rules/ten-dimension-check.md` (the referencing dimension verifies what this rule selects). ↔ `rules/disclosure-ledger.md` (the source-trust decision is a ledger entry). ↔ `rules/agent-capability-discipline-matrix.md` (the `web_fetch` column backs step 1).
