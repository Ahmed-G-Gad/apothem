<!-- SPDX-License-Identifier: MIT -->

# Security Policy

This document describes how to report security vulnerabilities in this project, the support matrix for active versions, and the response and disclosure timelines the maintainer commits to.

## Supported versions

| Version | Supported                                      |
| ------- | ---------------------------------------------- |
| 1.6.x   | ✓                                              |
| 1.5.x   | Critical security fixes only, until 2027-05-26 |
| 1.4.x   | Critical security fixes only, until 2027-04-28 |
| 1.3.x   | Critical security fixes only, until 2027-04-26 |
| 1.2.x   | Critical security fixes only, until 2027-04-25 |
| 1.1.x   | Critical security fixes only, until 2027-04-15 |
| 1.0.x   | ✗                                              |

The support matrix updates with each minor release; `scripts/release/bump_version.py` adds the new minor's row. The latest minor is always under active support and receives all security fixes. When multiple public minors exist, any previous-minor critical-fix-only window is listed here explicitly. Unlisted minors are unsupported; reporters should upgrade to a supported version before requesting a fix.

## Reporting a vulnerability

Two reporting channels are available. Use the primary channel whenever possible — it produces a private, auditable record that supports coordinated disclosure end-to-end.

**Primary (preferred): GitHub Private Vulnerability Reporting.** Visit the repository's **Security** tab and click **Report a vulnerability**. The repository has Private Vulnerability Reporting enabled, which opens a private workspace shared between the reporter and the maintainer, supports draft CVE allocation, and gives a controlled publication step at the end.

**Secondary: email.** Send a report to `me@ahmedgad.com`. Use this channel only when GitHub Security Advisories are unavailable, when the report concerns the GitHub account itself, or when the reporter has an established preference for email.

Every report — regardless of channel — should include:

- A clear description of the issue, including the security impact in plain language.
- Steps to reproduce, ideally as a minimal proof-of-concept.
- The affected version(s), with commit SHA when known.
- Any suggested mitigations, workarounds, or patches the reporter has already validated.

PGP-encrypted reporting may be supported in the future. Reporters who require encrypted email today should email the security contact above to request the current public key before sending sensitive material.

## Code of Conduct reports

