"""Tests for scripts/release/verify-provenance.{sh,ps1} and the documented
verification identity.

The documented verification failed on genuine v1.1.0 assets: the identity used
the lowercase owner while Sigstore certificates carry ``Ahmed-G-Gad``, the
documented regexp was unanchored, and the script looked for ``.sig``/``.crt``
pairs and per-artifact provenance files the release never ships. These tests
run the POSIX script against fake ``cosign`` and ``slsa-verifier`` binaries
that record their arguments, and check every documented identity pattern
against a forged certificate subject.

Layer 1 checks the release tag's maintainer signature. Each run fetches the
tag from a local fixture repository whose tag objects carry a stub OpenPGP
block, and git hands that block to a stub ``gpg`` that replays GnuPG status
lines, so no key, network or host keyring is involved. Every run gets its own
HOME, USERPROFILE, APPDATA, LOCALAPPDATA and git global config.
"""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Final

import pytest

from tests._shared.bash_resolver import SKIP_REASON, find_test_bash
from tests._shared.git_env import hermetic_git_env

REPO_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
SH_SCRIPT: Final[Path] = REPO_ROOT / "scripts" / "release" / "verify-provenance.sh"
PS1_SCRIPT: Final[Path] = REPO_ROOT / "scripts" / "release" / "verify-provenance.ps1"

VERSION = "9.9.9"
TAG = f"v{VERSION}"
IDENTITY = (
    "https://github.com/Ahmed-G-Gad/apothem/.github/workflows/release.yml"
    f"@refs/tags/{TAG}"
)
GENUINE_SAN = IDENTITY
FORGED_SAN = (
    "https://github.com/evil/x/.github/workflows/y.yml@refs/heads/"
    "github.com/Ahmed-G-Gad/apothem/.github/workflows/release.yml@refs/tags/v1.1.0"
)

_FAKE_TOOL = """#!/usr/bin/env bash
printf '%s\\n' "$*" >> "{log}"
exit "${{FAKE_{name}_EXIT:-0}}"
"""


def _fake_bin(tmp_path: Path) -> tuple[Path, Path]:
    """Write a fake ``cosign`` and ``slsa-verifier``; return their folder and log."""
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    log = tmp_path / "calls.log"
    for tool, name in (("cosign", "COSIGN"), ("slsa-verifier", "SLSA")):
        path = fake_bin / tool
        path.write_text(
            _FAKE_TOOL.format(log=log, name=name), encoding="utf-8", newline="\n"
        )
        path.chmod(0o755)
    return fake_bin, log


def _release_dir(tmp_path: Path, *, legacy_archive_sigs: bool = True) -> Path:
    """Lay out a release asset set shaped like the published one."""
    assets = tmp_path / "assets"
    assets.mkdir()
    wheel = f"apothem-{VERSION}-py3-none-any.whl"
    sdist = f"apothem-{VERSION}.tar.gz"
    archives = [f"apothem-{TAG}-linux.tar.gz", f"apothem-{TAG}-windows.zip"]
    for name in (wheel, sdist, *archives):
        (assets / name).write_bytes(name.encode())
    for name in (wheel, sdist):
        (assets / f"{name}.cosign.bundle").write_text("{}", encoding="utf-8")
    suffix = ".sig" if legacy_archive_sigs else ".cosign.bundle"
    sums = "".join(
        f"{hashlib.sha256(name.encode()).hexdigest()}  {name}\n" for name in archives
    )
    (assets / "SHA256SUMS").write_text(sums, encoding="utf-8", newline="\n")
    for name in (*archives, "SHA256SUMS"):
        (assets / f"{name}{suffix}").write_text("{}", encoding="utf-8")
    (assets / "provenance.intoto.jsonl").write_text("{}\n", encoding="utf-8")
    return assets


MAINTAINER_FINGERPRINT = "5C8998F9F241720445D3F28B70396FED9C634163"
OTHER_FINGERPRINT = "C2CD460ED9DCEF33C51123AE984AE72EA84995CA"


