# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - tests/test_plugins.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Updaters found installed at run time: when they are taken, how they are shown and that they are run like the others. The ones here are made up."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

from electro_hobby_3d_updater import i18n, plugins
from electro_hobby_3d_updater import ecosystems as registry
from electro_hobby_3d_updater import main as main_module
from electro_hobby_3d_updater.children import module_command

NOTE = "no published releases yet; on its default channel its updater installs nothing"
AUTHOR = "JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>"


class _Distribution:
    def __init__(self, name: str, author: str = AUTHOR) -> None:
        self.metadata = {"Name": name, "Author-email": author}


def _package(root: Path, name: str, descriptor: object = None, *, main: bool = True) -> None:
    folder = root / name.replace("-", "_")
    folder.mkdir()
    (folder / "__init__.py").write_text("raise RuntimeError('a plugin is never imported')", encoding="utf-8")
    if main:
        (folder / "main.py").write_text("", encoding="utf-8")
    if descriptor is not None:
        (folder / plugins.DESCRIPTOR).write_text(descriptor if isinstance(descriptor, str) else json.dumps(descriptor), encoding="utf-8")


@pytest.fixture
def installed(tmp_path, monkeypatch):
    """Two made-up updaters in a folder of the module path; discovery is on."""
    monkeypatch.setenv("ELECTRO_HOBBY_3D_UPDATER_PLUGINS", "1")
    monkeypatch.syspath_prepend(str(tmp_path))
    _package(tmp_path, "zzdemo-updater", {
        "display_name": "ZZDEMO", "order": 1, "tags": {"en": "A demo", "es": "Una demo"}, "accent": "#112233",
        "stripes": ["#ffffff", "#112233"], "no_releases": True,
    })
    _package(tmp_path, "zzplain-updater")
    return [_Distribution("zzplain-updater"), _Distribution("ZZDemo_Updater")]


def test_an_installed_updater_of_the_family_is_found_without_importing_it(installed):
    found = plugins.discover(installed)
    assert [(item["key"], item["display_name"]) for item in found] == [("zzdemo", "ZZDEMO"), ("zzplain", "ZZPLAIN")]
    assert found[1]["accent"] == "" and found[1]["stripes"] == () and found[1]["no_releases"] is False
    assert "zzdemo_updater" not in sys.modules


def test_what_is_not_an_updater_of_the_family_is_not_taken(tmp_path, monkeypatch):
    monkeypatch.setenv("ELECTRO_HOBBY_3D_UPDATER_PLUGINS", "1")
    monkeypatch.syspath_prepend(str(tmp_path))
    _package(tmp_path, "zzother-updater")
    _package(tmp_path, "zznomain-updater", main=False)
    _package(tmp_path, "urtc-updater-zz")
    assert plugins.discover([
        _Distribution("zzother-updater", "somebody@example.invalid"),
        _Distribution("zznomain-updater"),
        _Distribution("urtc-updater-zz"),
        _Distribution("zzabsent-updater"),
        _Distribution("urtc-updater"),
    ]) == []


def test_a_damaged_descriptor_leaves_the_defaults(tmp_path, monkeypatch):
    monkeypatch.setenv("ELECTRO_HOBBY_3D_UPDATER_PLUGINS", "1")
    monkeypatch.syspath_prepend(str(tmp_path))
    _package(tmp_path, "zzbroken-updater", "{not json")
    _package(tmp_path, "zzodd-updater", {"display_name": 7, "order": "x", "tags": [], "accent": "red", "stripes": "no", "no_releases": "yes", "preview_actions": ["status", "update"]})
    broken, odd = plugins.discover([_Distribution("zzbroken-updater"), _Distribution("zzodd-updater")])
    assert broken["display_name"] == "ZZBROKEN"
    assert (odd["display_name"], odd["order"], odd["tags"], odd["accent"], odd["stripes"], odd["no_releases"], odd["preview_actions"]) == ("ZZODD", 1000, (), "", (), False, ("update",))


@pytest.mark.parametrize("how", ("environment", "settings"))
def test_it_can_be_turned_off(installed, monkeypatch, tmp_path, how):
    if how == "environment":
        monkeypatch.setenv("ELECTRO_HOBBY_3D_UPDATER_PLUGINS", "0")
    else:
        monkeypatch.delenv("ELECTRO_HOBBY_3D_UPDATER_PLUGINS")
        settings = tmp_path / "settings.json"
        settings.write_text('{"plugins": false}', encoding="utf-8")
        monkeypatch.setattr(plugins, "SETTINGS_PATH", settings)
    assert plugins.discover(installed) == []


def test_with_no_plugin_only_the_ecosystems_of_this_tool_exist():
    assert [item.display_name for item in registry.build_ecosystems([])] == ["HYDRA-UMC", "URTC", "A.R.M.O.R.", "EH3D", "TOOLS"]


