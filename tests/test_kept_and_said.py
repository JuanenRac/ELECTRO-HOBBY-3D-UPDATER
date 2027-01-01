# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - tests/test_kept_and_said.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Where the updaters come from, what is remembered of a cut installation, what of the TOOLS programs can be put back or removed, the space on the disk,
the log of what was done and the questions asked of GitHub. No network, no real installation, nothing written outside the folder of each test."""
from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import sys
import urllib.error
from collections import namedtuple
from email.message import Message
from pathlib import Path

import pytest

from electro_hobby_3d_updater import local, rollback
from electro_hobby_3d_updater import main as main_module
from electro_hobby_3d_updater import tools_ecosystem as tools

MONITOR, ANDROID = tools.PROJECTS[0], tools.PROJECTS[1]
OLD, NEW = "a" * 40, "b" * 40


@pytest.fixture(autouse=True)
def clean(monkeypatch, tmp_path: Path):
    for name in ("SOURCE_BASE", "UPDATE_SOURCE", "LOCAL_ROOT"):
        monkeypatch.delenv(f"ELECTRO_HOBBY_3D_UPDATER_{name}", raising=False)
    monkeypatch.setattr(main_module, "SETTINGS_PATH", tmp_path / "settings.json")
    monkeypatch.setattr(main_module, "EH3D_SETTINGS_PATH", tmp_path / "eh3d-settings.json")
    monkeypatch.setattr(tools, "SETTINGS_PATH", tmp_path / "settings.json")
    monkeypatch.setattr(local, "JOURNAL_PATH", tmp_path / "journal.json")


# --- where the updaters come from --------------------------------------------------------------------------------------------------------------------------------------
def test_a_mirror_that_is_a_folder_of_this_computer_is_a_local_source(tmp_path: Path):
    mirror = tmp_path / "mirror"
    mirror.mkdir()
    settings = {"source_base_url": str(mirror)}
    assert local.update_source(settings) == "local"
    assert local.local_root(settings, tmp_path / "elsewhere") == mirror
    assert local.local_root({**settings, "local_root": str(tmp_path / "chosen")}, tmp_path) == tmp_path / "chosen"


def test_a_source_said_to_be_local_does_not_use_a_mirror_on_the_network(tmp_path: Path):
    settings = {"source_base_url": "https://mirror.example.invalid", "update_source": "local"}
    main_module.SETTINGS_PATH.write_text(json.dumps(settings), encoding="utf-8")
    assert main_module.source_base() != settings["source_base_url"]
    main_module.SETTINGS_PATH.write_text(json.dumps({**settings, "update_source": "github"}), encoding="utf-8")
    assert main_module.source_base() == settings["source_base_url"]


def test_a_local_repository_is_installed_with_the_build_tools_that_are_here(monkeypatch):
    pin = local.read_pins((Path(__file__).resolve().parents[1] / "pyproject.toml").read_text(encoding="utf-8"))[0]
    monkeypatch.setattr(local, "_setuptools_major", lambda: 80)
    assert "--no-build-isolation" in local.install_command(pin, "file:///r")
    assert "--no-build-isolation" not in local.install_command(pin, "https://github.com/JuanenRac/x.git")
    monkeypatch.setattr(local, "_setuptools_major", lambda: 0)
    assert "--no-build-isolation" not in local.install_command(pin, "file:///r")


# --- the record of an installation that did not finish ----------------------------------------------------------------------------------------------------------------
def test_each_updater_has_its_own_record_and_all_of_them_are_put_right(capsys):
    calls = []

    def pip(command, **_kwargs):
        calls.append(command[-1])
        return type("Result", (), {"returncode": 0})()

    seen: dict[str, int] = {}

    def check(module):
        seen[module] = seen.get(module, 0) + 1
        return "it cannot be imported" if seen[module] == 1 else None

    for name in ("eh3d-updater", "urtc-updater"):
        rollback.write_json(local.journal_of(name), {"name": name, "previous": f"{name} @ git+https://h/{name}@{OLD}"})
    local.recover_updater(runner=pip, check=check)
    assert sorted(call.split(" @ ")[0] for call in calls) == ["eh3d-updater", "urtc-updater"]
    assert not list(local.JOURNAL_PATH.parent.glob("journal*.json"))


def test_the_record_of_the_last_one_that_worked_is_not_written_over(tmp_path: Path):
    good = f"eh3d-updater @ git+https://h/r@{OLD}"
    rollback.write_json(local.journal_of("eh3d-updater"), {"name": "eh3d-updater", "previous": good})
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(f'dependencies = [\n    "eh3d-updater @ git+https://h/r@{NEW}",  # v0.2.0\n]\n', encoding="utf-8")

    calls = []

    def cut(command, **_kwargs):
        calls.append(command[-1])
        if len(calls) == 1:   # putting the good one back fails, as with no network
            return type("Result", (), {"returncode": 1})()
        raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        local.install_updaters(pyproject, None, installed=lambda _n: "0.1.0", runner=cut, check=lambda _m: "broken", current=lambda _n: f"eh3d-updater @ git+https://h/r@{NEW}")
    assert calls[0] == good
    assert json.loads(local.journal_of("eh3d-updater").read_text(encoding="utf-8"))["previous"] == good


# --- putting back and removing what is kept ---------------------------------------------------------------------------------------------------------------------------
def _monitor(folder: Path, version: str) -> None:
    path = folder / "src" / "github_actions_monitor" / "tool_version.py"
    path.parent.mkdir(parents=True)
    path.write_text(f'TOOL_VERSION = "{version}"\n', encoding="utf-8")


def _tools_root(tmp_path: Path) -> Path:
    root = tmp_path / "tools"
    _monitor(root / MONITOR, "2.2.4")
    for version in ("2.2.2", "2.2.3"):
        _monitor(root / ".previous" / f"{MONITOR}-{version}-1", version)
    return root


def _starts(_folder, _version, _root):
    return None


def test_a_kept_version_of_the_monitor_is_put_back_and_the_one_in_use_is_kept(tmp_path: Path, capsys):
    root = _tools_root(tmp_path)
    assert tools.restore_backup(MONITOR, root, only_list=True) == 0
    assert capsys.readouterr().out.split() == [f"{MONITOR}-2.2.3-1", f"{MONITOR}-2.2.2-1"]
    assert tools.restore_backup(MONITOR, root, check=_starts) == 0
    assert tools.monitor_version(root / MONITOR) == "2.2.3"
    assert tools.monitor_version(root / ".previous" / f"{MONITOR}-2.2.4-1") == "2.2.4"
    assert "restore-backup" in (root / tools.LOG_NAME).read_text(encoding="utf-8")


def test_a_named_copy_that_does_not_start_changes_nothing(tmp_path: Path, capsys):
    root = _tools_root(tmp_path)
    assert tools.restore_backup(MONITOR, root, name=f"{MONITOR}-2.2.2-1", check=lambda *_: "no module") == 1
    assert tools.monitor_version(root / MONITOR) == "2.2.4" and (root / ".previous" / f"{MONITOR}-2.2.2-1").is_dir()
    assert tools.restore_backup(MONITOR, root, name="nothing-of-that-name", check=_starts) == 1


def test_only_the_kept_versions_beyond_the_ones_asked_for_are_removed(tmp_path: Path, capsys):
    root = _tools_root(tmp_path)
    assert tools.clean_backups(root, keep=1, dry_run=True) == 0
    assert "would remove .previous" in capsys.readouterr().out and (root / ".previous" / f"{MONITOR}-2.2.2-1").is_dir()
    assert tools.clean_backups(root, keep=1) == 0
    assert sorted(path.name for path in (root / ".previous").iterdir()) == [f"{MONITOR}-2.2.3-1"]
    assert tools.monitor_version(root / MONITOR) == "2.2.4"
    assert tools.clean_backups(root, keep=-1) == 64


def test_the_commands_reach_the_tools_programs(tmp_path: Path, capsys):
    root = _tools_root(tmp_path)
    for arguments in (["restore-backup", "--ecosystem", "tools", MONITOR, "--list"], ["clean-backups", "--ecosystem", "tools", "--keep", "1", "--dry-run"]):
        seen = []

        def runner(command, **_kwargs):
            seen.append(command)
            return type("Result", (), {"returncode": 0})()

        args = main_module.build_parser().parse_args([*arguments, "--workspace", str(root)])
        assert main_module.dispatch(args, runner=runner) == 0
        words = seen[0][seen[0].index("--cli") + 1:]
        assert words[0] == arguments[0] and str(root) in " ".join(words)
        assert tools.main(words) == 0
    assert f"{MONITOR}-2.2.3-1" in capsys.readouterr().out


def test_status_of_all_does_not_take_the_folder_of_the_checkouts_for_the_tools(tmp_path: Path):
    def words(*arguments):
        seen = []

        def runner(command, **_kwargs):
            seen.append(command)
            return type("Result", (), {"returncode": 0})()

        main_module.dispatch(main_module.build_parser().parse_args(["status", *arguments]), runner=runner)
        return next(command for command in seen if "electro_hobby_3d_updater.tools_ecosystem" in command)

    assert "--workspace" not in words("--ecosystem", "all", "--workspace", str(tmp_path))
    assert str(tmp_path / "t") in words("--ecosystem", "all", "--workspace", str(tmp_path), "--tools-folder", str(tmp_path / "t"))
    assert str(tmp_path) in words("--ecosystem", "tools", "--workspace", str(tmp_path))


# --- space on the disk and the log -------------------------------------------------------------------------------------------------------------------------------------
def test_a_full_disk_is_said_before_anything_is_touched(tmp_path: Path, monkeypatch):
    usage = namedtuple("usage", "total used free")
    monkeypatch.setattr(shutil, "disk_usage", lambda _path: usage(100, 100, 0))
    with pytest.raises(tools.ToolsError, match="not enough space"):
        tools.need_space(tmp_path, 1)
    root = _tools_root(tmp_path)
    before = sorted(path.relative_to(root).as_posix() for path in root.rglob("*"))
    with pytest.raises(tools.ToolsError, match="not enough space"):
        tools._update_monitor(MONITOR, None, root / MONITOR, root, tmp_path, have="2.2.4", yes=True, runner=lambda *_a, **_k: pytest.fail("ran"), check=_starts)
    assert sorted(path.relative_to(root).as_posix() for path in root.rglob("*")) == before


def test_the_log_is_bounded_and_says_no_path(tmp_path: Path):
    (tmp_path / tools.LOG_NAME).write_text("x" * (tools.MAX_LOG_BYTES + 1), encoding="utf-8")
    tools.note(tmp_path, MONITOR, "update", "1", "2", False)
    text = (tmp_path / tools.LOG_NAME).read_text(encoding="utf-8")
    assert text.endswith(f"update {MONITOR} 1 -> 2 FAILED\n") and str(tmp_path) not in text
    assert (tmp_path / (tools.LOG_NAME + ".1")).is_file()


# --- the questions asked of GitHub ---------------------------------------------------------------------------------------------------------------------------------------
class _Reply(io.BytesIO):
    def __init__(self, data: bytes, etag: str) -> None:
        super().__init__(data)
        self.headers = {"ETag": etag}


def _headers(**values) -> Message:
    message = Message()
    for key, value in values.items():
        message[key.replace("_", "-")] = value
    return message


def test_the_list_of_releases_is_kept_and_then_asked_only_whether_it_changed(tmp_path: Path, monkeypatch):
    items = [{"tag_name": "v1.0.0", "draft": False, "prerelease": False, "body": "long text", "assets": [{"name": "a", "browser_download_url": "u"}]}]
    asked = []

    def opened(self, _address, _accept, headers=None):
        asked.append(headers or {})
        if headers and headers.get("If-None-Match") == '"1"':
            raise urllib.error.HTTPError("u", 304, "Not Modified", _headers(), None)
        return _Reply(json.dumps(items).encode(), '"1"')

    monkeypatch.setattr(tools.GitHub, "_open", opened)
    github = tools.GitHub(tmp_path / "cache.json")
    assert github.releases(ANDROID)[0]["tag_name"] == "v1.0.0"
    assert github.releases(ANDROID)[0]["tag_name"] == "v1.0.0" and len(asked) == 1
    monkeypatch.setattr(tools, "CACHE_SECONDS", 0)
    assert github.releases(ANDROID)[0]["tag_name"] == "v1.0.0" and asked[-1] == {"If-None-Match": '"1"'}
    assert "long text" not in (tmp_path / "cache.json").read_text(encoding="utf-8")


def test_a_used_up_limit_of_github_is_said_with_the_time(monkeypatch):
    def refused(*_args, **_kwargs):
        raise urllib.error.HTTPError("u", 403, "rate limit exceeded", _headers(X_RateLimit_Remaining="0", X_RateLimit_Reset="1900000000"), None)

    monkeypatch.setattr(tools.urllib.request, "urlopen", refused)
    with pytest.raises(tools.ToolsError, match=r"try again after \d\d:\d\d"):
        tools.GitHub().releases(ANDROID)


def test_another_refusal_is_not_called_a_limit(monkeypatch):
    def refused(*_args, **_kwargs):
        raise urllib.error.HTTPError("u", 403, "Forbidden", _headers(), None)

    monkeypatch.setattr(tools.urllib.request, "urlopen", refused)
    with pytest.raises(urllib.error.HTTPError):
        tools.GitHub().releases(ANDROID)


# --- the window ---------------------------------------------------------------------------------------------------------------------------------------------------------------
def test_the_window_remembers_its_language_and_keeps_the_folder_while_busy(tmp_path: Path):
    pytest.importorskip("PySide6")
    from electro_hobby_3d_updater.qt_gui import Bridge

    main_module.SETTINGS_PATH.write_text(json.dumps({"tools_folder": "x"}), encoding="utf-8")
    bridge = Bridge(tmp_path)
    bridge.setLanguage("de")
    assert json.loads(main_module.SETTINGS_PATH.read_text(encoding="utf-8")) == {"tools_folder": "x", "language": "de"}
    again = Bridge(tmp_path)
    assert again.languageIndex == 2
    (tmp_path / "other").mkdir()
    again._busy = True
    before = again.workspace
    again.setWorkspace(str(tmp_path / "other"))
    assert again.workspace == before
    again._busy = False
    again.setWorkspace(str(tmp_path / "other"))
    assert again.workspace != before


def test_the_window_does_not_close_over_work_in_progress_without_asking(tmp_path: Path):
    pytest.importorskip("PySide6")
    script = tmp_path / "close.py"
    script.write_text(CLOSE_SCRIPT, encoding="utf-8")
    environment = {**os.environ, "QT_QPA_PLATFORM": "offscreen", "PYTHONPATH": str(Path(local.__file__).resolve().parents[1]), "HOME": str(tmp_path), "USERPROFILE": str(tmp_path)}
    done = subprocess.run([sys.executable, str(script), str(tmp_path)], capture_output=True, text=True, timeout=120, env=environment, check=False)
    assert done.stdout.split() == ["busy-stays", "idle-closes"], done.stderr


CLOSE_SCRIPT = """
import sys
from pathlib import Path
from PySide6.QtCore import QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle
from electro_hobby_3d_updater import qt_gui

