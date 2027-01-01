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
import re
import subprocess
import sys
from importlib import metadata
from pathlib import Path

from . import rollback
from .children import module_command, neutral_folder
from .ecosystems import PINNED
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
    mirror = chosen("ELECTRO_HOBBY_3D_UPDATER_SOURCE_BASE", settings, "source_base_url")
    # a mirror that is a folder of this computer is a local source: nothing is then read from GitHub
    return SOURCE_GITHUB if mirror and folder_mirror(settings) is None else SOURCE_LOCAL


def folder_mirror(settings: dict) -> Path | None:
    """The mirror of `source_base_url` when it is a folder that is there, else None."""
    text = chosen("ELECTRO_HOBBY_3D_UPDATER_SOURCE_BASE", settings, "source_base_url")
    if not text or "://" in text:
        return None
    folder = Path(text).expanduser()
    return folder if folder.is_dir() else None


def local_root(settings: dict, default: Path) -> Path:
    text = chosen("ELECTRO_HOBBY_3D_UPDATER_LOCAL_ROOT", settings, "local_root")
    if text:
        return Path(text).expanduser()
    return folder_mirror(settings) or default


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
    return [*module_command("pip"), "install", "--no-deps", "--force-reinstall", *_without_network(repository), f"{pin.name} @ git+{repository}@{pin.sha}"]


def _without_network(repository: str) -> list[str]:
    """pip builds a package in an environment of its own, for which it downloads the build tools. From a local repository the ones installed here are
    used instead, when they are there and new enough to make a package by themselves."""
    if not repository.startswith("file:"):
        return []
    return ["--no-build-isolation"] if _setuptools_major() >= 70 else []


def _setuptools_major() -> int:
    """The major version of the setuptools installed here, 0 when there is none."""
    try:
        return int(metadata.version("setuptools").split(".")[0])
    except (metadata.PackageNotFoundError, ValueError):
        return 0


#: What is being replaced while pip works, so a run that is cut is put right by the next one. Each updater has a file of its own beside this name.
JOURNAL_PATH = Path.home() / ".electro_hobby_3d_updater_update.json"


def journal_of(name: str) -> Path:
    return JOURNAL_PATH.with_name(f"{JOURNAL_PATH.stem}-{name}{JOURNAL_PATH.suffix}")


def _journals() -> list[Path]:
    """Every record of an installation that did not finish; the single file of earlier versions too."""
    own = sorted(JOURNAL_PATH.parent.glob(f"{JOURNAL_PATH.stem}-*{JOURNAL_PATH.suffix}"))
    return ([JOURNAL_PATH] if JOURNAL_PATH.exists() else []) + own


def installed_source(name: str) -> str | None:
    """The pip requirement that installs again what is installed now (PEP 610: the address and the whole commit), or None when that is not recorded."""
    try:
        data = json.loads(metadata.distribution(name).read_text("direct_url.json") or "")
        return requirement_of(name, data["url"], data["vcs_info"]["commit_id"])
    except (metadata.PackageNotFoundError, OSError, ValueError, KeyError, TypeError):
        return None


def requirement_of(name: str, url: str, commit: str) -> str | None:
    if not (isinstance(url, str) and url.startswith(("https://", "file:")) and re.fullmatch(r"[0-9a-f]{40}", str(commit))):
        return None
    return f"{name} @ git+{url}@{commit}"


def _module_of(name: str) -> str | None:
    known = next((ecosystem.module for ecosystem in PINNED if ecosystem.distribution == name), None)
    if known is None and name.endswith("-updater"):   # one of a --pyproject file that is not installed yet
        known = name.replace("-", "_") + ".main"
    return known


def _reinstall(requirement: str, runner) -> bool:
    command = [*module_command("pip"), "install", "--no-deps", "--force-reinstall", requirement]
    environment = {key: value for key, value in os.environ.items() if key.upper() not in ("GITHUB_TOKEN", "GH_TOKEN")}
    return runner(command, check=False, cwd=neutral_folder(), env=environment).returncode == 0


