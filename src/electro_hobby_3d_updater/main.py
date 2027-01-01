# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - Entry point: main.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
#
# This tool is deliberately a THIN dispatcher, never a fourth
# implementation of manifest discovery/install/update: `--ecosystem
# <ecosystem>` picks which of the independent ecosystem updaters
# (hydra_umc_updater, urtc_updater, armor_updater, eh3d_updater, and any other
# that plugins.py finds installed) actually does the work, and this process runs it as a
# genuinely separate Python interpreter subprocess (`python -m <module>
# --cli ...`) - never imports its `main()` function directly into this
# same process. Independent argparse CLIs, each free to call
# `sys.exit()` and each parsing its own `sys.argv`, would corrupt each
# other if composed in-process; a subprocess is the same isolation a user
# gets running each command by hand, and is trivially testable by
# replacing the `runner` this module's own `dispatch()` calls.
#
# An ecosystem marked as having no published release yet says so before each of
# its actions, because on its default channel its updater installs nothing.
#
# TOOLS has no updater package either: tools_ecosystem.py, a module of this
# tool, installs the releases of its repositories and is run the same way.
#
# `status --ecosystem all` is the one thing this tool does that no single
# sub-updater does on its own: run all of them (in parallel - they are
# independent processes - with each one's output printed whole and in a
# fixed order) and report which ones failed, without stopping at the first.
# `versions` shows which version of each sub-updater is installed and
# warns when one is behind the latest on GitHub. `install`/`update` always
# need exactly one ecosystem and one project name - there is no "update
# everything across every ecosystem" here, same non-negotiable stance
# each sub-updater's own CLI already takes for its own projects.
#
# `--workspace` MUST be forwarded explicitly - found for real while first
# exercising this tool end to end: every sub-updater's own
# `default_workspace_root()` resolves to ITS OWN package's parent
# directory (`Path(__file__).resolve().parents[3]`), correct only when
# that sub-updater is run from its own local sibling checkout. Once it is
# installed as a regular dependency of THIS project instead (this
# project's own `pyproject.toml` pulls them straight from GitHub),
# that heuristic resolves to somewhere under THIS project's own `.venv`,
# not the user's real workspace - silently discovering zero projects
# instead of failing loudly. Defaulting `--workspace` here to this
# project's own parent directory (the same depth, `parents[3]` from this
# file) and always forwarding it fixes that for the common case where
# ELECTRO-HOBBY-3D-UPDATER itself is checked out as a sibling of every
# other real repository, the same layout every sub-updater already
# assumes; `--workspace` stays overridable for anything else.
# =============================================================================
from __future__ import annotations

import argparse
import http.client
import os
import re
import subprocess
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, wait
from importlib import metadata
from pathlib import Path

from . import __version__, extras, local
from .children import CAPTURED_TEXT, child_environment, module_command, neutral_folder, print_whatever_the_console_holds
from .ecosystems import ECOSYSTEMS, ECOSYSTEMS_BY_KEY, PINNED
from .pins import Pin, version_tuple

#: Exit codes of the suite's command-line tools: 2 = done with warnings, 64 = wrong use.
EXIT_FAILED = 1
EXIT_WARNINGS = 2
EXIT_USAGE = 64
EXIT_INTERRUPTED = 130
#: Set to 1 to answer "yes" to the question `install` and `update` ask (the same as --yes).
ASSUME_YES = "ELECTRO_HOBBY_3D_UPDATER_ASSUME_YES"
#: Seconds `install` and `update` may take. It is longer than the longest build limit the updaters give themselves.
CHANGE_TIMEOUT = 7200.0
#: The repository of this tool, for its own line in `versions`.
OWN_REPOSITORY = "ELECTRO-HOBBY-3D-UPDATER"
#: What a project name may look like; one that starts with a hyphen would be read as an option by the sub-updater.
_PROJECT_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

ECOSYSTEM_KEYS = tuple(ecosystem.key for ecosystem in ECOSYSTEMS)
#: The commands only EH3D-UPDATER has.
EH3D_ACTIONS = ("check", "restore-backup", "clean-backups", "signature", "source")
#: Those of them that the TOOLS programs have too.
TOOLS_ACTIONS = ("restore-backup", "clean-backups")