def _validsig(primary: str) -> str:
    """GnuPG's status lines for a good signature whose primary key is PRIMARY."""
    return (
        "[GNUPG:] NEWSIG\n"
        f"[GNUPG:] GOODSIG {primary[-16:]} Release Signer <signer@example.invalid>\n"
        f"[GNUPG:] VALIDSIG {primary} 2026-11-28 1795865375 0 4 0 22 10 00 {primary}\n"
    )


GOOD_STATUS = _validsig(MAINTAINER_FINGERPRINT)
MISSING_KEY_STATUS = (
    "[GNUPG:] NEWSIG\n"
    "[GNUPG:] ERRSIG 70396FED9C634163 22 10 00 1795865375 9 "
    f"{MAINTAINER_FINGERPRINT}\n"
    "[GNUPG:] NO_PUBKEY 70396FED9C634163\n"
)


def _git(args: list[str], cwd: Path) -> str:
    """Run git in *cwd* without the host's settings and return what it printed."""
    result = subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        env=hermetic_git_env(),
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    assert result.returncode == 0, result.stderr
    return result.stdout.strip()


def _tag_repo(tmp_path: Path, tags: dict[str, str] | None = None) -> tuple[Path, str]:
    """A repository whose tags carry a stub OpenPGP block; return it and the
    tagged commit. TAGS maps each ref name to the name its tag object holds."""
    if shutil.which("git") is None:
        pytest.skip("git is not on PATH")
    repo = tmp_path / "origin"
    repo.mkdir()
    _git(["init", "--quiet"], repo)
    (repo / "README").write_text("release\n", encoding="utf-8")
    _git(["add", "README"], repo)
    _git(
        [
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=fixture@example.invalid",
            "-c",
            "commit.gpgsign=false",
            "commit",
            "--quiet",
            "-m",
            "release",
        ],
        repo,
    )
    commit = _git(["rev-parse", "HEAD"], repo)
    for ref, named in (tags or {TAG: TAG, "v9.9.8": "v9.9.8"}).items():
        body = tmp_path / f"{ref}.tag"
        body.write_text(
            f"object {commit}\ntype commit\ntag {named}\n"
            "tagger Fixture <fixture@example.invalid> 1700000000 +0000\n\n"
            "release\n-----BEGIN PGP SIGNATURE-----\n\nc3R1Yg==\n"
            "-----END PGP SIGNATURE-----\n",
            encoding="utf-8",
            newline="\n",
        )
        sha = _git(["hash-object", "-t", "tag", "-w", str(body)], repo)
        _git(["update-ref", f"refs/tags/{ref}", sha], repo)
    return repo, commit


def _isolated_env(tmp_path: Path, status: str, exit_code: int = 0) -> dict[str, str]:
    """A copy of the environment with its own home folders and a git global
    config whose gpg.program is a stub that prints STATUS and exits
    EXIT_CODE."""
    home = tmp_path / "home"
    home.mkdir(exist_ok=True)
    stub_dir = tmp_path / "stub-gpg"
    stub_dir.mkdir(exist_ok=True)
    (stub_dir / "status.txt").write_text(status, encoding="utf-8", newline="\n")
    stub = stub_dir / "gpg"
    stub.write_text(
        "#!/bin/sh\ncat >/dev/null\n"
        f"cat '{(stub_dir / 'status.txt').as_posix()}'\n"
        f"exit {exit_code}\n",
        encoding="utf-8",
        newline="\n",
    )
    stub.chmod(0o755)
    gitconfig = tmp_path / "gitconfig"
    gitconfig.write_text(
        f"[gpg]\n\tprogram = {stub.as_posix()}\n", encoding="utf-8", newline="\n"
    )
    env = hermetic_git_env()
    for key in [k for k in env if k.startswith(("APOTHEM_", "XDG_"))]:
        del env[key]
    env.pop("GNUPGHOME", None)
    env.update(
        {
            "HOME": str(home),
            "USERPROFILE": str(home),
            "APPDATA": str(home / "AppData" / "Roaming"),
            "LOCALAPPDATA": str(home / "AppData" / "Local"),
            "GIT_CONFIG_GLOBAL": str(gitconfig),
        }
    )
    return env


