"""Whether each harness's own tool is on this machine.

``apothem install`` writes a harness's configuration only when the tool it
configures is found, unless the operator overrides the check. The probes are
data, one entry per registered harness in ``harness-presence.yaml`` beside this
module; :func:`presence_table` loads and checks them, and :func:`probe` runs
one harness's probes in a fixed order and stops at the first hit:

1. ``gate: not-applicable`` -- no tool to detect: the probe reports it
   present with signal ``not-applicable``, and the install gate installs it
   only when named or overridden (``--harness all`` skips it);
2. ``executables`` -- a name found on ``PATH``;
3. ``app_paths`` for the platform -- an application folder that exists;
4. ``config_homes`` -- the tool's own config folder or file.

The probe reads only the filesystem and the environment it is given: it starts
no process, makes no network call, and treats an ``OSError`` as a miss.

The override is the ``--include-absent`` flag, the
:data:`INCLUDE_ABSENT_ENV` environment variable, or the profile's
``install.include_absent``; :func:`env_include_absent` reads the variable.
"""

from __future__ import annotations

import functools
import re
import shutil
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final, Literal, cast

import yaml

from apothem.lib.harness_registry import SUPPORTED_HARNESS_IDS

#: The data file, beside this module.
PRESENCE_FILENAME: Final[str] = "harness-presence.yaml"

#: The environment variable that installs a harness whose tool was not found.
#: A value of ``1``, ``true``, ``yes`` or ``on`` (any case) turns it on; any
#: other value, and an unset variable, leaves the check on. An empty value
#: means nothing, because Windows drops an empty variable from a child
#: process's environment.
INCLUDE_ABSENT_ENV: Final[str] = "APOTHEM_INCLUDE_ABSENT"

#: The shipped default: a harness whose tool is absent is not installed.
DEFAULT_INCLUDE_ABSENT: Final[bool] = False

_TRUTHY: Final[frozenset[str]] = frozenset({"1", "true", "yes", "on"})

#: The platforms an ``app_paths`` table and a ``platforms`` list name.
PLATFORMS: Final[tuple[str, ...]] = ("darwin", "linux", "win32")

#: The tokens a path in the data file may start with.
PATH_TOKENS: Final[tuple[str, ...]] = (
    "~",
    "%APPDATA%",
    "%LOCALAPPDATA%",
    "$XDG_CONFIG_HOME",
)

Signal = Literal["executable", "app", "config-home", "not-applicable"]


@dataclass(frozen=True)
class ConfigHome:
    """One config folder or file a tool keeps in the user's home.

    Attributes:
        default: Where the tool keeps it, starting with a path token.
        kind: ``dir`` or ``file``.
        env: The variable that moves it. Its value replaces ``default`` when set and not
            blank.
        platforms: The platforms the entry holds for.
        literal_tilde: Keep a leading ``~`` in that value as written, as Codex reads
            ``CODEX_HOME``.
        expand_vars: Drop surrounding blanks and expand variable references in that
            value first, as Hermes reads ``HERMES_HOME``.
    """

    default: str
    kind: Literal["dir", "file"]
    env: str | None = None
    platforms: tuple[str, ...] = PLATFORMS
    literal_tilde: bool = False
    expand_vars: bool = False


@dataclass(frozen=True)
class PresenceSpec:
    """The probes for one harness, as ``harness-presence.yaml`` lists them.

    Attributes:
        harness_id: The public id of the harness.
        not_applicable: The harness has no tool to look for, so it always counts as
            present.
        executables: The command names to look for on ``PATH``.
        app_paths: Platform -> the places an application is installed in.
        config_homes: The folders and files the tool keeps in the home.
        evidence: Where the vendor documents the probes.
        clarify: What is still unknown about them.
    """

    harness_id: str
    not_applicable: bool
    executables: tuple[str, ...]
    app_paths: Mapping[str, tuple[str, ...]]
    config_homes: tuple[ConfigHome, ...]
    evidence: str
    clarify: str


@dataclass(frozen=True)
class ToolPresence:
    """What :func:`probe` found for one harness.

    Attributes:
        harness_id: The public id of the harness.
        present: True when a probe hit.
        signal: The probe that hit, or ``None`` when none did.
        detail: What it found.
        looked_for: Every probe tried, for the message a skip or refusal prints.
        fallback_only: True when only the config home was found, for a harness whose pin
            documents no stronger signal.
    """

    harness_id: str
    present: bool
    signal: Signal | None
    detail: str
    looked_for: tuple[str, ...]
    fallback_only: bool

    def looked_for_text(self) -> str:
        """Return the probes tried, joined for a one-line message."""
        return "; ".join(self.looked_for) if self.looked_for else "no probes"


