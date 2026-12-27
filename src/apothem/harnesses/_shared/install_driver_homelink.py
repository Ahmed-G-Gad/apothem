"""Links that lead an install root, spelled inside the home, out of it.

The write guard (:mod:`.install_driver_pathsafety`) checks each target below
an install root. This module checks the folders above the root: a link there
that leads out of the home stops an install, update, uninstall or rollback
before anything is written, unless the operator named the folder outside the
home by its own path. It also builds the refusal texts the CLI shows, and
refuses an install root as wide as the home itself.
"""

from __future__ import annotations

import os
from pathlib import Path

from apothem.lib.harness_registry import public_id_for_package_key
from apothem.lib.next_command import inline_command
from apothem.lib.propagation import user_home

from .install_driver_pathsafety import (
    LINK_FIX_LEAD,
    _is_link,
    _leads_to,
    _link_fix,
    _normalized,
    _within_allowed_root,
)
from .install_driver_types import (
    MaterializationError,
    MaterializationResult,
    MaterializationRun,
    _path_text,
    _result,
)


def _names_same_folder(first: Path, second: Path) -> bool:
    """Return True when *first* and *second* name one folder.

    When both exist they are compared by file identity, which also matches a
    change of case on a case-insensitive volume, a short (8.3) name, a bind
    mount, a link or a junction. Otherwise, or when the filesystem reports no
    inode numbers (some network and FUSE mounts do), their resolved paths are
    compared.
    """
    try:
        stats = [first.stat(), second.stat()]
    except OSError:
        stats = []
    if stats and all(item.st_ino for item in stats):
        return os.path.samestat(stats[0], stats[1])
    return _normalized(first) == _normalized(second)


def _spelled_inside_home(path: Path) -> bool:
    """Return True when *path*, as spelled, passes through the home folder.

    One of its spelled ancestors (or *path* itself) is the home folder, by
    file identity: the home as it is spelled, resolved, in another case or by
    its short name.
    """
    home = user_home()
    return any(_names_same_folder(folder, home) for folder in (path, *path.parents))


def _link_leaving_home(root: Path) -> Path | None:
    """Return the link that leads *root*, spelled inside the home, out of it.

    ``None`` when *root* is spelled outside the home (the operator named that
    folder, through ``XDG_CONFIG_HOME`` or ``CODEX_HOME``), when it stays
    inside the home once resolved, or when no link sits between it and the
    home (a bind mount or a macOS firmlink naming the home another way leads
    nowhere else). The write guard stops its walk at the folder above the
    install root, so a link higher up (``CODEX_HOME=~/a/b/codex`` with ``~/a``
    leading out of the home) is found here. Of the links on the way up, the
    one named is the highest that leads out of the home itself, not a link
    below it that stays inside (``~/a`` leading to ``~/c`` while ``~/a/b``
    leads out names ``~/a/b``).
    """
    home = user_home()
    if not _spelled_inside_home(root) or _within_allowed_root(root, home):
        return None
    first: Path | None = None
    leading_out: Path | None = None
    for folder in (root, *root.parents):
        if _names_same_folder(folder, home):
            break
        if not _is_link(folder):
            continue
        first = first or folder
        if not _within_allowed_root(folder, home):
            leading_out = folder
    return leading_out or first


def _first_link(root: Path) -> Path | None:
    """Return the first link at or above *root*, read without resolving any."""
    for folder in (root, *root.parents):
        try:
            if _is_link(folder):
                return folder
        except OSError:
            return None
    return None


def link_leaving_home_refusal(
    root: Path, *, operation: str
) -> MaterializationResult | None:
    """Return the error for a link that leads an install root out of the home.

    A link loop counts as such a link on Python 3.10 to 3.12, where resolving
    one raises :class:`RuntimeError`; the first link found is named. From Python
    3.13 on it does not raise, so no link is named here, and the write that
    follows stops at the loop.

    Args:
        root: The install root.
        operation: The step's name, for the result.

    Returns:
        The error, whose ``detail["symlink"]`` names the link. None when there is no
        such link (see :func:`_link_leaving_home`) or a folder on the way cannot be
        read.
    """
    try:
        link = _link_leaving_home(root)
    except RuntimeError:
        link = _first_link(root) or root
    except (OSError, ValueError):
        return None
    if link is None:
        return None
    return _result(
        "error",
        operation,
        root,
        "target path crosses a link",
        detail={
            "symlink": _path_text(link),
            "leads_to": _leads_to(link),
            "fix": (
                f"Replace the link {link} with a real folder, or make it lead "
                "to a folder inside your home directory. A folder you name by "
                "its own path outside your home directory is followed."
            ),
        },
    )


def link_refusal_text(refusal: MaterializationResult) -> str:
    """Return where the link of a refusal leads, in parentheses.

    The text reads ``(<link> leads outside the home folder, to <where>)``, for
    use in an error message.

    Args:
        refusal: A result of :func:`link_leaving_home_refusal`.

    Returns:
        The text, without ``, to <where>`` when the result does not say where the link
        leads.
    """
    link = refusal.detail.get("symlink", refusal.path)
    leads_to = refusal.detail.get("leads_to")
    where = f", to {leads_to}" if leads_to and leads_to != link else ""
    return f"({link} leads outside the home folder{where})"