@pytest.fixture
def with_plugins(installed, monkeypatch):
    """The registry as it would be with the two made-up updaters installed."""
    everything = registry.build_ecosystems(plugins.discover(installed))
    by_key = {item.key: item for item in everything}
    keys = tuple(by_key)
    for module in (registry, main_module):
        monkeypatch.setattr(module, "ECOSYSTEMS", everything)
        monkeypatch.setattr(module, "ECOSYSTEMS_BY_KEY", by_key)
    monkeypatch.setattr(main_module, "ECOSYSTEM_KEYS", keys)
    return everything


def _runner(calls):
    class _Result:
        returncode = 0
        stdout = ""
        stderr = ""

    def run(command, **_kwargs):
        calls.append(command)
        return _Result()

    return run


def test_plugins_go_before_tools_and_are_offered_by_the_command_line(with_plugins):
    assert [item.key for item in with_plugins] == ["hydra-umc", "urtc", "armor", "eh3d", "zzdemo", "zzplain", "tools"]
    args = main_module.build_parser().parse_args(["status", "--ecosystem", "zzplain"])
    assert args.ecosystem == "zzplain"
    plain = main_module.ECOSYSTEMS_BY_KEY["zzplain"]
    assert (plain.module, plain.manifest_file, plain.distribution, plain.repository) == ("zzplain_updater.main", "zzplain.project.json", "zzplain-updater", "ZZPLAIN-UPDATER")


def test_a_plugin_is_run_like_the_others_and_says_when_it_has_no_release(with_plugins, tmp_path, capsys):
    calls = []
    args = main_module.build_parser().parse_args(["status", "--ecosystem", "zzdemo", "--offline", "--workspace", str(tmp_path)])
    assert main_module.dispatch(args, runner=_runner(calls)) == 0
    assert NOTE in capsys.readouterr().err
    assert calls[0] == [*module_command("zzdemo_updater.main"), "--cli", "status", "--offline", "--workspace", str(tmp_path)]

    calls.clear()
    args = main_module.build_parser().parse_args(["status", "--ecosystem", "all", "--workspace", str(tmp_path)])
    assert main_module.dispatch(args, runner=_runner(calls)) == 0
    assert [line.split(":")[0] for line in capsys.readouterr().err.splitlines() if NOTE in line] == ["ZZDEMO"]
    assert len(calls) == len(with_plugins)

    calls.clear()
    args = main_module.build_parser().parse_args(["update", "--ecosystem", "zzdemo", "P", "--preview", "--workspace", str(tmp_path)])
    assert main_module.dispatch(args, runner=_runner(calls)) == 64 and calls == []


def test_versions_of_a_plugin_name_no_pin(with_plugins, capsys):
    args = main_module.build_parser().parse_args(["versions"])
    assert main_module.show_versions(args, installed=lambda _d: "1.0.0", latest=lambda repository: {"ZZPLAIN-UPDATER": "2.0.0", "ELECTRO-HOBBY-3D-UPDATER": "0.0.1"}.get(repository, "1.0.0")) == 2
    (behind,) = [line for line in capsys.readouterr().out.splitlines() if "BEHIND" in line]
    assert behind.startswith("ZZPLAIN") and "pyproject" not in behind


def test_the_window_shows_a_plugin_as_it_describes_itself(with_plugins, tmp_path, monkeypatch):
    pytest.importorskip("PySide6.QtCore")
    from electro_hobby_3d_updater import qt_gui

    monkeypatch.setattr(qt_gui, "ECOSYSTEMS", with_plugins)
    monkeypatch.setattr(qt_gui, "ECOSYSTEMS_BY_KEY", {item.key: item for item in with_plugins})
    bridge = qt_gui.Bridge(tmp_path)
    cards = {card["key"]: card for card in bridge.ecosystems}
    assert (cards["zzdemo"]["accent"], cards["zzdemo"]["stripes"], cards["zzdemo"]["noReleases"]) == ("#112233", ["#ffffff", "#112233"], True)
    assert cards["zzplain"]["stripes"] == [qt_gui.DEFAULT_ACCENT]
    assert bridge.tr("es", "tag_zzdemo") == "Una demo" and bridge.tr("fr", "tag_zzdemo") == "A demo"
    assert bridge.tr("es", "tag_zzplain") == i18n.text("es", "tag_plugin")
    assert bridge.tr("en", "tag_urtc") == i18n.text("en", "tag_urtc")

    opened = []
    monkeypatch.setattr(qt_gui, "installed", lambda _module: True)
    monkeypatch.setattr(qt_gui.subprocess, "Popen", lambda command, **kwargs: opened.append((command, kwargs["env"])))
    bridge.openUpdater("zzplain")
    assert opened[0][0] == module_command("zzplain_updater.main")
    assert opened[0][1]["ZZPLAIN_WORKSPACE"] == str(tmp_path)


def test_it_is_off_until_asked_for(installed, monkeypatch, tmp_path):
    monkeypatch.delenv("ELECTRO_HOBBY_3D_UPDATER_PLUGINS")
    settings = tmp_path / "settings.json"
    monkeypatch.setattr(plugins, "SETTINGS_PATH", settings)
    assert plugins.discover(installed) == []
    settings.write_text('{"plugins": true}', encoding="utf-8")
    assert [item["key"] for item in plugins.discover(installed)] == ["zzdemo", "zzplain"]
