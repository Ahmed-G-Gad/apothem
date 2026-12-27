"""Read hook files and spell paths for ``doctor``'s hook probe.

The helpers here look at text and parsed JSON only, apart from :func:`walk`
and :func:`sha256_of`, which list and read a hook folder the probe already
trusts, and :func:`read_hook_file`, which reads one hook file. None of them
starts a program. :mod:`apothem.cli._doctor_hooks` uses them to find the hook
commands an install registered and to judge them, and keeps what it finds in
:class:`RegisteredHooks`.
"""

from __future__ import annotations

import errno
import hashlib
import os
import stat
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path, PurePath
from typing import BinaryIO, Final

from apothem.harnesses._shared.install_driver import is_apothem_hook
from apothem.lib.links import is_link

#: Marks the end of one level of :func:`user_handlers`'s walk.
_DONE = object()

#: The largest hook file doctor reads, and the largest hook script it hashes,
#: in bytes; every one Apothem writes is far smaller. A project's committers
#: choose their size.
MAX_HOOK_FILE_BYTES: Final = 4 * 1024 * 1024

#: Bytes :func:`sha256_of` reads at a time.
_BLOCK_BYTES: Final = 1024 * 1024

#: How :func:`_open_regular` opens a file: read only, and, where the system has
#: the flag, without waiting for a writer on a pipe.
_OPEN_FLAGS: Final = (
    os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NONBLOCK", 0)
)

#: Added to :data:`_OPEN_FLAGS` where a link must not be followed: the open
#: then fails on a link. Windows has no such flag.
_NO_FOLLOW: Final = getattr(os, "O_NOFOLLOW", 0)

#: The errors an open refused by :data:`_NO_FOLLOW` raises: ``ELOOP``, or
#: ``EMLINK`` on FreeBSD.
_LINK_ERRNOS: Final = frozenset({errno.ELOOP, errno.EMLINK})

#: Whether the opened file must have the ``st_dev`` and ``st_ino`` the path had
#: when looked at. Off on Windows, where some Python releases report the file
#: ID of a path and of an open file in different widths.
_SAME_FILE_CHECK: Final = os.name != "nt"


@dataclass(frozen=True)
class HookProbe:
    """What happened when doctor started one hook command.

    Attributes:
        command: The command line.
        ok: Whether it started and answered.
        detail: The outcome in words.
    """

    command: str
    ok: bool
    detail: str


@dataclass
class RegisteredHooks:
    """The hook commands an install registered, as doctor reads them.

    The control characters in every sentence and command are spelled out
    (:func:`printable`).

    Attributes:
        argvs: The commands doctor may start, each once.
        unstartable: The commands that cannot start, because their interpreter or script
            does not exist. Doctor reports them without starting anything.
        unchecked: One sentence for each command or hook file doctor does not start,
            with the reason.
        run_with: Sentence -> the Python the install recorded inside the project, where
            the fix needs one outside it. The fix never names it.
        fixes: Sentence -> its own fix, where no update helps: a file that is too large
            or not a regular file, or a link or stray Python file in the hook folder.
        update_leads: Sentence -> the words before the update command, where something
            else comes first, such as removing a link.
    """

    argvs: list[list[str]] = field(default_factory=list)
    unstartable: list[HookProbe] = field(default_factory=list)
    unchecked: list[str] = field(default_factory=list)
    run_with: dict[str, str] = field(default_factory=dict)
    fixes: dict[str, str] = field(default_factory=dict)
    update_leads: dict[str, str] = field(default_factory=dict)
    # What each list already holds, so nothing is kept twice. One set per list:
    # an argv never stands in for a sentence, nor a sentence for an argv.
    _argvs_seen: set[tuple[str, ...]] = field(
        default_factory=set, init=False, repr=False, compare=False
    )
    _probes_seen: set[HookProbe] = field(
        default_factory=set, init=False, repr=False, compare=False
    )
    _notes_seen: set[str] = field(
        default_factory=set, init=False, repr=False, compare=False
    )

    def add(self, argv: list[str]) -> None:
        """Keep *argv* to start, unless an earlier handler registered it.

        Args:
            argv: The command to start, as separate words.
        """
        key = tuple(argv)
        if key not in self._argvs_seen:
            self._argvs_seen.add(key)
            self.argvs.append(argv)

    def cannot_start(self, probe: HookProbe) -> None:
        """Keep a command that cannot start, once.

        Args:
            probe: The command and the reason.
        """
        shown = HookProbe(printable(probe.command), probe.ok, printable(probe.detail))
        if shown not in self._probes_seen:
            self._probes_seen.add(shown)
            self.unstartable.append(shown)

    def note(
        self,
        reason: str,
        *,
        run_with: str | None = None,
        fix: str | None = None,
        update_lead: str | None = None,
    ) -> None:
        """Keep the reason why doctor does not start a command or file, once.

        Args:
            reason: The sentence to report.
            run_with: The Python the install recorded inside the project, for
                :attr:`run_with`.
            fix: The fix, where no update helps, for :attr:`fixes`.
            update_lead: The words before the update command, for :attr:`update_leads`.
        """
        shown = printable(reason)
        if shown in self._notes_seen:
            return
        self._notes_seen.add(shown)
        self.unchecked.append(shown)
        if run_with is not None:
            self.run_with[shown] = run_with
        if fix is not None:
            self.fixes[shown] = fix
        if update_lead is not None:
            self.update_leads[shown] = update_lead


