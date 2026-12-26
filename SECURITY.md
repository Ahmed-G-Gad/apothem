# Security Policy

## Reporting a vulnerability

**Report privately, never in a public issue or discussion.**

- **Preferred: GitHub Private Vulnerability Reporting.** Open the repository's **Security** tab and click **Report a vulnerability**. It opens a private workspace shared by you and the maintainer, where a CVE can be drafted and the advisory published at the end.
- **Email: `me@ahmedgad.com`.** Use it when GitHub Security Advisories are unavailable, when the report concerns the GitHub account itself, or when you prefer email. If you need encryption, ask at that address for the current public key before you send anything sensitive.

Include:

- what the issue is and its security impact, in plain language;
- steps to reproduce it, ideally a minimal proof of concept;
- the affected versions, with the commit SHA if you know it;
- any mitigation, workaround or patch you have already tested.

Code of conduct reports ([`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md)) use the same private channels and get the same confidentiality, but are handled separately. For those, say what happened and when.

## Response timeline

Counted from the moment your report arrives through a channel above:

- **Acknowledgement:** within 48 hours.
- **Triage:** within 7 days. The maintainer confirms the scope and assigns a severity: Low, Medium, High or Critical.
- **Fix or public-disclosure decision:** within 90 days from triage. The maintainer ships a fix, publishes a mitigation advisory or, in exceptional cases, extends the window with your agreement.

## Public disclosure

Disclosure is coordinated. It happens once the fix is in a supported release, or 90 days after triage, whichever is sooner. For a High or Critical issue, the maintainer agrees the exact date with you so that users have time to upgrade. If you need a longer embargo, ask before the 90 days end; reasonable extensions are granted while a fix is in progress.

You are credited in the release notes that ship the fix if you want to be, and stay anonymous if you do not. Thank you for reporting responsibly.

## Supported versions

| Version | Supported                                      |
| ------- | ---------------------------------------------- |
| 2.0.x   | ✓                                              |
| 1.6.x   | Critical security fixes only, until 2027-06-26 |
| 1.5.x   | Critical security fixes only, until 2027-05-26 |
| 1.4.x   | Critical security fixes only, until 2027-04-28 |
| 1.3.x   | Critical security fixes only, until 2027-04-26 |
| 1.2.x   | Critical security fixes only, until 2027-04-25 |
| 1.1.x   | Critical security fixes only, until 2027-04-15 |
| 1.0.x   | ✗                                              |

The latest minor receives all security fixes. A minor that is not listed is unsupported: upgrade before you ask for a fix.

## Out of scope

- Social-engineering attacks on contributors, maintainers or users.
- Denial of service or volumetric abuse of public APIs that does not exploit a specific vulnerability.
- Vulnerabilities in third-party services, dependencies or platforms this project does not maintain. Report those upstream.

## Release signing

Every release tag from `v1.0.2` on is GPG-signed with the [maintainer signing key](#maintainer-signing-key), and the release workflow signs every file it publishes:

| Files in a GitHub Release | Sigstore cosign bundle | SLSA build provenance |
| --- | --- | --- |
| The sdist, the wheel, `apothem.vsix`, `sbom.cdx.json` | Yes | Yes, in `provenance.intoto.jsonl` |
| The three platform archives and `SHA256SUMS` | Yes | No |
| `provenance.intoto.jsonl` | No; the SLSA generator signs it inside its own DSSE envelope | Not applicable |

GitHub also records a build-provenance attestation for the four files in the first row. It does not gate the release, so a release can lack it.

### What the installers check

The one-shot installers check a release before they change `APOTHEM_HOME` or write any configuration, and stop if a check fails. The [install guide](https://apothem.ahmedgad.com/docs/install#trust-model) says which checks run by default and how to choose.

1. **The tag.** `git verify-tag` must pass, the signature must come from the maintainer key below and no other, even one your keyring trusts, and the signed tag must name the release being installed. A signed tag of another release, re-pointed at this name, is refused.
2. **The archive, when cosign is used.** cosign must confirm that `SHA256SUMS` was signed by the release workflow at that tag (`https://github.com/Ahmed-G-Gad/apothem/.github/workflows/release.yml@refs/tags/<tag>`, issuer `https://token.actions.githubusercontent.com`), in a run on the commit the signed tag points at (`--certificate-github-workflow-sha`). The archive's SHA-256 must then match `SHA256SUMS`.

Neither signature is enough alone. The workflow runs for any tag that is pushed, so its signature does not show that the maintainer released that commit. The tag signature says nothing about the archive. Without cosign, the installer uses a git clone of the checked tag; a git tag names its commit by a SHA-1 object ID, and the cosign path adds the archive's SHA-256.

Two settings weaken this, and the installers warn when you use them:

- `APOTHEM_VERIFY=checksum` does not verify the release. `SHA256SUMS` comes from the same release as the archive, so anyone who can change one can change both. It runs only with `APOTHEM_ALLOW_UNVERIFIED=1`.
- `APOTHEM_ALLOW_UNVERIFIED=1` lets an unsigned tag, or one signed by another key, through on the clone path. It never relaxes the cosign path.

The installers and updaters also:

- refuse to move to an [older release](https://apothem.ahmedgad.com/docs/how-to/installer-environment-variables#moving-to-an-older-release) unless you allow it, because a genuine older tag passes every signature check;
- refuse a download redirected to an address that is not https;
- [stop on a clone](https://apothem.ahmedgad.com/docs/install/updating#what-stops-an-update-of-a-clone) whose settings, attributes, submodules or untracked files could run or load something the release did not ship;
- [clear or set the git variables](https://apothem.ahmedgad.com/docs/how-to/installer-environment-variables#git-and-python-settings-the-scripts-change) that could redirect git, and trust the `git`, `gpg` and `cosign` on your `PATH` and your own git configuration;
- put the earlier install back if a step fails, and [hold a lock](https://apothem.ahmedgad.com/docs/install/troubleshooting#the-installer-stops-another-run-holds-the-lock) so that two runs cannot overlap.

**Keep `APOTHEM_HOME` in a folder only you can write to.** Anyone who can write there can change the code that `apothem` runs as you. The installers [warn, but do not stop](https://apothem.ahmedgad.com/docs/how-to/installer-environment-variables#keep-apothem_home-private).

### Minimum cosign version

Use cosign 2.6.5 or later, or 3.1.3 or later on the 3.x line. An older cosign can accept a forged signature bundle without checking who signed it ([GHSA-fx35-mq7g-6g98](https://github.com/sigstore/cosign/security/advisories/GHSA-fx35-mq7g-6g98)), so its check of `SHA256SUMS` proves nothing about the signer. The installers do not check the cosign version; run `cosign version` to see yours. The tag signature check does not use cosign and still applies.

### Release tags are not all the same kind of object

| Tag | Tag object | How to verify it |
| --- | --- | --- |
| `v2.0.0` | annotated, GPG-signed | `git verify-tag v2.0.0` |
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

A lightweight tag has no object to sign, so `git verify-tag v1.0.1` fails with "cannot verify a non-tag object", and the installer stops on `APOTHEM_REF=v1.0.1` with "unsigned or its signature did not verify". Published tags are never rewritten, so this is permanent. Pin `v1.0.2` or later for a verified install.

To verify a tag yourself, import the key as below, check its fingerprint, then run the command from the table inside a clone.

### Maintainer signing key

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

**If the fingerprint differs, do not install.** Report it through the channels above.

## Running Apothem in folders you do not trust

**Python files in the current folder.** The installers, updaters and uninstallers, the `apothem` command, the npm launcher, the hooks and the conformity gate's validators never load Python modules from the current folder, and a piped one-liner (`curl ... | sh`, `irm ... | iex`) never uses a local source tree. `python -m apothem` is different: `-m` reads the current folder first, so run it only from a folder you trust. An `apothem` command written by release 1.0.1 to 1.5.0 still reads the current folder until you run the installer again; an update does not replace it.

**The npm launcher** starts only a Python it finds through a full-path entry of `PATH`, so a `python` in the current folder never starts. `APOTHEM_PYTHON` must be a full path, or a name found the same way.

**Hooks** run in whatever folder the assistant opened, on every tool call. They start Python with `-E -s`: `-E` ignores `PYTHONPATH` and the other `PYTHON*` variables, and `-s` leaves out the user site-packages. An install made by an earlier release keeps its old hook commands until you run `apothem install` or `apothem update`.

**The Claude Code statusline.** Apothem never writes the `statusLine` setting. If you copied an earlier snippet into your `settings.json`, point it at `~/.claude/.apothem/support/statuslines/render.py` and add `-E -s` after the interpreter yourself. An update removes the old copy in `~/.claude/statuslines/` only when your `statusLine` does not run it.

**The conformity gate.** Start it by its script path with `-E -s`, as the [conformity gate docs](https://apothem.ahmedgad.com/docs/conformity-gate) show. It also runs `git` in the project it checks (for `--all`, `--all-perwrite` and the `--staged` checks), and a project's own `.git/config` can name a program for git to start. The gate overrides the settings known to do that: hooks, the pager, `core.fsmonitor`, the `gpg.*` signature programs, external diff and text conversion, `diff.submodule`, automatic maintenance, and the transports a partial clone fetches through. It starts `git` only from a full-path entry of your `PATH`. Two [limits remain](https://apothem.ahmedgad.com/docs/usage/conformity-gate#check-a-project-that-came-from-someone-else):

- The project can still make git read a path it names, for example through `include.path`, `includeIf`, `core.worktree`, the `gitdir:` line of a `.git` file, or `.git/objects/info/alternates`. On Windows, a network path there (`\\server\share`) makes Windows connect to that server and send your sign-in to it. (Git for Windows 2.55 refuses a network path in a `gitdir:` line before it connects, unless your own `safe.directory` setting allows that path.)
- A later git release can add a setting that starts a program.