def is_truthy(value: str | None) -> bool:
    """Return whether *value* turns an override on (``1/true/yes/on``)."""
    return value is not None and value.strip().lower() in _TRUTHY


def env_include_absent(env: Mapping[str, str]) -> bool:
    """Return whether :data:`INCLUDE_ABSENT_ENV` in *env* turns the override on."""
    return is_truthy(env.get(INCLUDE_ABSENT_ENV))


def normalize_platform(platform: str) -> str:
    """Return ``darwin``, ``win32`` or ``linux`` (every other POSIX platform).

    Args:
        platform: A ``sys.platform`` value.

    Returns:
        The platform key the presence table uses.

    Example:
        >>> normalize_platform("freebsd14")
        'linux'
    """
    if platform.startswith("win"):
        return "win32"
    if platform == "darwin":
        return "darwin"
    return "linux"


def _check_path_token(harness_id: str, raw: str) -> None:
    """Refuse a data-file path that does not start with an allowed token."""
    if not any(
        raw == token or raw.startswith((f"{token}/", f"{token}\\"))
        for token in PATH_TOKENS
    ):
        raise ValueError(
            f"{PRESENCE_FILENAME}: {harness_id}: path {raw!r} must start with one "
            f"of {', '.join(PATH_TOKENS)}"
        )


def _str_tuple(harness_id: str, key: str, value: object) -> tuple[str, ...]:
    if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        raise ValueError(f"{PRESENCE_FILENAME}: {harness_id}.{key} must be a list")
    return tuple(cast("list[str]", value))


def _parse_config_home(harness_id: str, raw: object) -> ConfigHome:
    """Return one ``config_homes`` entry of *harness_id*, checked field by field.

    Raises:
        ValueError: A field is missing or has a value the file may not hold.
    """
    if not isinstance(raw, Mapping):
        raise ValueError(f"{PRESENCE_FILENAME}: {harness_id}: bad config_homes entry")
    entry = cast("Mapping[str, Any]", raw)
    default = entry.get("default")
    kind = entry.get("kind")
    if not isinstance(default, str) or kind not in {"dir", "file"}:
        raise ValueError(
            f"{PRESENCE_FILENAME}: {harness_id}: config_homes needs default and kind"
        )
    _check_path_token(harness_id, default)
    env = entry.get("env")
    platforms = entry.get("platforms", list(PLATFORMS))
    tilde = entry.get("tilde", "expand")
    if env is not None and not isinstance(env, str):
        raise ValueError(f"{PRESENCE_FILENAME}: {harness_id}: env must be a name")
    plats = _str_tuple(harness_id, "platforms", platforms)
    if not set(plats) <= set(PLATFORMS) or tilde not in {"expand", "literal"}:
        raise ValueError(f"{PRESENCE_FILENAME}: {harness_id}: bad platforms or tilde")
    expand_vars = entry.get("expand_vars", False)
    if not isinstance(expand_vars, bool):
        raise ValueError(f"{PRESENCE_FILENAME}: {harness_id}: bad expand_vars")
    return ConfigHome(
        default=default,
        kind=cast("Literal['dir', 'file']", kind),
        env=env,
        platforms=plats,
        literal_tilde=tilde == "literal",
        expand_vars=expand_vars,
    )


def _parse_spec(harness_id: str, raw: object) -> PresenceSpec:
    """Return the probes of *harness_id*, checked field by field.

    Raises:
        ValueError: A field is missing or has a value the file may not hold.
    """
    if not isinstance(raw, Mapping):
        raise ValueError(f"{PRESENCE_FILENAME}: {harness_id} must be a mapping")
    entry = cast("Mapping[str, Any]", raw)
    gate = entry.get("gate", "probe")
    if gate not in {"probe", "not-applicable"}:
        raise ValueError(f"{PRESENCE_FILENAME}: {harness_id}: unknown gate {gate!r}")
    executables = _str_tuple(harness_id, "executables", entry.get("executables", []))
    raw_apps = entry.get("app_paths", {})
    if not isinstance(raw_apps, Mapping) or not set(raw_apps) <= set(PLATFORMS):
        raise ValueError(f"{PRESENCE_FILENAME}: {harness_id}: bad app_paths")
    app_paths: dict[str, tuple[str, ...]] = {}
    for plat in PLATFORMS:
        paths = _str_tuple(harness_id, f"app_paths.{plat}", raw_apps.get(plat, []))
        for path in paths:
            _check_path_token(harness_id, path)
        app_paths[plat] = paths
    raw_homes = entry.get("config_homes", [])
    if not isinstance(raw_homes, list):
        raise ValueError(f"{PRESENCE_FILENAME}: {harness_id}: bad config_homes")
    homes = tuple(_parse_config_home(harness_id, item) for item in raw_homes)
    evidence = entry.get("evidence", "")
    clarify = entry.get("clarify", "")
    if not isinstance(evidence, str) or not isinstance(clarify, str):
        raise ValueError(f"{PRESENCE_FILENAME}: {harness_id}: evidence/clarify text")
    return PresenceSpec(
        harness_id=harness_id,
        not_applicable=gate == "not-applicable",
        executables=executables,
        app_paths=app_paths,
        config_homes=homes,
        evidence=evidence,
        clarify=clarify,
    )