def _run(
    assets: Path,
    fake_bin: Path,
    *args: str,
    status: str = GOOD_STATUS,
    gpg_exit: int = 0,
    tags: dict[str, str] | None = None,
    **env_extra: str,
) -> subprocess.CompletedProcess[str]:
    """Run the shell script on *assets* with the fake tools first on ``PATH``.

    A repository with *tags* is made once per test, beside the assets.
    """
    bash = find_test_bash()
    if bash is None:
        pytest.skip(SKIP_REASON)
    tmp = assets.parent
    repo = tmp / "origin"
    if not repo.exists():
        _tag_repo(tmp, tags)
    env = _isolated_env(tmp, status, gpg_exit)
    env["PATH"] = f"{fake_bin}{os.pathsep}{env.get('PATH', '')}"
    env.update(env_extra)
    return subprocess.run(
        [bash, str(SH_SCRIPT), "--git-repo", str(repo), *args, str(assets)],
        env=env,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )


def _calls(log: Path, tool_marker: str) -> list[str]:
    if not log.exists():
        return []
    return [
        line for line in log.read_text().splitlines() if line.startswith(tool_marker)
    ]


def test_verifies_every_signed_asset_with_the_exact_identity(tmp_path: Path) -> None:
    fake_bin, log = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path)
    result = _run(assets, fake_bin)
    assert result.returncode == 0, result.stderr
    cosign = _calls(log, "verify-blob")
    assert len(cosign) == 5, cosign  # wheel, sdist, 2 archives, SHA256SUMS
    for call in cosign:
        assert "--bundle" in call
        assert f"--certificate-identity {IDENTITY}" in call
        assert (
            "--certificate-oidc-issuer https://token.actions.githubusercontent.com"
            in call
        )
        assert "identity-regexp" not in call
    signed = {call.rsplit(" ", 1)[1] for call in cosign}
    assert "SHA256SUMS" in signed
    assert f"apothem-{TAG}-linux.tar.gz" in signed


def test_slsa_layer_uses_the_single_provenance_and_mixed_case_source(
    tmp_path: Path,
) -> None:
    fake_bin, log = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path)
    assert _run(assets, fake_bin).returncode == 0
    slsa = _calls(log, "verify-artifact")
    assert len(slsa) == 1, slsa
    call = slsa[0]
    assert "--provenance-path provenance.intoto.jsonl" in call
    assert "--source-uri github.com/Ahmed-G-Gad/apothem" in call
    assert f"--source-tag {TAG}" in call
    assert f"apothem-{VERSION}-py3-none-any.whl" in call
    assert f"apothem-{VERSION}.tar.gz" in call
    assert "linux.tar.gz" not in call, "platform archives are not provenance subjects"


def test_accepts_new_style_archive_bundles(tmp_path: Path) -> None:
    fake_bin, log = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path, legacy_archive_sigs=False)
    assert _run(assets, fake_bin).returncode == 0
    assert len(_calls(log, "verify-blob")) == 5


def test_signed_sbom_is_verified_and_a_provenance_subject(tmp_path: Path) -> None:
    """New releases build, sign and hash the SBOM with the distributions."""
    fake_bin, log = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path, legacy_archive_sigs=False)
    (assets / "sbom.cdx.json").write_text("{}", encoding="utf-8")
    (assets / "sbom.cdx.json.cosign.bundle").write_text("{}", encoding="utf-8")
    assert _run(assets, fake_bin).returncode == 0
    assert any(c.endswith(" sbom.cdx.json") for c in _calls(log, "verify-blob"))
    (slsa,) = _calls(log, "verify-artifact")
    assert "sbom.cdx.json" in slsa


def test_unsigned_legacy_sbom_is_skipped(tmp_path: Path) -> None:
    """Releases up to v1.1.0 shipped an unsigned SBOM outside the provenance."""
    fake_bin, log = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path)
    (assets / "sbom.cdx.json").write_text("{}", encoding="utf-8")
    assert _run(assets, fake_bin).returncode == 0
    assert not any("sbom" in c for c in _calls(log, "verify-blob"))
    (slsa,) = _calls(log, "verify-artifact")
    assert "sbom.cdx.json" not in slsa