def spelling(path: str) -> str | None:
    """Return an absolute path in the form that two spellings of it share.

    Letter case and separators are folded the way this system folds them.
    Nothing is looked up on disk.

    Args:
        path: The path as it was written.

    Returns:
        The form to compare, or None for a relative path or one with a ``..`` step: what
        those name depends on the folders and links on the way.
    """
    pure = PurePath(path)
    if not pure.is_absolute() or ".." in pure.parts:
        return None
    return os.path.normcase(str(pure))


def resolved_spelling(root: Path) -> str | None:
    """Return :func:`spelling` of the project's root with its links followed.

    Args:
        root: The project's root.

    Returns:
        The form to compare, or None when the root cannot be resolved.
    """
    try:
        return spelling(str(root.resolve()))
    except (OSError, RuntimeError):
        return None


def printable(text: str) -> str:
    """Return *text* with each character a terminal would act on spelled out.

    Hook-line text, and the names in a project's hook folder, are the
    project's, not Apothem's: shown as they are, a control character in them
    could move the cursor or repaint the report.
    """
    return "".join(
        char if char.isprintable() else f"<{ord(char):#04x}>" for char in text
    )


def sha256_of(path: Path) -> str | None:
    """Return the hash of a hook script.

    The file is read in blocks, so a large one costs no more memory.

    Args:
        path: The script.

    Returns:
        The SHA-256, or None when it cannot be read, is not a regular file
        (:func:`_open_regular`), or is larger than :data:`MAX_HOOK_FILE_BYTES`. Apothem
        writes no script that large, so such a file has changed.
    """
    digest = hashlib.sha256()
    read = 0
    try:
        with _open_regular(path) as handle:
            if os.fstat(handle.fileno()).st_size > MAX_HOOK_FILE_BYTES:
                return None
            for block in iter(lambda: handle.read(_BLOCK_BYTES), b""):
                read += len(block)
                if read > MAX_HOOK_FILE_BYTES:  # it grew once open
                    return None
                digest.update(block)
    except OSError:
        return None
    return digest.hexdigest()


class HookFileTooLargeError(ValueError):
    """A hook file is larger than doctor reads (:data:`MAX_HOOK_FILE_BYTES`)."""


class NotARegularFileError(OSError):
    """A path doctor reads names a pipe, a device, a folder or a link, not a file."""


#: The start of the fix for a project hook file doctor does not read because
#: it is reached through a link, which an update keeps. The note names the
#: file and the link (the file or one of its folders), which may lead to hooks
#: someone else wrote. Doctor ends the fix with the update command
#: (:attr:`RegisteredHooks.update_leads`).
LINK_FIX: Final = (
    "Check where the link named here leads. If you made it, replace the link "
    "itself with a real copy of the folder or file it leads to, check the hook "
    "commands in it, and run doctor again. If you did not make it, remove only "
    "the link itself, not the folder or file it leads to, and run"
)

#: The start of the fix for a hook command whose hook script is reached
#: through a link; the note names the script and the link (the script or one
#: of its folders). Doctor ends it with the update command.
SCRIPT_LINK_FIX: Final = (
    "Check where the link named here leads. If you made it, replace the link "
    "itself with a real copy of the folder or file it leads to, and run doctor "
    "again. If you did not make it, remove only the link itself, not the "
    "folder or file it leads to, and run"
)

#: The fix for a link, or a Python file the install did not write, inside a
#: project hook folder. An update keeps both, so it never clears the note.
FOLDER_ENTRY_FIX: Final = (
    "Remove the named entry from the hook folder (for a link, only the link "
    "itself, not the folder or file it leads to; move your own scripts "
    "elsewhere), then run doctor again."
)

#: The fix for a project hook file in a folder the operator cannot search,
#: which an update cannot change.
LOOKUP_FIX: Final = (
    "Give your account permission to open each folder on the path named here, "
    "then run doctor again."
)


def _look(path: Path, *, follow_link: bool) -> os.stat_result:
    """Return *path*'s stat, following a link only with *follow_link*."""
    # One os module for every look, the seam the tests replace.
    return os.stat(path) if follow_link else os.lstat(path)  # noqa: PTH116