def default_workspace_root() -> Path:
    """This project's own parent directory - see this module's header
    comment for why forwarding it explicitly to every sub-updater call is
    required, not optional.

    Only a source checkout (src/electro_hobby_3d_updater/ inside a folder that holds this project's own manifest) has the sibling layout;
    installed as a normal package the parents point into the Python installation, which must never be used as a workspace."""
    here = Path(__file__).resolve()
    if (here.parents[2] / "electro-hobby-3d.project.json").is_file():
        return here.parents[3]
    return Path.cwd()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="electro-hobby-3d-updater",
        description=(
            "Detects, installs, and updates JuanenRac's (Electro Hobby 3D) ecosystems - "
            f"{', '.join(ecosystem.display_name for ecosystem in ECOSYSTEMS)} - by delegating to each ecosystem's own dedicated updater. "
            "TOOLS has no updater package: this tool installs the releases of its repositories."
        ),
    )
    parser.add_argument("--version", action="version", version=f"electro-hobby-3d-updater {__version__}")
    subparsers = parser.add_subparsers(dest="action", required=True)

    status = subparsers.add_parser("status", help="what's installed, what version, what's on GitHub")
    status.add_argument(
        "--ecosystem",
        required=True,
        choices=(*ECOSYSTEM_KEYS, "all"),
        help="which ecosystem to check, or 'all' for every one of them",
    )
    status.add_argument("--offline", action="store_true", help="skip the GitHub check for every ecosystem run")
    status.add_argument("--workspace", help="Workspace root each ecosystem is scanned under (default: this tool's own parent directory). With `all` it is not the folder of the TOOLS programs.")
    status.add_argument("--tools-folder", help="the folder the TOOLS programs are installed in (default: `tools_folder` of the settings)")
    status.add_argument("--timeout-seconds", type=float, default=900.0, help="stop an updater that has not finished after this long (0 = no limit; default 900)")

    for action_name, help_text in (
        ("install", "clone + build one project that isn't installed yet"),
        ("update", "pull + rebuild one project that IS installed"),
    ):
        action_parser = subparsers.add_parser(action_name, help=help_text)
        action_parser.add_argument("--ecosystem", required=True, choices=ECOSYSTEM_KEYS, help="which ecosystem's own updater owns this project")
        action_parser.add_argument("project", help="the exact project/repository name, as that ecosystem's own manifest declares it")
        action_parser.add_argument("--workspace", help="Workspace root (default: this tool's own parent directory).")
        action_parser.add_argument("--timeout-seconds", type=float, default=CHANGE_TIMEOUT, help=f"stop an updater that has not finished after this long (0 = no limit; default {CHANGE_TIMEOUT:.0f})")
        action_parser.add_argument("--yes", action="store_true", help=f"do not ask before starting (also {ASSUME_YES}=1); without a terminal nothing is run unless this is given")
        action_parser.add_argument("--no-build", action="store_true", help="clone or pull only: skip the project's own build check (every ecosystem's updater accepts it)")
        action_parser.add_argument("--preview", action="store_true", help="show what would be done and change nothing (only for the ecosystems whose updater has it; others are refused with exit code 64)")

    versions = subparsers.add_parser("versions", help="installed version of each ecosystem's updater, and whether it is behind the source (the local repositories by default)")
    versions.add_argument("--offline", action="store_true", help="only show the installed versions, ask no source")

    pins = subparsers.add_parser("pins", help="compare the commits pinned in pyproject.toml with the latest tag of each updater (only informs)")
    pins.add_argument("--pyproject", help="the pyproject.toml to read (default: the one of this project's checkout)")

    updaters = subparsers.add_parser("install-updaters", help="install the pinned updaters from the local repositories (no GitHub), each at exactly its pinned commit")
    updaters.add_argument("--ecosystem", choices=tuple(ecosystem.key for ecosystem in PINNED), help="only this ecosystem's updater (default: every one that exists)")
    updaters.add_argument("--pyproject", help="the pyproject.toml to read the pins from (default: the one of this project's checkout)")
    updaters.add_argument("--dry-run", action="store_true", help="only show what would be installed")
    updaters.add_argument("--allow-downgrade", action="store_true", help="install the pinned version also over a newer installed one")

    _add_eh3d_actions(subparsers)
    return parser