def test_signed_vsix_is_verified(tmp_path: Path) -> None:
    """The release signs the VS Code extension; its bundle must verify."""
    fake_bin, log = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path, legacy_archive_sigs=False)
    (assets / "apothem.vsix").write_bytes(b"vsix")
    (assets / "apothem.vsix.cosign.bundle").write_text("{}", encoding="utf-8")
    assert _run(assets, fake_bin).returncode == 0
    assert any(c.endswith(" apothem.vsix") for c in _calls(log, "verify-blob"))


def test_vsix_is_a_provenance_subject(tmp_path: Path) -> None:
    """The build job hashes dist/*, the .vsix included, into the provenance."""
    fake_bin, log = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path, legacy_archive_sigs=False)
    (assets / "apothem.vsix").write_bytes(b"vsix")
    (assets / "apothem.vsix.cosign.bundle").write_text("{}", encoding="utf-8")
    assert _run(assets, fake_bin).returncode == 0
    (slsa,) = _calls(log, "verify-artifact")
    assert slsa.endswith(" apothem.vsix") or " apothem.vsix " in slsa


def test_unsigned_vsix_fails(tmp_path: Path) -> None:
    fake_bin, _ = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path)
    (assets / "apothem.vsix").write_bytes(b"vsix")
    result = _run(assets, fake_bin)
    assert result.returncode == 1
    assert "apothem.vsix has no signature bundle" in result.stderr


def test_explicit_tag_overrides_the_derived_one(tmp_path: Path) -> None:
    fake_bin, log = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path)
    # The archives and their manifest belong to v9.9.9; without the manifest
    # the other layers check the files against the named release.
    for name in ("SHA256SUMS", "SHA256SUMS.sig"):
        (assets / name).unlink()
    result = _run(assets, fake_bin, "--tag", "v9.9.8")
    assert result.returncode == 0, result.stderr
    assert all("refs/tags/v9.9.8" in c for c in _calls(log, "verify-blob"))


def test_unsigned_release_asset_fails(tmp_path: Path) -> None:
    fake_bin, _ = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path)
    (assets / f"apothem-{VERSION}.tar.gz.cosign.bundle").unlink()
    result = _run(assets, fake_bin)
    assert result.returncode == 1
    assert "no signature bundle" in result.stderr


def test_cosign_failure_fails_the_chain(tmp_path: Path) -> None:
    fake_bin, _ = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path)
    assert _run(assets, fake_bin, FAKE_COSIGN_EXIT="1").returncode == 1


def test_slsa_failure_fails_the_chain(tmp_path: Path) -> None:
    fake_bin, _ = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path)
    assert _run(assets, fake_bin, FAKE_SLSA_EXIT="1").returncode == 1


_FULL_RUN = (
    "verify-provenance: chain OK (4 of 4 layers verified: "
    "tag signature, cosign signatures, SHA256SUMS manifest, SLSA provenance)"
)


def test_a_full_run_names_every_layer(tmp_path: Path) -> None:
    fake_bin, _ = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path)
    result = _run(assets, fake_bin, "--tag", TAG)
    assert result.returncode == 0, result.stderr
    assert result.stderr.splitlines()[-1] == _FULL_RUN


def test_a_missing_manifest_is_named_as_skipped(tmp_path: Path) -> None:
    """A partial run must not read as a verified release."""
    fake_bin, _ = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path, legacy_archive_sigs=False)
    (assets / "SHA256SUMS").unlink()
    (assets / "SHA256SUMS.cosign.bundle").unlink()
    result = _run(assets, fake_bin)
    assert result.returncode == 0, result.stderr
    last = result.stderr.splitlines()[-1]
    assert "chain OK" not in last
    assert last == (
        "verify-provenance: partial check, 3 of 4 layers verified "
        "(tag signature, cosign signatures, SLSA provenance); skipped: "
        "SHA256SUMS manifest (no SHA256SUMS file). The release is not "
        "verified until all four layers run."
    )


