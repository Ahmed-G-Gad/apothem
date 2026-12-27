"""Find and start the hook commands an install registered, for ``doctor``.

The check is harness-neutral: it holds no vendor config format. It reads the
files the current install at the root being checked wrote (from that root's
install record in the ledger, under any spelling of the folder), parses the
JSON ones, and collects every handler mapping whose command line the shared
install driver recognizes as Apothem-owned (``is_apothem_hook``: a command plus
optional ``args`` that point at the materialized ``hooks/dispatch.py`` or
``conformity/gate.py``). The command line is the one the tool itself runs: each
tool reads its own keys (:data:`_COMMAND_KEYS`, and ``args`` only for a tool
in :data:`_ARGS_KEYS`), so a line kept under a key the tool does not read is
neither judged nor started. Both registration shapes in use resolve to an
argv: exec form (the command is the interpreter, ``args`` the script and its
arguments) and shell form (one command string, split with :mod:`shlex`). On
Windows, a shell-form line written for PowerShell (Grok Build's, and Copilot's
``powershell``) starts with the call operator ``&``, which is PowerShell
syntax rather than part of the argv, so it is dropped first.

A project's files are shared: anyone who can commit to the project can change
them, so a project hook line that looks like Apothem's is no proof that
Apothem wrote it. For a project-scope harness doctor reads the install record
of the named project, takes handlers only from the places each tool reads them
(:func:`project_handlers`), at most :data:`_MAX_PROJECT_HANDLERS` from a file,
and starts a line only when it runs nothing but known code: its interpreter is
spelled as the one that install recorded (``python_bin``, trusted because the
ledger lives in the operator's own home, unless it lies inside the project) or
as the Python Apothem runs under; the options before the script take no value
and run no code; the script is spelled as the dispatcher the install recorded,
in a hook folder reached through no link, whose files still match the recorded
SHA-256 checksums and which holds no other Python file; and the arguments after
it are the ``--contract`` names Apothem writes. Every check that reads only the
line comes first. Doctor then starts those trusted strings, not the tokens read
from the file, and it opens or looks up no path a hook line names unless that
path is already trusted, nor follows a link it finds, so a line cannot make it
touch a path of its choosing, such as a network share. A trusted interpreter or
dispatcher that is gone is reported as unable to start, without starting
anything; any other line, and one whose trusted path cannot be looked up,
is reported as unchecked, with the reason. Every reported text has its
control characters spelled out. Files under the
operator's own home (user-scope harnesses) are read as they are.

Each distinct interpreter, options and script is started once with a no-op
payload: the registered arguments plus ``--help``, and ``{}`` on stdin. The
dispatcher prints its usage and exits 0 once its imports load; the gate's
``--hook`` mode treats a payload with no target path as a silent pass. Either
way nothing is written. The probe runs in a scratch directory with
``PYTHONPATH`` removed, so it tests the hook's own bootstrap rather than the
CLI's import path. A missing interpreter, a missing script, or a crash at
import time fails the probe.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path, PurePath
from typing import Final

from apothem.cli._doctor_hook_text import (
    FOLDER_ENTRY_FIX,
    LINK_FIX,
    LOOKUP_FIX,
    SCRIPT_LINK_FIX,
    HookProbe,
    RegisteredHooks,
    owned_by_apothem,
    platform_command,
    printable,
    project_handlers,
    read_hook_file,
    resolved_spelling,
    sha256_of,
    spelling,
    unquoted,
    unread_fix,
    unread_reason,
    user_handlers,
    walk,
)
from apothem.harnesses._shared.install_driver_shared import same_location
from apothem.lib import install_ledger
from apothem.lib.error_text import error_text
from apothem.lib.harness_registry import get_harness_entry
from apothem.lib.links import is_link

#: Script names that identify an Apothem hook entry point inside an argv.
_HOOK_SCRIPTS = ("dispatch.py", "gate.py")

#: Seconds one probe may take; hook timeouts in harness configs use
#: vendor-specific units, so the probe applies its own ceiling.
_PROBE_TIMEOUT_SECONDS = 30

#: Characters of a failing probe's stderr kept for the report.
_DETAIL_LIMIT = 300

#: The keys each tool reads a hook's command line from, in its own order: on
#: Windows, then on macOS and Linux. GitHub Copilot reads ``powershell`` on
#: Windows and ``bash`` elsewhere and uses ``command`` only when that key is
#: absent (https://docs.github.com/en/copilot/reference/hooks-reference);
#: Codex reads ``commandWindows`` on Windows before ``command``. Every other
#: tool reads ``command`` alone (:data:`_COMMAND_ONLY`).
_COMMAND_KEYS: Final[dict[str, tuple[tuple[str, ...], tuple[str, ...]]]] = {
    "github_copilot": (("powershell", "command"), ("bash", "command")),
    "codex": (("commandWindows", "command"), ("command",)),
}
_COMMAND_ONLY: Final[tuple[tuple[str, ...], tuple[str, ...]]] = (
    ("command",),
    ("command",),
)

#: The tools that read a hook's argument list, and its key. Claude Code runs
#: ``command`` as the program and ``args`` as its arguments (the exec form its
#: settings template writes). Every other tool runs its command line as one
#: shell line and never reads ``args``, so a list kept there is ignored, as the
#: tool ignores it. (GitHub Copilot's CLI reads ``args`` only beside ``exec``,
#: a key doctor does not read and Apothem does not write.)
_ARGS_KEYS: Final[dict[str, str]] = {"claude_code": "args"}

#: The install mode of a file that holds nothing but hook registrations.
_HOOK_FILE_MODE = "native_hooks"

#: The most handlers doctor reads from one project hook file. An install
#: writes a handful; a file a commit filled with thousands would otherwise cost
#: minutes. The rest are reported as not read.
_MAX_PROJECT_HANDLERS = 100

#: Python options a project hook line may pass before its script: ones that
#: take no value and run no code (for example ``-E``, ``-s``, ``-I``). Apothem's
#: own lines pass none. Any other option leaves the line unstarted.
_SAFE_PYTHON_OPTIONS = re.compile(r"-[BEIOSsu]+")

#: A name after ``--contract`` in a project hook line: a contract id, an event
#: or a route, of a length Apothem writes. Never an option, so the ``--help``
#: doctor appends stays one, and never so long that the command cannot start.
_PLAIN_NAME = re.compile(r"[A-Za-z0-9][\w.-]{0,63}")

#: The most names a project hook line may pass after ``--contract``.
_MAX_NAMES = 8

#: Suffixes Python imports a module from. A hook folder file with one of them
#: that the install did not write could replace a module the dispatcher loads.
_IMPORTABLE_SUFFIXES = frozenset({".py", ".pyc", ".pyo", ".pyw", ".pyd", ".so"})

#: Ends the sentence for a project hook line doctor did not start.
_NOT_STARTED = "so it was not started"

_UNREAD: Final = object()  # what _ProjectInstall._load returns for an unread file


class LedgerOpenError(Exception):
    """The ledger file exists but the system will not open it.

    Raised by :func:`registered_hooks` for an :class:`OSError` from the ledger
    read alone, so the caller tells a ledger it cannot open apart from an
    error while it checks the hook files. The original error is the cause.
    """


def registered_hooks(
    package_key: str, *, root: Path, project: bool = False
) -> RegisteredHooks | None:
    """Find the hook commands that one install of Apothem registered.

    Only the current install record of *root* is read, under whichever spelling
    of the folder the ledger holds (see :func:`_install_record`). A newer
    install elsewhere, in a project deleted since or another ``CODEX_HOME``,
    never stands in for it. In a project only a line that runs nothing but known
    code is kept to start (see the module docstring).

    Args:
        package_key: The adapter's folder name.
        root: The harness folder, or the project's root with *project*.
        project: Whether the harness is installed per project.

    Returns:
        The commands, or None when *root* has no install record, so that the caller can
        report the check as not run.

    Raises:
        install_ledger.LedgerError: The ledger exists but cannot be read.
        LedgerOpenError: The system will not open the ledger file.
    """
    try:
        record = _install_record(package_key, root)
    except OSError as exc:
        raise LedgerOpenError(exc) from exc
    if record is None:
        return None
    keys = _command_keys(package_key)
    args_key = _ARGS_KEYS.get(package_key)
    hooks = RegisteredHooks()
    if not project:
        for target in record.targets:
            if target.path.endswith(".json"):
                _read_user_file(
                    Path(target.path),
                    keys,
                    args_key,
                    hooks,
                    _may_hold_hooks(package_key, target),
                )
        return hooks
    # The record's own spelling of the root: every path it lists is under it.
    checked = _ProjectInstall(Path(record.root), record, keys, args_key)
    for target in record.targets:
        checked.read_file(target, hooks, _may_hold_hooks(package_key, target))
    return hooks


def _same_folder(spelling: str, root: Path) -> bool:
    """Return True when the recorded root *spelling* names *root*'s folder.

    :func:`same_location` folds letter case only where the OS does (Windows).
    On a volume that ignores case but keeps it, as macOS does by default, two
    spellings that differ only in case are one folder when both exist with one
    file ID (``st_dev`` and ``st_ino``, neither 0). Names that differ otherwise
    are never joined by file ID, since some network drives give every folder
    the same one, and a case-sensitive folder holds ``Proj`` and ``proj`` as
    two IDs.
    """
    if same_location(spelling, root):
        return True
    left, right = os.path.normpath(spelling), os.path.normpath(str(root))
    if left == right or left.lower() != right.lower():
        return False
    try:
        first, second = Path(left).stat(), Path(right).stat()
    except (OSError, ValueError):
        return False
    return bool(first.st_ino and first.st_dev) and os.path.samestat(first, second)


def _install_record(package_key: str, root: Path) -> install_ledger.LedgerRecord | None:
    """Return the current install record at *root*, under any spelling of *root*.

    The ledger keys a record by the root text the install was given, and one
    folder has several spellings (another letter case on Windows, a ``..``
    step, a path through a link: ``CODEX_HOME`` is taken as written). The exact
    spelling is tried first, then each spelling the ledger holds for the same
    folder, newest first, so the check reads the install that is there rather
    than reporting it as not checked.

    Raises:
        install_ledger.LedgerError: The ledger exists but cannot be read.
    """
    record = install_ledger.current_install_record(package_key, root=root)
    if record is not None:
        return record
    records = install_ledger.read_records(package_key)
    spellings = dict.fromkeys(earlier.root for earlier in reversed(records))
    spellings.pop(str(root), None)
    for earlier_root in spellings:
        if not _same_folder(earlier_root, root):
            continue
        record = install_ledger.current_install_record(package_key, root=earlier_root)
        if record is not None:
            return record
    return None


def probe_hooks(argvs: list[list[str]]) -> list[HookProbe]:
    """Start each command once and return what happened.

    Two commands with the same interpreter, options and script count as one,
    whatever follows the script.

    Args:
        argvs: The commands, as separate words.
    """
    seen: set[tuple[str, ...]] = set()
    probes: list[HookProbe] = []
    for argv in argvs:
        index = next(
            (at for at, arg in enumerate(argv) if at and arg.endswith(_HOOK_SCRIPTS)),
            len(argv) - 1,
        )
        key = tuple(argv[: index + 1])
        if key in seen:
            continue
        seen.add(key)
        probes.append(_start(argv, display=" ".join(key)))
    return probes


def _command_keys(package_key: str) -> tuple[str, ...]:
    """Return the keys *package_key*'s tool reads a command line from, here."""
    windows, posix = _COMMAND_KEYS.get(package_key, _COMMAND_ONLY)
    return windows if _on_windows() else posix