def _open_descriptor(path: Path, flags: int) -> int:
    """Open *path* with *flags*; the seam the tests replace."""
    return os.open(path, flags)


def _still_regular(path: Path, follow_link: bool) -> bool:
    """Return False when a second look finds *path* is no longer a regular file.

    A path that cannot be looked at again counts as still regular, so the
    open's own error is the one reported. Only a followed look that fails as
    on a junction to a file, which Windows cannot follow (``NotADirectoryError``),
    is made again without following it, and the path counts as no regular
    file only when that look finds a folder (the junction). A link to a file
    under the home stays one the open's own error explains.
    """
    try:
        return stat.S_ISREG(_look(path, follow_link=follow_link).st_mode)
    except NotADirectoryError:
        if not follow_link:
            return True
    except OSError:
        return True
    try:
        return not stat.S_ISDIR(_look(path, follow_link=False).st_mode)
    except OSError:
        return True


def _open_regular(path: Path, *, follow_link: bool = False) -> BinaryIO:
    """Open *path* to read, only when it is a regular file and still one once open.

    The path is looked at first, so a pipe is never opened and the open cannot
    wait for a writer. Without *follow_link*, a link is not a regular file:
    the look does not follow it, and on POSIX neither does the open itself.
    With it, a link to a regular file is read, as for a file under the
    operator's own home, which a dotfile manager may keep as a link. Where the
    system has the flag, the open waits on no pipe, and on POSIX the opened
    file must be the one looked at (``st_dev`` and ``st_ino``), so a path
    swapped for a link or a device in between is not read. On Windows only the
    look before the open guards against such a swap: the system has no flag
    that refuses a link, and Python reports the file ID of a path and of an
    open file in different widths on some releases and file systems. An open
    that fails is looked at again, so a file swapped for a folder or a
    junction in between is named as not a regular file, not left unexplained.

    Raises:
        NotARegularFileError: *path* is not a regular file, before or once open.
        OSError: *path* cannot be looked up or opened.
    """
    before = _look(path, follow_link=follow_link)
    if not stat.S_ISREG(before.st_mode):
        raise NotARegularFileError(errno.EINVAL, "not a regular file", str(path))
    try:
        descriptor = _open_descriptor(
            path, _OPEN_FLAGS | (0 if follow_link else _NO_FOLLOW)
        )
    except OSError as exc:
        # Swapped for a link since the look, or, on Windows, for a folder or a
        # junction, which the open refuses as access denied.
        if exc.errno in _LINK_ERRNOS or not _still_regular(path, follow_link):
            raise NotARegularFileError(
                errno.EINVAL, "not a regular file", str(path)
            ) from exc
        raise
    try:
        after = os.fstat(descriptor)
        if not stat.S_ISREG(after.st_mode) or (
            _SAME_FILE_CHECK and not os.path.samestat(before, after)
        ):
            raise NotARegularFileError(errno.EINVAL, "not a regular file", str(path))
        return os.fdopen(descriptor, "rb")
    except BaseException:
        os.close(descriptor)
        raise


def read_hook_file(path: Path, *, follow_link: bool = False) -> str:
    """Return a hook file's text.

    Args:
        path: The file.
        follow_link: Whether to read a file that is reached through a link.

    Returns:
        The text, read as UTF-8.

    Raises:
        HookFileTooLargeError: The file is larger than :data:`MAX_HOOK_FILE_BYTES`.
        NotARegularFileError: The path is not a regular file.
        OSError: The file cannot be read.
        UnicodeDecodeError: The file is not UTF-8.
    """
    with _open_regular(path, follow_link=follow_link) as handle:
        data = handle.read(MAX_HOOK_FILE_BYTES + 1)
    if len(data) > MAX_HOOK_FILE_BYTES:
        raise HookFileTooLargeError(path)
    return data.decode("utf-8")


def unread_reason(path: Path, error: Exception) -> str | None:
    """Say why doctor did not read a hook file.

    Whether the tool may run hooks from that file is for the caller to judge
    (``_may_hold_hooks``). :func:`unread_fix` gives the fix.

    Args:
        path: The file.
        error: What reading it raised.

    Returns:
        One sentence for a file that is too large or not a regular file. None for any
        other error, which the caller judges.
    """
    if isinstance(error, HookFileTooLargeError):
        what = f"larger than {MAX_HOOK_FILE_BYTES // 2**20} MB"
    elif isinstance(error, NotARegularFileError):
        what = "not a regular file"
    else:
        return None
    return f"{path} is {what}, so no hook in it was read"