def _add_eh3d_actions(subparsers) -> None:
    """The commands of EH3D-UPDATER that the other updaters do not have. Each is handed over as it is."""
    added = {}
    for action_name, help_text, workspace in (
        ("check", "EH3D: only say what can be updated (exit 10 when something can)", True),
        ("restore-backup", "EH3D and TOOLS: put a kept previous installation of one project back", True),
        ("clean-backups", "EH3D and TOOLS: remove the kept previous installations", True),
        ("signature", "EH3D: show or set whether updates must be signed", False),
        ("source", "EH3D: show or set where updates come from", False),
    ):
        action = added[action_name] = subparsers.add_parser(action_name, help=help_text)
        if action_name in TOOLS_ACTIONS:
            action.add_argument("--ecosystem", required=True, choices=("eh3d", "tools"), help="EH3D-UPDATER and the TOOLS programs have this command")
        else:
            action.add_argument("--ecosystem", required=True, choices=("eh3d",), help="only EH3D-UPDATER has this command")
        if workspace:
            action.add_argument("--workspace", help="Workspace root (default: this tool's own parent directory).")
        action.add_argument("--timeout-seconds", type=float, default=900.0, help="stop the updater if it has not finished after this long (0 = no limit; default 900)")
    added["check"].add_argument("--notify", action="store_true", help="also show a desktop notification when updates are available")
    added["check"].add_argument("--quiet", action="store_true", help="print nothing when everything is up to date")
    added["check"].add_argument("--profile", help="only the projects of this station profile")
    added["restore-backup"].add_argument("project", help="the exact project name")
    added["restore-backup"].add_argument("--list", action="store_true", help="only list the kept previous installations")
    added["restore-backup"].add_argument("--backup", help="the name of the one to put back (default: the newest)")
    added["clean-backups"].add_argument("--keep", type=int, default=0, help="previous installations to keep per project (default: 0)")
    added["clean-backups"].add_argument("--dry-run", action="store_true", help="only list what would be removed")
    added["signature"].add_argument("--set", dest="choice", choices=("release", "warn", "require"), help="save this choice")
    added["source"].add_argument("--set", dest="choice", choices=("packages", "releases", "github"), help="save this choice (`releases` needs an EH3D-UPDATER newer than 0.1.4)")
    added["source"].add_argument("--packages-root", metavar="DIR", help="the folder of releases (empty: the default)")
    added["source"].add_argument("--install-dir", metavar="DIR", help="where releases are installed (empty: the default)")


def _eh3d_arguments(args: argparse.Namespace) -> list[str]:
    """The options of an EH3D command. A value goes attached with `=`, so one that starts with a hyphen is not read as another option."""
    words = [args.project] if args.action == "restore-backup" else []
    for flag, name in (("--notify", "notify"), ("--quiet", "quiet"), ("--list", "list"), ("--dry-run", "dry_run")):
        if getattr(args, name, False):
            words.append(flag)
    for flag, name in (("--profile", "profile"), ("--backup", "backup"), ("--keep", "keep"), ("--set", "choice")):
        value = getattr(args, name, None)
        if value is not None:
            words.append(f"{flag}={value}")
    for flag, name in (("--packages-root", "packages_root"), ("--install-dir", "install_dir")):
        value = getattr(args, name, None)
        if value is not None:
            # made absolute here: the updater is run from another folder than this one
            words.append(f"{flag}={os.path.abspath(os.path.expanduser(value)) if value else ''}")
    return words