def _named_link(link: str, leads_to: str | None) -> str:
    """Return ``<link> is a link to <where>``; without *where* when it is unknown."""
    named = f"{link} is a link"
    if leads_to and leads_to != link:
        named += f" to {leads_to}"
    return named


def leads_to_text(link: str) -> str:
    """Return where *link* leads, as display text (the link itself for a loop)."""
    return _leads_to(Path(link))


def unnamed_link_text(result: MaterializationResult) -> str | None:
    """Return the link and its fix for a refusal that does not name them.

    A write refused because a link leads it out of the allowed folder keeps the
    message ``target escapes the folders Apothem may write to`` and records the
    link in ``detail["symlink"]``. The text reads ``<link> is a link to <where>.
    To fix it, replace the link ...``, without a final full stop, for a line
    that reports the refusal.

    Args:
        result: The refusal.

    Returns:
        The text, or None when *result* names no link or its message already does.
    """
    link = result.detail.get("symlink")
    if not link or link in result.message:
        return None
    named = _named_link(link, result.detail.get("leads_to"))
    return f"{named}{LINK_FIX_LEAD}{_link_fix(Path(link))}"


def link_refusal_reason_and_fix(
    result: MaterializationResult,
) -> tuple[str, str] | None:
    """Return the reason and the fix the command line prints for a link refusal.

    Three refusals name a link:

    (1) One from :func:`link_leaving_home_refusal` carries its own fix. Its
    reason names the link, where it leads and that this is outside the home.

    (2) One of the write guard (``target path crosses a link``) already names
    the kind of link, the link and where it leads, then the fix after
    :data:`~.install_driver_pathsafety.LINK_FIX_LEAD`. The reason is the part
    before the last such lead, since a folder name may hold the same words. The
    fix names the link, so it is given once.

    (3) One for a target that ``escapes the folders Apothem may write to`` names
    no link, so the reason is ``<message>: <link> is a link to <where>``.

    Args:
        result: The refusal.

    Returns:
        ``(reason, fix)``, or None when *result* has no ``detail["symlink"]``.
    """
    link = result.detail.get("symlink")
    if not link:
        return None
    named = _named_link(link, result.detail.get("leads_to"))
    own_fix = result.detail.get("fix")
    if own_fix:
        return f"{result.message}: {named}, outside your home directory", own_fix
    reason, lead, _ = result.message.rpartition(LINK_FIX_LEAD)
    fix = _link_fix(Path(link), named=True)
    return (
        reason if lead else f"{result.message}: {named}",
        f"{fix[:1].upper()}{fix[1:]}.",
    )


def refuse_link_leaving_home(
    harness_name: str,
    root: Path,
    *,
    operation: str,
    uninstall: bool = False,
    dry_run: bool = False,
) -> None:
    """Stop when a link leads an install root out of the home.

    This runs before an install, update or uninstall of a harness whose root an
    environment variable moves (see :func:`_link_leaving_home`), and before
    anything is written or removed. A link loop on the way up is refused too
    where Python raises for it (3.10 to 3.12), naming the first link found. A
    folder that cannot be read is left to the write guard, which still checks
    every target. Read-only commands never call this.

    Args:
        harness_name: The harness, for the error's run.
        root: The install root.
        operation: The step's name, for the result.
        uninstall: Whether an uninstall asks. Its message also carries the fix, because
            the uninstall prints only the message.
        dry_run: True for a preview.

    Raises:
        MaterializationError: When there is such a link, or a link loop.
    """
    refusal = link_leaving_home_refusal(root, operation=operation)
    if refusal is None:
        return
    verb = "uninstall refused" if uninstall else "install stopped"
    message = f"{verb}: {refusal.message} {link_refusal_text(refusal)}"
    if uninstall:
        message += f". {refusal.detail['fix']}"
    raise MaterializationError(
        message,
        MaterializationRun(harness=harness_name, dry_run=dry_run, results=(refusal,)),
    )


def refuse_wide_root(
    harness_name: str,
    root: Path,
    problem: str | None,
    *,
    operation: str,
    dry_run: bool = False,
) -> None:
    """Stop when a folder is too wide to install into.

    This runs before an install or update writes anything. An uninstall, a
    rollback and a verify never call it, so an install recorded in such a folder
    can still be checked and removed.

    Args:
        harness_name: The harness, for the command in the fix.
        root: The folder.
        problem: The text of :func:`apothem.lib.tool_folder.whole_folder_problem`, or
            None for a folder that is fine.
        operation: The step's name, for the result.
        dry_run: True for a preview.

    Raises:
        MaterializationError: When there is a problem.
    """
    if problem is None:
        return
    uninstall = inline_command(
        "uninstall", harness=public_id_for_package_key(harness_name)
    )
    fix = (
        "Set the variable to a folder of its own. An install already in this "
        f"folder can still be removed with: {uninstall}"
    )
    refusal = _result("error", operation, root, problem, detail={"fix": fix})
    raise MaterializationError(
        f"install refused: {problem}. {fix}",
        MaterializationRun(harness=harness_name, dry_run=dry_run, results=(refusal,)),
    )


def relative_root_warnings(
    root: Path, note: str | None, *, operation: str
) -> list[MaterializationResult]:
    """Return the warning *note* about the variable that gives *root*, if any.

    *note* is the text of :func:`apothem.lib.tool_folder.relative_folder_note`.
    """
    return [] if note is None else [_result("warning", operation, root, note)]