#: The install modes of a file a tool runs hook commands from: its own hook
#: file, and a settings file the hooks are merged into. A copy under
#: ``.apothem/support`` (``merge_tree_entries``) is not one.
_HOOK_BEARING_MODES: Final = frozenset({_HOOK_FILE_MODE, "write_text"})


def _may_hold_hooks(package_key: str, target: install_ledger.LedgerTarget) -> bool:
    """Return True when *package_key*'s tool may run hook commands from *target*.

    Only a harness whose registry entry gives it native hooks registers hook
    commands in a file its tool reads (OpenCode and OpenClaw keep theirs in
    the support folder), and only in a file of :data:`_HOOK_BEARING_MODES`. A
    file doctor could not read is named only when this is True.
    """
    native = get_harness_entry(package_key).capability_status.get("hooks")
    return native == "native" and target.mode in _HOOK_BEARING_MODES


def _read_user_file(
    path: Path,
    keys: tuple[str, ...],
    args_key: str | None,
    hooks: RegisteredHooks,
    may_hold_hooks: bool,
) -> None:
    """Collect the hook commands in a file under the operator's own home.

    The file is the operator's, so it is read through a link, as a dotfile
    manager may keep it. A file larger than doctor reads, or one that is not a
    regular file, is noted as unchecked (:func:`unread_reason`) when its tool
    may run hooks from it (*may_hold_hooks*). One that
    cannot be read, is not JSON, or is nested too deep to parse adds nothing
    and no note: a settings file the tool reads more leniently may hold no hook
    at all.
    """
    try:
        document = json.loads(read_hook_file(path, follow_link=True))
    except (OSError, ValueError, RecursionError) as exc:
        reason = unread_reason(path, exc)
        if reason is not None and may_hold_hooks:
            hooks.note(reason, fix=unread_fix(exc))
        return
    for handler in user_handlers(document, keys, args_key):
        argv = _handler_argv(handler, keys, args_key=args_key)
        if argv is not None:
            hooks.add(argv)