def _go_back(name: str, module: str, previous: str | None, *, runner, check, journal: Path) -> None:
    """Puts the updater that was installed back and says what happened."""
    if previous is None:
        print(f"     {name}: what was installed before has no recorded commit (or there was none), so it cannot be put back", file=sys.stderr)
        return
    if _reinstall(previous, runner) and check(module) is None:
        print(f"     {name}: the previous one was put back", file=sys.stderr)
        journal.unlink(missing_ok=True)
    else:
        print(f"     {name}: the previous one could not be put back; run install-updaters again, or: pip install --no-deps --force-reinstall \"{previous}\"", file=sys.stderr)


def recover_updater(*, runner, check) -> None:
    """Earlier runs that were cut while pip worked, or that could not put an updater back: when it does not start, the one that was there is put back."""
    for journal in _journals():
        data = read_settings(journal)
        name, previous = data.get("name"), data.get("previous")
        module = _module_of(name) if isinstance(name, str) else None
        if module is None or not isinstance(previous, str) or not previous.startswith(f"{name} @ git+"):
            journal.unlink(missing_ok=True)
            continue
        problem = check(module)
        if problem is None:
            journal.unlink(missing_ok=True)
            continue
        print(f"{name}: an earlier installation did not finish and it does not start ({problem})", file=sys.stderr)
        _go_back(name, module, previous, runner=runner, check=check, journal=journal)


def install_updaters(pyproject: Path, root: Path | None, *, installed, runner=subprocess.run, only: str | None = None, dry_run: bool = False, allow_downgrade: bool = False,
                     check=None, current=None, extra: list[Pin] | None = None) -> int:
    """Installs the pinned updaters one by one. `root` is the folder of the local repositories, or None to take them from the address of each pin.
    `extra` are the ones of the person's list: the address of each is its own folder or https address, whatever `root` says.

    An updater newer than its pin is left as it is unless `allow_downgrade`. After each one its command line must start; when it does not, or pip fails and
    leaves it broken, the one that was there is installed again. 0 when every one is done or left, 1 when one could not be."""
    check = check or rollback.module_start_problem
    current = current or installed_source
    if not dry_run:
        recover_updater(runner=runner, check=check)
    extra = extra or []
    pins = []
    if pyproject.is_file() or not extra:
        try:
            pins = read_pins(pyproject.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeDecodeError) as error:
            print(f"{pyproject} cannot be read as UTF-8 text: {error}", file=sys.stderr)
            return 1
    pins = [pin for pin in [*pins, *extra] if only is None or pin.name == only]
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
        listed = pin in extra
        if listed and pin.url.startswith("https://"):
            address = pin.url
        elif root is None and not listed:
            address = pin.url + ".git"
        else:
            folder = Path(pin.url).expanduser() if listed else root / repository_of(pin)
            if not has_commit(folder, pin.sha):
                print(f"FAIL {pin.name}: {folder} is not a repository that holds the pinned commit {pin.sha[:12]}", file=sys.stderr)
                failed += 1
                continue
            address = folder.resolve().as_uri()
        command = install_command(pin, address)
        # the build code of what is installed has no use for the person's GitHub token
        environment = {key: value for key, value in os.environ.items() if key.upper() not in ("GITHUB_TOKEN", "GH_TOKEN")}
        if dry_run:
            print(f"WOULD {pin.name} v{pin.version} from {address} at {pin.sha[:12]}")
            continue
        print(f"Installing {pin.name} v{pin.version} from {address} at {pin.sha[:12]} ...", flush=True)
        module = _module_of(pin.name)
        previous = current(pin.name)
        journal = journal_of(pin.name)
        # a record that is already there names the last one that worked: what is installed now may be the broken one
        if previous is not None and not journal.exists():
            rollback.write_json(journal, {"name": pin.name, "previous": previous})
        previous = read_settings(journal).get("previous") or previous
        code = runner(command, check=False, cwd=neutral_folder(), env=environment).returncode
        problem = None if module is None else check(module)
        if code == 0 and problem is None:
            journal.unlink(missing_ok=True)
            print(f"OK   {pin.name} v{pin.version}")
            continue
        failed += 1
        print(f"FAIL {pin.name}: {'pip did not install it' if code != 0 else 'it does not start: ' + problem}", file=sys.stderr)
        if problem is None:   # pip failed and left the one that was there
            journal.unlink(missing_ok=True)
        else:
            _go_back(pin.name, module, previous, runner=runner, check=check, journal=journal)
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
