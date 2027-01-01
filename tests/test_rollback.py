# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - Tests of the start check, the way back and the signed APK: test_rollback.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""A new version that does not start leaves, or gets back, the one that was there; a run cut at any step is undone by the next one; an APK release must
be signed when that is asked for. The monitor here is a few lines of Python that are really started; releases and keys are made by the tests."""
from __future__ import annotations

import base64
import io
import json
import shutil
import zipfile
from importlib import util
from pathlib import Path

import pytest

from electro_hobby_3d_updater import local, rollback
from electro_hobby_3d_updater import tools_ecosystem as tools
from electro_hobby_3d_updater.ecosystems import PINNED

_SPEC = util.spec_from_file_location("helpers_of_test_tools", Path(__file__).with_name("test_tools.py"))
helpers = util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(helpers)

MONITOR, ANDROID, APK, KEYS, SECRET = helpers.MONITOR, helpers.ANDROID, helpers.APK, helpers.KEYS, helpers.SECRET


@pytest.fixture(autouse=True)
def clean(monkeypatch, tmp_path: Path):
    monkeypatch.setattr(tools, "SETTINGS_PATH", tmp_path / "settings.json")
    monkeypatch.delenv("ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_SIGNATURE", raising=False)
    monkeypatch.setenv("ELECTRO_HOBBY_3D_UPDATER_APK_CERTIFICATE_SHA256", helpers.hashlib.sha256(helpers.CERTIFICATE).hexdigest())
    monkeypatch.setattr(local, "JOURNAL_PATH", tmp_path / "pip-journal.json")


def _program(version: str, *, starts: bool = True) -> dict[str, str]:
    return {
        "src/github_actions_monitor/tool_version.py": f'TOOL_VERSION = "{version}"\n',
        "bin/monitor_cli.py": f"print('monitor_cli {version}')\n",
        "bin/actions_monitor.py": "print('help')\n" if starts else "import a_module_that_is_not_there\n",
    }


def _release(version: str, *, starts: bool = True):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as zf:
        for name, text in _program(version, starts=starts).items():
            zf.writestr(f"github_actions_monitor/{name}", text)
    return (version, helpers._monitor_files(version, zip_bytes=buffer.getvalue()), False)


def _write(folder: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(text, encoding="utf-8")


class Updater:
    """Stands in for monitor_updater.py: writes `files` over the installation, then ends as told."""

    def __init__(self, files: dict[str, str], *, code: int = 0, raises: BaseException | None = None) -> None:
        self.files, self.code, self.raises, self.calls = files, code, raises, 0

    def __call__(self, command, **_kwargs):
        self.calls += 1
        _write(Path(command[command.index("--dir") + 1]), self.files)
        if self.raises is not None:
            raise self.raises
        return type("Result", (), {"returncode": self.code})()


def _installed(tmp_path: Path) -> tuple[Path, Path]:
    """A monitor 2.2.3 with data of the person in its folder."""
    root = tmp_path / "tools"
    _write(root / MONITOR, {**_program("2.2.3"), "data/history.json": "[1, 2, 3]", "config/actions_monitor.json": "{}"})
    return root, root / MONITOR


def _update(root: Path, runner, *, starts: bool = True, **kwargs) -> int:
    source = helpers.Source({MONITOR: [_release("2.2.4", starts=starts)]})
    return tools.put(MONITOR, "update", root, source=source, keys=KEYS, runner=runner, yes=True, **kwargs)


def _assert_as_before(target: Path) -> None:
    assert tools.monitor_version(target) == "2.2.3"
    assert (target / "data" / "history.json").read_text(encoding="utf-8") == "[1, 2, 3]"
    assert (target / "bin" / "actions_monitor.py").read_text(encoding="utf-8") == "print('help')\n"


def test_a_good_update_starts_and_keeps_a_copy_of_the_previous_version(tmp_path: Path):
    root, target = _installed(tmp_path)
    assert _update(root, Updater(_program("2.2.4"))) == 0
    assert tools.monitor_version(target) == "2.2.4" and not rollback.journal_path(root, MONITOR).exists()
    assert tools.monitor_version(root / ".previous" / f"{MONITOR}-2.2.3-1") == "2.2.3"
    assert not (target / "data" / "config").exists()   # the check writes nothing into the installation


def test_a_new_version_that_does_not_start_is_not_even_handed_to_the_updater(tmp_path: Path, capsys):
    root, target = _installed(tmp_path)
    updater = Updater(_program("2.2.4", starts=False))
    assert _update(root, updater, starts=False) == 1
    assert updater.calls == 0 and "does not start" in capsys.readouterr().err
    _assert_as_before(target)


def test_a_first_install_that_does_not_start_installs_nothing(tmp_path: Path):
    source = helpers.Source({MONITOR: [_release("2.2.4", starts=False)]})
    assert tools.put(MONITOR, "install", tmp_path / "tools", source=source, keys=KEYS) == 1
    assert not (tmp_path / "tools" / MONITOR).exists()


def test_an_installation_that_does_not_start_after_the_update_gets_the_previous_one_back(tmp_path: Path, capsys):
    root, target = _installed(tmp_path)
    assert _update(root, Updater(_program("2.2.4", starts=False))) == 1
    _assert_as_before(target)
    assert "2.2.3 was put back" in capsys.readouterr().err
    assert tools.monitor_version(root / ".failed" / f"{MONITOR}-2.2.4-1") == "2.2.4"   # nothing is deleted
    assert not rollback.journal_path(root, MONITOR).exists()


@pytest.mark.parametrize("updater", [
    Updater({"bin/actions_monitor.py": "half", "src/github_actions_monitor/tool_version.py": 'TOOL_VERSION = "2.2.4"\n'}, code=1),
    Updater({"bin/actions_monitor.py": "half a file ("}, code=1),
    Updater({"bin/actions_monitor.py": "half a file ("}, raises=OSError("the updater could not go on")),
])
def test_an_updater_that_fails_half_way_is_undone(tmp_path: Path, updater: Updater):
    root, target = _installed(tmp_path)
    assert _update(root, updater) == 1
    _assert_as_before(target)


def test_an_updater_that_changes_nothing_leaves_no_copy_behind(tmp_path: Path):
    root, target = _installed(tmp_path)
    assert _update(root, Updater({}, code=3)) == 1
    _assert_as_before(target)
    assert list((root / ".previous").iterdir()) == [] and not rollback.journal_path(root, MONITOR).exists()


@pytest.mark.parametrize("files", [
    {"bin/actions_monitor.py": "half a file ("},
    {"src/github_actions_monitor/tool_version.py": 'TOOL_VERSION = "2.2.4"\n'},   # it would start: still half written
])
def test_a_cut_while_the_updater_works_is_undone_by_the_next_run(tmp_path: Path, files: dict[str, str], capsys):
    root, target = _installed(tmp_path)
    with pytest.raises(KeyboardInterrupt):
        _update(root, Updater(files, raises=KeyboardInterrupt()))
    assert rollback.journal_path(root, MONITOR).exists()
    tools.show_status(root, source=helpers.Source({}), offline=True)
    assert "did not finish" in capsys.readouterr().out
    tools.recover(MONITOR, root, check=tools.start_problem)
    _assert_as_before(target)
    assert not rollback.journal_path(root, MONITOR).exists()


@pytest.mark.parametrize("starts, version", [(True, "2.2.4"), (False, "2.2.3")])
def test_a_cut_between_the_updater_and_the_start_check_only_needs_the_check(tmp_path: Path, starts: bool, version: str):
    root, target = _installed(tmp_path)
    rollback.keep_previous(root, MONITOR, "2.2.3", "2.2.4")
    _write(target, _program("2.2.4", starts=starts))
    rollback.set_phase(root, MONITOR, rollback.PHASE_UPDATED)
    tools.recover(MONITOR, root, check=tools.start_problem)
    assert tools.monitor_version(target) == version


@pytest.mark.parametrize("step", ["nothing moved", "bad one moved", "all moved"])
def test_a_cut_while_the_previous_version_is_put_back_is_finished_by_the_next_run(tmp_path: Path, step: str):
    root, target = _installed(tmp_path)
    copy = rollback.keep_previous(root, MONITOR, "2.2.3", "2.2.4")
    _write(target, _program("2.2.4", starts=False))
    rollback.set_phase(root, MONITOR, rollback.PHASE_RESTORING)
    if step != "nothing moved":
        (root / ".failed").mkdir()
        target.rename(root / ".failed" / "moved")
    if step == "all moved":
        copy.rename(target)
    tools.recover(MONITOR, root, check=tools.start_problem)
    _assert_as_before(target)
    assert not rollback.journal_path(root, MONITOR).exists()


def test_a_cut_while_the_copy_is_made_changes_nothing(tmp_path: Path, monkeypatch, capsys):
    root, target = _installed(tmp_path)

    def cut(source, destination, **_kwargs):
        Path(destination).mkdir()
        raise OSError("no space left on the disk")

    monkeypatch.setattr(shutil, "copytree", cut)
    updater = Updater(_program("2.2.4"))
    assert _update(root, updater) == 1
    assert updater.calls == 0 and not rollback.journal_path(root, MONITOR).exists() and list((root / ".previous").iterdir()) == []
    assert "nothing was updated" in capsys.readouterr().err
    _assert_as_before(target)


def test_a_lost_copy_is_said_and_nothing_is_moved(tmp_path: Path, capsys):
    root, target = _installed(tmp_path)
    copy = rollback.keep_previous(root, MONITOR, "2.2.3", "2.2.4")
    shutil.rmtree(copy)
    assert _update(root, Updater(_program("2.2.4"))) == 1
    assert "is not there" in capsys.readouterr().err and target.is_dir()


def test_only_one_run_at_a_time_changes_a_project(tmp_path: Path, capsys):
    root, target = _installed(tmp_path)
    updater = Updater(_program("2.2.4"))
    with rollback.locked(root, MONITOR):
        assert _update(root, updater) == 1
    assert updater.calls == 0 and "another run" in capsys.readouterr().err


# --- the signature of an APK release ------------------------------------------------------------------------------------------------------------------------------------
def _apk_release(version: str, *, signature: str | None):
    files = helpers._apk_files(signed=False)
    if signature is not None:
        data = files[tools.SUMS_NAME] if signature == "good" else b"another file"
        files[tools.SIGNATURE_NAME] = base64.b64encode(helpers._sign(SECRET, data)[1]) + b"\n"
    return helpers.Source({ANDROID: [(version, files, False)]})


def _apk(tmp_path: Path, signature: str | None) -> int:
    return tools.put(ANDROID, "install", tmp_path / "tools", source=_apk_release("0.1.4", signature=signature), keys=KEYS)


def _require(monkeypatch, value: str) -> None:
    monkeypatch.setenv("ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_SIGNATURE", value)


@pytest.mark.parametrize("signature, required, code", [("good", True, 0), ("good", False, 0), ("wrong", True, 1), ("wrong", False, 1), (None, True, 1), (None, False, 0)])
def test_an_apk_release_is_used_only_with_the_signature_that_is_asked_for(tmp_path: Path, monkeypatch, signature, required, code):
    _require(monkeypatch, "1" if required else "0")
    assert _apk(tmp_path, signature) == code
    assert (tmp_path / "tools" / ANDROID / "0.1.4" / APK).is_file() is (code == 0)


def test_the_requirement_is_on_when_not_set_and_off_only_for_a_clear_no(tmp_path: Path, monkeypatch):
    assert tools.apk_signature_required() is True
    for value, expected in ((False, False), ("no", False), ("off", False), (True, True), ("yes", True), ("nope", True), ("", True), (1, True), (0, False)):
        tools.SETTINGS_PATH.write_text(json.dumps({"require_apk_signature": value}), encoding="utf-8")
        assert tools.apk_signature_required() is expected, value
    tools.SETTINGS_PATH.write_text(json.dumps({"require_apk_signature": False}), encoding="utf-8")
    _require(monkeypatch, "")
    assert tools.apk_signature_required() is False


def test_an_unsigned_apk_release_installs_nothing_unless_the_requirement_is_set_to_off(tmp_path: Path):
    assert _apk(tmp_path, None) == 1
    assert not (tmp_path / "tools" / ANDROID).exists()


def test_status_and_preview_say_that_an_apk_is_not_signed(tmp_path: Path, monkeypatch, capsys):
    source = _apk_release("0.1.4", signature=None)
    _require(monkeypatch, "0")
    tools.show_status(tmp_path, source=source)
    assert "(not signed)" in capsys.readouterr().out
    _require(monkeypatch, "1")
    tools.show_status(tmp_path, source=source)
    assert "it will not be installed" in capsys.readouterr().out
    assert tools.put(ANDROID, "install", tmp_path, source=source, preview=True, keys=KEYS) == 1
    assert source.downloaded == []


# --- the updaters -------------------------------------------------------------------------------------------------------------------------------------------------------
OLD, NEW = "a" * 40, "b" * 40
PREVIOUS = f"eh3d-updater @ git+https://github.com/JuanenRac/EH3D-UPDATER.git@{OLD}"


class Pip:
    """Remembers which commit of the updater is installed; `broken` ones do not start."""

    def __init__(self, *, broken=(NEW,), cut: bool = False) -> None:
        self.installed, self.broken, self.cut, self.calls = OLD, broken, cut, []

    def __call__(self, command, **_kwargs):
        self.calls.append(command[-1])
        self.installed = command[-1].rsplit("@", 1)[-1]
        if self.cut:
            self.cut = False
            raise KeyboardInterrupt
        return type("Result", (), {"returncode": 0})()

    def check(self, _module):
        return "it cannot be imported" if self.installed in self.broken else None


def _install(tmp_path: Path, pip: Pip) -> int:
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(f'dependencies = [\n    "{PREVIOUS.replace(OLD, NEW)}",  # v0.2.0\n]\n', encoding="utf-8")
    return local.install_updaters(pyproject, None, installed=lambda _name: "0.1.3", runner=pip, check=pip.check, current=lambda _name: PREVIOUS)


def test_an_updater_that_does_not_start_is_replaced_by_the_one_that_was_there(tmp_path: Path, capsys):
    pip = Pip()
    assert _install(tmp_path, pip) == 1
    assert pip.installed == OLD and pip.calls[-1] == PREVIOUS and not local.journal_of("eh3d-updater").exists()
    assert "was put back" in capsys.readouterr().err


def test_a_cut_while_pip_works_is_put_right_by_the_next_run(tmp_path: Path, capsys):
    pip = Pip(cut=True)
    with pytest.raises(KeyboardInterrupt):
        _install(tmp_path, pip)
    assert local.journal_of("eh3d-updater").exists()
    local.recover_updater(runner=pip, check=pip.check)
    assert pip.installed == OLD and not local.journal_of("eh3d-updater").exists()


def test_a_journal_that_names_something_else_runs_nothing(tmp_path: Path):
    pip = Pip()
    for data in ({"name": "requests", "previous": "requests @ git+https://x/y@" + OLD}, {"name": "eh3d-updater", "previous": "--index-url=x"}, {}):
        local.JOURNAL_PATH.write_text(json.dumps(data), encoding="utf-8")
        local.recover_updater(runner=pip, check=lambda _module: "broken")
    assert pip.calls == []


def test_only_a_whole_commit_from_https_or_a_local_folder_can_be_installed_again():
    assert local.requirement_of("eh3d-updater", "https://h/r", OLD) == f"eh3d-updater @ git+https://h/r@{OLD}"
    assert local.requirement_of("eh3d-updater", "file:///c/r", OLD)
    assert local.requirement_of("eh3d-updater", "ssh://h/r", OLD) is None
    assert local.requirement_of("eh3d-updater", "https://h/r", "abc") is None


def test_the_installed_updaters_pass_the_start_check():
    found = [ecosystem for ecosystem in PINNED if util.find_spec(ecosystem.module.split(".")[0])]
    if not found:
        pytest.skip("no updater is installed here")
    for ecosystem in found:
        assert rollback.module_start_problem(ecosystem.module) is None, ecosystem.module