def presence_path() -> Path:
    """Return the path of the shipped ``harness-presence.yaml``."""
    return Path(__file__).with_name(PRESENCE_FILENAME)


@functools.cache
def presence_table() -> Mapping[str, PresenceSpec]:
    """Load ``harness-presence.yaml``; its keys must equal the registered ids.

    Returns:
        Harness id -> probe spec, in registry order.

    Raises:
        ValueError: When the file is malformed or its harness set differs from
            :data:`SUPPORTED_HARNESS_IDS`.
    """
    data = yaml.safe_load(presence_path().read_text(encoding="utf-8"))
    if not isinstance(data, Mapping) or data.get("schema_version") != 1:
        raise ValueError(f"{PRESENCE_FILENAME}: expected schema_version 1")
    harnesses = data.get("harnesses")
    if not isinstance(harnesses, Mapping):
        raise ValueError(f"{PRESENCE_FILENAME}: missing the harnesses table")
    keys = set(harnesses)
    expected = set(SUPPORTED_HARNESS_IDS)
    if keys != expected:
        missing = sorted(expected - keys)
        extra = sorted(str(k) for k in keys - expected)
        raise ValueError(
            f"{PRESENCE_FILENAME}: harness ids differ from the registry "
            f"(missing {missing}, unknown {extra})"
        )
    return {
        harness_id: _parse_spec(harness_id, harnesses[harness_id])
        for harness_id in SUPPORTED_HARNESS_IDS
    }


def _env_value(env: Mapping[str, str], name: str) -> str | None:
    """Return *name* from *env*, matching case-insensitively as Windows does."""
    if name in env:
        return env[name]
    upper = name.upper()
    for key, value in env.items():
        if key.upper() == upper:
            return value
    return None


def _join(base: Path, rest: str) -> Path:
    """Join *rest* (``/`` or ``\\`` separated) onto *base*."""
    parts = [part for part in rest.replace("\\", "/").split("/") if part]
    return base.joinpath(*parts) if parts else base


def expand_path(raw: str, *, home: Path, env: Mapping[str, str]) -> Path:
    """Expand a data-file path that starts with one of :data:`PATH_TOKENS`.

    ``%APPDATA%`` and ``%LOCALAPPDATA%`` fall back to their Windows defaults
    under *home*; ``$XDG_CONFIG_HOME`` falls back to ``~/.config`` when unset,
    blank or relative, as the XDG specification says.

    Args:
        raw: The path from the data file.
        home: The folder that ``~`` and the fallbacks start from.
        env: The environment to read the variables from.

    Returns:
        The path; it need not exist.

    Raises:
        ValueError: *raw* starts with no known token.
    """
    for prefix in PATH_TOKENS:
        if raw == prefix or raw.startswith((f"{prefix}/", f"{prefix}\\")):
            rest = raw[len(prefix) :]
            break
    else:
        raise ValueError(f"path {raw!r} does not start with a known token")
    if prefix == "~":
        base = home
    elif prefix == "%APPDATA%":
        value = (_env_value(env, "APPDATA") or "").strip()
        base = Path(value) if value else home / "AppData" / "Roaming"
    elif prefix == "%LOCALAPPDATA%":
        value = (_env_value(env, "LOCALAPPDATA") or "").strip()
        base = Path(value) if value else home / "AppData" / "Local"
    else:
        value = (_env_value(env, "XDG_CONFIG_HOME") or "").strip()
        base = Path(value) if value and Path(value).is_absolute() else home / ".config"
    return _join(base, rest)


