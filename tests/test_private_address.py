# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - tests/test_private_address.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The validation of the repository refuses the address of a real machine of the workshop in a tracked file."""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import ci_validate  # noqa: E402

pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")

# in two pieces, so that this file does not hold it either
REAL = "192.168.0." + "180"


def _tracked(root: Path, text: str) -> None:
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    (root / "notes.txt").write_text(text, encoding="utf-8")
    subprocess.run(["git", "-C", str(root), "add", "notes.txt"], check=True)


def test_a_tracked_file_with_the_real_address_is_refused(tmp_path: Path):
    _tracked(tmp_path, f"server = http://{REAL}:18200\n")
    found = ci_validate.private_address_problems(tmp_path)
    assert len(found) == 1 and "notes.txt" in found[0]


def test_other_addresses_are_accepted(tmp_path: Path):
    _tracked(tmp_path, f"192.0.2.10 192.168.0.18 {REAL}0 1{REAL}\n")
    assert ci_validate.private_address_problems(tmp_path) == []


def test_without_git_data_the_check_fails_instead_of_passing(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    assert ci_validate.private_address_problems(tmp_path)


def test_the_repository_itself_is_clean():
    assert ci_validate.private_address_problems(Path(__file__).resolve().parents[1]) == []
