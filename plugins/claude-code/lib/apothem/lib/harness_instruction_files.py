"""Which file gives each harness the user's standing instructions.

A harness installed in the home carries the text in the instruction file its
install already writes. A harness installed in a project must not: that file
may be committed. Where its vendor documents a personal file, the install
writes a private copy there (``harnesses/_shared/user_instructions_copy.py``); where
none does, the project's file names the user's own file and the assistant reads
it. ``tests/unit/test_harness_instruction_files.py`` holds the documentation
page to this table.
"""

from __future__ import annotations

import contextlib
import os
import sys
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from types import MappingProxyType
from typing import Final, Literal

from apothem.lib.atomic_io import has_crlf
from apothem.lib.harness_materializer import remove_managed_block
from apothem.lib.private_folder import project_around
from apothem.lib.propagation import user_home
from apothem.lib.tool_presence import expand_path
from apothem.lib.user_instructions import size

__all__ = [
    "HOME_PATHS",
    "INSTRUCTION_FILES",
    "InstructionFile",
    "copies",
]

#: ``anchor``: the install's own instruction file in the home. ``copy``: a
#: private file in the home, beside an install inside a project. ``pointer``:
#: no private file; the project's file names the user's own.
Carrier = Literal["anchor", "copy", "pointer"]


@dataclass(frozen=True)
class InstructionFile:
    """How one harness gets the user's standing instructions."""

    carrier: Carrier
    #: The file, starting with a token :func:`expand_path` knows.
    path: str
    #: The day the vendor page was read, as an ISO date.
    read: str
    page: str
    #: The file on Windows, when the tool keeps it elsewhere there.
    windows_path: str | None = None
    #: An environment variable that moves the tool's folder, and that folder. For
    #: an ``anchor``, the folder is the one an install in the home writes in.
    root_variable: str | None = None
    root: str | None = None
    #: Front matter that makes the tool load a ``copy`` in every session.
    front_matter: str = ""
    #: Write a ``copy`` only where the tool's own folder exists: for a folder
    #: whose presence tells Apothem the tool is there (``harness-presence.yaml``).
    needs_folder: bool = True
    #: The most the tool reads of the file; ``None`` when no page names one.
    limit: int | None = None
    unit: str = "characters"
    #: Room for what else Apothem writes in the file. What the user keeps there
    #: is measured (:meth:`room`).
    reserve: int = 0

    def file(self, *, root: Path | None = None, windows: bool | None = None) -> Path:
        """Return the file on this machine; it need not exist.

        Args:
            root: The folder the tool uses; by default, the one its variable or
                its documentation names.
            windows: Answer for Windows or not; by default, for this machine.

        Returns:
            The file's path; relative when the variable holds no full path.
        """
        below_root = self.path.removeprefix(f"{self.root}/")
        if root is not None and self.root:
            return root / below_root
        on_windows = sys.platform == "win32" if windows is None else windows
        moved = os.environ.get(self.root_variable, "") if self.root_variable else ""
        if moved.strip() and self.root:
            folder = Path(moved.strip())
            # The home of a user who does not exist leaves the path as it is.
            with contextlib.suppress(RuntimeError):
                folder = folder.expanduser()
            return folder / below_root
        return self._default(on_windows)

    def _default(self, windows: bool) -> Path:
        """Return the file where no variable moves the tool's folder."""
        raw = self.windows_path if windows and self.windows_path else self.path
        return expand_path(raw, home=user_home(), env=os.environ)

    def _folder_of(self, file: Path) -> Path:
        """Return the tool's folder when *file* is its instruction file."""
        below_root = len(Path(self.path).parts) - len(Path(self.root or "~").parts)
        return file.parents[below_root - 1]

    def tool_folder(self) -> Path:
        """Return the tool's own folder, which holds the file.

        Returns:
            The folder an install of the tool itself makes.
        """
        return self._folder_of(self.file())

    def moved(self, root: Path) -> bool:
        """Say whether *root* is not the folder the tool uses by default.

        Returns:
            True when a variable moved the folder; False for a tool without one.
        """
        if self.root is None:
            return False
        default = self._folder_of(self._default(sys.platform == "win32"))
        return os.path.realpath(root) != os.path.realpath(default)

    def misplaced(self, root: Path | None = None) -> str | None:
        """Say why the text must not be written in the tool's folder.

        A variable can put that folder in a project, where the file may be
        committed. The default folder is the user's own, also when they keep it
        under version control.

        Args:
            root: The tool's folder; by default, the one in use.

        Returns:
            The reason, or ``None`` for a folder of the user's own.
        """
        path = self.file(root=root)
        folder = self.tool_folder() if root is None else root
        if not path.is_absolute():
            return f"{path}, where the tool looks for it, is not a full path"
        project = project_around(folder) if self.moved(folder) else None
        return None if project is None else f"{path} is inside the project {project}"

    def room(self, root: Path | None = None) -> int | None:
        """Return the size the user's instructions and profile may take in the file.

        The user's own text in the file, outside Apothem's block, is taken off, so
        the tool reads the whole of both.

        Args:
            root: The tool's folder; by default, the one in use.

        Returns:
            The room as :meth:`measure` counts it, zero or more; ``None`` when no
            page names a limit.
        """
        if self.limit is None:
            return None
        try:
            text = self.file(root=root).read_text(encoding="utf-8", errors="replace")
        except OSError:
            text = ""
        own = self.measure(root)(remove_managed_block(text))
        return max(self.limit - self.reserve - own, 0)

    def measure(self, root: Path | None = None) -> Callable[[str], int]:
        """Return what counts a text the way the tool reads it from the file.

        Args:
            root: The tool's folder; by default, the one in use.

        Returns:
            A function from a text with ``\\n`` line ends to its size in
            :attr:`unit`, once written with the line ends the file has.
        """
        return partial(size, unit=self.unit, crlf=has_crlf(self.file(root=root)))

    def takes_copy(self) -> bool:
        """Return True when an install may write a private copy on this machine."""
        return self.carrier == "copy" and (
            not self.needs_folder or self.tool_folder().is_dir()
        )