def test_a_missing_tool_is_named_as_skipped(tmp_path: Path) -> None:
    if shutil.which("slsa-verifier") is not None:
        pytest.skip("a real slsa-verifier is on PATH")
    fake_bin, _ = _fake_bin(tmp_path)
    (fake_bin / "slsa-verifier").unlink()
    assets = _release_dir(tmp_path)
    result = _run(assets, fake_bin)
    assert result.returncode == 0, result.stderr
    assert "slsa-verifier absent; skipping layer 4" in result.stderr
    assert result.stderr.splitlines()[-1] == (
        "verify-provenance: partial check, 3 of 4 layers verified "
        "(tag signature, cosign signatures, SHA256SUMS manifest); skipped: "
        "SLSA provenance (slsa-verifier not found). The release is not "
        "verified until all four layers run."
    )


def test_require_all_fails_a_partial_check(tmp_path: Path) -> None:
    """--require-all lets a caller trust the exit status alone."""
    fake_bin, _ = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path, legacy_archive_sigs=False)
    (assets / "SHA256SUMS").unlink()
    (assets / "SHA256SUMS.cosign.bundle").unlink()
    result = _run(assets, fake_bin, "--require-all", "--tag", TAG)
    assert result.returncode == 1, result.stderr
    assert result.stderr.splitlines()[-1].startswith(
        "verify-provenance: partial check, 3 of 4 layers verified"
    )


def test_require_all_passes_a_full_check(tmp_path: Path) -> None:
    fake_bin, _ = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path)
    result = _run(assets, fake_bin, "--require-all", "--tag", TAG)
    assert result.returncode == 0, result.stderr
    assert result.stderr.splitlines()[-1] == _FULL_RUN


def test_require_all_needs_the_tag_named(tmp_path: Path) -> None:
    """The wheel's own file name cannot substitute for the release meant."""
    fake_bin, log = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path)
    result = _run(assets, fake_bin, "--require-all")
    assert result.returncode == 1, result.stderr
    assert "--require-all needs --tag" in result.stderr
    assert _calls(log, "verify-blob") == []


def test_a_tag_read_from_the_wheel_name_is_flagged(tmp_path: Path) -> None:
    fake_bin, _ = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path)
    result = _run(assets, fake_bin)
    assert result.returncode == 0, result.stderr
    assert "comes from the wheel's file name" in result.stderr


def test_checksum_mismatch_fails(tmp_path: Path) -> None:
    fake_bin, _ = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path)
    (assets / f"apothem-{TAG}-linux.tar.gz").write_bytes(b"tampered")
    assert _run(assets, fake_bin).returncode == 1


def test_no_tag_derivable_fails(tmp_path: Path) -> None:
    fake_bin, _ = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path)
    (assets / f"apothem-{VERSION}-py3-none-any.whl").unlink()
    (assets / f"apothem-{VERSION}-py3-none-any.whl.cosign.bundle").unlink()
    result = _run(assets, fake_bin)
    assert result.returncode == 1
    assert "--tag" in result.stderr


# Layer 1: the maintainer's tag signature


def test_cosign_is_bound_to_the_signed_tags_commit(tmp_path: Path) -> None:
    """Every bundle must come from a run on the commit the signed tag names."""
    fake_bin, log = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path)
    _, commit = _tag_repo(tmp_path)
    result = _run(assets, fake_bin, "--tag", TAG)
    assert result.returncode == 0, result.stderr
    cosign = _calls(log, "verify-blob")
    assert len(cosign) == 5, cosign
    for call in cosign:
        assert f"--certificate-github-workflow-sha {commit}" in call, call


def test_a_tag_signed_by_another_key_fails(tmp_path: Path) -> None:
    """git verify-tag accepts any key the keyring trusts; the script does not."""
    fake_bin, log = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path)
    result = _run(assets, fake_bin, "--tag", TAG, status=_validsig(OTHER_FINGERPRINT))
    assert result.returncode == 1, result.stderr
    assert "layer 1" in result.stderr
    assert f"not signed by the maintainer key {MAINTAINER_FINGERPRINT}" in (
        result.stderr
    )
    assert _calls(log, "verify-blob") == []


def test_a_second_signature_from_another_key_fails(tmp_path: Path) -> None:
    fake_bin, _ = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path)
    status = GOOD_STATUS + _validsig(OTHER_FINGERPRINT)
    result = _run(assets, fake_bin, "--tag", TAG, status=status)
    assert result.returncode == 1, result.stderr
    # git refuses two signatures itself; either way layer 1 stops the run.
    assert "verify-provenance: layer 1: " in result.stderr
    assert "chain OK" not in result.stderr


