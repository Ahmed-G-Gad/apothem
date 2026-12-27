"""Tell the user when an install replaced a file no Apothem install lists.

An install writes a command, skill, agent or rule whole, so a file or folder of
the same name gives way to it, after a backup. When an install record lists
that path, an earlier install wrote it and there is nothing to say. When none
does, it may be the user's own, so the result names it and its backup in a
``Note:`` line (:data:`~.install_driver_types.NOTICE`).
"""

from __future__ import annotations

from dataclasses import replace
from functools import cached_property
from typing import Final

from apothem.lib import install_ledger
from apothem.lib.harness_registry import SUPPORTED_PACKAGE_KEYS
from apothem.lib.propagation import InstallEntry

from .install_driver_hookfile import HOOK_FILE_MODE
from .install_driver_keys import _installs, path_key
from .install_driver_types import NOTICE, MaterializationResult

#: Modes that keep the user's own text or entries in the file they write.
_MERGING_MODES: Final[frozenset[str]] = frozenset({"sentinel_merge", HOOK_FILE_MODE})


class ReplacedFiles:
    """Adds the notice to the results of one install pass.

    The ledgers are read once, and only when a result replaced something. The
    pass has not written its own install record yet, so what they list is what
    earlier installs wrote.
    """

    def __init__(self) -> None:
        self._memo: dict[str, str] = {}

    def noted(
        self, entry: InstallEntry, results: list[MaterializationResult]
    ) -> list[MaterializationResult]:
        """Add a notice to each result that replaced a path no install lists.

        An entry that merges into the user's file replaces nothing, and a
        user-level folder is written only when Apothem is known to have made it
        (see :mod:`~.install_driver_skillguard`), so neither gets one. No result
        gets one when a ledger cannot be read, because nothing then tells an
        earlier install's file from the user's.

        Args:
            entry: The manifest entry that was applied.
            results: What it did.

        Returns:
            The results, in the same order.
        """
        if (
            entry.mode in _MERGING_MODES
            or entry.user_level
            or entry.ownership_class == "operator-owned"
        ):
            return results
        return [self._with_notice(result) for result in results]

    def _with_notice(self, result: MaterializationResult) -> MaterializationResult:
        """Return a result with the notice, when it replaced an unlisted path."""
        if result.outcome != "updated" or result.backup_path is None:
            return result
        listed = self._listed
        if listed is None or path_key(result.path, self._memo) in listed:
            return result
        notice = (
            f"replaced {result.path}, which no Apothem install lists; the copy "
            f"from before is at {result.backup_path}"
        )
        return replace(result, detail={**result.detail, NOTICE: notice})

    @cached_property
    def _listed(self) -> frozenset[str] | None:
        """The key of each path an install in place lists; None when unreadable.

        Every harness counts, because two of them can write one project folder.
        """
        try:
            return frozenset(
                path_key(target.path, self._memo)
                for package_key in SUPPORTED_PACKAGE_KEYS
                for record, in_place in _installs(
                    install_ledger.read_records(package_key)
                )
                if in_place
                for target in record.targets
            )
        except (OSError, install_ledger.LedgerError):
            return None
