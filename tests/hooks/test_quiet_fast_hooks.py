"""Hooks that stay quiet when nothing is wrong and cheap when they run.

Pins the behavior that keeps per-tool-call hooks from costing context or time:

* the guards anchor "inside the project" on the payload's ``cwd`` (never on the
  tree the hook is installed in), so a write to the project's own plans tree is
  silent under a plugin install;
* a firing guard injects only its ``## Advisory`` template, filled with the
  findings, plus a pointer to the full procedure;
* every guard for one matcher runs in one process and answers with one
  envelope;
* the Bash plan guard inspects write targets, not substrings, and the git
  reminder fires only on a mechanical finding;
* the compaction tracker reads the measured context size and resets after a
  compaction;
* the bootstrap caches the interpreter it probed and accepts several messages.
"""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

from tests._shared.bash_resolver import SKIP_REASON, find_test_bash

_REPO_ROOT = Path(__file__).resolve().parents[2]
_HOOKS_DIR = _REPO_ROOT / "src" / "apothem" / "hooks"
_MESSAGES = _HOOKS_DIR / "messages"
for _path in (_HOOKS_DIR, _HOOKS_DIR / "lib"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import dispatch  # noqa: E402
import emit_hook_context as ehc  # noqa: E402
import message_text  # noqa: E402
import proactive_compaction_tracker as pct  # noqa: E402
import state_dir  # noqa: E402

from apothem.lib.plugin_tree import build_plugin_hooks_json  # noqa: E402

_BASH = find_test_bash()
# Built in two parts so license scanners do not read the literal as this file's
# own license expression.
_HEADER = "# fixture\n"


def _project(tmp_path: Path) -> Path:
    root = tmp_path / "project"
    (root / ".git").mkdir(parents=True)
    return root


def _run(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    payload: dict[str, object],
    *messages: str,
) -> str:
    """Run the PreToolUse hooks named by *messages* and return the text they add."""
    stream = io.StringIO(json.dumps(payload))
    stream.isatty = lambda: False  # type: ignore[method-assign]
    monkeypatch.setattr(sys, "stdin", stream)
    ehc.run_hook_mode_multi(
        "PreToolUse", [str(_MESSAGES / f"{m}.md") for m in messages], False, _HOOKS_DIR
    )
    envelope = json.loads(capsys.readouterr().out)
    # No guard fired: the dispatcher answers the bare empty object.
    return str(envelope.get("hookSpecificOutput", {}).get("additionalContext", ""))


class TestProjectRoot:
    """The project is the git root above the payload ``cwd``."""

    def test_payload_cwd_wins(self, tmp_path: Path) -> None:
        root = _project(tmp_path)
        (root / "src").mkdir()
        assert ehc.target_project_root({"cwd": str(root / "src")}) == root.resolve()

    def test_plans_write_is_silent_whatever_tree_the_hook_lives_in(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        # The regression: the plan guard used the hook's install tree as the
        # project root, so every write to the project's own plans tree fired.
        root = _project(tmp_path)
        payload = {
            "tool_name": "Write",
            "cwd": str(root),
            "tool_input": {
                "file_path": str(root / ".apothem" / "plans" / "p.md"),
                "content": "---\nphases: 3\n---\nTracks CM-19 and Phase-B.\n",
            },
        }
        text = _run(
            monkeypatch,
            capsys,
            payload,
            "pretooluse-write",
            "pretooluse-write-plan-guard",
        )
        assert text == ""


class TestPlanVerdicts:
    """The plans-locality matrix, applied mechanically."""

    @pytest.mark.parametrize(
        "rel",
        [
            ".apothem/plans/s/PLAN.md",
            "docs/plan-notes.md",
            "src/x.py",
        ],
    )
    def test_inside_the_project_is_allowed(self, tmp_path: Path, rel: str) -> None:
        root = _project(tmp_path)
        assert (
            ehc.classify_plan_target(str(root / rel), "phases:\n", root)
            == ehc.PLAN_ALLOW
        )

    def test_a_plans_tree_elsewhere_is_redirect_required(self, tmp_path: Path) -> None:
        root = _project(tmp_path)
        target = tmp_path / "home" / ".claude" / ".apothem" / "plans" / "p.md"
        assert ehc.classify_plan_target(str(target), "", root) == ehc.PLAN_REDIRECT

    def test_a_plan_named_file_elsewhere_is_soft_flagged(self, tmp_path: Path) -> None:
        root = _project(tmp_path)
        target = tmp_path / "Desktop" / "release-plan.md"
        assert ehc.classify_plan_target(str(target), "", root) == ehc.PLAN_SOFT_FLAG

    def test_the_scratchpad_is_exempt_from_the_soft_flag(self, tmp_path: Path) -> None:
        root = _project(tmp_path)
        scratch = tmp_path / "scratch"
        target = scratch / "notes.md"
        exempt = ehc._exempt_roots({"scratchpad_dir": str(scratch)})
        assert ehc.classify_plan_target(str(target), "", root, exempt) == ehc.PLAN_ALLOW


class TestShellWriteTargets:
    """Only paths a command writes are classified."""

    @pytest.mark.parametrize(
        ("command", "expected"),
        [
            ("echo hi > out.md", ["out.md"]),
            ("cat >> 'a b.md' <<'EOF'\nx\nEOF", ["'a b.md'"]),
            ("ls | tee -a log.txt other.txt", ["log.txt", "other.txt"]),
            ("Get-Date | Out-File -FilePath plan.md", ["plan.md"]),
            ("cp a.md b.md && mv b.md c.md", ["b.md", "c.md"]),
            ("python -m pytest -q 2>/dev/null", []),
            ("ls .apothem/plans", []),
        ],
    )
    def test_targets(self, command: str, expected: list[str]) -> None:
        assert ehc.shell_write_targets(command) == expected

    @pytest.mark.parametrize(
        ("command", "expected"),
        [
            # The audit's false positive: a ``>`` and a ``|`` inside a
            # double-quoted grep pattern that also holds single quotes.
            (
                "grep -n \"'<project>/.apothem/plans/'\\|plans belong under\" a.md",
                [],
            ),
            ('echo "a > b.md"', []),
            ("echo 'x | tee y.md'", []),
            ('echo "it\'s > here.md" > out.md', ["out.md"]),
            ("echo a\\>b.md", []),
            ('echo hi >"out file.md"', ['"out file.md"']),
            ("echo hi >| clobber.md", ["clobber.md"]),
        ],
    )
    def test_quoted_redirects_are_data(self, command: str, expected: list[str]) -> None:
        assert ehc.shell_write_targets(command) == expected

    @pytest.mark.parametrize(
        ("command", "expected"),
        [
            # A quote inside a comment opens nothing: the next line still runs.
            (
                "# don't touch\necho x > ~/.claude/.apothem/plans/a.md",
                ["~/.claude/.apothem/plans/a.md"],
            ),
            (
                "ls # what's here\ncp a.md ~/.claude/.apothem/plans/a.md",
                ["~/.claude/.apothem/plans/a.md"],
            ),
            ("echo hi # > not.md", []),
            # A ``#`` inside a word starts no comment.
            ("echo a#b > out.md", ["out.md"]),
        ],
    )
    def test_comments_are_data(self, command: str, expected: list[str]) -> None:
        assert ehc.shell_write_targets(command) == expected

    @pytest.mark.parametrize(
        ("command", "expected"),
        [
            # A backslash is a path separator: the quoted path still closes.
            (
                'echo x > "C:\\tmp\\" ; echo y > ~/.claude/.apothem/plans/d.md',
                ['"C:\\tmp\\"', "~/.claude/.apothem/plans/d.md"],
            ),
            (
                'Copy-Item a "C:\\dest\\" ; Set-Content -Path ~/.apothem/plans/e.md -Value x',
                ['"C:\\dest\\"', "~/.apothem/plans/e.md"],
            ),
            # The backtick escapes a quote.
            ('Write-Output "a`" > b" ; echo y > out.md', ["out.md"]),
        ],
    )
    def test_powershell_quoting(self, command: str, expected: list[str]) -> None:
        assert ehc.shell_write_targets(command, powershell=True) == expected

    @pytest.mark.parametrize(
        ("command", "expected"),
        [
            # A block comment is data, on one line or across several.
            ("Write-Output x <# > a.md #> > out.md", ["out.md"]),
            (
                "<#\nSet-Content -Path ~/.apothem/plans/a.md -Value x\necho y > b.md\n#>\n"
                "echo z > out.md",
                ["out.md"],
            ),
            # A here-string is data, single- or double-quoted.
            (
                "$t = @'\necho x > ~/.apothem/plans/a.md\nit's > b.md\n'@\n"
                "Set-Content -Path out.md -Value $t",
                ["out.md"],
            ),
            (
                '$t = @"\nCopy-Item a ~/.apothem/plans/b.md\n"quoted" > c.md\n"@\n'
                "$t | Out-File -FilePath out.md",
                ["out.md"],
            ),
            # A real redirect right after the closing delimiter still counts.
            ("@'\nx > a.md\n'@ > ~/.apothem/plans/c.md", ["~/.apothem/plans/c.md"]),
            ("<# note #> echo x > ~/.apothem/plans/d.md", ["~/.apothem/plans/d.md"]),
            # A closing delimiter that does not start a line closes nothing.
            ("@'\n x '@ > a.md\n'@ > out.md", ["out.md"]),
            # ``<#`` or ``@'`` inside a quoted string or a line comment opens
            # nothing.
            ('Write-Output "<# not a comment" > out.md', ["out.md"]),
            ("Write-Output '@'\necho x > out.md", ["out.md"]),
            ("# see <# here\necho x > out.md", ["out.md"]),
            # An unterminated construct holds the rest of the command.
            ("echo x <# open\necho y > a.md", []),
            ("$t = @'\necho y > a.md\nSet-Content -Path b.md -Value x", []),
            ('echo x > out.md ; $t = @"\necho y > a.md', ["out.md"]),
            # CRLF line endings close a here-string like LF ones.
            ("$t = @'\r\necho > a.md\r\n'@\r\necho > out.md", ["out.md"]),
            # A closer with leading blanks closes nothing, so this one never
            # closes.
            ("$t=@'\nx > a.md\n  '@\necho > out.md", []),
            # Typographic quotes are quotes, and open here-strings too.
            ("echo \u2018<#\u2019 > out.md", ["out.md"]),
            ("echo \u201c<#\u201d > out.md", ["out.md"]),
            ("$t = @\u2018\necho > a.md\n\u2019@\necho > out.md", ["out.md"]),
            # A ``$( ... )`` subexpression in a string holds its own quotes.
            ('echo "$("a<#b")" > out.md', ["out.md"]),
            ('echo "$( "x$("y")" )" ; echo z > out.md', ["out.md"]),
            # An escaped ``<`` makes ``#`` part of a word, not a comment.
            ("echo `<# > a.md", ["a.md"]),
        ],
    )
    def test_powershell_blocks_are_data(
        self, command: str, expected: list[str]
    ) -> None:
        assert ehc.shell_write_targets(command, powershell=True) == expected

    def test_bash_keeps_its_own_reading(self) -> None:
        # ``<#`` is not a block comment in a POSIX shell: ``#`` starts a word,
        # so the rest of the line is a comment and the next line still runs.
        assert ehc.shell_write_targets("cat <# x #> a.md\necho y > b.md") == ["b.md"]
        # After an escaped ``<`` the ``#`` is part of a word, not a comment.
        assert ehc.shell_write_targets("echo \\<# > a.md") == ["a.md"]

    def test_powershell_tool_reaches_the_plan_guard(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        root = _project(tmp_path)
        target = (tmp_path / "home" / ".apothem" / "plans" / "d.md").as_posix()
        payload = {
            "tool_name": "PowerShell",
            "cwd": str(root),
            "tool_input": {"command": f'echo x > "C:\\tmp\\" ; echo y > {target}'},
        }
        text = _run(monkeypatch, capsys, payload, "pretooluse-bash-plan-guard")
        assert "redirect-required" in text
        # Read with POSIX quoting, the quote stays open and the target is garbled.
        assert f"`{target}`" in text

    def test_quoted_redirect_never_reaches_the_plan_guard(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        root = _project(tmp_path)
        command = "grep -n \"'<project>/.apothem/plans/'\\|plans belong under\" a.md"
        payload = {"cwd": str(root), "tool_input": {"command": command}}
        text = _run(
            monkeypatch,
            capsys,
            payload,
            "pretooluse-bash",
            "pretooluse-bash-plan-guard",
        )
        assert text == ""

    def test_reading_the_plans_tree_is_silent(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        root = _project(tmp_path)
        payload = {
            "tool_name": "Bash",
            "cwd": str(root),
            "tool_input": {"command": "mkdir -p .apothem/plans && ls .apothem/plans"},
        }
        assert _run(monkeypatch, capsys, payload, "pretooluse-bash-plan-guard") == ""

    def test_writing_a_global_plans_tree_fires_briefly(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        root = _project(tmp_path)
        target = tmp_path / "home" / ".apothem" / "plans" / "p.md"
        payload = {
            "tool_name": "Bash",
            "cwd": str(root),
            "tool_input": {"command": f"echo x > {target.as_posix()}"},
        }
        text = _run(monkeypatch, capsys, payload, "pretooluse-bash-plan-guard")
        assert "redirect-required" in text
        assert "Full procedure:" in text
        assert len(text) < 800


class TestNotebookCell:
    """The text of a notebook cell is read like the text of a file."""

    def test_a_plan_id_in_a_new_cell_is_named(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        root = _project(tmp_path)
        payload = {
            "tool_name": "NotebookEdit",
            "cwd": str(root),
            "tool_input": {
                "notebook_path": str(root / "n.ipynb"),
                "new_source": "# TM-10 says so",
            },
        }
        text = _run(monkeypatch, capsys, payload, "pretooluse-notebookedit")
        assert "`TM-10`" in text


class TestPlanTerms:
    """Public identifiers that look like plan ids are not plan terms."""

    def test_standard_ids_are_ignored(self) -> None:
        assert ehc._plan_terms("UTF-8, SHA-256, ISO-8601, CVE-2026-1, RFC-2119") == []

    def test_plan_ids_are_found(self) -> None:
        assert ehc._plan_terms("see CM-19 and Phase-B, again CM-19") == [
            "CM-19",
            "Phase-B",
        ]

    def test_writes_outside_the_project_are_not_scanned(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        root = _project(tmp_path)
        payload = {
            "tool_name": "Write",
            "cwd": str(root),
            "tool_input": {
                "file_path": str(tmp_path / "memory" / "m.md"),
                "content": "CM-19",
            },
        }
        assert _run(monkeypatch, capsys, payload, "pretooluse-write") == ""


class TestGitReminder:
    """The git reminder is a mechanical check, not a standing lecture."""

    def test_clean_commit_is_silent(self) -> None:
        assert (
            ehc._git_write_findings('git commit -m "fix(hooks): handle UTF-8 paths"')
            == []
        )

    def test_findings(self) -> None:
        command = 'git commit -m "close CM-7" -m "Co-Authored-By: Claude <noreply@anthropic.com>"'
        findings = ehc._git_write_findings(command)
        assert any("`CM-7`" in f for f in findings)
        assert any("attribution" in f for f in findings)

    def test_suite_root_numeric_prefix(self) -> None:
        findings = ehc._git_write_findings("git mv a.md .apothem/plans/s/00-NOTES.md")
        assert any("numeric prefix" in f for f in findings)

    @staticmethod
    def _bash_guard(command: str, root: Path) -> dict[str, str] | None:
        """Return the values the git reminder fills in for *command*."""
        payload: dict[str, object] = {
            "tool_name": "Bash",
            "cwd": str(root),
            "tool_input": {"command": command},
        }
        return ehc.guard_values(
            "PreToolUse", str(_MESSAGES / "pretooluse-bash.md"), payload, root
        )

    @pytest.mark.parametrize(
        "command",
        [
            # A heredoc body is data written to a file, not a git command.
            "cat > notes.txt <<'EOF'\nThen run git commit with\n"
            "Co-Authored-By: Claude <noreply@anthropic.com>\nEOF",
            "cat <<EOF > plan.md\ngit tag CM-7\nEOF\nls",
            # Git words inside another command's argument are not a git write.
            'echo "remember to git commit CM-7" && ls',
            "printf 'git branch Phase-B\\n' > notes.txt",
        ],
    )
    def test_data_that_mentions_git_is_not_a_git_write(
        self, command: str, tmp_path: Path
    ) -> None:
        assert self._bash_guard(command, _project(tmp_path)) is None

    @pytest.mark.parametrize(
        "command",
        [
            "git commit -F - <<'EOF'\nfix: x\n\n"
            "Co-Authored-By: Claude <noreply@anthropic.com>\nEOF",
            "git commit -m \"$(cat <<'EOF'\nfix: x\n\n"
            'Co-Authored-By: Claude <noreply@anthropic.com>\nEOF\n)"',
            "cd repo && git commit -m 'close CM-7'",
            "GIT_AUTHOR_DATE=now git tag -a v1 -m 'Phase-B done'",
        ],
    )
    def test_a_git_write_and_its_heredoc_message_are_scanned(
        self, command: str, tmp_path: Path
    ) -> None:
        values = self._bash_guard(command, _project(tmp_path))
        assert values is not None
        assert values["findings"]

    _AGENT_TRAILER = "Co-Authored-By: Claude <noreply@anthropic.com>"

    @pytest.mark.parametrize(
        "command",
        [
            f"(git commit -m 'fix: x' -m '{_AGENT_TRAILER}')",
            f"{{ git commit -m 'fix: x' -m '{_AGENT_TRAILER}'; }}",
            f"if true; then git commit -m 'fix: x' -m '{_AGENT_TRAILER}'; fi",
            f"for f in a; do git commit -m 'fix: x' -m '{_AGENT_TRAILER}'; done",
            f"while false; do :; done; until true; do :; done; "
            f"! git commit -m 'fix: x' -m '{_AGENT_TRAILER}'",
            f"echo $(git commit -m 'fix: x' -m '{_AGENT_TRAILER}')",
            f"echo \"$(git commit -m 'fix: x' -m '{_AGENT_TRAILER}')\"",
            f"echo `git commit -m 'fix: x' -m '{_AGENT_TRAILER}'`",
            f"if git commit -m 'fix: x' -m '{_AGENT_TRAILER}'; then :; fi",
            f"true && (cd repo && git commit -m 'fix: x' -m '{_AGENT_TRAILER}')",
            f"bash -c \"git commit -m 'fix: x' -m '{_AGENT_TRAILER}'\"",
            f"sh -ec \"git commit -m 'fix: x' -m '{_AGENT_TRAILER}'\"",
            f"eval \"git commit -m 'fix: x' -m '{_AGENT_TRAILER}'\"",
            # A quoted message that spans lines is one argument of one statement.
            f'git commit -m "fix: x\n\n{_AGENT_TRAILER}"',
            # A command that runs another command still reveals the git write.
            f"xargs git commit -m 'fix: x' -m '{_AGENT_TRAILER}'",
            f"timeout 60 git commit -m 'fix: x' -m '{_AGENT_TRAILER}'",
            f"env -C repo git commit -m 'fix: x' -m '{_AGENT_TRAILER}'",
            f"env -u HOME -S git commit -m 'fix: x' -m '{_AGENT_TRAILER}'",
            f"nice -n 5 ionice -c3 git commit -m 'fix: x' -m '{_AGENT_TRAILER}'",
            f"stdbuf -oL git commit -m 'fix: x' -m '{_AGENT_TRAILER}'",
            f"wsl git commit -m 'fix: x' -m '{_AGENT_TRAILER}'",
            f"wsl -d Ubuntu -- git commit -m 'fix: x' -m '{_AGENT_TRAILER}'",
            f"wsl bash -lc \"git commit -m 'fix: x' -m '{_AGENT_TRAILER}'\"",
            f'cmd /c git commit -m "fix: x" -m "{_AGENT_TRAILER}"',
            f"cmd.exe /K \"git commit -m fix -m '{_AGENT_TRAILER}'\"",
            f"pwsh -c \"git commit -m 'fix: x' -m '{_AGENT_TRAILER}'\"",
            f"powershell -NoProfile -Command \"git commit -m '{_AGENT_TRAILER}'\"",
            # Git's global options stand between ``git`` and the subcommand.
            f"git -C repo commit -m 'fix: x' -m '{_AGENT_TRAILER}'",
            f"git -c user.name=x commit -m 'fix: x' -m '{_AGENT_TRAILER}'",
            f"git --no-pager commit -m 'fix: x' -m '{_AGENT_TRAILER}'",
            f"git -P commit -m 'fix: x' -m '{_AGENT_TRAILER}'",
            f"git --git-dir=.git --work-tree . commit -m '{_AGENT_TRAILER}'",
            f"git --namespace ns -C repo tag -a v1 -m '{_AGENT_TRAILER}'",
        ],
    )
    def test_a_git_write_inside_shell_grouping_is_scanned(
        self, command: str, tmp_path: Path
    ) -> None:
        values = self._bash_guard(command, _project(tmp_path))
        assert values is not None
        assert "attribution" in values["findings"]

    @pytest.mark.parametrize(
        "command",
        [
            f"cat > msg.txt <<'EOF'\nfix: x\n\n{_AGENT_TRAILER}\nEOF\n"
            "git commit -F msg.txt",
            f"cat <<EOF > ./msg.txt\nfix: x\n\n{_AGENT_TRAILER}\nEOF\n"
            "git commit --file=msg.txt",
            f"tee msg.txt <<'EOF' >/dev/null\nfix: x\n\n{_AGENT_TRAILER}\nEOF\n"
            "git commit -a --file msg.txt",
            f"printf 'fix: x\\n\\n{_AGENT_TRAILER}\\n' > msg.txt && "
            "git commit -Fmsg.txt",
        ],
    )
    def test_a_message_file_the_commit_reads_is_scanned(
        self, command: str, tmp_path: Path
    ) -> None:
        values = self._bash_guard(command, _project(tmp_path))
        assert values is not None
        assert "attribution" in values["findings"]

    @pytest.mark.parametrize(
        "command",
        [
            # Only the git statement's own words are scanned.
            f"echo '{_AGENT_TRAILER}' && git commit -m 'fix: x'",
            "echo 'see CM-7'; git tag v1",
            # A file the commit does not read is not its message.
            f"cat > other.txt <<'EOF'\n{_AGENT_TRAILER}\nEOF\ngit commit -F msg.txt",
            # Quoted text is not a subshell or a command substitution.
            f"echo \"(git commit -m '{_AGENT_TRAILER}')\"",
            f"echo '$(git commit -m \"{_AGENT_TRAILER}\")'",
            f"ls # don't git commit -m '{_AGENT_TRAILER}'",
            # ``echo`` prints its words, and a git read is not a git write.
            f"echo git commit -m '{_AGENT_TRAILER}'",
            f"git -C repo log --grep '{_AGENT_TRAILER}'",
            f"pwsh -c \"Write-Output '{_AGENT_TRAILER}'\"",
            f"cmd /c echo {_AGENT_TRAILER}",
        ],
    )
    def test_text_beside_a_git_write_is_not_its_message(
        self, command: str, tmp_path: Path
    ) -> None:
        assert self._bash_guard(command, _project(tmp_path)) is None


class TestHotPathImports:
    """A per-tool-call hook loads no module it does not use."""

    def test_pretooluse_does_not_import_logging(self, tmp_path: Path) -> None:
        home = tmp_path / "home"
        home.mkdir()
        env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
        env.update(HOME=str(home), USERPROFILE=str(home))
        env["APOTHEM_HOOK_STATE_DIR"] = str(tmp_path / "state")
        payload = {
            "tool_name": "Bash",
            "cwd": str(tmp_path),
            "tool_input": {"command": "ls -la"},
        }
        result = subprocess.run(
            [
                sys.executable,
                "-E",
                "-s",
                "-X",
                "importtime",
                str(_HOOKS_DIR / "dispatch.py"),
                "PreToolUse",
                "pretooluse-bash",
                "pretooluse-bash-plan-guard",
                "pretooluse-eval-guard",
            ],
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            env=env,
            cwd=tmp_path,
            check=False,
        )
        assert result.returncode == 0, result.stderr[-2000:]
        imported = {
            line.rsplit("|", 1)[-1].strip()
            for line in result.stderr.splitlines()
            if line.startswith("import time:")
        }
        assert "emit_hook_context" in imported
        assert "logging" not in imported

    def test_stop_with_session_end_off_loads_no_handler(self, tmp_path: Path) -> None:
        home = tmp_path / "home"
        home.mkdir()
        env = {
            k: v
            for k, v in os.environ.items()
            if k != "PYTHONPATH" and not k.startswith("APOTHEM_")
        }
        env.update(HOME=str(home), USERPROFILE=str(home))
        env["APOTHEM_HOOK_STATE_DIR"] = str(tmp_path / "state")
        result = subprocess.run(
            [
                sys.executable,
                "-E",
                "-s",
                "-X",
                "importtime",
                str(_HOOKS_DIR / "dispatch.py"),
                "Stop",
                "stop",
            ],
            input=json.dumps({"session_id": "s", "cwd": str(tmp_path)}),
            capture_output=True,
            text=True,
            env=env,
            cwd=tmp_path,
            check=False,
        )
        assert result.returncode == 0, result.stderr[-2000:]
        assert json.loads(result.stdout) == {}
        imported = {
            line.rsplit("|", 1)[-1].strip()
            for line in result.stderr.splitlines()
            if line.startswith("import time:")
        }
        assert "session_end_gate" not in imported

    def test_the_dispatcher_reads_the_gate_s_opt_in_variable(self) -> None:
        import session_end_gate

        assert dispatch._SESSION_END_ENABLED_ENV == session_end_gate.ENABLED_ENV


class TestAdvisoryRendering:
    """A firing guard injects its short template, filled, and nothing else."""

    def test_every_guard_message_has_an_advisory(self) -> None:
        guards = sorted(_MESSAGES.glob("pretooluse-*.md"))
        missing = [
            p.name
            for p in guards
            if p.stem
            not in {
                "pretooluse-conformity",
                "pretooluse-askuserquestion-recommended",
                "pretooluse-usage-pause",
            }
            and message_text.advisory_section(p.read_text(encoding="utf-8")) is None
        ]
        assert missing == []

    def test_fill_leaves_unknown_placeholders(self) -> None:
        assert message_text.fill_placeholders("{a} {b} {}", {"a": "x"}) == "x {b} {}"

    def test_merged_envelope_is_short(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        root = _project(tmp_path)
        payload = {
            "tool_name": "Write",
            "cwd": str(root),
            "tool_input": {
                "file_path": str(root / "app.py"),
                "content": _HEADER + "value = eval(text)  # CM-19\n",
            },
        }
        text = _run(
            monkeypatch,
            capsys,
            payload,
            "pretooluse-write",
            "pretooluse-write-plan-guard",
            "pretooluse-eval-guard",
        )
        assert text.startswith("[tool=Write]")
        assert "`CM-19`" in text
        assert "`eval(`" in text
        assert text.count("Full procedure:") == 2
        assert "Fail-disposition" not in text
        assert len(text) < 1500


class TestFastParse:
    """The dispatcher reads its fixed shapes without argparse."""

    def test_positional_messages(self) -> None:
        parsed = dispatch.fast_parse(
            ["PreToolUse", "pretooluse-write", "pretooluse-eval-guard"]
        )
        assert parsed is not None
        assert parsed.event_name == "PreToolUse"
        assert [Path(p).name for p in parsed.context_files] == [
            "pretooluse-write.md",
            "pretooluse-eval-guard.md",
        ]

    def test_flag_form_repeats(self) -> None:
        parsed = dispatch.fast_parse(
            ["--event-name", "PreToolUse", "--context-file", "a.md", "-c", "b.md", "-q"]
        )
        assert parsed is not None
        assert parsed.context_files == ["a.md", "b.md"]
        assert parsed.quiet is True

    @pytest.mark.parametrize(
        "argv",
        [["--help"], ["--event-name=Stop"], [], ["--context-file"], ["-x", "Stop"]],
    )
    def test_anything_else_falls_back(self, argv: list[str]) -> None:
        assert dispatch.fast_parse(argv) is None


class TestPluginHooksJson:
    """One process per matcher; the tracker never blocks."""

    def test_one_entry_per_matcher(self) -> None:
        events = build_plugin_hooks_json("lib/apothem")["hooks"]
        assert isinstance(events, dict)
        for groups in events.values():
            for group in groups:
                assert len(group["hooks"]) == 1

    def test_tracker_is_async(self) -> None:
        events = build_plugin_hooks_json("lib/apothem")["hooks"]
        assert isinstance(events, dict)
        (post,) = events["PostToolUse"]
        assert post["hooks"][0].get("async") is True
        (pre_write,) = [g for g in events["PreToolUse"] if g["matcher"] == "Write"]
        assert "async" not in pre_write["hooks"][0]


class TestContextTracker:
    """The tracker measures the context instead of guessing from output bytes."""

    @pytest.fixture(autouse=True)
    def _isolate(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        """Keep the hook's state in *tmp_path* and the host's context settings out."""
        monkeypatch.setenv(state_dir.OVERRIDE_ENV, str(tmp_path / "state"))
        for name in (
            pct.CONTEXT_WINDOW_ENV,
            "CLAUDE_CODE_AUTO_COMPACT_WINDOW",
            pct.ENABLED_ENV,
        ):
            monkeypatch.delenv(name, raising=False)

    @staticmethod
    def _transcript(path: Path, tokens: int, *, sidechain: int | None = None) -> None:
        """Add an answer that used *tokens*, a subagent's when *sidechain* is True."""
        usage = {"input_tokens": 2, "cache_read_input_tokens": tokens - 2}
        lines = [{"type": "assistant", "message": {"usage": usage}}]
        if sidechain is not None:
            lines.append(
                {
                    "type": "assistant",
                    "isSidechain": True,
                    "message": {"usage": {"input_tokens": sidechain}},
                }
            )
        with path.open("a", encoding="utf-8") as handle:
            for line in lines:
                handle.write(json.dumps(line, separators=(",", ":")) + "\n")

    def test_reads_the_newest_main_thread_usage(self, tmp_path: Path) -> None:
        transcript = tmp_path / "t.jsonl"
        self._transcript(transcript, 1000)
        self._transcript(transcript, 5000, sidechain=99)
        assert pct.context_tokens({"transcript_path": str(transcript)}) == 5000

    @pytest.mark.parametrize(
        ("tokens", "window", "sent", "level"),
        [
            (100_000, None, 0, None),
            (130_000, None, 0, 1),
            (130_000, None, 1, None),
            (260_000, None, 0, 2),
            (400_000, 1_000_000, 0, None),
            (500_000, 1_000_000, 0, 1),
            (760_000, 1_000_000, 1, 2),
        ],
    )
    def test_policy(
        self, tokens: int, window: int | None, sent: int, level: int | None
    ) -> None:
        assert pct.advisory_level(tokens, window, sent) == level

    def test_two_advisories_then_compaction_restarts(self, tmp_path: Path) -> None:
        transcript = tmp_path / "t.jsonl"
        payload: dict[str, object] = {
            "session_id": "s",
            "transcript_path": str(transcript),
        }
        self._transcript(transcript, 130_000)
        first = pct.evaluate(payload)
        assert "130,000 tokens" in str(first["hookSpecificOutput"])  # type: ignore[index]
        assert pct.evaluate(payload) == {}
        self._transcript(transcript, 260_000)
        assert pct.evaluate(payload) != {}
        self._transcript(transcript, 270_000)
        assert pct.evaluate(payload) == {}
        self._transcript(transcript, 20_000)  # compacted
        assert pct.evaluate(payload) == {}
        self._transcript(transcript, 125_000)
        assert pct.evaluate(payload) != {}

    def test_model_text_never_asks_the_model_to_compact(self) -> None:
        for level in (1, 2):
            text = pct._advisory_text(level, 300_000, None).lower()
            assert "compact" not in text.replace("proactive-compaction", "")


class TestUnusualPayloads:
    """Payloads and settings a hook meets at the edges."""

    def test_relative_targets_resolve_against_the_payload_cwd(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        root = _project(tmp_path)
        (root / "sub").mkdir()
        inside = {
            "tool_name": "Bash",
            "cwd": str(root / "sub"),
            "tool_input": {"command": "echo x > ../.apothem/plans/s/PHASE.md"},
        }
        assert _run(monkeypatch, capsys, inside, "pretooluse-bash-plan-guard") == ""
        escaping = {
            "tool_name": "Bash",
            "cwd": str(root / "sub"),
            "tool_input": {"command": "echo x > ../../home/.apothem/plans/p.md"},
        }
        assert "redirect-required" in _run(
            monkeypatch, capsys, escaping, "pretooluse-bash-plan-guard"
        )

    def test_apply_patch_targets_are_classified(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        root = _project(tmp_path)
        outside = (tmp_path / "home" / ".apothem" / "plans" / "p.md").as_posix()
        patch = (
            f"*** Begin Patch\n*** Add File: {outside}\n+master-plan: x\n*** End Patch"
        )
        payload = {
            "tool_name": "apply_patch",
            "cwd": str(root),
            "tool_input": {"command": patch},
        }
        assert "redirect-required" in _run(
            monkeypatch, capsys, payload, "pretooluse-write-plan-guard"
        )
        local = (root / ".apothem" / "plans" / "p.md").as_posix()
        patch = f"*** Begin Patch\n*** Add File: {local}\n+tracks CM-19\n*** End Patch"
        payload = {
            "tool_name": "apply_patch",
            "cwd": str(root),
            "tool_input": {"command": patch},
        }
        text = _run(
            monkeypatch,
            capsys,
            payload,
            "pretooluse-write",
            "pretooluse-write-plan-guard",
        )
        assert text == ""

    @pytest.mark.parametrize(
        ("command", "expected"),
        [
            ("cp a.md b.md > log.txt", ["log.txt", "b.md"]),
            ("cp -t /dest a.md b.md", ["/dest"]),
            ("mv --target-directory=/dest a.md", ["/dest"]),
            ("touch a.md b.md", ["a.md", "b.md"]),
            ("echo hi # > x.md", []),
            ("Set-Content -Value hi -Path plan.md", ["plan.md"]),
            ("Out-File -Encoding utf8 -FilePath:x.md", ["x.md"]),
            ("Copy-Item a.md -Destination b.md", ["b.md"]),
            ("New-Item -ItemType File notes.md", ["notes.md"]),
            ("FOO=1 sudo tee -a out.md", ["out.md"]),
            ("cat > s.py <<'EOF'\nif a > b.md:\n    pass\nEOF", ["s.py"]),
        ],
    )
    def test_write_target_forms(self, command: str, expected: list[str]) -> None:
        assert ehc.shell_write_targets(command) == expected

    def test_targets_are_capped(self) -> None:
        command = "; ".join(f"echo x > f{i}.md" for i in range(200))
        assert len(ehc.shell_write_targets(command)) == ehc._MAX_SHELL_TARGETS

    def test_unc_paths_are_never_resolved(self) -> None:
        assert (
            ehc._resolve_target("\\\\server\\share\\.apothem\\plans\\p.md", Path.cwd())
            is None
        )
        assert (
            ehc._resolve_target("//server/share/.apothem/plans/p.md", Path.cwd())
            is None
        )

    def test_os_temp_dir_is_exempt_without_temp_variables(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        import tempfile

        for name in ("TMPDIR", "TEMP", "TMP"):
            monkeypatch.delenv(name, raising=False)
        root = _project(tmp_path / "work")
        target = Path(tempfile.gettempdir()) / "apothem-test-notes.md"
        verdict = ehc.classify_plan_target(
            str(target), "", root, lambda: ehc._exempt_roots(None)
        )
        assert verdict == ehc.PLAN_ALLOW

    @pytest.mark.parametrize(
        "command",
        [
            'git commit -m "x" -m "Co-Authored-By: Jane Doe <jane@example.com>"',
            'git commit -m "x" -m "Co-Authored-By: Ro Bot <robot@example.com>"',
            'git commit -m "fix: explain the Claude Code hook contract"',
        ],
    )
    def test_human_and_product_mentions_are_not_attribution(self, command: str) -> None:
        assert ehc._git_write_findings(command) == []

    @pytest.mark.parametrize(
        "command",
        [
            'git commit -m "x" -m "Co-Authored-By: Qwen Coder <q@example.com>"',
            'git commit -m "x" -m "Co-Authored-By: ci <ci-bot@example.com>"',
            'git commit -m "[ai] tidy imports"',
            'git -c user.email=noreply@anthropic.com commit -m "x"',
            'git commit -m "update the Resumption Contract"',
        ],
    )
    def test_attribution_and_plan_vocabulary_are_found(self, command: str) -> None:
        assert ehc._git_write_findings(command) != []

    def test_adversarial_inputs_stay_fast(self) -> None:
        import time

        long_line = "Co-Authored-By: " + "a" * 50_000
        many_tokens = "cp " + " ".join(f"f{i}" for i in range(20_000)) + " dest"
        yaml_calls = "yaml.load(" * 20_000
        # This process's CPU time, not wall time: a runaway pattern burns
        # CPU, while a busy CI runner only makes the test wait its turn.
        started = time.process_time()
        ehc._git_write_findings("git commit -m '" + long_line + "'")
        ehc.shell_write_targets(many_tokens)
        ehc.shell_write_targets("<# @' " * 20_000, powershell=True)
        ehc.shell_write_targets("@'\n" + "'@ x\n" * 20_000, powershell=True)
        ehc.shell_write_targets('"$("' * 20_000, powershell=True)
        ehc._eval_primitives(yaml_calls)
        assert time.process_time() - started < 2.0


@pytest.mark.skipif(_BASH is None, reason=SKIP_REASON)
def test_bootstrap_ignores_a_relative_state_dir(tmp_path: Path) -> None:
    assert _BASH is not None
    env = dict(os.environ)
    env["APOTHEM_HOOK_STATE_DIR"] = "relative-state"
    payload = json.dumps({"tool_name": "Write", "cwd": str(tmp_path), "tool_input": {}})
    result = subprocess.run(
        [
            _BASH,
            str(_HOOKS_DIR / "lib" / "bootstrap.sh"),
            "PreToolUse",
            str(_MESSAGES / "pretooluse-write.md"),
        ],
        input=payload,
        capture_output=True,
        text=True,
        env=env,
        cwd=tmp_path,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert not (tmp_path / "relative-state").exists()


@pytest.mark.skipif(_BASH is None, reason=SKIP_REASON)
def test_bootstrap_caches_the_interpreter_and_takes_several_messages(
    tmp_path: Path,
) -> None:
    assert _BASH is not None
    env = dict(os.environ)
    env["APOTHEM_HOOK_STATE_DIR"] = str(tmp_path / "state")
    payload = json.dumps({"tool_name": "Write", "cwd": str(tmp_path), "tool_input": {}})
    stub = _HOOKS_DIR / "lib" / "bootstrap.sh"
    for _ in range(2):
        result = subprocess.run(
            [
                _BASH,
                str(stub),
                "PreToolUse",
                str(_MESSAGES / "pretooluse-write.md"),
                str(_MESSAGES / "pretooluse-eval-guard.md"),
            ],
            input=payload,
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )
        assert result.returncode == 0, result.stderr
        envelope = json.loads(result.stdout.strip().splitlines()[-1])
        assert envelope == {}
    cached = (
        (tmp_path / "state" / "interpreter-path").read_text(encoding="utf-8").strip()
    )
    assert cached


def _bootstrap_env(tmp_path: Path, **extra: str) -> dict[str, str]:
    """Return variables for the shell launcher, with a home and state of its own."""
    home = tmp_path / "home"
    home.mkdir(exist_ok=True)
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(("APOTHEM_", "CLAUDE_", "PYTHON"))
    }
    env.update(HOME=str(home), USERPROFILE=str(home))
    env["APOTHEM_HOOK_STATE_DIR"] = str(tmp_path / "state")
    env.update(extra)
    return env


def _run_bootstrap(
    env: dict[str, str], tmp_path: Path, event: str, *messages: str
) -> subprocess.CompletedProcess[str]:
    """Run the hooks through ``bootstrap.sh``, the way a plugin install does."""
    assert _BASH is not None
    payload = json.dumps({"session_id": "s", "cwd": str(tmp_path), "tool_input": {}})
    return subprocess.run(
        [
            _BASH,
            str(_HOOKS_DIR / "lib" / "bootstrap.sh"),
            event,
            *(str(_MESSAGES / f"{m}.md") for m in messages),
        ],
        input=payload,
        capture_output=True,
        text=True,
        env=env,
        cwd=tmp_path,
        check=False,
    )


def _fake_python(folder: Path, marker: Path) -> Path:
    """An executable named like Python that records each start in *marker*."""
    folder.mkdir(parents=True, exist_ok=True)
    fake = folder / "python3"
    fake.write_text(
        f"#!/bin/sh\nprintf started >> '{marker.as_posix()}'\nprintf '{{}}\n'\n",
        encoding="utf-8",
        newline="\n",
    )
    fake.chmod(0o755)
    return fake


def _cache(tmp_path: Path, interpreter: str) -> Path:
    cache = tmp_path / "state" / "interpreter-path"
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(interpreter + "\n", encoding="utf-8", newline="\n")
    return cache


@pytest.mark.skipif(_BASH is None, reason=SKIP_REASON)
def test_bootstrap_answers_stop_without_python_when_session_end_is_off(
    tmp_path: Path,
) -> None:
    marker = tmp_path / "started"
    fake = _fake_python(tmp_path / "bin", marker)
    cache = _cache(tmp_path, fake.as_posix())
    os.utime(cache, (fake.stat().st_mtime + 60, fake.stat().st_mtime + 60))

    off = _run_bootstrap(_bootstrap_env(tmp_path), tmp_path, "Stop", "stop")
    assert off.returncode == 0, off.stderr
    assert off.stdout.strip() == "{}"
    assert not marker.exists(), "the Stop hook started Python with the opt-in off"

    on = _run_bootstrap(
        _bootstrap_env(tmp_path, APOTHEM_SESSION_END_ENABLED="1"),
        tmp_path,
        "Stop",
        "stop",
    )
    assert on.returncode == 0, on.stderr
    assert marker.exists(), "the opted-in Stop hook must still run the gate"


@pytest.mark.skipif(_BASH is None, reason=SKIP_REASON)
def test_bootstrap_answers_usage_pause_without_python_when_no_usage_is_saved(
    tmp_path: Path,
) -> None:
    marker = tmp_path / "started"
    fake = _fake_python(tmp_path / "bin", marker)
    cache = _cache(tmp_path, fake.as_posix())
    os.utime(cache, (fake.stat().st_mtime + 60, fake.stat().st_mtime + 60))

    absent = _run_bootstrap(
        _bootstrap_env(tmp_path), tmp_path, "PreToolUse", "pretooluse-usage-pause"
    )
    assert absent.returncode == 0, absent.stderr
    assert absent.stdout.strip() == "{}"
    assert not marker.exists(), "the usage pause started Python with no usage file"

    usage = tmp_path / "state" / "usage" / "rate-limits.json"
    usage.parent.mkdir(parents=True)
    usage.write_text("{}", encoding="utf-8")
    present = _run_bootstrap(
        _bootstrap_env(tmp_path), tmp_path, "PreToolUse", "pretooluse-usage-pause"
    )
    assert present.returncode == 0, present.stderr
    assert marker.exists(), "with a usage file the handler must run"


@pytest.mark.skipif(_BASH is None, reason=SKIP_REASON)
def test_bootstrap_usage_check_skips_the_plugin_data_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The plugin case: ``CLAUDE_PLUGIN_DATA`` set, no state override.

    The status line runs without ``CLAUDE_PLUGIN_DATA`` and writes the usage
    file under the shared root; the plugin hook runs with it. The bash
    shortcut must look where Python's ``shared_usage_file_text`` looks, or it
    answers ``{}`` beside a usage file and the pause never fires.
    """
    plugin_data = tmp_path / "plugin-data"
    xdg = tmp_path / "xdg"
    env = _bootstrap_env(tmp_path, CLAUDE_PLUGIN_DATA=str(plugin_data))
    env.pop("APOTHEM_HOOK_STATE_DIR")
    env["XDG_STATE_HOME"] = str(xdg)

    # The interpreter cache is plugin-scoped state: under the plugin data folder.
    marker = tmp_path / "started"
    fake = _fake_python(tmp_path / "bin", marker)
    cache = plugin_data / "state" / "interpreter-path"
    cache.parent.mkdir(parents=True)
    cache.write_text(fake.as_posix() + "\n", encoding="utf-8", newline="\n")
    os.utime(cache, (fake.stat().st_mtime + 60, fake.stat().st_mtime + 60))

    # Python names the shared file under XDG_STATE_HOME, not the plugin folder.
    monkeypatch.delenv("APOTHEM_HOOK_STATE_DIR", raising=False)
    monkeypatch.setenv("CLAUDE_PLUGIN_DATA", str(plugin_data))
    monkeypatch.setenv("XDG_STATE_HOME", str(xdg))
    shared_usage = Path(state_dir.shared_usage_file_text())
    assert shared_usage == xdg / "apothem" / "usage" / "rate-limits.json"

    # A usage file in the plugin data folder is not the one the status line
    # writes: the shortcut still answers without Python.
    stale = plugin_data / "state" / "usage" / "rate-limits.json"
    stale.parent.mkdir(parents=True)
    stale.write_text("{}", encoding="utf-8")
    absent = _run_bootstrap(env, tmp_path, "PreToolUse", "pretooluse-usage-pause")
    assert absent.returncode == 0, absent.stderr
    assert absent.stdout.strip() == "{}"
    assert not marker.exists(), "the shortcut read the plugin data folder"

    # The file the status line writes makes the handler run.
    shared_usage.parent.mkdir(parents=True)
    shared_usage.write_text("{}", encoding="utf-8")
    present = _run_bootstrap(env, tmp_path, "PreToolUse", "pretooluse-usage-pause")
    assert present.returncode == 0, present.stderr
    assert marker.exists(), "the shortcut missed the shared usage file"


@pytest.mark.skipif(_BASH is None, reason=SKIP_REASON)
def test_bootstrap_reprobes_a_cached_program_that_is_not_python(
    tmp_path: Path,
) -> None:
    marker = tmp_path / "started"
    folder = tmp_path / "bin"
    fake = _fake_python(folder, marker)
    not_python = fake.rename(folder / "notepad")
    cache = _cache(tmp_path, not_python.as_posix())
    os.utime(cache, (not_python.stat().st_mtime + 60,) * 2)

    result = _run_bootstrap(
        _bootstrap_env(tmp_path), tmp_path, "PreToolUse", "pretooluse-write"
    )

    assert result.returncode == 0, result.stderr
    assert not marker.exists(), "the bootstrap ran a cached program that is not Python"
    envelope = json.loads(result.stdout.strip().splitlines()[-1])
    # No guard fires on an empty Write; the real dispatcher answers {}.
    assert envelope == {}
    assert "notepad" not in cache.read_text(encoding="utf-8")


@pytest.mark.skipif(_BASH is None, reason=SKIP_REASON)
def test_bootstrap_reprobes_when_the_interpreter_changed_after_the_cache(
    tmp_path: Path,
) -> None:
    marker = tmp_path / "started"
    fake = _fake_python(tmp_path / "bin", marker)
    cache = _cache(tmp_path, fake.as_posix())
    # The interpreter file is newer than the cache: it was replaced in place.
    os.utime(cache, (fake.stat().st_mtime - 3600,) * 2)

    result = _run_bootstrap(
        _bootstrap_env(tmp_path), tmp_path, "PreToolUse", "pretooluse-write"
    )

    assert result.returncode == 0, result.stderr
    assert not marker.exists(), "the bootstrap trusted a cache older than its target"
    envelope = json.loads(result.stdout.strip().splitlines()[-1])
    # No guard fires on an empty Write; the real dispatcher answers {}.
    assert envelope == {}


@pytest.mark.skipif(_BASH is None, reason=SKIP_REASON)
def test_bootstrap_reprobes_when_the_interpreter_folder_changed_after_the_cache(
    tmp_path: Path,
) -> None:
    marker = tmp_path / "started"
    fake = _fake_python(tmp_path / "bin", marker)
    cache = _cache(tmp_path, fake.as_posix())
    # A package manager keeps the archive's file date and renames the new
    # program into place (or relinks it), so the program looks older than the
    # cache while the folder that holds it changed after the cache was written.
    old = fake.stat().st_mtime - 7200
    os.utime(fake, (old, old))
    os.utime(cache, (old + 3600, old + 3600))
    os.utime(fake.parent, (old + 3600, old + 3600))

    hit = _run_bootstrap(
        _bootstrap_env(tmp_path), tmp_path, "PreToolUse", "pretooluse-write"
    )
    assert hit.returncode == 0, hit.stderr
    assert marker.exists(), "an unchanged program and folder must be a cache hit"
    marker.unlink()

    _cache(tmp_path, fake.as_posix())
    os.utime(cache, (old + 3600, old + 3600))
    os.utime(fake.parent, (old + 7200, old + 7200))
    result = _run_bootstrap(
        _bootstrap_env(tmp_path), tmp_path, "PreToolUse", "pretooluse-write"
    )

    assert result.returncode == 0, result.stderr
    assert not marker.exists(), "the bootstrap trusted a cache older than its folder"
    envelope = json.loads(result.stdout.strip().splitlines()[-1])
    # No guard fires on an empty Write; the real dispatcher answers {}.
    assert envelope == {}


class TestCacheAwareTiming:
    """The tracker notices an expired prompt cache past the save-state point.

    An expired cache means the next request re-reads the whole context at full
    price, so the advisory goes straight to "compact now" and says why.
    """

    @pytest.fixture(autouse=True)
    def _isolate(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        """Keep the hook's state in *tmp_path* and the host's cache settings out."""
        monkeypatch.setenv(state_dir.OVERRIDE_ENV, str(tmp_path / "state"))
        for name in (
            pct.CONTEXT_WINDOW_ENV,
            "CLAUDE_CODE_AUTO_COMPACT_WINDOW",
            pct.ENABLED_ENV,
            "CLAUDE_CODE_PROMPT_CACHE_TTL",
            "ENABLE_PROMPT_CACHING_1H",
        ):
            monkeypatch.delenv(name, raising=False)

    @staticmethod
    def _transcript(path: Path, tokens: int, stamp: str) -> None:
        usage = {"input_tokens": 2, "cache_read_input_tokens": tokens - 2}
        line = {"type": "assistant", "timestamp": stamp, "message": {"usage": usage}}
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(line, separators=(",", ":")) + "\n")

    def test_ttl_follows_the_harness_settings(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        assert pct.prompt_cache_ttl() == 300
        monkeypatch.setenv("ENABLE_PROMPT_CACHING_1H", "1")
        assert pct.prompt_cache_ttl() == 3600
        monkeypatch.setenv("CLAUDE_CODE_PROMPT_CACHE_TTL", "5m")
        assert pct.prompt_cache_ttl() == 300
        monkeypatch.setenv("CLAUDE_CODE_PROMPT_CACHE_TTL", "1h")
        assert pct.prompt_cache_ttl() == 3600

    def test_a_saved_usage_record_means_the_hour(self) -> None:
        usage = Path(state_dir.shared_usage_file_text())
        usage.parent.mkdir(parents=True, exist_ok=True)
        usage.write_text("{}", encoding="utf-8")
        assert pct.prompt_cache_ttl() == 3600

    def test_idle_time_comes_from_the_transcript_then_the_duration(self) -> None:
        assert pct.idle_seconds({}, 1000.0, now=1400.0) == 400.0
        assert pct.idle_seconds({"duration_ms": 90_000}, None, now=1.0) == 90.0
        assert pct.idle_seconds({"duration_ms": True}, None, now=1.0) is None
        # A clock skew (answer "after" now) falls back to the duration.
        assert pct.idle_seconds({"duration_ms": 2000}, 5.0, now=1.0) == 2.0

    def test_cold_cache_past_the_save_point_escalates(self) -> None:
        assert pct.advisory_level(130_000, None, 0, cache_cold=True) == 2
        assert pct.advisory_level(130_000, None, 1, cache_cold=True) == 2
        # Below the save-state point a cold cache changes nothing.
        assert pct.advisory_level(100_000, None, 0, cache_cold=True) is None

    def test_evaluate_reports_the_cold_cache(self, tmp_path: Path) -> None:
        transcript = tmp_path / "t.jsonl"
        self._transcript(transcript, 130_000, "2020-01-01T00:00:00Z")
        payload = {"session_id": "cold", "transcript_path": str(transcript)}

        envelope = pct.evaluate(payload)

        assert "prompt cache expired" in str(envelope["systemMessage"])
        context = str(envelope["hookSpecificOutput"])
        assert "prompt cache has expired" in context
        assert "compact" not in context.replace("proactive-compaction", "").lower()
        # Level 2 spends the cycle's budget: no repeat.
        assert pct.evaluate(payload) == {}

    def test_warm_cache_keeps_the_gentle_first_step(self, tmp_path: Path) -> None:
        transcript = tmp_path / "t.jsonl"
        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        self._transcript(transcript, 130_000, now)

        envelope = pct.evaluate(
            {"session_id": "warm", "transcript_path": str(transcript)}
        )

        assert "prompt cache" not in str(envelope)
        assert "growing" in str(envelope["systemMessage"])