def test_a_missing_maintainer_key_names_the_import(tmp_path: Path) -> None:
    fake_bin, _ = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path)
    result = _run(assets, fake_bin, "--tag", TAG, status=MISSING_KEY_STATUS, gpg_exit=2)
    assert result.returncode == 1, result.stderr
    assert "maintainer public key is not in the keyring" in result.stderr
    assert "gpg --import" in result.stderr


def test_a_repointed_tag_fails(tmp_path: Path) -> None:
    """A signed tag for another release, moved to this name, is refused."""
    fake_bin, log = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path)
    _tag_repo(tmp_path, {TAG: "v1.0.0"})
    result = _run(assets, fake_bin, "--tag", TAG)
    assert result.returncode == 1, result.stderr
    assert "re-pointed" in result.stderr
    assert _calls(log, "verify-blob") == []


def test_a_tag_missing_from_the_repository_fails(tmp_path: Path) -> None:
    fake_bin, _ = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path)
    result = _run(assets, fake_bin, "--tag", "v9.9.7")
    assert result.returncode == 1, result.stderr
    assert "could not fetch the v9.9.7 tag" in result.stderr


# Layer 3: the manifest names only this release's archives


def test_cosign_checks_the_manifest_before_it_is_read(tmp_path: Path) -> None:
    fake_bin, log = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path)
    result = _run(assets, fake_bin, "--tag", TAG)
    assert result.returncode == 0, result.stderr
    assert _calls(log, "verify-blob")[0].endswith(" SHA256SUMS")
    assert result.stderr.index("layer 2") < result.stderr.index("layer 3")


@pytest.mark.parametrize("form", ["absolute", "parent"])
def test_a_manifest_line_naming_another_path_fails_unopened(
    tmp_path: Path, form: str
) -> None:
    """``sha256sum -c`` would open any path the unchecked manifest names."""
    fake_bin, _ = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path)
    outside = tmp_path / "outside.txt"
    outside.write_bytes(b"elsewhere")
    named = outside.as_posix() if form == "absolute" else "../outside.txt"
    digest = hashlib.sha256(b"elsewhere").hexdigest()
    with (assets / "SHA256SUMS").open("a", encoding="utf-8", newline="\n") as sums:
        sums.write(f"{digest}  {named}\n")
    result = _run(assets, fake_bin, "--tag", TAG)
    assert result.returncode == 1, result.stderr
    assert "line 3 does not name a v9.9.9 platform archive" in result.stderr
    assert "no file it names was opened" in result.stderr


def test_a_manifest_for_another_release_fails(tmp_path: Path) -> None:
    fake_bin, _ = _fake_bin(tmp_path)
    assets = _release_dir(tmp_path)
    result = _run(assets, fake_bin, "--tag", "v9.9.8")
    assert result.returncode == 1, result.stderr
    assert "does not name a v9.9.8 platform archive" in result.stderr


# Documented identity patterns

_DOCS = (
    REPO_ROOT / "site" / "content" / "docs" / "runbooks" / "release-cycle.mdx",
    REPO_ROOT / "site" / "content" / "docs" / "security" / "index.mdx",
    REPO_ROOT / "SECURITY.md",
    SH_SCRIPT,
    PS1_SCRIPT,
)
_REGEXP_ARG = re.compile(r"--certificate-identity-regexp\s+['\"]([^'\"]+)['\"]")


def _documented_regexps() -> list[str]:
    found: list[str] = []
    for path in _DOCS:
        found.extend(_REGEXP_ARG.findall(path.read_text(encoding="utf-8")))
    return found


def test_documented_regexps_are_anchored_and_reject_a_forged_subject() -> None:
    patterns = _documented_regexps()
    assert patterns, "the security page documents an anchored regexp for any tag"
    for pattern in patterns:
        assert pattern.startswith("^"), f"{pattern} is not anchored at the start"
        assert pattern.endswith("$"), f"{pattern} is not anchored at the end"
        assert re.search(pattern, GENUINE_SAN), f"{pattern} rejects the genuine SAN"
        assert re.search(pattern, FORGED_SAN) is None, f"{pattern} accepts a forgery"


