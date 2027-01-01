# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - The ecosystems: ecosystems.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The one place that names JuanenRac's (Electro Hobby 3D) independent
software ecosystems, in the order they are shown everywhere, and which
installed package/CLI module answers for each one. Adding an ecosystem is one
entry here - main.py itself never hardcodes an ecosystem name. The person can add
more of his own (extras.py), and ask for the ones found installed (plugins.py);
both are off from the start. An ecosystem marked `no_releases` has an
updater but no published release yet, and that is said wherever it is shown.
TOOLS has no updater package: its command line is a module of this tool
(tools_ecosystem.py), so it has a module but no distribution nor repository."""
from __future__ import annotations

from dataclasses import dataclass

from . import extras, plugins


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

    #: Found at run time (plugins.py): it has no pin in pyproject.toml, and says itself how it is shown.
    plugin: bool = False
    #: The line under its name in the window, one (language code, text) per language. Plugins only.
    tags: tuple[tuple[str, str], ...] = ()
    #: Its colour, and the colours of the bar at the top of its card. Plugins only.
    accent: str = ""
    stripes: tuple[str, ...] = ()
    #: From the list of the person (extras.py), and where `install-updaters` takes it from when the list says so.
    extra: bool = False
    source: str | None = None
    commit: str | None = None
    version: str | None = None

    @property
    def pinned(self) -> bool:
        """Has an updater package of its own."""
        return self.distribution is not None

    @property
    def built_in(self) -> bool:
        """Its command line is a module of this tool."""
        return not self.pinned


def _from_plugin(found: dict) -> Ecosystem:
    key = found["key"]
    package = key.replace("-", "_") + "_updater"
    extra = found.get("extra", False)
    return Ecosystem(
        key, found["display_name"], f"{package}.main", f"{key}.project.json", f"{key}-updater", None if extra else f"{key.upper()}-UPDATER", found["preview_actions"],
        no_releases=found["no_releases"], plugin=True, tags=found["tags"], accent=found["accent"], stripes=found["stripes"],
        extra=extra, source=found.get("source"), commit=found.get("commit"), version=found.get("version"),
    )


def build_ecosystems(found: list[dict]) -> tuple[Ecosystem, ...]:
    """The ones this tool has by itself, then the added ones (found installed or listed by the person), and TOOLS last."""
    own = (
        Ecosystem("hydra-umc", "HYDRA-UMC", "hydra_umc_updater.main", "hydra-umc.project.json", "hydra-umc-updater", "HYDRA-UMC-UPDATER"),
        Ecosystem("urtc", "URTC", "urtc_updater.main", "urtc.project.json", "urtc-updater", "URTC-UPDATER"),
        Ecosystem("armor", "A.R.M.O.R.", "armor_updater.main", "armor.project.json", "armor-updater", "ARMOR-UPDATER"),
        Ecosystem("eh3d", "EH3D", "eh3d_updater.main", "eh3d.project.json", "eh3d-updater", "EH3D-UPDATER", ("install", "update")),
    )
    tools = Ecosystem("tools", "TOOLS", "electro_hobby_3d_updater.tools_ecosystem", "electro-hobby-3d.project.json", None, None, ("install", "update"), own_folder=True)
    taken = {item.key for item in own} | {tools.key, "all"}
    return (*own, *(_from_plugin(item) for item in found if item["key"] not in taken), tools)


ECOSYSTEMS: tuple[Ecosystem, ...] = build_ecosystems(extras.merge(plugins.discover(), extras.load()[0]))

#: The ecosystems whose updater is a package of its own (pinned in pyproject.toml, or an added one).
PINNED: tuple[Ecosystem, ...] = tuple(ecosystem for ecosystem in ECOSYSTEMS if ecosystem.pinned)

ECOSYSTEMS_BY_KEY: dict[str, Ecosystem] = {ecosystem.key: ecosystem for ecosystem in ECOSYSTEMS}
