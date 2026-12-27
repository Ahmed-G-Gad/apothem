"""Installs turn off a tool's own co-author lines where the tool has a switch.

Human-only authorship is an Apothem discipline. Where a vendor documents a
setting that adds its product as a commit co-author or a pull-request
attribution line, the install turns it off as a default: a value the operator
set is left as it is by install, and uninstall removes only what Apothem wrote.
These tests run the adapter's own install and uninstall, the path a real
install takes.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from apothem.harnesses._shared.install_driver import MaterializationError
from apothem.harnesses.qwen_code import QwenCodeAdapter
from apothem.harnesses.qwen_code.materializer import materialize_native_config


def _adapter(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> tuple[QwenCodeAdapter, Path]:
    """Return a Qwen Code adapter whose settings file is in *tmp_path*."""
    adapter = QwenCodeAdapter()
    target = tmp_path / "settings.json"
    monkeypatch.setattr(type(adapter), "output_path", property(lambda self: target))
    return adapter, target


def _general(target: Path) -> object:
    loaded = json.loads(target.read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return loaded.get("general")


def test_qwen_code_renders_commit_and_pr_attribution_off() -> None:
    rendered = json.loads(materialize_native_config({}))
    assert rendered["general"] == {"gitCoAuthor": {"commit": False, "pr": False}}


def test_qwen_code_fresh_install_turns_both_off(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    adapter, target = _adapter(tmp_path, monkeypatch)
    adapter.install({})
    assert _general(target) == {"gitCoAuthor": {"commit": False, "pr": False}}
    adapter.uninstall()
    assert not target.exists()


def test_qwen_code_uninstall_removes_only_the_defaults_it_added(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    adapter, target = _adapter(tmp_path, monkeypatch)
    target.write_text(json.dumps({"general": {"vimMode": True}}), encoding="utf-8")
    adapter.install({})
    assert _general(target) == {
        "vimMode": True,
        "gitCoAuthor": {"commit": False, "pr": False},
    }
    adapter.uninstall()
    assert _general(target) == {"vimMode": True}


@pytest.mark.parametrize("value", [True, False])
def test_qwen_code_install_and_uninstall_keep_an_operator_value(
    value: bool, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # False equals what Apothem writes, but the operator set it first.
    adapter, target = _adapter(tmp_path, monkeypatch)
    operator = {"general": {"gitCoAuthor": {"commit": value}, "vimMode": True}}
    target.write_text(json.dumps(operator), encoding="utf-8")
    adapter.install({})
    assert _general(target) == {
        "gitCoAuthor": {"commit": value, "pr": False},
        "vimMode": True,
    }
    # A second install (an update) neither flips the operator's value nor
    # drops the default Apothem wrote.
    adapter.install({})
    assert _general(target) == {
        "gitCoAuthor": {"commit": value, "pr": False},
        "vimMode": True,
    }
    adapter.uninstall()
    assert _general(target) == operator["general"]


def test_qwen_code_keeps_an_operator_edit_made_after_install(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    adapter, target = _adapter(tmp_path, monkeypatch)
    target.write_text(json.dumps({"general": {"vimMode": True}}), encoding="utf-8")
    adapter.install({})
    settings = json.loads(target.read_text(encoding="utf-8"))
    settings["general"]["gitCoAuthor"]["pr"] = True
    target.write_text(json.dumps(settings), encoding="utf-8")
    adapter.install({})
    assert _general(target) == {
        "vimMode": True,
        "gitCoAuthor": {"commit": False, "pr": True},
    }
    adapter.uninstall()
    assert _general(target) == {"vimMode": True, "gitCoAuthor": {"pr": True}}


def test_qwen_code_keeps_the_older_boolean_form(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    adapter, target = _adapter(tmp_path, monkeypatch)
    operator = {"general": {"gitCoAuthor": True}}
    target.write_text(json.dumps(operator), encoding="utf-8")
    adapter.install({})
    assert _general(target) == {"gitCoAuthor": True}
    adapter.uninstall()
    assert _general(target) == {"gitCoAuthor": True}


def test_qwen_code_refuses_a_settings_file_it_cannot_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    adapter, target = _adapter(tmp_path, monkeypatch)
    content = '{"general": {"vimMode": true}}'.encode("utf-16")
    target.write_bytes(content)
    with pytest.raises(MaterializationError):
        adapter.install({})
    assert target.read_bytes() == content


def test_qwen_code_uninstall_without_a_record_keeps_the_operators_switches(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # With no install record, nothing shows Apothem wrote the switches or the
    # context file name, so every setting stays.
    adapter, target = _adapter(tmp_path, monkeypatch)
    operator = {"gitCoAuthor": {"commit": False, "pr": False}}
    settings = {"context": {"fileName": "QWEN.md"}, "general": operator}
    target.write_text(json.dumps(settings), encoding="utf-8")
    adapter.uninstall()
    assert json.loads(target.read_text(encoding="utf-8")) == settings
