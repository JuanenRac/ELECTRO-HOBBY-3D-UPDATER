# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - tests/test_current_folder.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""A module put in the current folder is never run in place of an updater. The children are real processes of this Python."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from electro_hobby_3d_updater import main as main_module
from electro_hobby_3d_updater.children import module_command, neutral_folder

#: This Python's own way (-P from 3.11) and the one for 3.10, which works on every version.
VERSIONS = [tuple(sys.version_info), (3, 10)]


def _environment() -> dict[str, str]:
    return {key: value for key, value in os.environ.items() if key not in ("PYTHONPATH", "PYTHONSAFEPATH")}


@pytest.mark.parametrize("version", VERSIONS)
@pytest.mark.parametrize("planted", ["planted_updater", "runpy"])
def test_a_module_in_the_current_folder_is_not_run(tmp_path: Path, version, planted):
    (tmp_path / f"{planted}.py").write_text("open('ran.txt', 'w').close()\n", encoding="utf-8")
    subprocess.run(module_command("planted_updater", version=version), cwd=tmp_path, env=_environment(), capture_output=True, timeout=60, check=False)
    assert not (tmp_path / "ran.txt").exists()


@pytest.mark.parametrize("version", VERSIONS)
def test_an_installed_module_still_runs_with_its_arguments(tmp_path: Path, version):
    done = subprocess.run([*module_command("json.tool", version=version), "--help"], cwd=tmp_path, env=_environment(), capture_output=True, text=True, timeout=60, check=False)
    assert done.returncode == 0, done.stderr
    assert "json" in done.stdout.lower()


@pytest.mark.parametrize("arguments", [["status", "--ecosystem", "urtc"], ["status", "--ecosystem", "all"], ["update", "--ecosystem", "urtc", "URTC-FLASHER"]])
def test_every_updater_is_run_from_the_neutral_folder_with_an_absolute_workspace(arguments, monkeypatch, tmp_path: Path):
    monkeypatch.chdir(tmp_path)
    seen = []

    def runner(command, **kwargs):
        seen.append((command, kwargs))
        return subprocess.CompletedProcess(command, 0, "", "")

    args = main_module.build_parser().parse_args([*arguments, "--workspace", "projects"])
    assert main_module.dispatch(args, runner=runner) == 0
    assert seen
    for command, kwargs in seen:
        assert kwargs["cwd"] == neutral_folder()
        if "electro_hobby_3d_updater.tools_ecosystem" in command:   # these programs are not in the folder of the source checkouts
            assert "--workspace" not in command
            continue
        assert command[command.index("--workspace") + 1] == str(tmp_path / "projects")


@pytest.mark.skipif(os.name != "nt", reason="a root with no drive is a Windows path")
def test_a_workspace_with_a_root_and_no_drive_takes_the_drive_of_the_current_folder(monkeypatch, tmp_path: Path):
    monkeypatch.chdir(tmp_path)
    chosen = main_module.workspace_arguments("urtc", "\\projects")[1]
    assert chosen == tmp_path.drive + "\\projects"
