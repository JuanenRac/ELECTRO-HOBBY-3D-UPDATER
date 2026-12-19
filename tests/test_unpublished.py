# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - tests/test_unpublished.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The ecosystems that have no updater yet: shown as having no published versions, without an error, a process, or a request to any source."""
from __future__ import annotations

import json
import socket
import subprocess
import urllib.request

import pytest

from electro_hobby_3d_updater import i18n, unpublished
from electro_hobby_3d_updater.ecosystems import ECOSYSTEMS, PINNED, WITH_UPDATER
from electro_hobby_3d_updater.main import build_parser, dispatch, show_versions

NEW = ("synwave", "nexuswave")


def _repository(workspace, name, manifest, content='{"version": "0.0.1"}'):
    folder = workspace / name
    folder.mkdir()
    (folder / manifest).write_text(content, encoding="utf-8")


@pytest.fixture
def no_outside_world(monkeypatch):
    """Any process or connection fails the test."""
    def refuse(*_args, **_kwargs):
        raise AssertionError("nothing may be started or asked for an ecosystem without an updater")

    monkeypatch.setattr(subprocess, "Popen", refuse)
    monkeypatch.setattr(urllib.request, "urlopen", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)


def _runner(calls):
    class _Result:
        returncode = 0
        stdout = ""
        stderr = ""

    def run(command, **_kwargs):
        calls.append(command[2])
        return _Result()

    return run


def test_the_ecosystems_are_in_the_same_order_everywhere_and_two_have_no_updater():
    assert [e.display_name for e in ECOSYSTEMS] == ["HYDRA-UMC", "URTC", "A.R.M.O.R.", "EH3D", "SYNWAVE", "NEXUSWAVE", "TOOLS"]
    assert [e.key for e in WITH_UPDATER] == ["hydra-umc", "urtc", "armor", "eh3d", "tools"]
    assert [e.key for e in PINNED] == ["hydra-umc", "urtc", "armor", "eh3d"]
    assert [e.key for e in ECOSYSTEMS if e.built_in] == ["tools"]
    for ecosystem in ECOSYSTEMS:
        assert ecosystem.pinned == (ecosystem.repository is not None)
    for ecosystem in ECOSYSTEMS[:-1]:
        assert ecosystem.manifest_file == f"{ecosystem.key}.project.json"


@pytest.mark.parametrize("key", NEW)
def test_status_lists_the_repositories_as_having_no_published_versions(key, tmp_path, capsys, no_outside_world):
    _repository(tmp_path, f"{key.upper()}-SERVER", f"{key}.project.json")
    _repository(tmp_path, f"{key.upper()}-CORE", f"{key}.project.json", json.dumps({"version": "0.0.2"}))
    _repository(tmp_path, "OTHER", "urtc.project.json")
    calls = []
    args = build_parser().parse_args(["status", "--ecosystem", key, "--workspace", str(tmp_path)])

    assert dispatch(args, runner=_runner(calls)) == 0
    out = capsys.readouterr().out
    assert calls == []
    assert "no published versions yet" in out and f"{tmp_path}: 2" in out and "OTHER" not in out
    assert out.index(f"{key.upper()}-CORE") < out.index(f"{key.upper()}-SERVER")
    assert "0.0.2" in out and "0.0.1" in out


def test_a_workspace_without_them_and_a_damaged_manifest_are_not_errors(tmp_path, capsys, no_outside_world):
    args = build_parser().parse_args(["status", "--ecosystem", "synwave", "--workspace", str(tmp_path / "missing")])
    assert dispatch(args, runner=_runner([])) == 0
    assert ": 0" in capsys.readouterr().out
    for number, content in enumerate(("{", "[]", '{"version": 3}', "{}")):
        _repository(tmp_path, f"SYNWAVE-{number}", "synwave.project.json", content)
    assert [version for _name, version in unpublished.repositories(tmp_path, "synwave.project.json")] == ["?"] * 4


def test_status_all_runs_only_the_updaters_and_keeps_the_order(tmp_path, capsys, no_outside_world):
    _repository(tmp_path, "NEXUSWAVE-CORE", "nexuswave.project.json")
    calls = []
    args = build_parser().parse_args(["status", "--ecosystem", "all", "--workspace", str(tmp_path)])

    assert dispatch(args, runner=_runner(calls)) == 0
    captured = capsys.readouterr()
    assert sorted(calls) == ["armor_updater.main", "eh3d_updater.main", "electro_hobby_3d_updater.tools_ecosystem", "hydra_umc_updater.main", "urtc_updater.main"]
    heads = [line.strip("= ") for line in captured.err.splitlines() if line.startswith("===")]
    assert heads == [e.display_name for e in ECOSYSTEMS]
    assert "NEXUSWAVE-CORE" in captured.out and "FAILED" not in captured.err


@pytest.mark.parametrize("key", NEW)
@pytest.mark.parametrize("action", ("install", "update"))
def test_install_and_update_are_refused_and_nothing_runs(key, action, capsys, no_outside_world):
    calls = []
    for extra in ([], ["--preview"]):
        args = build_parser().parse_args([action, "--ecosystem", key, "P", "--workspace", "/ws", *extra])
        assert dispatch(args, runner=_runner(calls)) == 64
    assert calls == []
    assert "no published versions yet" in capsys.readouterr().err


def test_versions_says_it_without_asking_the_source(capsys):
    asked = []
    args = build_parser().parse_args(["versions"])

    assert show_versions(args, installed=lambda _d: "1.0.0", latest=lambda repository: asked.append(repository) or "1.0.0") == 0
    lines = capsys.readouterr().out.splitlines()
    assert asked == [e.repository for e in PINNED]
    assert [line.split()[0] for line in lines] == [e.display_name for e in ECOSYSTEMS]
    assert all("no published versions yet" in line for line in lines[4:6])
    assert "part of this tool" in lines[6]


def test_install_updaters_takes_only_the_ecosystems_that_have_one():
    with pytest.raises(SystemExit):
        build_parser().parse_args(["install-updaters", "--ecosystem", "synwave"])


def test_the_window_has_its_texts_and_lists_without_starting_anything(tmp_path, monkeypatch):
    for key in ("unpublished", "repositories", "tag_synwave", "tag_nexuswave", "tag_tools", "get_latest", "confirm_tools"):
        assert key in i18n.keys()
    qtcore = pytest.importorskip("PySide6.QtCore")
    from electro_hobby_3d_updater.qt_gui import Bridge

    app = qtcore.QCoreApplication.instance() or qtcore.QCoreApplication([])
    _repository(tmp_path, "SYNWAVE-CORE", "synwave.project.json")
    bridge = Bridge(tmp_path)
    monkeypatch.setattr(subprocess, "run", lambda *_a, **_k: pytest.fail("no process for an ecosystem without an updater"))
    monkeypatch.setattr(subprocess, "Popen", lambda *_a, **_k: pytest.fail("no process for an ecosystem without an updater"))
    cards = bridge.ecosystems
    assert [card["name"] for card in cards] == [e.display_name for e in ECOSYSTEMS]
    assert [card["available"] for card in cards[4:]] == [False, False, True]
    assert [card["builtIn"] for card in cards] == [False] * 6 + [True]
    assert [len(card["stripes"]) for card in cards] == [1, 1, 1, 1, 4, 3, 1]
    bridge.openUpdater("nexuswave")
    bridge._check(["synwave"], False)
    app.processEvents()
    assert "No published versions yet" in bridge.log and "SYNWAVE-CORE  0.0.1" in bridge.log and "Repositories found: 1" in bridge.log
