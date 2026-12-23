# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - tests/test_eh3d_commands.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The commands that only EH3D-UPDATER has: what is handed over to it, and what is refused before anything runs."""
from __future__ import annotations

import os

import pytest

from electro_hobby_3d_updater import main
from electro_hobby_3d_updater.children import module_command

BASE = [*module_command("eh3d_updater.main"), "--cli"]


@pytest.fixture(autouse=True)
def git_checkouts(monkeypatch):
    monkeypatch.setattr(main.local, "eh3d_uses_releases", lambda *_: False)


def _run(words: list[str], code: int = 0):
    calls = []

    class Result:
        returncode = code

    def runner(command, **_kwargs):
        calls.append(command)
        return Result()

    answer = main.dispatch(main.build_parser().parse_args(words), runner=runner)
    return answer, calls


def _handed_over(words: list[str]) -> list[str]:
    code, calls = _run(words)
    assert code == 0 and len(calls) == 1 and calls[0][: len(BASE)] == BASE
    return calls[0][len(BASE):]


@pytest.mark.parametrize("words, expected", [
    (["check", "--ecosystem", "eh3d"], ["check"]),
    (["check", "--ecosystem", "eh3d", "--notify", "--quiet", "--profile", "bench"], ["check", "--notify", "--quiet", "--profile=bench"]),
    (["restore-backup", "--ecosystem", "eh3d", "EH3D-SERVER", "--list"], ["restore-backup", "EH3D-SERVER", "--list"]),
    (["restore-backup", "--ecosystem", "eh3d", "EH3D-SERVER", "--backup", "EH3D-SERVER.backup-1"], ["restore-backup", "EH3D-SERVER", "--backup=EH3D-SERVER.backup-1"]),
    (["clean-backups", "--ecosystem", "eh3d", "--keep", "2", "--dry-run"], ["clean-backups", "--dry-run", "--keep=2"]),
])
def test_a_command_of_the_checkouts_is_handed_over_with_the_workspace(words, expected, tmp_path):
    assert _handed_over([*words, "--workspace", str(tmp_path)]) == [*expected, "--workspace", str(tmp_path)]
    assert _handed_over(words) == [*expected, "--workspace", str(main.default_workspace_root())]


def test_releases_keep_their_own_folder(monkeypatch):
    monkeypatch.setattr(main.local, "eh3d_uses_releases", lambda *_: True)
    assert _handed_over(["check", "--ecosystem", "eh3d"]) == ["check"]


@pytest.mark.parametrize("words, expected", [
    (["signature", "--ecosystem", "eh3d"], ["signature"]),
    (["signature", "--ecosystem", "eh3d", "--set", "require"], ["signature", "--set=require"]),
    (["source", "--ecosystem", "eh3d", "--set", "releases"], ["source", "--set=releases"]),
    (["source", "--ecosystem", "eh3d", "--packages-root", "", "--install-dir", ""], ["source", "--packages-root=", "--install-dir="]),
])
def test_the_settings_commands_take_no_workspace(words, expected):
    assert _handed_over(words) == expected


def test_a_relative_folder_is_made_absolute(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    words = _handed_over(["source", "--ecosystem", "eh3d", "--packages-root", "repos", "--install-dir", "apps"])
    assert words == ["source", f"--packages-root={os.path.abspath('repos')}", f"--install-dir={os.path.abspath('apps')}"]


def test_the_exit_code_of_the_updater_is_the_answer():
    assert _run(["check", "--ecosystem", "eh3d"], code=10)[0] == 10


@pytest.mark.parametrize("name", ["--backup=x", "a b", "../up", ".hidden"])
def test_a_name_that_is_not_a_project_runs_nothing(name, capsys):
    code, calls = _run(["restore-backup", "--ecosystem", "eh3d", "--", name])
    assert code == main.EXIT_USAGE and calls == [] and "nothing was run" in capsys.readouterr().err


@pytest.mark.parametrize("words", [
    ["check"], ["check", "--ecosystem", "urtc"], ["signature", "--ecosystem", "all"], ["source", "--ecosystem", "eh3d", "--set", "web"],
    ["signature", "--ecosystem", "eh3d", "--set", "off"],
])
def test_only_eh3d_has_these_commands_and_their_choices(words):
    with pytest.raises(SystemExit):
        main.build_parser().parse_args(words)