[`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) routes enforcement concerns to the same private channels described above. A conduct report reaches the right place here — it is received privately and handled with the same confidentiality as a security report, though security vulnerabilities and conduct concerns are triaged as separate tracks. The reproduction detail requested above applies to security reports; a conduct report needs only a clear account of what happened and when.

## Release signing

Release tags (`vMAJOR.MINOR.PATCH`) are GPG-signed. Every distributed file of a GitHub Release (the sdist, the wheel, the VS Code package `apothem.vsix`, the SBOM `sbom.cdx.json`, the three platform archives and their `SHA256SUMS` manifest) has its own Sigstore cosign signature bundle. The SLSA provenance file `provenance.intoto.jsonl` has no cosign bundle; the SLSA generator signs it inside its own DSSE envelope. SLSA build provenance covers four of those files: the sdist, the wheel, `apothem.vsix` and `sbom.cdx.json`. The release also asks GitHub to record a build-provenance attestation for the same four files; that record is separate from `provenance.intoto.jsonl` and does not gate the release, so a release can lack it. The platform archives and `SHA256SUMS` have no SLSA provenance; they are covered by their cosign signatures and, for the installers, by the signed tag check below. The one-shot installers check a release before materializing any configuration and abort, fail-closed, when the check does not succeed:

- **With cosign installed** (the default whenever `cosign` is on PATH and `APOTHEM_HOME` is not a git clone), two checks are required, and either failing aborts the install before `APOTHEM_HOME` changes. First, the release tag must carry a valid signature from the maintainer key, checked as in the next item, and the signed tag object must be the one named for that release: a validly signed tag for another release, re-pointed at this name, is refused. Then the installer downloads the release's platform archive, `SHA256SUMS` and `SHA256SUMS.cosign.bundle`. cosign must confirm that the release workflow at that tag (`https://github.com/Ahmed-G-Gad/apothem/.github/workflows/release.yml@refs/tags/<tag>`, issuer `https://token.actions.githubusercontent.com`) signed `SHA256SUMS`, and, through its `--certificate-github-workflow-sha` check, that the certificate it verified was issued to a run on the commit the signed tag points at. The installer does not read the certificate itself; cosign makes that comparison. The archive's SHA-256 must then match `SHA256SUMS`. Both signatures are needed because each proves something the other does not: the release workflow runs for any tag that is pushed, so its signature alone does not show that the maintainer released that commit, and the tag signature alone says nothing about the archive. This path needs `git`, `gpg` with the maintainer public key imported, and cosign.
- **Without cosign**, or when `APOTHEM_HOME` already holds a git clone, the installer clones the repository (or fetches into the existing clone) and runs `git verify-tag`. The signature must be valid and made by the maintainer key below: the installer compares GnuPG's primary-key fingerprint with the one published here and refuses a tag signed by any other key, even one the local keyring trusts. The signed tag object must also name the release being installed. An existing clone is fetched and its new tag is checked before the clone is checked out, so a failed check leaves the clone where it was, and a clone with changes to its tracked files, or other local changes that the checkout would overwrite, stops the update rather than losing them. The update scripts follow the same order. A git tag names its commit by a SHA-1 object ID; the cosign path adds the SHA-256 digest of the archive. This check needs `gpg` and the maintainer public key in the local keyring; import the key once as shown under [Maintainer signing key](#maintainer-signing-key).

`APOTHEM_VERIFY` picks a path explicitly: `release` (require both checks, and so cosign), `signature` (require the tag check), or `checksum` (the archive's SHA-256 alone). Checksum mode does not verify the release. SHA256SUMS comes from the same release as the archive, so a match only shows the download isn't damaged; anyone who can change the release's files can change both. The installers therefore run `checksum` only when `APOTHEM_ALLOW_UNVERIFIED=1` is also set, and warn before they download. `APOTHEM_ALLOW_UNVERIFIED=1` can also downgrade a failed tag check to a warning on the clone path only; it never relaxes the `release` path or the check that the signed tag names the release. Because it lets an unsigned tag, or one signed by another key, through, that re-pointed-tag check protects only tags that carry the maintainer key's signature. The installers build the new source beside `APOTHEM_HOME`, swap it in only after every check has passed, and put the earlier install back unchanged if a step fails or you stop the run with Ctrl+C or a termination signal. A forced kill or a power loss can leave folders beside `APOTHEM_HOME`: the next fetched install names each one and what it holds, stops before it changes anything, and deletes nothing. Each run of the install, update and uninstall scripts holds the lock `<APOTHEM_HOME>.lock`, so a second run stops. An update in place accepts only the settings `git clone` and `git init` write for a full clone in the clone's own `.git/config` and `.git/config.worktree`, plus branch settings (a branch's `remote` and `pushremote` must be `origin`), `user.name`, `user.email`, `maintenance.auto`, `maintenance.strategy`, `pull.rebase` and `pull.ff`. It stops on any other setting there (a partial clone's included), on a setting whose name holds a line break, on a `filter=` or `diff=` in `.git/info/attributes`, on that file or a config file that is not a plain file, and on a clone that borrows objects from another repository (`objects/info/alternates`) before any git command that reads the clone's index or objects. It stops on a submodule, on a git repository in the clone that git does not track (git would read the attributes in it), on a `.gitattributes` file in the work tree that git does not track, that differs from the committed copy, or whose committed copy git cannot read or reads as bytes that do not match its ID, and on one whose committed or work-tree copy names a filter or diff driver (before any git command that applies one; `git diff` can run a program that a diff driver names, and though the update's own `git diff` turns that off, the check keeps such a driver out of the clone); the engine's own data folders, such as `backups`, where no release writes, are not read for these unless the clone tracks files there. It also stops on files under `src` (spelled in any case) that git does not track; a dry run of the installers makes the same checks, and replacing a clone with `--yes` runs the settings, attributes (the `.gitattributes` and untracked repository checks included) and submodule checks first. After the checkout it removes the `__pycache__` folders under `src` before the engine runs from the clone. Every git command on the clone runs with the clone's hooks, a pager, automatic maintenance and the file-system monitor off, and no submodule recursion. For the whole run, the installers and updaters set `GIT_NO_LAZY_FETCH=1`, so git never fetches a missing object on its own, and `GIT_ALLOW_PROTOCOL` to the file, git, http, https and ssh transports, so neither your environment nor an address in the clone's config can widen that list or make git run a helper program such as `ext::`. They clear `GIT_CONFIG`, `GIT_CONFIG_GLOBAL`, `GIT_CONFIG_SYSTEM` and `GIT_ATTR_SOURCE`, and empty `attr.tree` on every git command on the clone, so git never reads attributes from another tree; they also empty `core.attributesFile` on those commands and set `GIT_ATTR_NOSYSTEM=1`, so no attributes file outside the clone applies, and a macro defined in one cannot name a filter. The PowerShell scripts put these variables, and the ones they set (`GIT_NO_REPLACE_OBJECTS`, `GIT_NO_LAZY_FETCH`, `GIT_ALLOW_PROTOCOL` and `GIT_ATTR_NOSYSTEM`), back when the run ends; they read git's output as UTF-8, whatever the console's code page, so a clone whose git folder or files have non-ASCII names gets the same checks. All the scripts keep `GIT_CONFIG_NOSYSTEM` as you set it; your own global and system git config still apply, and `git`, `gpg` and `cosign` are the ones found on `PATH`, trusted as found. The tag is read once, and the commit it names is the one checked out. On Windows PowerShell 5.1 and 7, a download redirected through any address that is not https is refused, as the POSIX installers' `curl` does. `APOTHEM_HOME` must be a folder only you can write, since anyone who can write to it can change the code the `apothem` command runs; on Windows, a folder made at the root of a drive (such as `C:\apothem`) can be changed by every user who signs in, under Windows' default permissions. Each fetched install and its dry run, and each update without `APOTHEM_SOURCE`, warns, without stopping, when others can write to `APOTHEM_HOME` or the folder that holds it, or own either; on Windows the warning comes from `install.ps1` and `update.ps1`, as `install.sh` and `update.sh` do not check under Git Bash, MSYS2 or Cygwin. The installers and updaters also refuse, before they fetch anything, to move `APOTHEM_HOME` to a release older than the one it holds, whether `APOTHEM_REF` pins it or it is the newest tag the remote lists (a remote that hides newer tags), unless `--allow-downgrade` (`-AllowDowngrade`) or `APOTHEM_ALLOW_DOWNGRADE=1` is given: the check that the signed tag names the release stops a re-pointed tag, not a genuine older one. The [install guide](https://apothem.ahmedgad.com/docs/install#trust-model) lists every mode.

A piped one-liner (`curl ... | sh`, `irm ... | iex`) never runs a local tree. It does not look in the current folder or its parent folders. The installers use a local tree only when you run the checkout's own `scripts/installer/install.sh` (or `install.ps1`) by its path, from any folder, or when `APOTHEM_SOURCE` names it. The installers, updaters and uninstallers, the `apothem` shims, the npm launcher, the hooks and the conformity gate's validator processes keep the current folder off Python's module search path. A `python -m apothem` command you type yourself does not: `-m` reads modules from the current folder first, so run it only from a folder you trust. The npm launcher also finds `python3`, `python` and `py` only in the full-path entries of `PATH` and starts the one it finds by its full path, so a program of that name in the current folder never starts (Windows would otherwise look there first); `APOTHEM_PYTHON` must be a full path, or a name found the same way. The installers' `git` commands that do not work on a clone do not read a repository in the current folder. Empty and relative entries in your own `PYTHONPATH` are not passed on to the engine by any launcher (the installers, updaters, uninstallers, the POSIX and Windows `apothem` shims, and the npm launcher). A kept entry must be a full path: on Windows a drive path such as `C:\lib` or a network path, elsewhere a path that starts with `/`. A rooted `\lib` or a drive-relative `C:lib` is dropped. The sh scripts ask the Python they run which form it reads, and the `apothem` shim they write keeps that form. A Windows Python (the usual one under Git Bash) gets the engine paths in Windows form, joined with `;`, and keeps only the drive and network paths of your `PYTHONPATH`. A POSIX Python, including Cygwin's and MSYS2's own `python3`, gets POSIX paths joined with `:` and keeps only entries that start with `/`. The updaters do not rewrite an existing `apothem` shim: to replace a shim written by release 1.0.1 to 1.5.0, run the installer (`install.sh` or `install.ps1`) again.

Hook commands that the Apothem adapters write, and the Claude Code plugin's hook script, start Python with `-E -s`. A hook runs in whatever folder the assistant opened, on every tool call, and an empty `PYTHONPATH` entry stands for that folder. `-E` makes Python ignore `PYTHONPATH` and the other `PYTHON*` variables, and `-s` leaves out the user site-packages. The hooks use only the standard library and their own files. An install made by an earlier release keeps the old commands until `apothem install` or `apothem update` runs again; an update replaces them and leaves your own hooks alone, and an uninstall removes both forms. The conformity gate starts each of its validator processes with `-E -s` as well. When you run the gate yourself, start it by its script path with `-E -s` too, as the [conformity gate docs](https://apothem.ahmedgad.com/docs/conformity-gate) show, so the checked project's Python files and your `PYTHONPATH` stay out of it. That covers Python only; the next paragraph covers the `git` the gate runs. The Claude Code statusline snippet in `~/.claude/.apothem/support/statuslines/conformity.json` starts Python with `-E -s` too. No install or update writes the `statusLine` setting, so if you copied an earlier snippet's command into your `settings.json`, point it at `~/.claude/.apothem/support/statuslines/render.py` (an update removes the old copy in `~/.claude/statuslines/` only when your `statusLine` does not run it) and add `-E -s` after the interpreter yourself.

The conformity gate runs `git` in the project it checks: `--all-perwrite` lists the tracked files, three standalone validators read the tracked files or the commit history, and the two `--staged` change-set checks read the staged change. A repository's own `.git/config`, the files it includes and `.git/config.worktree` can name a program for git to start while it only reads: a file-system monitor (`core.fsmonitor`), a signature checker (`gpg.program`, `gpg.ssh.program` or `gpg.x509.program`, started by `log.showSignature` or a `%G` placeholder in `format.pretty`), a second git inside a submodule that reads the submodule's own settings (`diff.submodule=diff`), or, in a partial clone, the transport that fetches a missing object (`remote.<name>.uploadpack`, `core.sshCommand`, an `ext::` address). Every git command the gate runs turns these off with options on git's command line, which win over every configuration file and reach any git that git starts: no file-system monitor, no hooks, pager or automatic maintenance, signature programs set to a path where nothing can exist, no external diff or text-conversion program, submodule changes shown as commit ids only, and no diff order file (`diff.orderFile`), excludes file (`core.excludesFile`) or mailmap file read. File contents are read with `git cat-file blob`, which refuses a submodule entry. It also sets `GIT_NO_LAZY_FETCH=1` and an empty `GIT_ALLOW_PROTOCOL`, which allows no transport whatever the repository's `protocol.*` settings say. The gate starts git only from a full-path entry of your `PATH`: it skips empty and relative entries, which name the current folder, and the current folder that Windows searches first for a program. git gets only those `PATH` entries for the programs it starts by name. A project that arrives with its `.git` folder from someone else therefore cannot make the gate's git commands run a program through any of these settings. Two limits remain: the repository can still make git read a path elsewhere through any setting or repository file that names one, for example `include.path` or `includeIf`, `core.worktree`, the `gitdir:` line of a `.git` file, or borrowed objects (`.git/objects/info/alternates`), and on Windows a network path there (`\\server\share`) makes Windows connect to that server and send your sign-in to it (Git for Windows 2.55 refuses a network path in a `gitdir:` line before it connects, unless your own `safe.directory` setting allows that path); and the list covers the settings known today, so a later git release can add one it does not cover. Your own global and system git configuration and `GIT_*` variables still apply, except the settings and variables named here, which the gate sets for its own git commands.

To verify a release tag locally: import the maintainer signing key, confirm the imported key's fingerprint, then run `git verify-tag <tag>` inside the clone.

### Release tags are not all the same kind of object

| Tag | Tag object | How to verify it |
| --- | --- | --- |
| `v1.6.0` | annotated, GPG-signed | `git verify-tag v1.6.0` |
| `v1.5.0` | annotated, GPG-signed | `git verify-tag v1.5.0` |
| `v1.4.0` | annotated, GPG-signed | `git verify-tag v1.4.0` |
| `v1.3.0` | annotated, GPG-signed | `git verify-tag v1.3.0` |
| `v1.2.2` | annotated, GPG-signed | `git verify-tag v1.2.2` |
| `v1.2.1` | annotated, GPG-signed | `git verify-tag v1.2.1` |
| `v1.2.0` | annotated, GPG-signed | `git verify-tag v1.2.0` |
| `v1.1.0` | annotated, GPG-signed | `git verify-tag v1.1.0` |
| `v1.0.2` | annotated, GPG-signed | `git verify-tag v1.0.2` |
| `v1.0.1` | lightweight (no tag object) | `git verify-commit v1.0.1` — the commit it names is GPG-signed |

`v1.0.1` was pushed as a lightweight tag. A lightweight tag has no object to sign, so `git verify-tag v1.0.1` fails ("cannot verify a non-tag object") and the one-shot installer, when it checks the tag (every network install does, except in `checksum` mode), aborts with its "unsigned or its signature did not verify" message when `APOTHEM_REF=v1.0.1`. The release commit itself is signed, so `git verify-commit v1.0.1` verifies it. Published tags are kept as they are rather than rewritten, so this limit is permanent for `v1.0.1`: pin `v1.0.2` or later for a verified install. Every release from `v1.0.2` on is an annotated, signed tag (`git tag -a -s`).

### Maintainer signing key

Release tags are signed with this key. The installers pin its fingerprint, so a tag signed by any other key is refused:

| Field | Value |
| --- | --- |
| Owner | Ahmed G. Gad `<me@ahmedgad.com>` |
| Algorithm | ed25519 |
| Fingerprint | `5C89 98F9 F241 7204 45D3  F28B 7039 6FED 9C63 4163` |
| Published at | <https://github.com/ahmed-g-gad.gpg> |

Import it once, then check that `gpg` prints the fingerprint above:

```shell
curl -fsSL https://github.com/ahmed-g-gad.gpg | gpg --import
gpg --fingerprint 70396FED9C634163
```

On Windows, `git verify-tag` reads the keyring of the `gpg` that ships with
Git for Windows, so run the same commands through Git's own `bash`:

```powershell
& "$env:ProgramFiles\Git\bin\bash.exe" -c 'curl -fsSL https://github.com/ahmed-g-gad.gpg | gpg --import && gpg --fingerprint 70396FED9C634163'
```

If the fingerprint differs, do not install: report it through the channels
above.

## Response timeline

The maintainer commits to the following service levels, measured from the moment the report is received through the channels above:

- **Acknowledgement:** within 48 hours of receipt. The reporter receives confirmation that the report was received and is under review.
- **Triage and severity assessment:** within 7 days. The maintainer assigns a severity rating (Low / Medium / High / Critical) and confirms scope.
- **Fix or public-disclosure decision:** within 90 days from triage. The maintainer either ships a fix, publishes a mitigation advisory, or — in exceptional cases — extends the window with the reporter's agreement.

## Public-disclosure timeline

This project follows coordinated disclosure. Public disclosure happens after the fix lands in a supported release, or 90 days after triage, whichever is sooner. For High or Critical issues, the maintainer coordinates with the reporter on the exact disclosure date so that downstream consumers have time to upgrade. Reporters who need an embargo extension should request it before the 90-day window closes; the maintainer will grant reasonable extensions when a fix is in active progress.

## Out of scope

The following are not in scope for this policy:

- Social-engineering attacks against contributors, maintainers, or end users.
- Denial-of-service or volumetric abuse of public APIs that does not exploit a specific vulnerability.
- Vulnerabilities in third-party services, dependencies, or platforms not maintained by this project — report those upstream.

## Acknowledgement

Responsible reporters make this project safer for every user. The maintainer thanks every researcher who follows this policy and welcomes coordinated disclosure. Reporters who wish to be credited will be acknowledged in the release notes that ship the fix; reporters who prefer to remain anonymous will have their preference respected.
