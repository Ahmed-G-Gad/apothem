"""Run every documented install channel the way an anonymous new user would.

Why this check exists. The README and the install pages promise eight install
channels to people without access to this repository. A private repository, an
unpublished listing or a missing signing key turns a documented command into a
failure that only a new user sees. This driver runs each channel's documented commands in an isolated home
directory, with credentials removed from the environment and Git prompts
disabled, and reports which channels work.

What a channel runs. Each channel lists the commands exactly as the README
prints them (``documented``), so ``tests/scripts/test_channel_smoke.py`` can
assert the two stay in step. The driver runs the CLI equivalent where the
README shows an in-app slash command (the Claude Code plugin channel) and adds
the flag a non-interactive run needs where the tool would otherwise prompt
(``--consent``, ``-y``). Those adaptations are listed per channel in ``steps``.

What it does not do. It never uses a token, never writes outside its own
temporary directory, and never sends telemetry. The harness CLIs and runtimes a
channel names as prerequisites must already be on ``PATH``; a missing one is
reported as a failure, not skipped, unless ``--allow-missing-tools`` is passed
for a local run.

Usage::

    python scripts/dev/channel_smoke.py --list            # channel ids as JSON
    python scripts/dev/channel_smoke.py --channel npm     # run one channel
    python scripts/dev/channel_smoke.py --all             # run every channel

Exit status: 0 when every selected channel passes, 1 when any fails, 3 on a
usage error.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

REPO = "ahmed-g-gad/apothem"
REPO_URL = f"https://github.com/{REPO}"
SITE = "https://apothem.ahmedgad.com"
#: Where GitHub serves the maintainer's public signing key.
KEY_URL = "https://github.com/ahmed-g-gad.gpg"
#: The documented one-time key import before a verified one-shot install.
POSIX_KEY_IMPORT = f"curl -fsSL {KEY_URL} | gpg --import"
WINDOWS_KEY_IMPORT = (
    '& "$env:ProgramFiles\\Git\\bin\\bash.exe" -c '
    f"'curl -fsSL {KEY_URL} | gpg --import'"
)
STEP_TIMEOUT_SECONDS = 900
EXIT_OK = 0
EXIT_FAIL = 1
EXIT_USAGE = 3

#: Environment variable names that can carry a credential. The driver removes
#: every match so a run proves the channel works anonymously.
_CREDENTIAL_NAME = re.compile(
    r"(TOKEN|SECRET|PASSWORD|PASSWD|API_KEY|APIKEY|AUTH|CREDENTIAL|_KEY$)",
    re.IGNORECASE,
)
_CREDENTIAL_EXACT = frozenset(
    {"GH_HOST", "GITHUB_ACTOR", "NPM_CONFIG_USERCONFIG", "NODE_AUTH_TOKEN"}
)


@dataclass(frozen=True)
class Step:
    """One command a channel runs.

    Attributes:
        argv: The command and its arguments. With *interpreter*, only the first entry
            counts: the documented command line.
        interpreter: ``sh`` or ``pwsh``, the shell that gets the command line; None runs
            *argv* directly.
        cwd: Where to run it, relative to the channel's working folder.
    """

    argv: tuple[str, ...]
    interpreter: str | None = None
    cwd: str = "."


@dataclass(frozen=True)
class Channel:
    """One documented install channel, and the commands that prove it works.

    Attributes:
        id: The name on the command line and in the report.
        title: The number and name in the documentation.
        documented: The command lines a reader finds in the documentation.
        requires: The commands that must be on ``PATH``.
        steps: What to run, in order.
        runner: The GitHub Actions runner the channel needs.
        notes: How the steps differ from the documented lines.
    """

    id: str
    title: str
    documented: tuple[str, ...]
    requires: tuple[str, ...]
    steps: tuple[Step, ...]
    runner: str = "ubuntu-latest"
    notes: tuple[str, ...] = field(default_factory=tuple)


def _npx(*args: str) -> Step:
    return Step(("npx", "@ahmed-g-gad/apothem", *args))


CHANNELS: tuple[Channel, ...] = (
    Channel(
        id="claude-code-plugin",
        title="1 — Claude Code plugin",
        documented=(
            f"/plugin marketplace add {REPO}",
            "/plugin install apothem@apothem",
        ),
        requires=("claude",),
        steps=(
            Step(("claude", "plugin", "marketplace", "add", REPO)),
            Step(
                (
                    "claude",
                    "plugin",
                    "install",
                    "apothem@apothem",
                    "--scope",
                    "user",
                    "-y",
                )
            ),
        ),
        notes=("Runs the CLI form of the in-app /plugin commands.",),
    ),
    Channel(
        id="npm",
        title="2 — npm shim (npx)",
        documented=(
            "npx @ahmed-g-gad/apothem quickstart --harness claude-code --yes",
            "npx @ahmed-g-gad/apothem verify --harness claude-code",
            "npx @ahmed-g-gad/apothem --version",
        ),
        requires=("npx", "python3"),
        steps=(
            _npx("--version"),
            _npx("quickstart", "--harness", "claude-code", "--yes"),
            _npx("verify", "--harness", "claude-code"),
        ),
    ),
    Channel(
        id="npm-github",
        title="2 — npm shim from GitHub",
        documented=(f"npx github:{REPO} install --harness claude-code",),
        requires=("npx", "python3", "git"),
        steps=(Step(("npx", f"github:{REPO}", "--version")),),
    ),
    Channel(
        id="installer-posix",
        title="3 — one-shot installer (POSIX)",
        documented=(POSIX_KEY_IMPORT, f"curl -fsSL {SITE}/install.sh | sh"),
        requires=("curl", "sh", "git", "gpg", "python3"),
        steps=(
            Step((POSIX_KEY_IMPORT,), interpreter="sh"),
            Step((f"curl -fsSL {SITE}/install.sh | sh",), interpreter="sh"),
        ),
    ),
    Channel(
        id="installer-windows",
        title="3 — one-shot installer (Windows)",
        documented=(WINDOWS_KEY_IMPORT, f"irm {SITE}/install.ps1 | iex"),
        requires=("pwsh", "git"),
        steps=(
            Step((WINDOWS_KEY_IMPORT,), interpreter="pwsh"),
            Step((f"irm {SITE}/install.ps1 | iex",), interpreter="pwsh"),
        ),
        runner="windows-latest",
    ),
    Channel(
        id="vscode-extension",
        title="4 — VS Code family extension",
        documented=("code --install-extension apothem.vsix",),
        requires=("curl", "code"),
        steps=(
            Step(
                (
                    "curl",
                    "-fsSL",
                    "-o",
                    "apothem.vsix",
                    f"{REPO_URL}/releases/latest/download/apothem.vsix",
                )
            ),
            Step(("code", "--install-extension", "apothem.vsix")),
        ),
        notes=("Downloads the .vsix the README says each release attaches.",),
    ),
    Channel(
        id="vscode-marketplace",
        title="4 — VS Code family extension (Marketplace)",
        documented=("code --install-extension ahmed-g-gad.apothem-vscode",),
        requires=("code",),
        steps=(Step(("code", "--install-extension", "ahmed-g-gad.apothem-vscode")),),
        notes=(
            "Installs the published extension from the Visual Studio Marketplace"
            " by its identifier.",
        ),
    ),
    Channel(
        id="gemini-cli-extension",
        title="5 — Gemini CLI extension",
        documented=(
            f"gemini extensions install {REPO_URL}",
            "npx @ahmed-g-gad/apothem install --harness gemini-cli --project .",
            "npx @ahmed-g-gad/apothem verify --harness gemini-cli --project .",
        ),
        requires=("gemini", "npx", "python3"),
        steps=(
            Step(("gemini", "extensions", "install", REPO_URL, "--consent")),
            _npx("install", "--harness", "gemini-cli", "--project", "."),
            _npx("verify", "--harness", "gemini-cli", "--project", "."),
        ),
        notes=("Adds --consent, which skips the interactive confirmation.",),
    ),
    Channel(
        id="qwen-code-extension",
        title="6 — Qwen Code extension",
        documented=(
            f"qwen extensions install {REPO}",
            "npx @ahmed-g-gad/apothem install --harness qwen-code",
            "npx @ahmed-g-gad/apothem verify --harness qwen-code",
        ),
        requires=("qwen", "npx", "python3"),
        steps=(
            Step(("qwen", "extensions", "install", f"{REPO}:apothem", "--consent")),
            _npx("install", "--harness", "qwen-code"),
            _npx("verify", "--harness", "qwen-code"),
        ),
        notes=(
            "Adds --consent, which skips the interactive confirmation.",
            "Names the plugin (`:apothem`): the repository is also a Claude Code"
            " marketplace, so Qwen Code otherwise asks which plugin to install.",
        ),
    ),
    Channel(
        id="codex-plugin",
        title="7 — Codex plugin",
        documented=(
            f"codex plugin marketplace add {REPO} --sparse .agents/plugins"
            " --sparse plugins/apothem",
            "codex plugin add apothem@apothem",
            "npx @ahmed-g-gad/apothem install --harness codex",
            "npx @ahmed-g-gad/apothem verify --harness codex",
        ),
        requires=("codex", "npx", "python3"),
        steps=(
            Step(
                (
                    "codex",
                    "plugin",
                    "marketplace",
                    "add",
                    REPO,
                    "--sparse",
                    ".agents/plugins",
                    "--sparse",
                    "plugins/apothem",
                )
            ),
            Step(("codex", "plugin", "add", "apothem@apothem")),
            _npx("install", "--harness", "codex"),
            _npx("verify", "--harness", "codex"),
        ),
    ),
    Channel(
        id="direct-engine",
        title="8 — direct engine (python -m apothem)",
        documented=(
            f"git clone {REPO_URL}",
            "PYTHONPATH=src python -m apothem install --harness claude-code",
            "PYTHONPATH=src python -m apothem verify --harness claude-code",
        ),
        requires=("git", "python"),
        steps=(
            Step(("git", "clone", "--depth", "1", REPO_URL, "apothem")),
            Step(
                ("PYTHONPATH=src python -m apothem install --harness claude-code",),
                interpreter="sh",
                cwd="apothem",
            ),
            Step(
                ("PYTHONPATH=src python -m apothem verify --harness claude-code",),
                interpreter="sh",
                cwd="apothem",
            ),
        ),
        notes=("Needs the documented click and rich prerequisites.",),
    ),
)


def channel_ids() -> list[str]:
    """Return every channel id in documentation order."""
    return [channel.id for channel in CHANNELS]


def anonymous_env(home: Path) -> dict[str, str]:
    """Return an environment with credentials removed and ``HOME`` isolated.

    Git is pointed at an empty global config so no credential helper, URL
    rewrite, or stored token from the host applies, and its terminal prompt is
    disabled so a private source fails at once instead of waiting for input.

    Args:
        home: The folder that stands in for the home folder; the tool folders and the
            empty git config are made in it.

    Returns:
        The environment for the channel's commands.
    """
    env = {
        name: value
        for name, value in os.environ.items()
        if not _CREDENTIAL_NAME.search(name) and name not in _CREDENTIAL_EXACT
    }
    git_config = home / ".gitconfig-empty"
    git_config.parent.mkdir(parents=True, exist_ok=True)
    git_config.write_text("", encoding="utf-8")
    # Codex refuses a CODEX_HOME that does not exist yet.
    for tool_home in (".claude", ".codex"):
        (home / tool_home).mkdir(exist_ok=True)
    env.update(
        {
            "HOME": str(home),
            "USERPROFILE": str(home),
            "XDG_CONFIG_HOME": str(home / ".config"),
            "XDG_DATA_HOME": str(home / ".local" / "share"),
            "XDG_STATE_HOME": str(home / ".local" / "state"),
            "XDG_CACHE_HOME": str(home / ".cache"),
            "CLAUDE_CONFIG_DIR": str(home / ".claude"),
            "CODEX_HOME": str(home / ".codex"),
            "HERMES_HOME": str(home / ".hermes"),
            "GIT_CONFIG_GLOBAL": str(git_config),
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_TERMINAL_PROMPT": "0",
            "GCM_INTERACTIVE": "never",
            "npm_config_yes": "true",
            "npm_config_userconfig": str(home / ".npmrc"),
            "NO_COLOR": "1",
        }
    )
    return env


def missing_tools(channel: Channel) -> list[str]:
    """Return the prerequisite commands a channel names that are not on PATH."""
    return [tool for tool in channel.requires if shutil.which(tool) is None]


def _command(step: Step) -> list[str]:
    if step.interpreter == "sh":
        return ["sh", "-c", step.argv[0]]
    if step.interpreter == "pwsh":
        return ["pwsh", "-NoProfile", "-NonInteractive", "-Command", step.argv[0]]
    return list(step.argv)


def _display(step: Step) -> str:
    return step.argv[0] if step.interpreter else " ".join(step.argv)


def _stop_gpg_agents(env: dict[str, str]) -> None:
    """Stop the gpg daemons a step started in the temporary home.

    ``git verify-tag`` and a key import start gpg-agent (and keyboxd), which
    keep files under the temporary home open. On Windows an open file cannot
    be deleted, so the temporary directory could not be removed.
    """
    candidates = [shutil.which("gpgconf")]
    if os.name == "nt":
        program_files = os.environ.get("PROGRAMFILES", r"C:\Program Files")
        git_usr_bin = Path(program_files) / "Git" / "usr" / "bin"
        candidates.append(str(git_usr_bin / "gpgconf.exe"))
    for gpgconf in candidates:
        if gpgconf and Path(gpgconf).exists():
            with contextlib.suppress(OSError, subprocess.TimeoutExpired):
                subprocess.run(  # noqa: S603 - fixed argv
                    [gpgconf, "--kill", "all"],
                    env=env,
                    stdin=subprocess.DEVNULL,
                    capture_output=True,
                    timeout=60,
                    check=False,
                )


def run_channel(
    channel: Channel, *, allow_missing_tools: bool = False
) -> dict[str, object]:
    """Run one channel in a new temporary home.

    The run stops at the first command that fails or takes too long.

    Args:
        channel: The channel to run.
        allow_missing_tools: Report a channel whose commands are not all on ``PATH`` as
            skipped; False reports it as failed.

    Returns:
        The channel's ``status``, with a ``reason`` when it could not start and one
        entry in ``steps`` per command run.
    """
    record: dict[str, object] = {"channel": channel.id, "title": channel.title}
    absent = missing_tools(channel)
    if absent:
        record["status"] = "skipped" if allow_missing_tools else "failed"
        record["reason"] = "prerequisite not on PATH: " + ", ".join(absent)
        record["steps"] = []
        return record
    steps: list[dict[str, object]] = []
    with tempfile.TemporaryDirectory(
        prefix=f"channel-{channel.id}-", ignore_cleanup_errors=True
    ) as tmp:
        root = Path(tmp)
        home = root / "home"
        work = root / "work"
        home.mkdir()
        work.mkdir()
        env = anonymous_env(home)
        for step in channel.steps:
            cwd = work / step.cwd
            try:
                done = subprocess.run(  # noqa: S603 - argv is a fixed table above
                    _command(step),
                    cwd=cwd,
                    env=env,
                    stdin=subprocess.DEVNULL,
                    capture_output=True,
                    text=True,
                    timeout=STEP_TIMEOUT_SECONDS,
                    check=False,
                )
                code, tail = done.returncode, (done.stdout + done.stderr)[-2000:]
            except (OSError, subprocess.TimeoutExpired) as exc:
                code, tail = -1, f"{type(exc).__name__}: {exc}"
            steps.append({"command": _display(step), "exit": code, "output_tail": tail})
            if code != 0:
                break
        _stop_gpg_agents(env)
    record["steps"] = steps
    completed = len(steps) == len(channel.steps) and all(s["exit"] == 0 for s in steps)
    record["status"] = "passed" if completed else "failed"
    return record


def main(argv: list[str] | None = None) -> int:
    """Parse arguments, run the selected channels, and print a JSON report.

    Args:
        argv: The arguments without the program name; None reads the command line.

    Returns:
        0 when no selected channel failed, 1 when one did, or the usage code for an
        unknown channel.
    """
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n", 1)[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--list", action="store_true", help="print channel ids as JSON")
    group.add_argument(
        "--channel", action="append", help="run this channel (repeatable)"
    )
    group.add_argument("--all", action="store_true", help="run every channel")
    parser.add_argument(
        "--runner",
        help="with --list, print only the channels that run on this runner label",
    )
    parser.add_argument(
        "--allow-missing-tools",
        action="store_true",
        help="report a channel whose prerequisites are missing as skipped",
    )
    args = parser.parse_args(argv)

    if args.list:
        chosen = [c for c in CHANNELS if args.runner in (None, c.runner)]
        print(json.dumps([c.id for c in chosen]))
        return EXIT_OK

    selected = list(CHANNELS) if args.all else []
    for wanted in args.channel or []:
        match = [c for c in CHANNELS if c.id == wanted]
        if not match:
            print(
                f"unknown channel: {wanted}; known: {', '.join(channel_ids())}",
                file=sys.stderr,
            )
            return EXIT_USAGE
        selected.extend(match)

    results = [
        run_channel(channel, allow_missing_tools=args.allow_missing_tools)
        for channel in selected
    ]
    print(json.dumps(results, indent=2))
    failed = [r["channel"] for r in results if r["status"] == "failed"]
    for result in results:
        print(f"{result['status']:>8}  {result['channel']}", file=sys.stderr)
    return EXIT_FAIL if failed else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
