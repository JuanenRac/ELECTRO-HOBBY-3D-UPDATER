# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - tests/test_extras.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The list of extra updaters of the person: empty from the start, off until he turns one on. The ones here are made up."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from electro_hobby_3d_updater import ecosystems as registry
from electro_hobby_3d_updater import extras, i18n, local, plugins
from electro_hobby_3d_updater import main as main_module

COMMIT = "a" * 40


def _file(folder: Path, *entries: object) -> Path:
    file = folder / "extras.json"
    file.write_text(json.dumps({"extras": list(entries)}), encoding="utf-8")
    return file


def _listed(**values: object) -> dict:
    return {"name": "zzdemo-updater", "enabled": True, **values}


def _registry(monkeypatch, entries: list[dict]):
    everything = registry.build_ecosystems(extras.merge([], entries))
    by_key = {item.key: item for item in everything}
    monkeypatch.setattr(main_module, "ECOSYSTEMS", everything)
    monkeypatch.setattr(main_module, "ECOSYSTEMS_BY_KEY", by_key)
    monkeypatch.setattr(main_module, "ECOSYSTEM_KEYS", tuple(by_key))
    monkeypatch.setattr(main_module, "PINNED", tuple(item for item in everything if item.pinned))
    return by_key


def test_there_is_nothing_extra_from_the_start(tmp_path, monkeypatch):
    assert extras.load(tmp_path / "absent.json") == ([], [])
    monkeypatch.delenv("ELECTRO_HOBBY_3D_UPDATER_PLUGINS")
    monkeypatch.setattr(plugins, "SETTINGS_PATH", tmp_path / "absent-settings.json")
    assert plugins.discover() == []
    assert not list(Path(__file__).resolve().parents[1].glob("*extras*.json"))


def test_an_entry_is_off_until_it_says_true(tmp_path):
    for value in (None, False, "true", 1):
        entry = {"name": "zzdemo-updater"} if value is None else _listed(enabled=value)
        entries, problems = extras.load(_file(tmp_path, entry))
        assert problems == [] and extras.merge([], entries) == []


def test_an_entry_that_is_off_hides_the_installed_updater(tmp_path):
    found = [plugins._described("zzdemo", {})]
    entries, _ = extras.load(_file(tmp_path, _listed(enabled=False)))
    assert extras.merge(found, entries) == []


def test_an_entry_that_is_on_goes_before_tools_and_describes_itself(tmp_path, monkeypatch):
    entries, problems = extras.load(_file(tmp_path, _listed(display_name="ZZDEMO", tags={"en": "A demo"}, accent="#112233")))
    by_key = _registry(monkeypatch, entries)
    assert problems == [] and list(by_key) == ["hydra-umc", "urtc", "armor", "eh3d", "zzdemo", "tools"]
    item = by_key["zzdemo"]
    assert (item.module, item.display_name, item.accent, item.extra, item.repository, item.source) == ("zzdemo_updater.main", "ZZDEMO", "#112233", True, None, None)


@pytest.mark.parametrize("entry", (
    {"name": "urtc-updater"},
    {"name": "not a name"},
    {"name": "zzdemo-updater", "source": "folder", "commit": "main", "version": "1.0.0"},
    {"name": "zzdemo-updater", "source": "folder", "commit": COMMIT},
    {"name": "zzdemo-updater", "source": "http://example.invalid/x", "commit": COMMIT, "version": "1.0.0"},
    {"name": "zzdemo-updater", "commit": COMMIT, "version": "1.0.0"},
    "text",
))
def test_a_wrong_entry_is_left_out_and_said(tmp_path, entry):
    entries, problems = extras.load(_file(tmp_path, entry))
    assert entries == [] and len(problems) == 1


def test_a_damaged_file_is_said_and_adds_nothing(tmp_path):
    file = tmp_path / "extras.json"
    for text in ("{not json", "[]"):
        file.write_text(text, encoding="utf-8")
        entries, problems = extras.load(file)
        assert entries == [] and len(problems) == 1


def test_the_file_can_be_another_one(tmp_path, monkeypatch):
    monkeypatch.setenv(extras.ENVIRONMENT, str(_file(tmp_path, _listed())))
    assert [item["key"] for item in extras.load()[0]] == ["zzdemo"]


def test_versions_compare_with_the_list_and_ask_no_source(tmp_path, monkeypatch, capsys):
    entries, _ = extras.load(_file(tmp_path, _listed(source=str(tmp_path), commit=COMMIT, version="2.0.0")))
    _registry(monkeypatch, entries)
    asked = []
    args = main_module.build_parser().parse_args(["versions"])
    assert main_module.show_versions(args, installed=lambda _d: "1.0.0", latest=lambda repository: asked.append(repository) or "0.0.1") == 2
    assert None not in asked
    (line,) = [line for line in capsys.readouterr().out.splitlines() if "BEHIND" in line]
    assert line.startswith("ZZDEMO") and "listed 2.0.0" in line


def test_a_missing_extra_says_what_to_do(tmp_path, monkeypatch, capsys):
    entries, _ = extras.load(_file(tmp_path, _listed(source=str(tmp_path), commit=COMMIT, version="1.0.0")))
    _registry(monkeypatch, entries)
    args = main_module.build_parser().parse_args(["status", "--ecosystem", "zzdemo", "--offline", "--workspace", str(tmp_path)])
    main_module.dispatch(args, runner=lambda command, **_kwargs: subprocess.CompletedProcess(command, 1))
    assert "install-updaters --ecosystem zzdemo" in capsys.readouterr().err


def test_install_updaters_takes_an_extra_from_its_own_folder_at_its_commit(tmp_path, monkeypatch, capsys):
    repository = tmp_path / "repository"
    repository.mkdir()
    entries, _ = extras.load(_file(tmp_path, _listed(source=str(repository), commit=COMMIT, version="1.0.0")))
    _registry(monkeypatch, entries)
    monkeypatch.setattr(local, "has_commit", lambda folder, sha: folder == repository and sha == COMMIT)
    monkeypatch.setattr(main_module, "installed_version", lambda _d: None)
    args = main_module.build_parser().parse_args(["install-updaters", "--ecosystem", "zzdemo", "--dry-run", "--pyproject", str(tmp_path / "absent.toml")])
    monkeypatch.setattr(main_module, "ECOSYSTEMS_BY_KEY", {item.key: item for item in main_module.ECOSYSTEMS})
    assert main_module.install_updaters(args) == 0
    assert f"WOULD zzdemo-updater v1.0.0 from {repository.resolve().as_uri()} at {COMMIT[:12]}" in capsys.readouterr().out


def test_the_window_texts_of_an_extra_exist_in_every_language():
    for key in ("tag_extra", "missing_extra"):
        assert len({i18n.text(code, key) for code, _name in i18n.LANGUAGES}) == len(i18n.LANGUAGES)