def _command_for(ecosystem_key: str, args: argparse.Namespace) -> list[str]:
    ecosystem = ECOSYSTEMS_BY_KEY[ecosystem_key]
    command = [*module_command(ecosystem.module), "--cli", args.action]
    if args.action in TOOLS_ACTIONS and ecosystem.built_in:
        command += _eh3d_arguments(args)
    elif args.action in EH3D_ACTIONS:
        command += _eh3d_arguments(args)
        if args.action in ("signature", "source"):
            return command
    elif args.action == "status":
        if getattr(args, "offline", False):
            command.append("--offline")
        if ecosystem.built_in:
            # the folder of the source checkouts is not the folder of these programs: only an explicit one is given
            given = getattr(args, "tools_folder", None) or (getattr(args, "workspace", None) if args.ecosystem != "all" else None)
            return command + (workspace_arguments(ecosystem_key, given) if given else [])
    else:
        command.append(args.project)
        if getattr(args, "no_build", False):
            command.append("--no-build")
        if getattr(args, "preview", False):
            command.append("--preview")
        if ecosystem.built_in and getattr(args, "yes", False):   # only an explicit --yes: else the monitor's updater shows its plan and asks
            command.append("--yes")
    return command + workspace_arguments(ecosystem_key, getattr(args, "workspace", None))


def workspace_arguments(ecosystem_key: str, chosen_workspace: str | None) -> list[str]:
    """The `--workspace` of a sub-updater run: the one the person gave, else the default. EH3D-UPDATER installing from releases keeps its own install
    folder: giving it the folder of the source checkouts would make it install there."""
    if chosen_workspace:
        # made absolute here: the updater is run from another folder than this one
        # on Windows a folder with a root and no drive (`\\projects`) belongs to the drive of this folder, not to the one of the folder the updater runs from
        keep = os.name != "nt" and Path(chosen_workspace).root
        return ["--workspace", chosen_workspace if keep else os.path.abspath(chosen_workspace)]
    if ECOSYSTEMS_BY_KEY[ecosystem_key].own_folder:
        return []
    if ecosystem_key == "eh3d" and local.eh3d_uses_releases(installed_version("eh3d-updater"), EH3D_SETTINGS_PATH):
        return []
    return ["--workspace", str(default_workspace_root())]


def _timeout(args: argparse.Namespace) -> float | None:
    """The limit for one sub-updater run: a git prompt waiting for a credential, or a hung
    network, must not block this command for ever. 0 or less means no limit."""
    value = getattr(args, "timeout_seconds", None)
    return value if value and value > 0 else None


def _say_no_releases(ecosystem) -> None:
    """What the person must know before reading what an updater answers for an ecosystem that has published nothing."""
    if ecosystem.no_releases:
        print(f"{ecosystem.display_name}: no published releases yet; on its default channel its updater installs nothing", file=sys.stderr)
        sys.stderr.flush()


def _say_missing_extra(ecosystem) -> None:
    """An updater of the person's list that is not installed yet: its run will fail, and this says what to do."""
    if ecosystem.extra and installed_version(ecosystem.distribution) is None:
        how = f"run `install-updaters --ecosystem {ecosystem.key}`" if ecosystem.source else "install it in this Python"
        print(f"{ecosystem.display_name}: not installed; {how}", file=sys.stderr)
        sys.stderr.flush()


def _confirm(args: argparse.Namespace) -> int:
    """0 when the person wants the project installed or updated; else the exit code to end with, and nothing is run."""
    if getattr(args, "yes", False) or os.environ.get(ASSUME_YES) == "1":
        return 0
    name = ECOSYSTEMS_BY_KEY[args.ecosystem].display_name
    chosen = workspace_arguments(args.ecosystem, args.workspace)
    folder = chosen[1] if chosen else "the updater's own folder"
    what = f"{args.action} {args.project} ({name}) in {folder}"
    if not (sys.stdin is not None and sys.stdin.isatty()):
        print(f"{what}: this needs a confirmation and there is no terminal to ask in; run it again with --yes. Nothing was run", file=sys.stderr)
        return EXIT_USAGE
    try:
        answer = input(f"{what}? [y/N] ")
    except EOFError:
        answer = ""
    if answer.strip().lower() in ("y", "yes"):
        return 0
    print("nothing was run", file=sys.stderr)
    return EXIT_FAILED


