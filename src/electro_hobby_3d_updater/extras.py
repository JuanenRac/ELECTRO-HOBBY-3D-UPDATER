# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - Extra updaters chosen by the person: extras.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Updaters the person lists in a file of his own. This tool ships with no such file, so there are none until he writes one.

The file is ``~/.electro_hobby_3d_updater_extras.json`` (``ELECTRO_HOBBY_3D_UPDATER_EXTRAS_FILE`` names another one)::

    {"extras": [{"name": "example-updater", "enabled": false,
                 "source": "D:/repositories/EXAMPLE-UPDATER", "commit": "<40 characters>", "version": "1.0.0"}]}

* ``name`` is ``<prefix>-updater``; its command line is ``python -m <prefix>_updater.main``.
* ``enabled`` must be ``true`` for it to be shown and run. Anything else leaves it off.
* ``source`` (a folder that holds its repository, or an ``https://`` address), ``commit`` (a whole commit id, never a
  branch) and ``version`` go together: with them ``install-updaters`` installs it. Without them it is one you install.
* ``display_name``, ``order``, ``tags``, ``accent``, ``stripes``, ``no_releases`` and ``preview_actions`` are the same
  as in the ``ecosystem.json`` of an updater found installed.

A wrong entry is left out and said. Standard library only."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

from . import plugins

ENVIRONMENT = "ELECTRO_HOBBY_3D_UPDATER_EXTRAS_FILE"
DEFAULT_PATH = Path.home() / ".electro_hobby_3d_updater_extras.json"

_COMMIT_RE = re.compile(r"^[0-9a-fA-F]{40}$")
_VERSION_RE = re.compile(r"^\d+(?:\.\d+){1,3}$")
_DESCRIPTION = ("display_name", "order", "tags", "accent", "stripes", "no_releases", "preview_actions")


def path() -> Path:
    chosen = os.environ.get(ENVIRONMENT, "").strip()
    return Path(chosen).expanduser() if chosen else DEFAULT_PATH


def _entry(raw: object, taken: set[str]) -> tuple[dict | None, str]:
    """One checked entry, or None and what is wrong with it."""
    if not isinstance(raw, dict):
        return None, "an entry is not an object"
    name = raw.get("name")
    match = plugins._NAME_RE.match(name) if isinstance(name, str) else None
    if match is None:
        return None, f"{name!r} is not a name of the form <prefix>-updater"
    if name in plugins.KNOWN or match.group(1) in ("all", "tools") or name in taken:
        return None, f"{name} is already there"
    source, commit, version = (raw.get(key) for key in ("source", "commit", "version"))
    if source is not None or commit is not None:
        if not (isinstance(source, str) and source.strip() and (source.startswith("https://") or "://" not in source)):
            return None, f"{name}: `source` is not a folder or an https address"
        if not (isinstance(commit, str) and _COMMIT_RE.match(commit)):
            return None, f"{name}: `commit` is not a whole commit id of 40 characters"
        if not (isinstance(version, str) and _VERSION_RE.match(version)):
            return None, f"{name}: `version` is missing or is not a version"
    description = {key: raw[key] for key in _DESCRIPTION if key in raw}
    return {
        "name": name, "key": match.group(1), "enabled": raw.get("enabled") is True, "description": description,
        "source": source, "commit": commit, "version": version if source is not None else None,
    }, ""


def load(file: Path | None = None) -> tuple[list[dict], list[str]]:
    """The entries of the file and what is wrong with it. No file is no entries and nothing wrong. Never raises."""
    file = path() if file is None else file
    try:
        data = json.loads(file.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return [], []
    except (OSError, ValueError) as error:
        return [], [f"{file} cannot be read: {error}"]
    items = data.get("extras") if isinstance(data, dict) else None
    if not isinstance(items, list):
        return [], [f"{file} has no `extras` list"]
    entries: list[dict] = []
    problems: list[str] = []
    for raw in items:
        entry, problem = _entry(raw, {item["name"] for item in entries})
        if entry is None:
            problems.append(f"{file}: {problem}")
        else:
            entries.append(entry)
    return entries, problems


def merge(found: list[dict], entries: list[dict]) -> list[dict]:
    """The updaters found installed, with the list of the person over them: an entry that is off hides its updater, one that
    is on adds it (or describes the installed one)."""
    listed = {entry["key"] for entry in entries}
    merged = [item for item in found if item["key"] not in listed]
    installed = {item["key"]: item for item in found}
    for entry in entries:
        if not entry["enabled"]:
            continue
        described = plugins._described(entry["key"], entry["description"])
        before = installed.get(entry["key"])
        if before is not None:
            described = {key: (value if key in entry["description"] else before[key]) for key, value in described.items()}
        merged.append({**described, "extra": True, "source": entry["source"], "commit": entry["commit"], "version": entry["version"]})
    return sorted(merged, key=lambda item: (item["order"], item["key"]))