class _ProjectInstall:
    """One project install's record, to judge the hook lines found in its files.

    Paths are compared by spelling only (:func:`spelling`). A path is opened
    or looked up only once it is trusted: the interpreter the install recorded,
    the Python Apothem runs under, or a file the install recorded, reached from
    the project root through no link. Each such lookup is made once.
    """

    def __init__(
        self,
        root: Path,
        record: install_ledger.LedgerRecord,
        keys: tuple[str, ...],
        args_key: str | None,
    ) -> None:
        self._root = root
        self._keys = keys
        self._args_key = args_key
        # The root as recorded, and as the operator's system resolves it (the
        # install records the interpreter resolved): a path under either is
        # inside the project.
        self._root_keys = {
            key
            for key in (spelling(str(root)), resolved_spelling(root))
            if key is not None
        }
        # The root spellings a path inside is walked down from, to look for a
        # link on it: as recorded, then as resolved when that differs.
        self._bases = [root]
        if resolved_spelling(root) not in (None, spelling(str(root))):
            self._bases.append(root.resolve())
        # The files and folders the install wrote, by spelling: the path as
        # recorded and its checksum. A folder target lists its files' checksums;
        # a record from before checksums lists files and folders with none.
        self._files: dict[str, tuple[str, str | None]] = {}
        for target in record.targets:
            if target.files is None:
                self._remember(target.path, target.digest)
            for relative, digest in (target.files or {}).items():
                self._remember(str(Path(target.path, relative)), digest)
        # The interpreters doctor may start, by spelling, each mapped to the
        # string doctor starts: the one the install recorded, unless it lives
        # in the project, whose files others can change, then the Python doctor
        # runs under. The first string trusted for a spelling keeps it.
        self._recorded_python = record.python_bin
        self._recorded_inside = record.python_bin is not None and self._inside(
            record.python_bin
        )
        trusted: list[str] = []
        if record.python_bin is not None and not self._recorded_inside:
            trusted.append(record.python_bin)
        if sys.executable:
            executable = Path(sys.executable)
            trusted += [
                sys.executable,
                str(executable.resolve()),
                str(executable.absolute()),
            ]
        self._pythons: dict[str, str] = {}
        for interpreter in trusted:
            key = spelling(interpreter)
            if key is not None:
                self._pythons.setdefault(key, interpreter)
        # One answer per trusted path and per hook folder.
        self._looked_up: dict[tuple[str, str], bool] = {}
        self._links: dict[str, Path | None] = {}
        self._folders: dict[str, tuple[str, str | None] | None] = {}

    def _remember(self, path: str, digest: str | None) -> None:
        key = spelling(path)
        if key is not None:
            self._files[key] = (path, digest)

    def _inside(self, path: str) -> bool:
        """Return True when *path* is spelled as a path inside the project."""
        key = spelling(path)
        return key is not None and any(
            key.startswith(root + os.sep) for root in self._root_keys
        )

    def _cached(self, kind: str, path: Path) -> bool:
        """Return the answer to *kind* (exists, is a file) for *path*, once."""
        key = (kind, str(path))
        if key not in self._looked_up:
            self._looked_up[key] = path.exists() if kind == "exists" else path.is_file()
        return self._looked_up[key]

    def _link_on_path(self, path: Path) -> Path | None:
        """Return the first link from the project root down to *path*, or ``None``; once.

        Each step is looked at without following it, after the steps above it
        were found to be no link, so the check itself never leaves the project.
        The walk starts from the root spelling *path* is under, as recorded or
        as resolved. Callers pass only a path :meth:`_inside` the project; any
        other cannot be checked, so it is returned itself and never trusted.
        """
        key = str(path)
        if key not in self._links:
            self._links[key] = self._first_link(path)
        return self._links[key]

    def _first_link(self, path: Path) -> Path | None:
        """Look for :meth:`_link_on_path`'s link, uncached."""
        for base in self._bases:
            try:
                relative = PurePath(os.path.normcase(str(path))).relative_to(
                    os.path.normcase(str(base))
                )
            except ValueError:
                continue
            # The steps as *path* spells them (the comparison folded their case).
            steps = path.parts[len(path.parts) - len(relative.parts) :]
            current = base
            for part in steps:
                current = current / part
                if is_link(current):
                    return current
            return None
        return path

    def read_file(
        self,
        target: install_ledger.LedgerTarget,
        hooks: RegisteredHooks,
        may_hold: bool,
    ) -> None:
        """Judge each Apothem-looking hook line in one project file.

        *may_hold* is :func:`_may_hold_hooks` for *target*."""
        path = Path(target.path)
        if not target.path.endswith(".json") or not self._inside(target.path):
            return
        hook_file = target.mode == _HOOK_FILE_MODE
        document = self._load(path, hook_file, hooks, may_hold)
        if document is _UNREAD:
            return
        found = 0
        for handler in project_handlers(document):
            if not owned_by_apothem(
                handler, self._keys, self._args_key, project_scope=True
            ):
                continue
            argv = _handler_argv(handler, self._keys, args_key=self._args_key)
            if argv is None:
                continue
            if found == _MAX_PROJECT_HANDLERS:
                hooks.note(
                    f"{path} holds more than {_MAX_PROJECT_HANDLERS} hook commands; "
                    f"doctor read only the first {_MAX_PROJECT_HANDLERS}"
                )
                return
            found += 1
            try:
                self._judge(argv, path, hooks)
            except OSError as exc:  # a lookup Python 3.10 to 3.13 raise from
                hooks.note(
                    f"a hook command in {path} runs a file doctor cannot look up "
                    f"({error_text(exc)}), {_NOT_STARTED}"
                )
        if hook_file and not found:
            hooks.note(f"{path} holds no hook command doctor can start")

    def _load(
        self, path: Path, hook_file: bool, hooks: RegisteredHooks, may_hold: bool
    ) -> object:
        """Return *path*'s JSON, or :data:`_UNREAD` once the reason is noted.

        A lookup error, a link, a file too large or not regular is noted for a
        file its tool may run hooks from (*may_hold*, :func:`_may_hold_hooks`),
        hooks merged into settings included; a link also for a file of nothing
        but hooks (*hook_file*), and text that is not JSON only for that."""
        try:
            link = self._link_on_path(path)
        except OSError as exc:
            # Python 3.10 to 3.13 raise from a lookup in a folder the operator
            # cannot search, where later releases answer False.
            if may_hold:
                hooks.note(
                    f"{path} cannot be looked up ({error_text(exc)}), so no hook in it was read",
                    fix=LOOKUP_FIX,
                )
            return _UNREAD
        if link is not None:
            if hook_file or may_hold:
                hooks.note(
                    f"{path} is reached through the link {link}, so no hook in "
                    "it was read",
                    update_lead=LINK_FIX,
                )
            return _UNREAD
        try:
            document: object = json.loads(read_hook_file(path))
        except (OSError, ValueError, RecursionError) as exc:
            reason = unread_reason(path, exc)
            if reason is None and hook_file:
                reason = f"{path} cannot be read as JSON, so no hook in it was started"
            if reason is not None and may_hold:
                hooks.note(reason, fix=unread_fix(exc))
            return _UNREAD
        return document

    def _judge(self, argv: list[str], source: Path, hooks: RegisteredHooks) -> None:
        """Keep the trusted form of *argv* to start, or say why it is not started."""
        interpreter, rest = argv[0], argv[1:]
        options: list[str] = []
        while len(options) < len(rest) and rest[len(options)].startswith("-"):
            options.append(rest[len(options)])
        script = rest[len(options)] if len(options) < len(rest) else None
        tail = rest[len(options) + 1 :]
        display = interpreter if script is None else f"{interpreter} {script}"
        line = f"a hook command in {source}"
        # The checks that read only the line come first.
        python = self._pythons.get(spelling(interpreter) or "")
        if python is None:
            self._untrusted_python(line, interpreter, hooks)
            return
        if not all(_SAFE_PYTHON_OPTIONS.fullmatch(option) for option in options):
            hooks.note(
                f"{line} starts Python with an option Apothem does not write, "
                f"{_NOT_STARTED}"
            )
            return
        recorded = None if script is None else self._files.get(spelling(script) or "")
        if recorded is None or Path(recorded[0]).name != "dispatch.py":
            hooks.note(
                f"{line} runs {script}, which this install did not write, {_NOT_STARTED}"
            )
            return
        names = tail[1:]
        if (
            tail[:1] != ["--contract"]
            or not 0 < len(names) <= _MAX_NAMES
            or not all(_PLAIN_NAME.fullmatch(name) for name in names)
        ):
            hooks.note(
                f"{line} passes arguments Apothem does not write, {_NOT_STARTED}"
            )
            return
        # Only trusted paths are looked at from here on, each once.
        dispatcher = Path(recorded[0])
        if not self._inside(recorded[0]):
            hooks.note(
                f"{line} runs {dispatcher}, which is outside the project "
                f"{self._root}, {_NOT_STARTED}"
            )
            return
        link = self._link_on_path(dispatcher)
        if link is not None:
            hooks.note(
                f"{line} runs {dispatcher}, reached through the link {link}, "
                f"{_NOT_STARTED}",
                update_lead=SCRIPT_LINK_FIX,
            )
            return
        if not self._cached("exists", Path(python)):
            hooks.cannot_start(
                HookProbe(display, False, "the interpreter does not exist")
            )
            return
        if not self._cached("is-file", dispatcher):
            hooks.cannot_start(
                HookProbe(display, False, "the hook script does not exist")
            )
            return
        problem = self._folder_problem(dispatcher.parent)
        if problem is not None:
            reason, fix = problem
            hooks.note(reason, fix=fix)
            return
        hooks.add([python, *options, str(dispatcher), *tail])

    def _untrusted_python(
        self, line: str, interpreter: str, hooks: RegisteredHooks
    ) -> None:
        """Note why *interpreter* is not one doctor starts."""
        recorded = self._recorded_python
        if recorded is not None and self._recorded_inside:
            # Either way the fix is an update under a Python outside the
            # project: under the same Python it would record that one again.
            where = "inside the project, where others can change it"
            if spelling(interpreter) == spelling(recorded):
                what = f"the Python the install recorded, which is {where}"
            else:
                what = (
                    f"not the Python the install recorded ({recorded}, "
                    f"which is {where})"
                )
            hooks.note(
                f"{line} runs {interpreter}, {what}, {_NOT_STARTED}", run_with=recorded
            )
        elif recorded is None:
            hooks.note(
                f"{line} runs {interpreter}, which is not the Python Apothem runs "
                f"under ({sys.executable}), and the install was recorded by an "
                f"earlier Apothem that kept no interpreter, {_NOT_STARTED}"
            )
        else:
            hooks.note(
                f"{line} runs {interpreter}, not the Python the install recorded "
                f"({recorded}) or the one Apothem runs under ({sys.executable}), "
                f"{_NOT_STARTED}"
            )

    def _folder_problem(self, folder: Path) -> tuple[str, str | None] | None:
        """Return why *folder*'s scripts cannot be trusted, or ``None``; once per folder.

        The reason comes with its own fix when no update clears it (a link or
        a Python file the install did not write, which an update keeps), and
        with ``None`` when the update fix does.
        """
        key = spelling(str(folder)) or ""
        if key not in self._folders:
            self._folders[key] = self._check_folder(folder, key)
        return self._folders[key]

    def _check_folder(self, folder: Path, key: str) -> tuple[str, str | None] | None:
        """Compare *folder* with the files and checksums the install recorded."""
        prefix = key + os.sep
        recorded = {
            spelled: entry
            for spelled, entry in self._files.items()
            if spelled == key or spelled.startswith(prefix)
        }
        reason = f"the hook scripts in {folder}"
        stop = "so no hook command that runs them was started"
        if any(digest is None for _, digest in recorded.values()):
            return (
                f"{reason} were installed by an earlier Apothem that kept no "
                f"checksums of them, {stop}",
                None,
            )
        try:
            for entry, kind in walk(folder):
                shown = os.path.relpath(entry, folder)
                if kind == "link":
                    return f"{reason} hold a link, {shown}, {stop}", FOLDER_ENTRY_FIX
                if (
                    kind == "file"
                    and entry.suffix.lower() in _IMPORTABLE_SUFFIXES
                    and spelling(str(entry)) not in recorded
                ):
                    return (
                        f"{reason} hold {shown}, which the install did not write, {stop}",
                        FOLDER_ENTRY_FIX,
                    )
        except OSError:
            return f"{reason} cannot be read, {stop}", None
        for spelled, (path, digest) in sorted(recorded.items()):
            if sha256_of(Path(path)) != digest:
                shown = os.path.relpath(spelled, key)
                return f"{reason} changed after the install ({shown}), {stop}", None
        return None


