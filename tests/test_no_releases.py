# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - tests/test_no_releases.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The ecosystems that have an updater but no published release yet: their updater is run like any other, and it is said before it answers that nothing is installed by default."""
from __future__ import annotations

from pathlib import Path

import pytest

from electro_hobby_3d_updater import i18n, pins
from electro_hobby_3d_updater.children import module_command
from electro_hobby_3d_updater.ecosystems import ECOSYSTEMS, ECOSYSTEMS_BY_KEY, PINNED
from electro_hobby_3d_updater.main import build_parser, dispatch, show_versions

NEW = ("synwave", "nexuswave")
NOTE = "no published releases yet; on its default channel its updater installs nothing"


def _runner(calls):
    class _Result:
        returncode = 0
        stdout = ""
        stderr = ""

    def run(command, **_kwargs):
        calls.append(command)
        return _Result()

    return run


def test_the_ecosystems_are_in_the_same_order_everywhere_and_two_have_no_releases():
    assert [e.display_name for e in ECOSYSTEMS] == ["HYDRA-UMC", "URTC", "A.R.M.O.R.", "EH3D", "SYNWAVE", "NEXUSWAVE", "TOOLS"]
    assert [e.key for e in PINNED] == ["hydra-umc", "urtc", "armor", "eh3d", "synwave", "nexuswave"]
    assert [e.key for e in ECOSYSTEMS if e.built_in] == ["tools"]
    assert [e.key for e in ECOSYSTEMS if e.no_releases] == list(NEW)
    for ecosystem in ECOSYSTEMS:
        assert ecosystem.pinned == (ecosystem.repository is not None)
    for ecosystem in ECOSYSTEMS[:-1]:
        assert ecosystem.manifest_file == f"{ecosystem.key}.project.json"
    for key in NEW:
        ecosystem = ECOSYSTEMS_BY_KEY[key]
        assert (ecosystem.module, ecosystem.distribution, ecosystem.repository) == (f"{key}_updater.main", f"{key}-updater", f"{key.upper()}-UPDATER")


def test_both_new_updaters_are_pinned_to_a_whole_commit():
    text = (Path(__file__).resolve().parents[1] / "pyproject.toml").read_text(encoding="utf-8")
    found = {pin.name: pin for pin in pins.read_pins(text)}
    assert [found[f"{key}-updater"].full for key in NEW] == [True, True]


@pytest.mark.parametrize("key", NEW)
def test_status_says_there_is_no_release_and_runs_the_updater(key, tmp_path, capsys):
    calls = []
    args = build_parser().parse_args(["status", "--ecosystem", key, "--offline", "--workspace", str(tmp_path)])

    assert dispatch(args, runner=_runner(calls)) == 0
    assert NOTE in capsys.readouterr().err
    assert calls[0] == [*module_command(f"{key}_updater.main"), "--cli", "status", "--offline", "--workspace", str(tmp_path)]


def test_status_all_says_it_only_for_those_two(tmp_path, capsys):
    args = build_parser().parse_args(["status", "--ecosystem", "all", "--workspace", str(tmp_path)])
    assert dispatch(args, runner=_runner([])) == 0
    noted = [line.split(":")[0] for line in capsys.readouterr().err.splitlines() if NOTE in line]
    assert noted == ["SYNWAVE", "NEXUSWAVE"]


@pytest.mark.parametrize("key", NEW)
@pytest.mark.parametrize("action", ("install", "update"))
def test_install_and_update_say_it_and_are_handed_over(key, action, capsys):
    calls = []
    args = build_parser().parse_args([action, "--ecosystem", key, "P", "--workspace", "/ws"])
    assert dispatch(args, runner=_runner(calls)) == 0
    assert NOTE in capsys.readouterr().err
    assert calls[0][:len(module_command("x")) + 2] == [*module_command(f"{key}_updater.main"), "--cli", action]

    calls.clear()
    args = build_parser().parse_args([action, "--ecosystem", key, "P", "--preview", "--workspace", "/ws"])
    assert dispatch(args, runner=_runner(calls)) == 64 and calls == []


def test_versions_says_which_ecosystems_have_no_release(capsys):
    args = build_parser().parse_args(["versions"])

    assert show_versions(args, installed=lambda _d: "1.0.0", latest=lambda _r: "1.0.0") == 0
    lines = capsys.readouterr().out.splitlines()
    assert [line.split()[0] for line in lines] == [e.display_name for e in ECOSYSTEMS]
    assert ["no published releases yet" in line for line in lines] == [False] * 4 + [True] * 2 + [False]
    assert "part of this tool" in lines[6]


def test_the_window_marks_them_and_starts_the_check_of_their_updater(tmp_path, monkeypatch):
    for key in ("unpublished", "tag_synwave", "tag_nexuswave", "tag_tools", "get_latest", "confirm_tools"):
        assert key in i18n.keys()
    qtcore = pytest.importorskip("PySide6.QtCore")
    from electro_hobby_3d_updater import qt_gui

    app = qtcore.QCoreApplication.instance() or qtcore.QCoreApplication([])
    bridge = qt_gui.Bridge(tmp_path)
    cards = bridge.ecosystems
    assert [card["name"] for card in cards] == [e.display_name for e in ECOSYSTEMS]
    assert [card["noReleases"] for card in cards] == [False] * 4 + [True] * 2 + [False]
    assert [card["builtIn"] for card in cards] == [False] * 6 + [True]
    assert [len(card["stripes"]) for card in cards] == [1, 1, 1, 1, 4, 3, 1]

    ran = []

    class _Done:
        returncode = 0
        stdout = "table\n"
        stderr = ""

    monkeypatch.setattr(qt_gui, "installed", lambda _module: True)
    monkeypatch.setattr(qt_gui.subprocess, "run", lambda command, **_kwargs: ran.append(command) or _Done())
    bridge._check(["synwave"], True)
    app.processEvents()
    assert ran[0][:len(module_command("x")) + 3] == [*module_command("synwave_updater.main"), "--cli", "status", "--offline"]
    assert "No published releases yet" in bridge.log and "table" in bridge.log