app = QGuiApplication([])
QQuickStyle.setStyle("Basic")
engine = QQmlApplicationEngine()
bridge = qt_gui.Bridge(Path(sys.argv[1]))
engine.rootContext().setContextProperty("backend", bridge)
engine.load(QUrl.fromLocalFile(str(Path(qt_gui.__file__).with_name("qml") / "Main.qml")))
window = engine.rootObjects()[0]
window.show()
bridge._apply_busy(True)
window.close()
app.processEvents()
print("busy-stays" if window.isVisible() else "busy-closed", flush=True)
window.setProperty("closeAnyway", False)
bridge._apply_busy(False)
window.close()
app.processEvents()
print("idle-stays" if window.isVisible() else "idle-closes", flush=True)
"""


def test_the_check_of_the_window_has_the_limit_of_the_command_line_and_says_when_it_passes(tmp_path: Path, monkeypatch):
    pytest.importorskip("PySide6")
    from electro_hobby_3d_updater import qt_gui

    limits, lines = [], []

    def stuck(command, **kwargs):
        limits.append(kwargs["timeout"])
        raise subprocess.TimeoutExpired(command, kwargs["timeout"])

    monkeypatch.setattr(qt_gui, "installed", lambda _module: True)
    monkeypatch.setattr(qt_gui, "run_with_tree_timeout", stuck)
    bridge = qt_gui.Bridge(tmp_path)
    bridge._lineAdded.connect(lines.append)
    bridge._apply_busy(True)
    bridge._check(["urtc"], True)
    assert limits == [900] and any("timed out" in line for line in lines) and not bridge.busy


def test_asking_armor_updater_to_update_itself_is_warned(capsys):
    seen = main_module.build_parser().parse_args(["update", "--ecosystem", "armor", "ARMOR-UPDATER"])
    main_module.warn_of_self_update(seen)
    assert "WARNING" in capsys.readouterr().err
    main_module.warn_of_self_update(main_module.build_parser().parse_args(["update", "--ecosystem", "armor", "ARMOR-SERVER"]))
    assert capsys.readouterr().err == ""


def test_a_dry_run_of_the_bump_shows_the_version_that_would_be_next():
    root = Path(__file__).resolve().parents[1]
    done = subprocess.run([sys.executable, str(root / "bump.py"), "--dry-run"], capture_output=True, text=True, timeout=60, check=False)
    current = json.loads((root / "electro-hobby-3d.project.json").read_text(encoding="utf-8"))["version"]
    assert done.returncode == 0 and f"current version {current}, next " in done.stdout and f"next {current};" not in done.stdout