def _on_windows() -> bool:
    """Return True on Windows; the platform seam the tests monkeypatch."""
    return sys.platform == "win32"


def _handler_argv(
    handler: dict[str, object], keys: tuple[str, ...], *, args_key: str | None = None
) -> list[str] | None:
    """Resolve a handler mapping to the argv the harness would run.

    *args_key* names the argument list of a tool that reads one
    (:data:`_ARGS_KEYS`); for any other tool the command is one shell line.
    """
    command = platform_command(handler, keys)
    if command is None or not command.strip():
        return None
    args = handler.get(args_key) if args_key is not None else None
    if isinstance(args, list):
        return [command, *(str(arg) for arg in args)]
    windows = _on_windows()
    line = command.lstrip()
    if windows and line.startswith("&"):  # PowerShell's call operator, not a program
        line = line[1:]
    try:
        tokens = shlex.split(line, posix=not windows)
    except ValueError:
        return None
    return [unquoted(token) for token in tokens] or None


def _start(argv: list[str], *, display: str) -> HookProbe:
    """Run one hook command with the no-op payload in a scratch directory."""
    display = printable(display)
    env = {key: value for key, value in os.environ.items() if key != "PYTHONPATH"}
    with tempfile.TemporaryDirectory(prefix="apothem-doctor-") as scratch:
        try:
            completed = subprocess.run(  # noqa: S603 - a project argv is rebuilt from trusted strings; a home one is the operator's own config; no shell
                [*argv, "--help"],
                input="{}",
                capture_output=True,
                encoding="utf-8",
                errors="replace",
                cwd=scratch,
                env=env,
                timeout=_PROBE_TIMEOUT_SECONDS,
                check=False,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            return HookProbe(
                display, False, printable(f"{type(exc).__name__}: {error_text(exc)}")
            )
    if completed.returncode == 0:
        return HookProbe(display, True, "")
    tail = (completed.stderr or completed.stdout).strip().splitlines()
    detail = tail[-1] if tail else f"exit {completed.returncode}"
    return HookProbe(
        display,
        False,
        printable(f"exit {completed.returncode}: {detail[:_DETAIL_LIMIT]}"),
    )
