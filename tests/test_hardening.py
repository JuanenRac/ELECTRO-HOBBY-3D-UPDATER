# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - tests/test_hardening.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Asking before a change, stopping what was started, and saying only what was really checked. No network; the only programs run are small Python ones of the
tests themselves."""
from __future__ import annotations

import http.client
import io
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

import test_rollback as way_back
import test_tools as helpers
from electro_hobby_3d_updater import __version__, local, rollback
from electro_hobby_3d_updater import main as main_module
from electro_hobby_3d_updater import tools_ecosystem as tools
from test_tools import ANDROID, KEYS, MONITOR, Source, the_test_certificate  # noqa: F401


class Ran:
    def __init__(self, code=0):
        self.code, self.calls = code, []

    def __call__(self, command, **kwargs):
        self.calls.append((command, kwargs))
        return subprocess.CompletedProcess(command, self.code)


class Terminal(io.StringIO):
    def isatty(self):
        return True


def _args(*words):
    return main_module.build_parser().parse_args(list(words))


# --- the question before install and update ---------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("action", ["install", "update"])
@pytest.mark.parametrize("ecosystem", ["hydra-umc", "armor", "eh3d"])
def test_without_a_terminal_and_without_yes_nothing_is_run(tmp_path, monkeypatch, capsys, action, ecosystem):
    monkeypatch.delenv("ELECTRO_HOBBY_3D_UPDATER_ASSUME_YES", raising=False)
    monkeypatch.setattr(sys, "stdin", io.StringIO())
    runner = Ran()
    args = _args(action, "--ecosystem", ecosystem, "SOME-PROJECT", "--workspace", str(tmp_path))
    assert main_module.dispatch(args, runner=runner) == 64
    assert runner.calls == []
    assert "--yes" in capsys.readouterr().err


@pytest.mark.parametrize("answer, code, runs", [("n\n", 1, 0), ("", 1, 0), ("y\n", 0, 1)])
def test_the_answer_of_the_person_decides(tmp_path, monkeypatch, answer, code, runs):
    monkeypatch.delenv("ELECTRO_HOBBY_3D_UPDATER_ASSUME_YES", raising=False)
    monkeypatch.setattr(sys, "stdin", Terminal(answer))
    runner = Ran()
    args = _args("update", "--ecosystem", "armor", "SOME-PROJECT", "--workspace", str(tmp_path))
    assert main_module.dispatch(args, runner=runner) == code
    assert len(runner.calls) == runs


def test_yes_runs_it_and_eh3d_does_not_ask_a_second_time(tmp_path, monkeypatch):
    monkeypatch.delenv("ELECTRO_HOBBY_3D_UPDATER_ASSUME_YES", raising=False)
    monkeypatch.delenv("EH3D_UPDATER_ASSUME_YES", raising=False)
    monkeypatch.setattr(sys, "stdin", io.StringIO())
    runner = Ran()
    assert main_module.dispatch(_args("install", "--ecosystem", "eh3d", "SOME-PROJECT", "--workspace", str(tmp_path), "--yes"), runner=runner) == 0
    assert runner.calls[0][1]["env"]["EH3D_UPDATER_ASSUME_YES"] == "1"


# --- time limits and interruptions -------------------------------------------------------------------------------------------------------------------------------------
def test_install_and_update_may_take_longer_than_the_longest_build_of_an_updater(capsys, tmp_path):
    for action in ("install", "update"):
        assert _args(action, "--ecosystem", "armor", "X").timeout_seconds > 3600 + 1800

    def hangs(command, **kwargs):
        raise subprocess.TimeoutExpired(command, kwargs["timeout"])

    assert main_module.dispatch(_args("update", "--ecosystem", "armor", "X", "--workspace", str(tmp_path)), runner=hangs) == 1
    assert "may be half done" in capsys.readouterr().err


def test_ctrl_c_ends_the_updater_that_was_started(monkeypatch):
    real = subprocess.Popen.communicate
    started = []

    def interrupted(process, *args, **kwargs):
        if not started:
            started.append(process)
            raise KeyboardInterrupt
        return real(process, *args, **kwargs)

    monkeypatch.setattr(subprocess.Popen, "communicate", interrupted)
    before = time.monotonic()
    with pytest.raises(KeyboardInterrupt):
        main_module.run_with_tree_timeout([sys.executable, "-I", "-c", "import time; time.sleep(30)"])
    assert started[0].poll() is not None
    assert time.monotonic() - before < 20


def test_ctrl_c_on_the_command_line_ends_with_its_own_code(monkeypatch, capsys):
    def interrupted(_args, **_kwargs):
        raise KeyboardInterrupt

    monkeypatch.setattr(main_module, "dispatch", interrupted)
    monkeypatch.setattr(sys, "argv", ["electro-hobby-3d-updater", "pins"])
    assert main_module.main() == 130


# --- versions and pins say what they could not check ---------------------------------------------------------------------------------------------------------------------
def test_versions_that_checked_nothing_does_not_end_well(capsys):
    assert main_module.show_versions(_args("versions"), installed=lambda _d: "1.0.0", latest=lambda _r: None) == 1
    assert "could not be checked" in capsys.readouterr().err


def test_versions_says_when_this_tool_itself_is_behind(capsys):
    latest = lambda repository: "999.0.0" if repository == "ELECTRO-HOBBY-3D-UPDATER" else "1.0.0"  # noqa: E731
    assert main_module.show_versions(_args("versions"), installed=lambda _d: "1.0.0", latest=latest) == 2
    assert f"installed {__version__}  latest 999.0.0  <- BEHIND" in capsys.readouterr().out


def test_pins_that_could_not_be_checked_do_not_end_well(capsys):
    assert main_module.show_pins(_args("pins"), latest=lambda _url: None) == 1
    assert "could not be checked" in capsys.readouterr().err


# --- what TOOLS says is what is there --------------------------------------------------------------------------------------------------------------------------------
def test_an_old_apk_published_with_a_new_number_is_not_kept(tmp_path, capsys):
    source = Source({ANDROID: [("0.1.9", helpers._apk_files(version="0.1.4"), False)]})
    assert helpers._put(ANDROID, "install", tmp_path, source) == 1
    assert not (tmp_path / ANDROID / "0.1.9").exists()
    assert "says it is version 0.1.4" in capsys.readouterr().err


def test_an_updater_that_ends_well_without_updating_is_not_reported_as_ready(tmp_path, capsys):
    source = Source({MONITOR: [("2.2.3", helpers._monitor_files("2.2.3"), False)]})
    assert helpers._put(MONITOR, "install", tmp_path, source) == 0
    source.data[MONITOR].append(("2.2.4", helpers._monitor_files("2.2.4"), False))
    capsys.readouterr()
    assert helpers._put(MONITOR, "update", tmp_path, source) == 1
    said = capsys.readouterr()
    assert "ready" not in said.out and "2.2.3 is still installed" in said.err
    assert not rollback.journal_path(tmp_path, MONITOR).exists()


def test_data_written_after_a_cut_update_stays_with_the_person(tmp_path: Path, capsys):
    root, target = way_back._installed(tmp_path)
    rollback.keep_previous(root, MONITOR, "2.2.3", "2.2.4")
    way_back._write(target, way_back._program("2.2.4"))
    past = rollback.journal_path(root, MONITOR).stat().st_mtime - 100
    os.utime(rollback.journal_path(root, MONITOR), (past, past))
    history = target / "data" / "history.json"
    history.write_text("[1, 2, 3, 4]", encoding="utf-8")
    (target / "data" / "new.json").write_text("{}", encoding="utf-8")
    tools.recover(MONITOR, root, check=tools.start_problem)
    assert tools.monitor_version(target) == "2.2.3"
    assert history.read_text(encoding="utf-8") == "[1, 2, 3, 4]"
    assert (target / "data" / "new.json").is_file()
    assert (target / "data" / "history.json.before-update-1").read_text(encoding="utf-8") == "[1, 2, 3]"
    assert "data/history.json" in capsys.readouterr().out


class Cut(Source):
    def releases(self, project):
        raise http.client.IncompleteRead(b"")


def test_a_cut_answer_is_an_error_that_is_said_and_not_a_crash(tmp_path, capsys):
    assert tools.show_status(tmp_path, source=Cut({})) == 1
    assert tools.put(ANDROID, "install", tmp_path, source=Cut({}), keys=KEYS) == 1
    assert "cannot be read" in capsys.readouterr().err


# --- what pip and the launcher hand over --------------------------------------------------------------------------------------------------------------------------------
def test_pip_is_not_given_the_github_token(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "not-a-real-token")
    monkeypatch.setenv("GH_TOKEN", "not-a-real-token")
    runner = Ran()
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(f'dependencies = [\n    "eh3d-updater @ git+https://github.com/JuanenRac/EH3D-UPDATER.git@{"a" * 40}",  # v0.2.0\n]\n', encoding="utf-8")
    assert local.install_updaters(pyproject, None, installed=lambda _n: None, runner=runner, check=lambda _m: None, current=lambda _n: None) == 0
    environment = runner.calls[0][1]["env"]
    assert "GITHUB_TOKEN" not in environment and "GH_TOKEN" not in environment


@pytest.mark.skipif(os.name != "nt", reason="run.bat is for Windows")
def test_run_bat_keeps_the_exit_code_and_a_path_with_an_ampersand(tmp_path: Path):
    project = Path(__file__).resolve().parents[1]
    (tmp_path / "run.bat").write_bytes((project / "run.bat").read_bytes())
    package = tmp_path / "electro_hobby_3d_updater"
    package.mkdir()
    (package / "__init__.py").write_text("", encoding="utf-8")
    (package / "main.py").write_text("import sys\nprint('|'.join(sys.argv[1:]))\nsys.exit(10)\n", encoding="utf-8")
    environment = {**os.environ, "CI": "1", "PATH": str(Path(sys.executable).parent) + os.pathsep + os.environ.get("PATH", "")}
    environment.pop("PYTHONPATH", None)
    done = subprocess.run(["cmd", "/d", "/c", str(tmp_path / "run.bat"), "status", "--workspace", "C:\\a & b"], capture_output=True, text=True, env=environment, timeout=120, check=False)
    assert done.returncode == 10, done.stdout + done.stderr
    assert "status|--workspace|C:\\a & b" in done.stdout