def _run_one(ecosystem_key: str, args: argparse.Namespace, *, runner) -> int:
    ecosystem = ECOSYSTEMS_BY_KEY[ecosystem_key]
    name = ecosystem.display_name
    print(f"=== {name} ===", file=sys.stderr)
    _say_no_releases(ecosystem)
    _say_missing_extra(ecosystem)
    environment = child_environment(captured=False)
    if ecosystem_key == "eh3d" and args.action in ("install", "update"):
        environment["EH3D_UPDATER_ASSUME_YES"] = "1"   # the person has just been asked here
    try:
        return runner(_command_for(ecosystem_key, args), timeout=_timeout(args), env=environment, cwd=neutral_folder()).returncode
    except subprocess.TimeoutExpired:
        print(f"{name}: did not finish within {_timeout(args):.0f} seconds and was stopped (change it with --timeout-seconds)", file=sys.stderr)
        if args.action in ("install", "update"):
            print(f"{name}: the {args.action} may be half done; run `status --ecosystem {ecosystem_key}` before anything else", file=sys.stderr)
        return 1


class _TimedOut:
    """Stands in for a finished run whose updater had to be stopped."""

    returncode = 1
    stdout = ""

    def __init__(self, message: str) -> None:
        self.stderr = message + chr(10)


def _status_all(args: argparse.Namespace, *, runner) -> int:
    """The sub-updaters run at the same time (they are independent
    processes, and each one spends most of its time waiting on GitHub);
    their captured output is printed whole, one ecosystem after another in
    the fixed ECOSYSTEMS order, so the report reads the same as before."""
    def run(ecosystem):
        try:
            return runner(_command_for(ecosystem.key, args), capture_output=True, text=True, timeout=_timeout(args), env=child_environment(captured=True), cwd=neutral_folder(), **CAPTURED_TEXT)
        except subprocess.TimeoutExpired:
            return _TimedOut(f"{ecosystem.display_name}: did not finish within {_timeout(args):.0f} seconds and was stopped (change it with --timeout-seconds)")

    with ThreadPoolExecutor(max_workers=len(ECOSYSTEMS)) as pool:
        futures = [pool.submit(run, ecosystem) for ecosystem in ECOSYSTEMS]
        try:
            pending = set(futures)
            while pending:   # waited in short steps, so Ctrl+C is heard also on Windows
                pending = wait(pending, timeout=0.2).not_done
        except KeyboardInterrupt:
            stop_running()   # the updaters are in groups of their own: Ctrl+C does not reach them by itself
            raise
        results = {key: future.result() for key, future in zip(ECOSYSTEM_KEYS, futures, strict=True)}
    failed = []
    for ecosystem in ECOSYSTEMS:
        print(f"=== {ecosystem.display_name} ===", file=sys.stderr)
        _say_no_releases(ecosystem)
        _say_missing_extra(ecosystem)
        result = results[ecosystem.key]
        if getattr(result, "stdout", None):
            sys.stdout.write(result.stdout)
            sys.stdout.flush()
        if getattr(result, "stderr", None):
            sys.stderr.write(result.stderr)
        if result.returncode != 0:
            failed.append(ecosystem.display_name)
    if failed:
        print(f"FAILED: {', '.join(failed)}", file=sys.stderr)
        return 1
    return 0


def _version_tuple(text: str) -> tuple[int, ...]:
    return tuple(int(part) for part in re.findall(r"\d+", text)[:4])


DEFAULT_SOURCE_BASE = "https://raw.githubusercontent.com/JuanenRac"
SETTINGS_PATH = Path.home() / ".electro_hobby_3d_updater_settings.json"
EH3D_SETTINGS_PATH = Path.home() / ".eh3d_updater_settings.json"


def source_base() -> str:
    """Where `versions` reads the pyproject.toml of each updater: the environment
    variable ELECTRO_HOBBY_3D_UPDATER_SOURCE_BASE, else `source_base_url` in the
    settings file (~/.electro_hobby_3d_updater_settings.json), else the local
    repositories (`local_root`), or GitHub when `update_source` is `github`. An
    `https://` address serves `<base>/<repository>/main/pyproject.toml`; a folder
    of this computer holds `<base>/<repository>/pyproject.toml`. A mirror that is
    neither is not used."""
    settings = local.read_settings(SETTINGS_PATH)
    raw = os.environ.get("ELECTRO_HOBBY_3D_UPDATER_SOURCE_BASE") or settings.get("source_base_url")
    if isinstance(raw, str):
        text = raw.strip().rstrip("/\\")
        # `update_source` said to be local wins over a mirror on the network, here as everywhere else
        explicit = local.chosen("ELECTRO_HOBBY_3D_UPDATER_UPDATE_SOURCE", settings, "update_source").lower()
        if text.lower().startswith("https://") and len(text) > len("https://") and explicit != local.SOURCE_LOCAL:
            return text
        if text and Path(text).is_dir():
            return text
    if local.update_source(settings) == local.SOURCE_GITHUB:
        return DEFAULT_SOURCE_BASE
    return str(local.local_root(settings, default_workspace_root()))


