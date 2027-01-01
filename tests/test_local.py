# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - tests/test_local.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Working without GitHub: the local source, the pins read against local repositories, installing the updaters from them and the workspace of EH3D-UPDATER."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from electro_hobby_3d_updater.children import module_command
from electro_hobby_3d_updater import local
from electro_hobby_3d_updater import main as main_module

ENVIRONMENT = (
    "ELECTRO_HOBBY_3D_UPDATER_SOURCE_BASE", "ELECTRO_HOBBY_3D_UPDATER_UPDATE_SOURCE", "ELECTRO_HOBBY_3D_UPDATER_LOCAL_ROOT",
    "EH3D_UPDATER_UPDATE_SOURCE", "EH3D_UPDATER_SOURCE_BASE",
)


@pytest.fixture(autouse=True)
def clean(monkeypatch, tmp_path: Path):
    for name in ENVIRONMENT:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(main_module, "SETTINGS_PATH", tmp_path / "settings.json")
    monkeypatch.setattr(main_module, "EH3D_SETTINGS_PATH", tmp_path / "eh3d-settings.json")
    # the pip of these tests installs nothing: there is no updater to start or to go back to (test_rollback.py does that)
    monkeypatch.setattr(local, "JOURNAL_PATH", tmp_path / "update-journal.json")
    monkeypatch.setattr(local.rollback, "module_start_problem", lambda _module: None)
    monkeypatch.setattr(local, "installed_source", lambda _name: None)


def test_the_source_is_local_unless_github_or_a_mirror_is_chosen():
    assert local.update_source({}) == "local"
    assert local.update_source({"update_source": "github"}) == "github"
    assert local.update_source({"update_source": "somewhere"}) == "local"
    assert local.update_source({"source_base_url": "https://mirror.example.invalid"}) == "github"
    assert local.update_source({"source_base_url": "https://mirror.example.invalid", "update_source": "local"}) == "local"


def _repository(root: Path, name: str, *tags: str) -> str:
    folder = root / name
    folder.mkdir(parents=True)

    def git(*arguments: str) -> str:
        done = subprocess.run(["git", "-C", str(folder), "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", *arguments],
                              capture_output=True, text=True, check=True)
        return done.stdout.strip()

    git("init", "-q")
    (folder / "pyproject.toml").write_text('[project]\nversion = "0.2.0"\n', encoding="utf-8")
    git("add", "pyproject.toml")
    git("commit", "-q", "-m", "one")
    for tag in tags:
        git("tag", tag)
    return git("rev-parse", "HEAD")


def _pyproject(tmp_path: Path, sha: str, version: str = "0.2.0") -> Path:
    path = tmp_path / "pyproject.toml"
    path.write_text(f'dependencies = [\n    "eh3d-updater @ git+https://github.com/JuanenRac/EH3D-UPDATER.git@{sha}",  # v{version}\n]\n', encoding="utf-8")
    return path


needs_git = pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")


@needs_git
def test_the_latest_tag_is_read_from_the_local_repository(tmp_path: Path):
    _repository(tmp_path / "repos", "EH3D-UPDATER", "v0.1.9", "v0.1.10", "notes")
    url = "https://github.com/JuanenRac/EH3D-UPDATER"
    assert local.local_tag(tmp_path / "repos", url) == "0.1.10"
    assert local.local_tag(tmp_path / "elsewhere", url) is None


@needs_git
def test_pins_are_compared_with_the_local_tags_without_asking_github(tmp_path: Path, monkeypatch, capsys):
    sha = _repository(tmp_path / "repos", "EH3D-UPDATER", "v0.3.0")
    monkeypatch.setenv("ELECTRO_HOBBY_3D_UPDATER_LOCAL_ROOT", str(tmp_path / "repos"))
    args = main_module.build_parser().parse_args(["pins", "--pyproject", str(_pyproject(tmp_path, sha))])
    assert main_module.show_pins(args) == 2
    assert "behind the latest tag v0.3.0" in capsys.readouterr().out


