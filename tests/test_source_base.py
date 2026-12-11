# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - tests/test_source_base.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Where `versions` reads the version of each updater: the local repositories by default, GitHub when it is chosen, or a mirror given in the settings file or the environment."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from electro_hobby_3d_updater import main as main_module


@pytest.fixture
def no_source(monkeypatch, tmp_path: Path) -> Path:
    for name in ("ELECTRO_HOBBY_3D_UPDATER_SOURCE_BASE", "ELECTRO_HOBBY_3D_UPDATER_UPDATE_SOURCE", "ELECTRO_HOBBY_3D_UPDATER_LOCAL_ROOT"):
        monkeypatch.delenv(name, raising=False)
    path = tmp_path / "settings.json"
    monkeypatch.setattr(main_module, "SETTINGS_PATH", path)
    return path


def test_the_local_repositories_are_the_default(no_source: Path):
    here = str(main_module.default_workspace_root())
    assert main_module.source_base() == here
    no_source.write_text("not json", encoding="utf-8")
    assert main_module.source_base() == here


def test_github_is_used_only_when_it_is_chosen(no_source: Path, monkeypatch):
    no_source.write_text(json.dumps({"update_source": "github"}), encoding="utf-8")
    assert main_module.source_base() == main_module.DEFAULT_SOURCE_BASE
    monkeypatch.setenv("ELECTRO_HOBBY_3D_UPDATER_UPDATE_SOURCE", "local")
    assert main_module.source_base() == str(main_module.default_workspace_root())


def test_the_settings_file_and_the_environment_choose_a_mirror(no_source: Path, monkeypatch, tmp_path: Path):
    no_source.write_text(json.dumps({"source_base_url": "https://mirror.example.invalid/raw/"}), encoding="utf-8")
    assert main_module.source_base() == "https://mirror.example.invalid/raw"
    monkeypatch.setenv("ELECTRO_HOBBY_3D_UPDATER_SOURCE_BASE", str(tmp_path))
    assert main_module.source_base() == str(tmp_path)


@pytest.mark.parametrize("value", ["http://plain.example.invalid", "ftp://x", "https://", "/no/such/folder/here", 7])
def test_a_value_that_is_neither_https_nor_a_folder_is_not_used(no_source: Path, value):
    no_source.write_text(json.dumps({"source_base_url": value, "update_source": "github"}), encoding="utf-8")
    assert main_module.source_base() == main_module.DEFAULT_SOURCE_BASE


def test_the_version_is_read_from_a_folder_mirror(no_source: Path, monkeypatch, tmp_path: Path):
    mirror = tmp_path / "mirror"
    (mirror / "EH3D-UPDATER").mkdir(parents=True)
    (mirror / "EH3D-UPDATER" / "pyproject.toml").write_text('[project]\nname = "eh3d-updater"\nversion = "9.8.7"\n', encoding="utf-8")
    monkeypatch.setenv("ELECTRO_HOBBY_3D_UPDATER_SOURCE_BASE", str(mirror))

    def urlopen(*_args, **_kwargs):
        raise AssertionError("GitHub is not asked when a mirror is set")

    monkeypatch.setattr(main_module.urllib.request, "urlopen", urlopen)
    assert main_module.latest_version_on_github("EH3D-UPDATER") == "9.8.7"
    assert main_module.latest_version_on_github("URTC-UPDATER") is None


def test_an_https_mirror_is_asked_for_the_file_of_main(no_source: Path, monkeypatch):
    monkeypatch.setenv("ELECTRO_HOBBY_3D_UPDATER_SOURCE_BASE", "https://mirror.example.invalid/raw")
    asked: list[str] = []

    class Answer:
        def __enter__(self):
            return self

        def __exit__(self, *_exc):
            return False

        def read(self, _limit):
            return b'version = "1.2.3"\n'

    def urlopen(request, timeout):
        asked.append(request.full_url)
        return Answer()

    monkeypatch.setattr(main_module.urllib.request, "urlopen", urlopen)
    assert main_module.latest_version_on_github("ARMOR-UPDATER") == "1.2.3"
    assert asked == ["https://mirror.example.invalid/raw/ARMOR-UPDATER/main/pyproject.toml"]
