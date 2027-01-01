# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - Updaters found at run time: plugins.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Finds the other updaters that are installed in this Python, besides the ones pyproject.toml pins.

An installed distribution is taken when all of this is true:

* its name is ``<prefix>-updater`` and is not one this tool already has;
* its metadata names the maintainer of this tool as its author;
* its package ``<prefix>_updater`` has a ``main.py``, the command line every updater of the family has.

Nothing of it is imported: it is only ever run as ``python -m <package>.main``, like the others. The package may hold an
``ecosystem.json`` that says how to show it (every field is optional): ``display_name``, ``order``, ``tags`` (language code
to text), ``accent`` and ``stripes`` (``#rrggbb``), ``no_releases`` and ``preview_actions``.

It is on by default. ``ELECTRO_HOBBY_3D_UPDATER_PLUGINS=0`` in the environment, or ``"plugins": false`` in
``~/.electro_hobby_3d_updater_settings.json``, turns it off. Standard library only."""
from __future__ import annotations

import json
import os
import re
from importlib import metadata
from importlib.util import find_spec
from pathlib import Path
from typing import Iterable

AUTHOR = "electrohobby3d@gmail.com"
#: The updaters this tool has by itself, and this tool: never taken as a plugin.
KNOWN = ("hydra-umc-updater", "urtc-updater", "armor-updater", "eh3d-updater", "electro-hobby-3d-updater")
DESCRIPTOR = "ecosystem.json"
SETTINGS_PATH = Path.home() / ".electro_hobby_3d_updater_settings.json"

_NAME_RE = re.compile(r"^([a-z0-9]+(?:-[a-z0-9]+)*)-updater$")
_COLOUR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


def enabled() -> bool:
    value = os.environ.get("ELECTRO_HOBBY_3D_UPDATER_PLUGINS", "").strip().lower()
    if value:
        return value not in ("0", "false", "no", "off")
    try:
        settings = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return True
    return not (isinstance(settings, dict) and settings.get("plugins") is False)


def _package_folder(package: str) -> Path | None:
    try:
        spec = find_spec(package)
    except (ImportError, ValueError):
        return None
    for folder in (spec.submodule_search_locations or []) if spec else []:
        if (Path(folder) / "main.py").is_file():
            return Path(folder)
    return None


def _descriptor(folder: Path) -> dict:
    try:
        data = json.loads((folder / DESCRIPTOR).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _described(prefix: str, data: dict) -> dict:
    """The descriptor with every value checked; a value that is not what it should be is left out."""
    name = data.get("display_name")
    order = data.get("order")
    tags = data.get("tags")
    accent = data.get("accent")
    stripes = data.get("stripes")
    actions = data.get("preview_actions")
    return {
        "key": prefix,
        "display_name": name if isinstance(name, str) and 0 < len(name) <= 24 else prefix.upper(),
        "order": order if isinstance(order, int) else 1000,
        "tags": tuple((code, text) for code, text in tags.items() if isinstance(text, str)) if isinstance(tags, dict) else (),
        "accent": accent if isinstance(accent, str) and _COLOUR_RE.match(accent) else "",
        "stripes": tuple(colour for colour in stripes if isinstance(colour, str) and _COLOUR_RE.match(colour)) if isinstance(stripes, list) else (),
        "no_releases": data.get("no_releases") is True,
        "preview_actions": tuple(action for action in ("install", "update") if isinstance(actions, list) and action in actions),
    }


def discover(distributions: Iterable | None = None) -> list[dict]:
    """The plugins of this Python, in their own order (`order` of the descriptor, then the name). Never raises for a damaged one."""
    if not enabled():
        return []
    found: dict[str, dict] = {}
    for distribution in metadata.distributions() if distributions is None else distributions:
        try:
            info = distribution.metadata
            name = re.sub(r"[-_.]+", "-", info["Name"] or "").lower()
            author = f"{info.get('Author-email') or ''} {info.get('Author') or ''}"
        except (OSError, UnicodeDecodeError, TypeError, KeyError, AttributeError):
            continue
        match = _NAME_RE.match(name)
        if match is None or name in KNOWN or name in found or AUTHOR not in author:
            continue
        folder = _package_folder(name.replace("-", "_"))
        if folder is not None:
            found[name] = _described(match.group(1), _descriptor(folder))
    return sorted(found.values(), key=lambda item: (item["order"], item["key"]))
