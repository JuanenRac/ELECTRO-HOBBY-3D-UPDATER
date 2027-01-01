# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - Start check and way back: rollback.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Whether a new version starts, and how the previous one is put back when it does not.

The check runs the program only far enough to show that it loads (a version and a help text), in a process of its own, with a time limit and with the
monitor's folders of configuration, data and logs pointed at an empty scratch folder. It starts no server and reads nothing of the person.

Before an update the whole installation is copied aside, and a small journal says what is going on, so an update that is cut (power, a killed process) is
undone at the next run. Nothing of the person is deleted: the version that failed is moved to `.failed/` and the copies of earlier versions stay in `.previous/`.

Standard library only."""
from __future__ import annotations

import contextlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from .children import CAPTURED_TEXT, child_environment, module_command, neutral_folder

#: Seconds a start check may take when `start_timeout_seconds` is not set.
DEFAULT_START_TIMEOUT = 60.0
PREVIOUS = ".previous"
FAILED = ".failed"

PHASE_UPDATING = "updating"    # the updater is at work: an installation found like this may be half written
PHASE_UPDATED = "updated"      # the updater ended well: only the start check is left
PHASE_RESTORING = "restoring"  # the previous version is being put back

_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class RollbackError(Exception):
    """The previous version could not be kept or put back."""


def _run(command: list[str], *, environment: dict[str, str], folder: str, timeout: float) -> tuple[int, str]:
    try:
        result = subprocess.run(command, capture_output=True, env=environment, cwd=folder, timeout=timeout, check=False, creationflags=_NO_WINDOW,
                                stdin=subprocess.DEVNULL, **CAPTURED_TEXT)
    except subprocess.TimeoutExpired:
        return -1, f"did not answer within {timeout:.0f} seconds"
    except OSError as error:
        return -1, str(error)
    lines = (result.stderr or result.stdout or "").strip().splitlines()
    return result.returncode, (result.stdout or "") if result.returncode == 0 else (lines[-1][:200] if lines else f"exit code {result.returncode}")


def monitor_start_problem(product: Path, version: str, scratch: Path, *, timeout: float = DEFAULT_START_TIMEOUT) -> str | None:
    """None when the monitor in `product` starts and says it is `version`; else why not."""
    environment = child_environment(captured=True)
    for kind in ("CONFIG", "DATA", "LOGS", "AI"):
        environment[f"MONITOR_{kind}_DIR"] = str(scratch / kind.lower())
    for script, argument in (("monitor_cli.py", "--version"), ("actions_monitor.py", "--help")):
        entry = product / "bin" / script
        if not entry.is_file():
            return f"bin/{script} is missing"
        code, text = _run([sys.executable, "-I", "-B", str(entry), argument], environment=environment, folder=str(scratch), timeout=timeout)
        if code != 0:
            return f"bin/{script} {argument}: {text}"
        if argument == "--version" and version not in text.split():
            return f"bin/{script} does not say it is version {version}"
    return None


def module_start_problem(module: str, *, timeout: float = DEFAULT_START_TIMEOUT) -> str | None:
    """None when the command line of an installed updater loads and prints its help."""
    code, text = _run([*module_command(module), "--cli", "--help"], environment=child_environment(captured=True), folder=neutral_folder(), timeout=timeout)
    return None if code == 0 else text


def write_json(path: Path, data: dict) -> None:
    """Written aside and moved into place, so a cut leaves the old file or the new one."""
    aside = path.with_name(path.name + ".new")
    with open(aside, "w", encoding="utf-8") as handle:
        handle.write(json.dumps(data, indent=2) + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(aside, path)


def journal_path(root: Path, project: str) -> Path:
    return root / f".update-{project}.json"


def read_journal(root: Path, project: str) -> dict | None:
    path = journal_path(root, project)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not all(isinstance(data[key], str) for key in ("from", "to", "previous", "phase")):
            raise ValueError("a value is not text")
    except FileNotFoundError:
        return None
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise RollbackError(f"{path} cannot be read ({error}): look at {root / PREVIOUS} and then remove the file") from None
    return data


def _free_name(folder: Path, stem: str) -> Path:
    number = 1
    while (folder / f"{stem}-{number}").exists():
        number += 1
    return folder / f"{stem}-{number}"


def keep_previous(root: Path, project: str, version: str, target_version: str) -> Path:
    """Copies the installation aside and then opens the journal. The copy gets its name only when it is whole."""
    holder = root / PREVIOUS
    holder.mkdir(parents=True, exist_ok=True)
    copy = _free_name(holder, f"{project}-{version}")
    partial = copy.with_name(copy.name + ".partial")
    shutil.rmtree(partial, ignore_errors=True)   # what a cut left of an earlier copy
    try:
        shutil.copytree(root / project, partial, symlinks=True)
        os.replace(partial, copy)
    except (OSError, shutil.Error) as error:
        shutil.rmtree(partial, ignore_errors=True)
        raise RollbackError(f"the installed version could not be copied aside, so nothing was updated: {str(error)[:200]}") from None
    write_json(journal_path(root, project), {"from": version, "to": target_version, "previous": copy.name, "phase": PHASE_UPDATING})
    return copy


def set_phase(root: Path, project: str, phase: str) -> None:
    data = read_journal(root, project)
    if data is not None:
        write_json(journal_path(root, project), {**data, "phase": phase})


def close(root: Path, project: str, *, drop_copy: bool = False) -> None:
    """Ends the journal. `drop_copy` removes the copy made for this update, only when the installation was not changed."""
    data = read_journal(root, project)
    journal_path(root, project).unlink(missing_ok=True)
    if drop_copy and data is not None:
        shutil.rmtree(root / PREVIOUS / Path(data["previous"]).name, ignore_errors=True)


def restore(root: Path, project: str) -> str:
    """Puts the previous version back. It can be cut at any step and run again. Returns the version put back."""
    data = read_journal(root, project)
    if data is None:
        raise RollbackError(f"{project}: there is no update to undo")
    target, copy = root / project, root / PREVIOUS / Path(data["previous"]).name
    if copy.is_dir():
        try:
            set_phase(root, project, PHASE_RESTORING)
            if target.exists():
                holder = root / FAILED
                holder.mkdir(parents=True, exist_ok=True)
                os.rename(target, _free_name(holder, f"{project}-{data['to']}"))
            os.rename(copy, target)
        except OSError as error:
            raise RollbackError(f"{project}: the previous version could not be put back ({error}). Stop the program if it is running and run the update again; "
                                f"the copy is in {copy}") from None
    elif not (data["phase"] == PHASE_RESTORING and target.is_dir()):
        raise RollbackError(f"{project}: the copy of the previous version ({copy}) is not there")
    journal_path(root, project).unlink(missing_ok=True)
    return data["from"]


#: The folders of an installation where the person's own configuration and data are written.
PERSONAL = ("config", "data")


def carry_newer(root: Path, project: str, failed_version: str, since_ns: int) -> list[str]:
    """Copies into the restored installation the files of `config` and `data` that the version moved to `.failed/` wrote after `since_ns`.
    A file of the restored version that would be replaced is kept beside it. Returns what was copied."""
    holder, target = root / FAILED, root / project
    moved = sorted(holder.glob(f"{project}-{failed_version}-*"), key=lambda path: int(path.name.rsplit("-", 1)[1]))
    if not moved:
        return []
    source, carried = moved[-1], []
    for folder in PERSONAL:
        for path in sorted((source / folder).rglob("*")):
            if path.is_symlink() or not path.is_file() or path.stat().st_mtime_ns <= since_ns:
                continue
            relative = path.relative_to(source)
            there = target / relative
            if there.is_file():
                if there.read_bytes() == path.read_bytes():
                    continue
                shutil.copy2(there, _free_name(there.parent, there.name + ".before-update"))
            there.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, there)
            carried.append(relative.as_posix())
    return carried


@contextlib.contextmanager
def locked(root: Path, project: str):
    """One run at a time for a project. The system frees the lock when the process ends, however it ends."""
    root.mkdir(parents=True, exist_ok=True)
    with open(root / f".lock-{project}", "a+b") as handle:
        try:
            if os.name == "nt":
                import msvcrt

                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise RollbackError(f"{project}: another run is installing or updating it") from None
        try:
            yield
        finally:
            if os.name == "nt":
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