def latest_version_on_github(repository: str) -> str | None:
    """The version in the repository's own pyproject.toml, from the source of
    `source_base` (the local repositories unless GitHub or a mirror is chosen),
    or None when it cannot be reached."""
    base = source_base()
    try:
        if base.lower().startswith("https://"):
            url = f"{base}/{repository}/main/pyproject.toml"
            request = urllib.request.Request(url, headers={"User-Agent": "electro-hobby-3d-updater"})
            with urllib.request.urlopen(request, timeout=15) as response:
                text = response.read(1 << 20).decode("utf-8", errors="replace")
        else:
            with open(Path(base) / repository / "pyproject.toml", "rb") as handle:
                text = handle.read(1 << 20).decode("utf-8", errors="replace")
    except (OSError, http.client.HTTPException):   # HTTPException: the answer was cut in the middle or was not HTTP
        return None
    match = re.search(r'^version\s*=\s*"([^"]+)"', text, re.M)
    return match.group(1) if match else None


def installed_version(distribution: str) -> str | None:
    try:
        return metadata.version(distribution)
    except metadata.PackageNotFoundError:
        return None


def show_versions(args: argparse.Namespace, *, installed=installed_version, latest=latest_version_on_github) -> int:
    """0 when nothing is behind, 2 when something is, 1 when an updater could not be checked."""
    behind = unknown = checked = 0
    for ecosystem in ECOSYSTEMS:
        if ecosystem.built_in:
            print(f"{ecosystem.display_name:<11} {'-':<18} part of this tool: `status --ecosystem {ecosystem.key}` compares each program with its newest release")
            continue
        have = installed(ecosystem.distribution)
        line = f"{ecosystem.display_name:<11} {ecosystem.distribution:<18} installed {have or 'NOT INSTALLED'}"
        if ecosystem.extra:   # no source is asked: the version in the person's list is the one to compare with
            if ecosystem.version:
                line += f"  listed {ecosystem.version}"
                if have is None or version_tuple(have) < version_tuple(ecosystem.version):
                    line += "  <- BEHIND your list: run install-updaters"
                    behind += 1
        elif not args.offline:
            newest = latest(ecosystem.repository)
            checked += 1
            if newest is None:
                line += "  (not found in the source)"
                unknown += 1
            else:
                line += f"  latest {newest}"
                if have is None or version_tuple(have) < version_tuple(newest):
                    line += "  <- BEHIND the source" if ecosystem.plugin else "  <- BEHIND the source: this tool pins each updater to a reviewed commit in pyproject.toml; update the pin there, then run install-updaters"
                    behind += 1
        if ecosystem.no_releases:
            line += "  (no published releases yet: it installs nothing on its default channel)"
        print(line)
    # this tool itself: an old copy holds old pins and would otherwise say that all is well
    own = f"{'this tool':<11} {'electro-hobby-3d-updater':<18} installed {__version__}"
    if not args.offline:
        newest = latest(OWN_REPOSITORY)
        if newest is None:
            own += "  (not found in the source)"
        else:
            own += f"  latest {newest}"
            if version_tuple(__version__) < version_tuple(newest):
                own += "  <- BEHIND the source: get the newer copy of this tool"
                behind += 1
    print(own)
    if unknown:
        print(f"{unknown} of {checked} updaters could not be checked", file=sys.stderr)
        return EXIT_FAILED
    return 0 if behind == 0 else EXIT_WARNINGS