class _Runner:
    def __init__(self, returncode: int = 0) -> None:
        self.calls: list[list[str]] = []
        self.returncode = returncode

    def __call__(self, command, **_kwargs):
        self.calls.append(command)
        return subprocess.CompletedProcess(command, self.returncode)


@needs_git
def test_install_updaters_takes_the_local_repository_at_exactly_the_pinned_commit(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(local, "_setuptools_major", lambda: 80)
    sha = _repository(tmp_path / "repos", "EH3D-UPDATER")
    runner = _Runner()
    code = local.install_updaters(_pyproject(tmp_path, sha), tmp_path / "repos", installed=lambda _name: None, runner=runner)
    assert code == 0
    address = (tmp_path / "repos" / "EH3D-UPDATER").resolve().as_uri()
    assert runner.calls == [[*module_command("pip"), "install", "--no-deps", "--force-reinstall", "--no-build-isolation", f"eh3d-updater @ git+{address}@{sha}"]]


@needs_git
def test_a_repository_without_the_pinned_commit_installs_nothing(tmp_path: Path, capsys):
    _repository(tmp_path / "repos", "EH3D-UPDATER")
    runner = _Runner()
    assert local.install_updaters(_pyproject(tmp_path, "0" * 40), tmp_path / "repos", installed=lambda _name: None, runner=runner) == 1
    assert runner.calls == []
    assert "pinned commit" in capsys.readouterr().err


def test_a_newer_installed_updater_is_kept_unless_the_downgrade_is_asked_for(tmp_path: Path, capsys):
    pyproject = _pyproject(tmp_path, "a" * 40)
    runner = _Runner()
    assert local.install_updaters(pyproject, None, installed=lambda _name: "0.9.0", runner=runner) == 0
    assert runner.calls == []
    assert "KEPT" in capsys.readouterr().out
    assert local.install_updaters(pyproject, None, installed=lambda _name: "0.9.0", runner=runner, allow_downgrade=True) == 0
    assert runner.calls[0][-1] == f"eh3d-updater @ git+https://github.com/JuanenRac/EH3D-UPDATER.git@{'a' * 40}"


def test_an_abbreviated_pin_and_a_failing_pip_are_failures(tmp_path: Path):
    assert local.install_updaters(_pyproject(tmp_path, "abcdef1"), None, installed=lambda _name: None, runner=_Runner()) == 1
    assert local.install_updaters(_pyproject(tmp_path, "b" * 40), None, installed=lambda _name: None, runner=_Runner(1)) == 1


def test_a_dry_run_runs_nothing(tmp_path: Path, capsys):
    runner = _Runner()
    assert local.install_updaters(_pyproject(tmp_path, "c" * 40), None, installed=lambda _name: None, runner=runner, dry_run=True) == 0
    assert runner.calls == []
    assert "WOULD eh3d-updater" in capsys.readouterr().out


@pytest.mark.parametrize("installed, settings, forced", [
    ("0.1.3", {}, False),
    ("0.2.0", {"update_source": "packages"}, False),
    ("0.1.3", {"update_source": "github"}, True),
    ("0.1.3", {"source_base_url": "https://mirror.example.invalid"}, True),
    ("0.1.2", {}, True),
    (None, {}, True),
])
def test_the_workspace_is_not_forced_on_an_eh3d_updater_that_installs_releases(monkeypatch, installed, settings, forced):
    main_module.EH3D_SETTINGS_PATH.write_text(json.dumps(settings), encoding="utf-8")
    monkeypatch.setattr(main_module, "installed_version", lambda _name: installed)
    default = ["--workspace", str(main_module.default_workspace_root())]
    assert main_module.workspace_arguments("eh3d", None) == (default if forced else [])
    assert main_module.workspace_arguments("urtc", None) == default
    assert main_module.workspace_arguments("eh3d", "/chosen") == ["--workspace", os.path.abspath("/chosen")]
