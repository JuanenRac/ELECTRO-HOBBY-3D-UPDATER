# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - The seven ecosystems: ecosystems.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The one place that names JuanenRac's (Electro Hobby 3D) seven independent
software ecosystems, in the order they are shown everywhere, and which
installed package/CLI module answers for each one. Adding an ecosystem is one
entry here - main.py itself never hardcodes an ecosystem name. An ecosystem
marked `no_releases` has an updater but no published release yet, and that is
said wherever it is shown. TOOLS has no updater package: its command line is a module of
this tool (tools_ecosystem.py), so it has a module but no distribution nor
repository."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Ecosystem:
    #: The `--ecosystem` CLI value - short, stable, never localized.
    key: str
    #: Human-readable name for status output and the About text.
    display_name: str
    #: The installed package's own CLI module, run as `python -m MODULE
    #: --cli ...` - never imported directly (see main.py's own module
    #: docstring for why: four independent argparse CLIs sharing one
    #: process's sys.argv/sys.exit would corrupt each other).
    module: str
    #: The manifest filename this ecosystem's own updater discovers by -
    #: purely informational here (status --help text), matched inside
    #: that ecosystem's own updater, never re-checked by this dispatcher.
    manifest_file: str
    #: The pip distribution name of that updater (`versions` reads its
    #: installed version) and its GitHub repository (`versions` reads the
    #: latest version from that repository's own pyproject.toml).
    distribution: str | None
    repository: str | None
    #: The actions (`install`, `update`) whose own CLI accepts `--preview`, which shows what would be done and changes nothing. Every updater accepts `--no-build`.
    preview_actions: tuple[str, ...] = ()

    #: A folder of its own to install into: the workspace of the source checkouts is not forced on it.
    own_folder: bool = False

    #: No repository of the ecosystem has a published release yet, so its updater installs nothing on its default channel. It is said before every action.
    no_releases: bool = False

    @property
    def pinned(self) -> bool:
        """Has an updater package of its own, pinned in pyproject.toml."""
        return self.distribution is not None

    @property
    def built_in(self) -> bool:
        """Its command line is a module of this tool."""
        return not self.pinned


ECOSYSTEMS: tuple[Ecosystem, ...] = (
    Ecosystem("hydra-umc", "HYDRA-UMC", "hydra_umc_updater.main", "hydra-umc.project.json", "hydra-umc-updater", "HYDRA-UMC-UPDATER"),
    Ecosystem("urtc", "URTC", "urtc_updater.main", "urtc.project.json", "urtc-updater", "URTC-UPDATER"),
    Ecosystem("armor", "A.R.M.O.R.", "armor_updater.main", "armor.project.json", "armor-updater", "ARMOR-UPDATER"),
    Ecosystem("eh3d", "EH3D", "eh3d_updater.main", "eh3d.project.json", "eh3d-updater", "EH3D-UPDATER", ("install", "update")),
    Ecosystem("synwave", "SYNWAVE", "synwave_updater.main", "synwave.project.json", "synwave-updater", "SYNWAVE-UPDATER", no_releases=True),
    Ecosystem("nexuswave", "NEXUSWAVE", "nexuswave_updater.main", "nexuswave.project.json", "nexuswave-updater", "NEXUSWAVE-UPDATER", no_releases=True),
    Ecosystem("tools", "TOOLS", "electro_hobby_3d_updater.tools_ecosystem", "electro-hobby-3d.project.json", None, None, ("install", "update"), own_folder=True),
)

#: The ecosystems whose updater is a package pinned in pyproject.toml.
PINNED: tuple[Ecosystem, ...] = tuple(ecosystem for ecosystem in ECOSYSTEMS if ecosystem.pinned)

ECOSYSTEMS_BY_KEY: dict[str, Ecosystem] = {ecosystem.key: ecosystem for ecosystem in ECOSYSTEMS}
