#!/usr/bin/env python3
# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - tools/install_for_ci.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Install this project, its development tools and its pinned updaters on a
CI runner, which has no account of its own on GitHub.

The SYNWAVE and NEXUSWAVE updaters are left out, with a warning, when their
repository cannot be read without one; no test needs them installed. Every
other updater is required: if it cannot be installed, the run fails."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from electro_hobby_3d_updater.pins import read_pins  # noqa: E402

OPTIONAL = ("synwave-updater", "nexuswave-updater")


def can_be_read(url: str) -> bool:
    """True when `git ls-remote` reads the repository without asking for a password."""
    result = subprocess.run(
        ["git", "ls-remote", url + ".git", "HEAD"],
        capture_output=True, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"}, timeout=60, check=False,
    )
    return result.returncode == 0


def main() -> int:
    pins = read_pins((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    wanted = []
    for pin in pins:
        if pin.name in OPTIONAL and not can_be_read(pin.url):
            print(f"::warning::{pin.name} is not installed: its repository cannot be read from here")
            continue
        wanted.append(f"{pin.name} @ git+{pin.url}.git@{pin.sha}")
    pip = [sys.executable, "-m", "pip", "install"]
    subprocess.run([*pip, *wanted, "pytest>=8.0"], check=True, timeout=900)
    subprocess.run([*pip, "--no-deps", "-e", str(ROOT)], check=True, timeout=600)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