def unread_fix(error: Exception) -> str | None:
    """Return the fix that goes with :func:`unread_reason`.

    An update leaves the user's file alone, so the file itself has to change.

    Args:
        error: What reading the file raised.

    Returns:
        One or two sentences, or None where :func:`unread_reason` gives None.
    """
    if isinstance(error, HookFileTooLargeError):
        return (
            f"Shrink the file named here below {MAX_HOOK_FILE_BYTES // 2**20} MB, "
            "then run doctor again."
        )
    if isinstance(error, NotARegularFileError):
        return "Replace the path named here with a regular file, then run doctor again."
    return None


def unquoted(token: str) -> str:
    """Remove the quotes that :mod:`shlex` leaves around a word on Windows.

    Args:
        token: One word of a command line.

    Returns:
        The word without a pair of double or single quotes around it; PowerShell takes
        both.
    """
    if len(token) >= 2 and token[0] == token[-1] and token[0] in "\"'":
        return token[1:-1]
    return token


def platform_command(handler: dict[str, object], keys: tuple[str, ...]) -> str | None:
    """Return the command line a hook entry runs on this system.

    Args:
        handler: The entry from the hook file.
        keys: The keys the tool reads the command from, the first match first.

    Returns:
        The command line, or None when no key holds text.
    """
    for key in keys:
        command = handler.get(key)
        if isinstance(command, str):
            return command
    return None


def owned_by_apothem(
    handler: dict[str, object],
    keys: tuple[str, ...],
    args_key: str | None,
    *,
    project_scope: bool = False,
) -> bool:
    """Tell whether a hook entry runs a command of Apothem.

    Only the keys the tool itself reads count, so a value it ignores never makes
    an entry look like Apothem's.

    Args:
        handler: The entry from the hook file.
        keys: The keys the tool reads the command from.
        args_key: The key of the argument list, or None for a tool without one.
        project_scope: Whether the file belongs to a project.
    """
    command = platform_command(handler, keys)
    if command is None:
        return False
    args = handler.get(args_key) if args_key is not None else None
    return is_apothem_hook(
        {"command": command, "args": args}, project_scope=project_scope
    )


def user_handlers(
    document: object, keys: tuple[str, ...], args_key: str | None
) -> Iterator[dict[str, object]]:
    """Yield every hook entry of Apothem in a file under the user's home.

    An entry counts by the command line it runs, which is also what doctor
    starts. The walk keeps its own stack, so a file nested as deep as
    :func:`json.loads` accepts does not run out of call depth.

    Args:
        document: The parsed file.
        keys: The keys the tool reads the command from.
        args_key: The key of the argument list, or None for a tool without one.
    """
    pending: list[Iterator[object]] = [iter((document,))]
    while pending:
        node = next(pending[-1], _DONE)
        if node is _DONE:
            pending.pop()
        elif isinstance(node, dict):
            if owned_by_apothem(node, keys, args_key):
                yield node
            pending.append(iter(node.values()))
        elif isinstance(node, list):
            pending.append(iter(node))


def project_handlers(document: object) -> Iterator[dict[str, object]]:
    """Yield the hook entries of a project's hook file, where the tools read them.

    There are three forms. GitHub Copilot and Grok Build put the entries in
    ``hooks.<event>[]``, CodeBuddy and Devin Local in
    ``hooks.<event>[].hooks[]``, and Kiro has a list ``hooks[]`` with each
    command under ``action``. Anything nested elsewhere is left alone, so a
    value next to an entry never counts as one.

    Args:
        document: The parsed file.
    """
    if not isinstance(document, dict):
        return
    hooks = document.get("hooks")
    if isinstance(hooks, list):
        for hook in hooks:
            if isinstance(hook, dict) and isinstance(hook.get("action"), dict):
                yield hook["action"]
        return
    if not isinstance(hooks, dict):
        return
    for entries in hooks.values():
        if not isinstance(entries, list):
            continue
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            group = entry.get("hooks")
            if isinstance(group, list):
                yield from (handler for handler in group if isinstance(handler, dict))
            else:
                yield entry


def walk(folder: Path) -> Iterator[tuple[Path, str]]:
    """Yield everything under a folder, with its kind.

    A link is never followed, not even to see whether it leads to a folder.

    Args:
        folder: The folder to walk.

    Yields:
        The path, and ``link``, ``folder`` or ``file``.

    Raises:
        OSError: A folder under *folder* cannot be listed.
    """
    pending = [folder]
    while pending:
        current = pending.pop()
        with os.scandir(current) as listing:
            entries = sorted(listing, key=lambda entry: entry.name)
        for entry in entries:
            path = Path(entry.path)
            if entry.is_symlink() or is_link(path):
                yield path, "link"
            elif entry.is_dir(follow_symlinks=False):
                yield path, "folder"
                pending.append(path)
            else:
                yield path, "file"