_READ: Final[str] = "2026-12-26"

#: Each harness that takes instructions, by public id. ``glm`` is a model
#: backend and takes none.
INSTRUCTION_FILES: Final[Mapping[str, InstructionFile]] = MappingProxyType(
    {
        "antigravity": InstructionFile(
            "anchor",
            "~/.gemini/GEMINI.md",
            _READ,
            "https://antigravity.google/docs/rules/",
            root="~/.gemini",
            limit=24_000,
            unit="bytes",
            reserve=5_000,
        ),
        "claude-code": InstructionFile(
            "anchor",
            "~/.claude/CLAUDE.md",
            _READ,
            "https://code.claude.com/docs/en/memory",
            root_variable="CLAUDE_CONFIG_DIR",
            root="~/.claude",
        ),
        "cline": InstructionFile(
            "anchor",
            "~/.cline/rules/apothem-rules.md",
            _READ,
            "https://docs.cline.bot/customization/cline-rules",
            root_variable="CLINE_DIR",
            root="~/.cline",
        ),
        "codebuddy": InstructionFile(
            "copy",
            "~/.codebuddy/rules/apothem-user-instructions.md",
            _READ,
            "https://www.codebuddy.cn/docs/cli/memory",
            root="~/.codebuddy",
            front_matter="---\nalwaysApply: true\n---\n",
        ),
        "codex": InstructionFile(
            "anchor",
            "~/.codex/AGENTS.md",
            _READ,
            "https://developers.openai.com/codex/guides/agents-md",
            root_variable="CODEX_HOME",
            root="~/.codex",
        ),
        "deepseek-harness": InstructionFile(
            "anchor",
            "~/.dsh/AGENTS.md",
            "2026-12-21",
            "https://github.com/deepseek-ai/deepseek-harness/blob/"
            "22a53e17f6b4c38096bfa655da76c46f2f9887b3/"
            "packages/context/agent-instructions/README.md",
            root_variable="DSH_HOME",
            root="~/.dsh",
            limit=65_536,
            unit="bytes",
            reserve=24_000,
        ),
        # Antigravity reads this file too. Where Apothem is installed for it, that
        # install's block is there already, and the copy leaves it alone.
        "gemini-cli": InstructionFile(
            "copy",
            "~/.gemini/GEMINI.md",
            _READ,
            "https://geminicli.com/docs/cli/gemini-md/",
            root="~/.gemini",
        ),
        # Not a file in ~/.copilot/instructions/: Copilot CLI loads one of those
        # only once it works with a file that its ``applyTo`` matches.
        "github-copilot": InstructionFile(
            "copy",
            "~/.copilot/copilot-instructions.md",
            _READ,
            "https://docs.github.com/en/copilot/how-tos/copilot-cli/"
            "customize-copilot/add-custom-instructions",
            root_variable="COPILOT_HOME",
            root="~/.copilot",
        ),
        "grok-build": InstructionFile(
            "copy",
            "~/.grok/AGENTS.md",
            _READ,
            "https://docs.grok.com/build/features/project-rules",
            root="~/.grok",
        ),
        "hermes": InstructionFile(
            "anchor",
            "~/.hermes/apothem/rules/00-apothem-profile.md",
            "2026-12-25",
            "https://hermesagent.com/docs/user-guide/features/personality",
            windows_path="%LOCALAPPDATA%/hermes/apothem/rules/00-apothem-profile.md",
            root_variable="HERMES_HOME",
            root="~/.hermes",
        ),
        "kimi-code": InstructionFile(
            "copy",
            "~/.kimi-code/AGENTS.md",
            _READ,
            "https://moonshotai.github.io/kimi-code/en/customization/agents",
            root_variable="KIMI_CODE_HOME",
            root="~/.kimi-code",
        ),
        "kiro": InstructionFile(
            "copy",
            "~/.kiro/steering/apothem-user-instructions.md",
            _READ,
            "https://kiro.dev/docs/steering/",
            root="~/.kiro",
            front_matter="---\ninclusion: always\n---\n",
        ),
        "muse-code": InstructionFile(
            "pointer",
            "<project>/.agents/AGENTS.md",
            _READ,
            "https://dev.meta.ai/docs/muse-code/configuration",
        ),
        "open-claw": InstructionFile(
            "anchor",
            "~/.openclaw/workspace/apothem/AGENTS.md",
            "2026-11-09",
            "https://docs.openclaw.ai/gateway/config-agents/workspace-and-bootstrap",
            root="~/.openclaw",
            limit=20_000,
            reserve=8_000,
        ),
        "opencode": InstructionFile(
            "anchor",
            "~/.config/opencode/apothem/rules/00-apothem-profile.md",
            _READ,
            "https://opencode.ai/docs/instructions/",
            root_variable="OPENCODE_CONFIG_DIR",
            root="~/.config/opencode",
        ),
        "qwen-code": InstructionFile(
            "anchor",
            "~/.qwen/QWEN.md",
            _READ,
            "https://qwenlm.github.io/qwen-code-docs/en/users/features/memory/",
            root="~/.qwen",
        ),
        "trae": InstructionFile(
            "copy",
            "~/.trae/user_rules/apothem-user-instructions.md",
            _READ,
            "https://www.trae.ai/blog/trae_tutorial_0825",
            root="~/.trae",
            front_matter="---\nalwaysApply: true\n---\n",
            limit=20_000,
            unit="bytes",
            reserve=500,
        ),
        "windsurf": InstructionFile(
            "copy",
            "~/.devin/rules/apothem-user-instructions.md",
            _READ,
            "https://docs.devin.ai/cli/extensibility/rules",
            root="~/.devin",
            needs_folder=False,
            front_matter="---\ntrigger: always_on\n---\n",
        ),
        "zed": InstructionFile(
            "copy",
            "~/.config/zed/AGENTS.md",
            _READ,
            "https://zed.dev/docs/ai/instructions",
            windows_path="%APPDATA%/Zed/AGENTS.md",
            root="~/.config/zed",
        ),
    }
)


def copies() -> dict[str, InstructionFile]:
    """Return the harnesses whose install writes a private copy in the home."""
    return {
        harness: entry
        for harness, entry in INSTRUCTION_FILES.items()
        if entry.carrier == "copy"
    }


#: The private copies, relative to the home, for the real-home guard. The
#: Windows one is where ``%APPDATA%`` points by default.
HOME_PATHS: Final[tuple[str, ...]] = (
    *(entry.path for entry in copies().values()),
    "~/AppData/Roaming/Zed/AGENTS.md",
)