def show_pins(args: argparse.Namespace, *, latest=None) -> int:
    """The pins of pyproject.toml against the latest tag of each repository. 0 when all are current, 2 (done with warnings) when one is behind, 1 when one could not be checked."""
    from .pins import check_pins, describe, latest_tag

    pyproject = Path(args.pyproject) if getattr(args, "pyproject", None) else Path(__file__).resolve().parents[2] / "pyproject.toml"
    if not pyproject.is_file():
        print(f"no pyproject.toml at {pyproject}", file=sys.stderr)
        return EXIT_USAGE
    if latest is None:
        settings = local.read_settings(SETTINGS_PATH)
        if local.update_source(settings) == local.SOURCE_GITHUB:
            latest = latest_tag
        else:
            root = local.local_root(settings, default_workspace_root())
            latest = lambda url: local.local_tag(root, url)  # noqa: E731
    try:
        reports = check_pins(pyproject, latest=latest)
    except (OSError, UnicodeDecodeError) as error:
        print(f"{pyproject} cannot be read as UTF-8 text: {error}", file=sys.stderr)
        return EXIT_USAGE
    if not reports:
        print(f"{pyproject} holds no pinned updater (damaged or not the file of this project)", file=sys.stderr)
        return EXIT_USAGE
    for report in reports:
        print(describe(report) + ("  <- BEHIND" if report.behind else ""))
    unknown = sum(report.latest is None for report in reports)
    if unknown:
        print(f"{unknown} of {len(reports)} pins could not be checked", file=sys.stderr)
        return EXIT_FAILED
    return EXIT_WARNINGS if any(report.behind for report in reports) else 0


def install_updaters(args: argparse.Namespace, *, runner=subprocess.run) -> int:
    """`install-updaters`: the pinned updaters from the local repositories, or from GitHub when that is the chosen source."""
    pyproject = Path(args.pyproject) if args.pyproject else Path(__file__).resolve().parents[2] / "pyproject.toml"
    listed = [Pin(item.distribution, item.source, item.commit, item.version) for item in PINNED if item.extra and item.source and args.ecosystem in (None, item.key)]
    if not pyproject.is_file() and not listed:
        print(f"no pyproject.toml at {pyproject}", file=sys.stderr)
        return EXIT_USAGE
    settings = local.read_settings(SETTINGS_PATH)
    root = None if local.update_source(settings) == local.SOURCE_GITHUB else local.local_root(settings, default_workspace_root())
    only = ECOSYSTEMS_BY_KEY[args.ecosystem].distribution if args.ecosystem else None
    return local.install_updaters(pyproject, root, installed=installed_version, runner=runner, only=only, dry_run=args.dry_run, allow_downgrade=args.allow_downgrade, extra=listed)


#: The processes this module has running, so that an interruption can stop them all.
_RUNNING: set = set()
_RUNNING_LOCK = threading.Lock()


def run_with_tree_timeout(command, *, timeout=None, capture_output=False, text=False, **kwargs):
    """`subprocess.run` that, when the time runs out, stops the whole tree of the sub-updater and not only its first process
    (the build scripts it starts would otherwise stay alive). It only ever touches the process it started."""
    if capture_output:
        kwargs["stdout"] = kwargs["stderr"] = subprocess.PIPE
    if os.name == "nt":
        kwargs["creationflags"] = kwargs.get("creationflags", 0) | subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kwargs["start_new_session"] = True
    deadline = None if timeout is None else time.monotonic() + timeout
    with subprocess.Popen(command, text=text, **kwargs) as process:
        with _RUNNING_LOCK:
            _RUNNING.add(process)
        try:
            while True:   # in short steps: on Windows a single long wait does not hear Ctrl+C until the updater ends
                step = 0.2 if deadline is None else min(0.2, max(0.0, deadline - time.monotonic()))
                try:
                    out, err = process.communicate(timeout=step)
                    break
                except subprocess.TimeoutExpired:
                    if deadline is not None and time.monotonic() >= deadline:
                        _stop_tree(process)
                        process.communicate()
                        raise subprocess.TimeoutExpired(command, timeout) from None
        except KeyboardInterrupt:
            _interrupt_tree(process)
            raise
        finally:
            with _RUNNING_LOCK:
                _RUNNING.discard(process)
        return subprocess.CompletedProcess(command, process.returncode, out, err)


