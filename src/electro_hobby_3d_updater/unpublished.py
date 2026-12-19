# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - Ecosystems without an updater yet: unpublished.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""What can be said about an ecosystem that has no updater of its own yet: which of its repositories are in the workspace and the version each manifest holds, all
marked as having no published versions.

It only reads files of this computer: no network, no git, no GitHub API, and nothing is installed or changed. It is not an updater: when the ecosystem gets one,
its entry in ecosystems.py names it and this module is no longer used for it. Standard library only."""
from __future__ import annotations

import json
from pathlib import Path


def repositories(workspace: Path, manifest_file: str) -> list[tuple[str, str]]:
    """(folder name, version of its manifest) of every repository directly inside `workspace` that holds `manifest_file`, by name. A manifest that cannot
    be read shows "?" as the version; a workspace that cannot be read holds nothing."""
    try:
        folders = sorted((path for path in workspace.iterdir() if (path / manifest_file).is_file()), key=lambda path: path.name)
    except OSError:
        return []
    return [(folder.name, _version(folder / manifest_file)) for folder in folders]


def _version(manifest: Path) -> str:
    try:
        value = json.loads(manifest.read_text(encoding="utf-8-sig")).get("version")
    except (OSError, ValueError, AttributeError):
        return "?"
    return value if isinstance(value, str) and value else "?"
