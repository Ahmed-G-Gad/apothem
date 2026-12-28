"""An uninstall deletes a plain template file only while nobody edited it.

An operator-owned ``write_text`` entry that targets a plain-text file (not JSON
or YAML, which the structured stripper handles key by key) is one file as a
whole. The uninstall deletes it when Apothem created it and it is a copy of the
current template or still has the SHA-256 the install recorded, which covers a
template that changed since. Any other text is the user's.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from apothem.harnesses._shared import install_driver
from apothem.harnesses._shared.install_driver_digests import file_digest
from apothem.harnesses._shared.install_driver_removal import _plain_file_remainder
from apothem.harnesses.glm import GlmAdapter
from apothem.lib import propagation
from apothem.lib.install_ledger import LedgerTarget

_STRUCTURED_SUFFIXES = {".json", ".yaml", ".yml"}
_TEMPLATE = "name = 1\n"
_WRITTEN = "name = 0\n"


@pytest.fixture
def written(tmp_path: Path) -> Path:
    """Return a file with a text the install wrote and the template no longer has."""
    path = tmp_path / "file.toml"
    path.write_text(_WRITTEN, encoding="utf-8")
    return path


def _record(path: Path, *, created: bool, digest: str | None = None) -> LedgerTarget:
    """Return the record of *path*, with *created* saying whether Apothem made it."""
    return LedgerTarget(
        path=str(path),
        mode="write_text",
        ownership_class="operator-owned",
        created=created,
        digest=digest,
    )


def _remainder(path: Path, recorded: LedgerTarget | None) -> str | None:
    return _plain_file_remainder(
        path, path.read_text(encoding="utf-8"), _TEMPLATE, recorded=recorded
    )


@pytest.mark.parametrize("recorded", [True, False])
def test_a_copy_of_the_template_is_deleted(written: Path, recorded: bool) -> None:
    written.write_text(_TEMPLATE, encoding="utf-8")
    record = _record(written, created=True) if recorded else None
    assert _remainder(written, record) is None


def test_a_file_with_the_recorded_checksum_is_deleted(written: Path) -> None:
    record = _record(written, created=True, digest=file_digest(written))
    assert _remainder(written, record) is None


def test_an_edited_file_is_kept(written: Path) -> None:
    record = _record(written, created=True, digest=file_digest(written))
    written.write_text(_WRITTEN + "extra = true\n", encoding="utf-8")
    assert _remainder(written, record) == _WRITTEN + "extra = true\n"


def test_a_file_no_record_explains_is_kept(written: Path) -> None:
    assert _remainder(written, None) == _WRITTEN
    assert _remainder(written, _record(written, created=True)) == _WRITTEN


@pytest.mark.parametrize("text", [_TEMPLATE, _WRITTEN])
def test_a_file_that_was_there_before_the_install_is_kept(
    written: Path, text: str
) -> None:
    written.write_text(text, encoding="utf-8")
    record = _record(written, created=False, digest=file_digest(written))
    assert _remainder(written, record) == text


# The one adapter with such a file


def _provider(project: Path) -> Path:
    return project / ".apothem" / "providers" / "glm.toml"


@pytest.fixture
def project(tmp_path: Path) -> Path:
    folder = tmp_path / "project"
    folder.mkdir()
    return folder


@pytest.fixture
def other_source(tmp_path: Path) -> Path:
    """Return a source tree whose GLM template has another text."""
    (entry,) = propagation.load_manifest()["glm"].install
    template = tmp_path / "other" / "apothem" / entry.source
    template.parent.mkdir(parents=True)
    template.write_text('name = "other"\n', encoding="utf-8")
    return tmp_path / "other" / "apothem"


def test_an_uninstall_deletes_what_another_template_wrote(
    project: Path, other_source: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    with monkeypatch.context() as patch:
        patch.setattr(install_driver, "APOTHEM_SRC", other_source)
        GlmAdapter().install({}, project=project)
    assert _provider(project).read_text(encoding="utf-8") == 'name = "other"\n'

    GlmAdapter().uninstall(project=project)

    assert not _provider(project).exists()


def test_an_uninstall_keeps_an_edited_file(project: Path) -> None:
    adapter = GlmAdapter()
    adapter.install({}, project=project)
    provider = _provider(project)
    edited = provider.read_text(encoding="utf-8") + 'my_key = "kept"\n'
    provider.write_text(edited, encoding="utf-8", newline="\n")

    adapter.uninstall(project=project)

    assert provider.read_text(encoding="utf-8") == edited


def test_two_uninstalls_keep_a_file_that_was_there_before(project: Path) -> None:
    # The first uninstall closes the record, so the second has none.
    provider = _provider(project)
    provider.parent.mkdir(parents=True)
    provider.write_text("mine = 1\n", encoding="utf-8", newline="\n")
    adapter = GlmAdapter()
    adapter.install({}, project=project)

    for _ in range(2):
        adapter.uninstall(project=project)
        assert provider.read_text(encoding="utf-8") == "mine = 1\n"


def test_plain_file_templates_carry_no_path_token() -> None:
    # An uninstall without a record compares the file with the shipped text.
    for harness, rules in propagation.load_manifest().items():
        for entry in rules.install:
            if (
                entry.mode != "write_text"
                or entry.ownership_class != "operator-owned"
                or Path(entry.target).suffix.lower() in _STRUCTURED_SUFFIXES
            ):
                continue
            source = install_driver.resolve_source(entry.source)
            text = source.read_text(encoding="utf-8")
            assert "${" not in text, f"{harness}: {entry.source} has a path token"
