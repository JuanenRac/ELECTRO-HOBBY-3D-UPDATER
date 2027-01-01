# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - tests/test_tools_failed_update.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The signature of the monitor is required from end to end, with a key made for the tests, and an update of a TOOLS program that fails
leaves the version that was installed. No network and no real program is run."""
from __future__ import annotations

import base64
import os
from pathlib import Path

import pytest

from electro_hobby_3d_updater import tools_ecosystem as tools
from test_tools import ANDROID, APK, KEYS, MONITOR, Runner, Source, _apk_files, _monitor_files, _put, _sign, the_test_certificate  # noqa: F401

STRANGER = bytes(range(32, 64))


def _installed(root: Path, project: str) -> str | None:
    return tools.installed_version(root / project, project)


def _clean(root: Path) -> bool:
    return not list(root.glob("**/.download-*"))


def _monitor(root: Path, source_releases: list) -> Source:
    source = Source({MONITOR: source_releases})
    assert _put(MONITOR, "install", root, source) == 0
    return source


def _bad_signature(files: dict[str, bytes]) -> dict[str, bytes]:
    files[tools.SIGNATURE_NAME] = base64.b64encode(_sign(STRANGER, files[tools.SUMS_NAME])[1]) + b"\n"
    return files


def _altered_zip(files: dict[str, bytes]) -> dict[str, bytes]:
    files[tools.ZIP_NAME] += b"x"
    return files


def _unsigned(files: dict[str, bytes]) -> dict[str, bytes]:
    del files[tools.SIGNATURE_NAME]
    return files


@pytest.mark.parametrize("spoil", [_bad_signature, _altered_zip, _unsigned])
def test_a_monitor_update_that_is_not_signed_by_the_key_runs_nothing_and_keeps_the_version(tmp_path, spoil, capsys):
    source = _monitor(tmp_path, [("2.2.3", _monitor_files("2.2.3"), False)])
    source.data[MONITOR].append(("2.2.4", spoil(_monitor_files("2.2.4")), False))
    runner = Runner()
    assert _put(MONITOR, "update", tmp_path, source, runner=runner, yes=True) == 1
    assert runner.calls == [] and _installed(tmp_path, MONITOR) == "2.2.3" and _clean(tmp_path)
    # the release that follows, signed with the key, is handed to the updater of the monitor
    source.data[MONITOR].append(("2.2.5", _monitor_files("2.2.5"), False))
    assert _put(MONITOR, "update", tmp_path, source, runner=(runner := Runner(writes="2.2.5")), yes=True) == 0 and len(runner.calls) == 1


def test_a_monitor_updater_that_fails_is_reported_and_the_version_stays(tmp_path):
    source = _monitor(tmp_path, [("2.2.3", _monitor_files("2.2.3"), False)])
    source.data[MONITOR].append(("2.2.4", _monitor_files("2.2.4"), False))
    assert _put(MONITOR, "update", tmp_path, source, runner=Runner(3), yes=True) == 1
    assert _installed(tmp_path, MONITOR) == "2.2.3" and _clean(tmp_path)


def test_the_test_key_is_not_one_of_the_keys_of_the_releases():
    assert not set(KEYS) & set(tools.MONITOR_RELEASE_KEYS)


@pytest.mark.parametrize("failing", ["apk", "record"])
def test_an_apk_update_that_cannot_be_written_keeps_the_version_and_its_record(tmp_path, monkeypatch, failing):
    source = Source({ANDROID: [("1.0.0", _apk_files(b"one", version="1.0.0"), False)]})
    assert _put(ANDROID, "install", tmp_path, source) == 0
    source.data[ANDROID].append(("1.1.0", _apk_files(b"two", version="1.1.0"), False))
    record = (tmp_path / ANDROID / tools.RECORD_NAME).read_bytes()
    real = os.replace

    def replace(origin, destination):
        if Path(destination).name == (APK if failing == "apk" else tools.RECORD_NAME):
            raise OSError("disk full")
        return real(origin, destination)

    with monkeypatch.context() as broken:
        broken.setattr(tools.os, "replace", replace)
        assert _put(ANDROID, "update", tmp_path, source) == 1
    assert (tmp_path / ANDROID / tools.RECORD_NAME).read_bytes() == record
    assert _installed(tmp_path, ANDROID) == "1.0.0" and _clean(tmp_path)
    assert _put(ANDROID, "update", tmp_path, source) == 0 and _installed(tmp_path, ANDROID) == "1.1.0"
