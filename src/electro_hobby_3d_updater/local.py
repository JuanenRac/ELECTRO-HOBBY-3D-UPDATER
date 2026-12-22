# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - Working without GitHub: local.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The local source: the repositories in a folder of this computer or of a network share, instead of GitHub.

It is the default. `update_source` in `~/.electro_hobby_3d_updater_settings.json` (or
`ELECTRO_HOBBY_3D_UPDATER_UPDATE_SOURCE`) chooses `local` or `github`; when nothing is chosen and a
mirror is set with `source_base_url`, that mirror keeps being used. `local_root` (or
`ELECTRO_HOBBY_3D_UPDATER_LOCAL_ROOT`) names the folder that holds one repository per updater; by
default it is the folder that holds this checkout.

Nothing here asks the network. `install-updaters` installs each updater from the local repository at
exactly the commit pyproject.toml pins: a commit id names its content, so what is installed is what
was reviewed, wherever the repository came from.

Standard library only."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from .children import module_command, neutral_folder
from .pins import Pin, read_pins, version_tuple

SOURCE_LOCAL = "local"
SOURCE_GITHUB = "github"
SOURCES = (SOURCE_LOCAL, SOURCE_GITHUB)

#: The first version of EH3D-UPDATER that installs from a folder of releases and has its own folder to install into.
EH3D_RELEASES_SINCE = "0.1.3"

_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def read_settings(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def chosen(env: str, settings: dict, key: str) -> str:
    value = os.environ.get(env) or settings.get(key)
    return value.strip() if isinstance(value, str) else ""


def update_source(settings: dict) -> str:
    """`local` (the default) or `github`. A value that is not one of the two is `local`: nothing is then taken from the network."""
    value = chosen("ELECTRO_HOBBY_3D_UPDATER_UPDATE_SOURCE", settings, "update_source").lower()
    if value:
        return value if value in SOURCES else SOURCE_LOCAL
    return SOURCE_GITHUB if chosen("ELECTRO_HOBBY_3D_UPDATER_SOURCE_BASE", settings, "source_base_url") else SOURCE_LOCAL


def local_root(settings: dict, default: Path) -> Path:
    text = chosen("ELECTRO_HOBBY_3D_UPDATER_LOCAL_ROOT", settings, "local_root")
    return Path(text).expanduser() if text else default


def repository_of(pin: Pin) -> str:
    return pin.url.rstrip("/").rsplit("/", 1)[-1]


def _git(folder: Path, *arguments: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(folder), *arguments], capture_output=True, encoding="utf-8", errors="replace", timeout=60, check=False, creationflags=_NO_WINDOW)


def local_tag(root: Path, url: str) -> str | None:
    """The highest version tag of the local repository that has the name of the one at `url`, or None when it cannot be read."""
    folder = root / url.rstrip("/").rsplit("/", 1)[-1]
    if not (folder / ".git").exists():
        return None
    try:
        result = _git(folder, "tag", "--list")
    except (OSError, subprocess.SubprocessError):
        return None
    versions = [line.strip().removeprefix("v") for line in result.stdout.splitlines()]
    versions = [text for text in versions if text and all(part.isdigit() for part in text.split(".")) and 2 <= len(text.split(".")) <= 4]
    return max(versions, key=version_tuple) if result.returncode == 0 and versions else None


def has_commit(folder: Path, sha: str) -> bool:
    try:
        return (folder / ".git").exists() and _git(folder, "cat-file", "-e", f"{sha}^{{commit}}").returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def install_command(pin: Pin, repository: str) -> list[str]:
    """The pip command that installs one updater from `repository` (a file: or https: address) at the pinned commit. No dependency is fetched."""
    return [*module_command("pip"), "install", "--no-deps", "--force-reinstall", f"{pin.name} @ git+{repository}@{pin.sha}"]


def install_updaters(pyproject: Path, root: Path | None, *, installed, runner=subprocess.run, only: str | None = None, dry_run: bool = False, allow_downgrade: bool = False) -> int:
    """Installs the pinned updaters one by one. `root` is the folder of the local repositories, or None to take them from the address of each pin.

    An updater newer than its pin is left as it is unless `allow_downgrade`. 0 when every one is done or left, 1 when one could not be."""
    try:
        pins = read_pins(pyproject.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError) as error:
        print(f"{pyproject} cannot be read as UTF-8 text: {error}", file=sys.stderr)
        return 1
    pins = [pin for pin in pins if only is None or pin.name == only]
    if not pins:
        print(f"{pyproject} holds no pinned updater to install", file=sys.stderr)
        return 1
    failed = 0
    for pin in pins:
        if not pin.full:
            print(f"FAIL {pin.name}: the pin {pin.sha} is not a whole commit id", file=sys.stderr)
            failed += 1
            continue
        have = installed(pin.name)
        if have is not None and version_tuple(have) > version_tuple(pin.version) and not allow_downgrade:
            print(f"KEPT {pin.name} {have}: it is newer than the pinned v{pin.version} (--allow-downgrade installs the pinned one)")
            continue
        if root is None:
            address = pin.url + ".git"
        else:
            folder = root / repository_of(pin)
            if not has_commit(folder, pin.sha):
                print(f"FAIL {pin.name}: {folder} is not a repository that holds the pinned commit {pin.sha[:12]}", file=sys.stderr)
                failed += 1
                continue
            address = folder.resolve().as_uri()
        command = install_command(pin, address)
        if dry_run:
            print(f"WOULD {pin.name} v{pin.version} from {address} at {pin.sha[:12]}")
            continue
        print(f"Installing {pin.name} v{pin.version} from {address} at {pin.sha[:12]} ...", flush=True)
        if runner(command, check=False, cwd=neutral_folder()).returncode != 0:
            print(f"FAIL {pin.name}: pip did not install it", file=sys.stderr)
            failed += 1
        else:
            print(f"OK   {pin.name} v{pin.version}")
    return 1 if failed else 0


def eh3d_uses_releases(installed_version: str | None, settings_path: Path) -> bool:
    """Whether the installed EH3D-UPDATER takes releases from a folder (its own default), and so has its own install folder: the workspace of the source
    checkouts must then not be forced on it."""
    if installed_version is None or version_tuple(installed_version) < version_tuple(EH3D_RELEASES_SINCE):
        return False
    settings = read_settings(settings_path)
    value = chosen("EH3D_UPDATER_UPDATE_SOURCE", settings, "update_source").lower()
    if value:
        return value != SOURCE_GITHUB
    return not chosen("EH3D_UPDATER_SOURCE_BASE", settings, "source_base_url")