_LOWERCASE_IDENTITY = re.compile(
    r"--(?:certificate-identity(?:-regexp)?|source-uri)[ =]+['\"]?[^\s'\"]*"
    r"ahmed-g-gad/apothem"
)


def test_docs_use_the_certificate_owner_casing() -> None:
    """Identity checks are case-sensitive; certificates say Ahmed-G-Gad."""
    for path in _DOCS:
        text = path.read_text(encoding="utf-8")
        assert _LOWERCASE_IDENTITY.search(text) is None, path


def test_ps1_sibling_matches_the_posix_contract() -> None:
    text = PS1_SCRIPT.read_text(encoding="utf-8")
    assert "Ahmed-G-Gad/apothem" in text
    assert "--bundle" in text
    assert "--certificate-identity" in text
    assert "--certificate-identity-regexp" not in text
    assert "--certificate-github-workflow-sha" in text
    assert MAINTAINER_FINGERPRINT in text
    assert "provenance.intoto.jsonl" in text
    assert "--source-tag" in text
    assert "-Filter 'apothem.vsix'" in text, "the .vsix signature is checked"
    assert "chain OK (4 of 4 layers verified: $($layersOk -join ', '))" in text
    assert "partial check, $layersRun of 4 layers verified" in text
    for name in (
        "tag signature",
        "SHA256SUMS manifest",
        "cosign signatures",
        "SLSA provenance",
    ):
        assert f"$layersOk.Add('{name}')" in text, name


# The PowerShell sibling, executed

_FAKE_PS_TOOL = """Add-Content -LiteralPath '{log}' -Value ($args -join ' ')
exit $(if ($env:FAKE_{name}_EXIT) {{ [int]$env:FAKE_{name}_EXIT }} else {{ 0 }})
"""


def _fake_ps_bin(tmp_path: Path) -> tuple[Path, Path]:
    """Fake tools as .ps1 scripts, which pwsh resolves by bare name on PATH."""
    fake_bin = tmp_path / "psbin"
    fake_bin.mkdir()
    log = tmp_path / "ps-calls.log"
    for tool, name in (("cosign", "COSIGN"), ("slsa-verifier", "SLSA")):
        (fake_bin / f"{tool}.ps1").write_text(
            _FAKE_PS_TOOL.format(log=log, name=name), encoding="utf-8", newline="\n"
        )
    return fake_bin, log