#: What ``os.path.expandvars`` replaces, on POSIX and on Windows. Windows also
#: reads ``%NAME%``, keeps text in single quotes as written, and reads a doubled
#: ``%`` or ``$`` as one. A quote, ``%`` or ``${`` that is never closed keeps the
#: rest of the text as written.
_POSIX_VARS = re.compile(r"\$(?:(\w+)|\{([^}]*)\}|\{[^}]*)", re.ASCII)
_WINDOWS_VARS = re.compile(
    r"'[^']*'?|%%|\$\$|%([^%]+)%|%[^%]*|\$(?:([-\w]+)|\{([^}]*)\}|\{[^}]*)",
    re.ASCII,
)


def _expand_vars(value: str, *, env: Mapping[str, str], platform: str) -> str:
    """Expand variable references in *value* from *env*.

    The same result as :func:`os.path.expandvars`, which reads the process
    environment instead of *env*. An unknown name stays as written.
    """
    windows = platform == "win32"

    def replace(match: re.Match[str]) -> str:
        whole = match.group()
        if whole in {"%%", "$$"}:
            return whole[0]
        name = next((group for group in match.groups() if group), None)
        found = _env_value(env, name) if name and windows else env.get(name or "")
        return whole if found is None else found

    return (_WINDOWS_VARS if windows else _POSIX_VARS).sub(replace, value)


def _env_home(value: str, *, home: Path, literal_tilde: bool) -> Path:
    """Return the folder an environment override names.

    A leading ``~``, ``~/`` or ``~\\`` is expanded against *home* unless
    *literal_tilde*; a relative value names a folder under the current folder.
    """
    if not literal_tilde:
        if value == "~":
            return home
        if value.startswith(("~/", "~\\")):
            return _join(home, value[2:])
    return Path(value).absolute()


def _which_on(env: Mapping[str, str]) -> Callable[[str], str | None]:
    """Return a ``which`` that searches the ``PATH`` *env* carries."""
    search = _env_value(env, "PATH")

    def _which(name: str) -> str | None:
        return shutil.which(name, path=search)

    return _which


def _safe(check: Callable[[], object]) -> bool:
    """Return ``bool(check())``, or ``False`` when it raises ``OSError``."""
    try:
        return bool(check())
    except OSError:
        return False


def probe(
    harness_id: str,
    *,
    home: Path,
    env: Mapping[str, str],
    platform: str,
    which: Callable[[str], str | None] | None = None,
) -> ToolPresence:
    """Run *harness_id*'s probes and return what they found.

    *which* defaults to :func:`shutil.which` over the ``PATH`` in *env*.

    Args:
        harness_id: A registered harness id.
        home: The user's home folder.
        env: The environment to read ``PATH`` and the folder variables from.
        platform: A ``sys.platform`` value.
        which: Finds an executable by name, or None for the default.

    Returns:
        What was found, how, and every place that was looked in.

    Raises:
        KeyError: *harness_id* is not in the presence table.
    """
    spec = presence_table()[harness_id]
    if spec.not_applicable:
        return ToolPresence(
            harness_id, True, "not-applicable", "no tool to detect", (), False
        )
    find = which if which is not None else _which_on(env)
    plat = normalize_platform(platform)
    looked_for: list[str] = []
    for name in spec.executables:
        looked_for.append(f"{name} on PATH")
        found = None
        try:
            found = find(name)
        except OSError:
            found = None
        if found:
            return ToolPresence(
                harness_id,
                True,
                "executable",
                f"{name} on PATH ({found})",
                tuple(looked_for),
                False,
            )
    for raw in spec.app_paths.get(plat, ()):
        looked_for.append(raw)
        path = expand_path(raw, home=home, env=env)
        if _safe(path.exists):
            return ToolPresence(
                harness_id,
                True,
                "app",
                f"{raw} application folder",
                tuple(looked_for),
                False,
            )
    for config in spec.config_homes:
        if plat not in config.platforms:
            continue
        override = _env_value(env, config.env) if config.env else None
        if override is not None and override.strip():
            label = f"${config.env} ({override})"
            if config.expand_vars:
                override = _expand_vars(override.strip(), env=env, platform=plat)
            path = _env_home(override, home=home, literal_tilde=config.literal_tilde)
        else:
            label = config.default
            path = expand_path(config.default, home=home, env=env)
        looked_for.append(label)
        check = path.is_dir if config.kind == "dir" else path.is_file
        if _safe(check):
            noun = "config folder" if config.kind == "dir" else "config file"
            return ToolPresence(
                harness_id,
                True,
                "config-home",
                f"{label} {noun}",
                tuple(looked_for),
                bool(spec.clarify),
            )
    return ToolPresence(harness_id, False, None, "not found", tuple(looked_for), False)