def _interrupt_tree(process: subprocess.Popen) -> None:
    """Ends the updater after Ctrl+C: where there are signals it is first asked to stop, then everything it started is ended."""
    if os.name != "nt":
        import signal

        try:
            os.killpg(process.pid, signal.SIGINT)
            process.wait(timeout=10)
        except (OSError, subprocess.TimeoutExpired):
            pass
    _stop_tree(process)


def stop_running() -> None:
    """Stops every updater this process has running."""
    with _RUNNING_LOCK:
        running = list(_RUNNING)
    for process in running:
        _stop_tree(process)


def _stop_tree(process: subprocess.Popen) -> None:
    """Ends the process this module started and everything it started."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(process.pid)], capture_output=True, check=False)
    else:
        import signal

        try:
            os.killpg(process.pid, signal.SIGKILL)
        except OSError:
            process.kill()


def dispatch(args: argparse.Namespace, *, runner=run_with_tree_timeout) -> int:
    """Runs the real sub-updater(s) this call resolves to. `runner` takes
    a command list (plus subprocess.run keyword arguments) and returns an
    object with `.returncode` (and, when output is captured, `.stdout`/
    `.stderr`) - the shape of `subprocess.run`'s own return value, swapped
    out in tests for a fake that never actually spawns a process."""
    warn_of_self_update(args)
    if args.action == "versions":
        return show_versions(args)
    if args.action == "pins":
        return show_pins(args)
    if args.action == "install-updaters":
        return install_updaters(args)
    if args.action in ("install", "update", "restore-backup") and not _PROJECT_NAME_RE.match(args.project):
        print(f"{args.project!r} is not the name of a project (letters, digits, dots, hyphens and underscores, not starting with a hyphen); nothing was run", file=sys.stderr)
        return EXIT_USAGE
    if getattr(args, "preview", False) and args.action in ("install", "update"):
        ecosystem = ECOSYSTEMS_BY_KEY[args.ecosystem]
        if args.action not in ecosystem.preview_actions:
            print(f"{ecosystem.display_name}: its updater has no --preview for {args.action}; nothing was run", file=sys.stderr)
            return EXIT_USAGE
    if args.action == "status" and args.ecosystem == "all":
        return _status_all(args, runner=runner)
    if args.action in ("install", "update") and not getattr(args, "preview", False):
        refused = _confirm(args)
        if refused:
            return refused
    return _run_one(args.ecosystem, args, runner=runner)


def launch_window() -> int:
    """The window (qt_gui.py), when the optional PySide6 is installed; otherwise a clear hint and the command-line help."""
    try:
        from .qt_gui import launch_qt_gui
    except ImportError:
        print("The window needs PySide6: pip install -e \".[gui]\"  (the command line works without it)", file=sys.stderr)
        build_parser().print_help()
        return 1
    return launch_qt_gui(default_workspace_root())


def warn_of_self_update(args) -> None:
    """The updater of A.R.M.O.R. breaks its own installation when it updates itself: said before it is asked for."""
    if getattr(args, "ecosystem", None) == "armor" and args.action in ("install", "update") and str(getattr(args, "project", "")).upper() == "ARMOR-UPDATER":
        print("WARNING: ARMOR-UPDATER can break its own installation when it updates itself; it is safer to update it by hand "
              "(`electro-hobby-3d-updater install-updaters`).", file=sys.stderr)


def main() -> int:
    print_whatever_the_console_holds(sys.stdout, sys.stderr)
    # Without arguments (a double click) the window opens; with arguments this is the command line, exactly as before.
    if len(sys.argv) == 1:
        return launch_window()
    for problem in extras.load()[1]:
        print(problem, file=sys.stderr)
    parser = build_parser()
    args = parser.parse_args()
    try:
        return dispatch(args)
    except KeyboardInterrupt:
        print("interrupted: what was running was stopped; run `status` to see how it was left", file=sys.stderr)
        return EXIT_INTERRUPTED


if __name__ == "__main__":
    raise SystemExit(main())