def _run_ps(
    assets: Path,
    fake_bin: Path,
    *args: str,
    status: str = GOOD_STATUS,
    tags: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    """Run the PowerShell script on *assets* with the fake tools first on ``PATH``."""
    pwsh = shutil.which("pwsh")
    if pwsh is None:
        pytest.skip("pwsh is not on PATH")
    tmp = assets.parent
    repo = tmp / "origin"
    if not repo.exists():
        _tag_repo(tmp, tags)
    env = _isolated_env(tmp, status)
    env["PATH"] = f"{fake_bin}{os.pathsep}{env.get('PATH', '')}"
    return subprocess.run(
        [
            pwsh,
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(PS1_SCRIPT),
            "-AssetsDir",
            str(assets),
            "-GitRepo",
            str(repo),
            *args,
        ],
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


_ANSI_ESCAPE = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")


def _plain(output: str) -> str:
    """PowerShell's error view colours and wraps a message behind a ``|``
    gutter; return its words single-spaced."""
    words = _ANSI_ESCAPE.sub("", output).split()
    return " ".join(word for word in words if word != "|")


def test_ps1_full_run_names_every_layer(tmp_path: Path) -> None:
    fake_bin, log = _fake_ps_bin(tmp_path)
    assets = _release_dir(tmp_path)
    (assets / "apothem.vsix").write_bytes(b"vsix")
    (assets / "apothem.vsix.cosign.bundle").write_text("{}", encoding="utf-8")
    _, commit = _tag_repo(tmp_path)
    result = _run_ps(assets, fake_bin, "-Tag", TAG)
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines()[-1] == _FULL_RUN
    (slsa,) = _calls(log, "verify-artifact")
    assert "apothem.vsix" in slsa
    cosign = _calls(log, "verify-blob")
    assert cosign[0].endswith(" SHA256SUMS")
    for call in cosign:
        assert f"--certificate-github-workflow-sha {commit}" in call, call


def test_ps1_missing_manifest_is_a_partial_check(tmp_path: Path) -> None:
    fake_bin, _ = _fake_ps_bin(tmp_path)
    assets = _release_dir(tmp_path, legacy_archive_sigs=False)
    (assets / "SHA256SUMS").unlink()
    (assets / "SHA256SUMS.cosign.bundle").unlink()
    result = _run_ps(assets, fake_bin)
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines()[-1] == (
        "verify-provenance: partial check, 3 of 4 layers verified "
        "(tag signature, cosign signatures, SLSA provenance); skipped: "
        "SHA256SUMS manifest (no SHA256SUMS file). The release is not "
        "verified until all four layers run."
    )


def test_ps1_missing_tool_is_a_partial_check(tmp_path: Path) -> None:
    if shutil.which("slsa-verifier") is not None:
        pytest.skip("a real slsa-verifier is on PATH")
    fake_bin, _ = _fake_ps_bin(tmp_path)
    (fake_bin / "slsa-verifier.ps1").unlink()
    assets = _release_dir(tmp_path)
    result = _run_ps(assets, fake_bin)
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines()[-1] == (
        "verify-provenance: partial check, 3 of 4 layers verified "
        "(tag signature, cosign signatures, SHA256SUMS manifest); skipped: "
        "SLSA provenance (slsa-verifier not found). The release is not "
        "verified until all four layers run."
    )


def test_ps1_require_all_fails_a_partial_check(tmp_path: Path) -> None:
    fake_bin, _ = _fake_ps_bin(tmp_path)
    assets = _release_dir(tmp_path, legacy_archive_sigs=False)
    (assets / "SHA256SUMS").unlink()
    (assets / "SHA256SUMS.cosign.bundle").unlink()
    result = _run_ps(assets, fake_bin, "-RequireAll", "-Tag", TAG)
    assert result.returncode != 0
    assert "-RequireAll: 3 of 4 layers ran" in _plain(result.stderr)


def test_ps1_require_all_needs_the_tag_named(tmp_path: Path) -> None:
    fake_bin, log = _fake_ps_bin(tmp_path)
    assets = _release_dir(tmp_path)
    result = _run_ps(assets, fake_bin, "-RequireAll")
    assert result.returncode != 0
    assert "-RequireAll needs -Tag" in _plain(result.stderr)
    assert _calls(log, "verify-blob") == []


def test_ps1_a_tag_signed_by_another_key_fails(tmp_path: Path) -> None:
    fake_bin, log = _fake_ps_bin(tmp_path)
    assets = _release_dir(tmp_path)
    result = _run_ps(assets, fake_bin, "-Tag", TAG, status=_validsig(OTHER_FINGERPRINT))
    assert result.returncode != 0
    assert "not signed by the maintainer key" in _plain(result.stderr)
    assert _calls(log, "verify-blob") == []


def test_ps1_a_repointed_tag_fails(tmp_path: Path) -> None:
    fake_bin, _ = _fake_ps_bin(tmp_path)
    assets = _release_dir(tmp_path)
    _tag_repo(tmp_path, {TAG: "v1.0.0"})
    result = _run_ps(assets, fake_bin, "-Tag", TAG)
    assert result.returncode != 0
    assert "re-pointed" in _plain(result.stderr)


def test_ps1_a_manifest_line_naming_another_path_fails_unopened(
    tmp_path: Path,
) -> None:
    fake_bin, _ = _fake_ps_bin(tmp_path)
    assets = _release_dir(tmp_path)
    digest = hashlib.sha256(b"elsewhere").hexdigest()
    (tmp_path / "outside.txt").write_bytes(b"elsewhere")
    with (assets / "SHA256SUMS").open("a", encoding="utf-8", newline="\n") as sums:
        sums.write(f"{digest}  ../outside.txt\n")
    result = _run_ps(assets, fake_bin, "-Tag", TAG)
    assert result.returncode != 0
    assert "no file it names was opened" in _plain(result.stderr)
