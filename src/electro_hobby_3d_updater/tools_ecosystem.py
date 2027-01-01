# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - The TOOLS ecosystem: tools_ecosystem.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Installs and updates the TOOLS-* programs from the latest release of each repository. TOOLS has no updater package of its own, so this module is its
command line; main.py and the window run it as a separate process, like the updater of any other ecosystem.

Where the releases are read follows `update_source`, as for the other ecosystems (local.py). With the local source, the default, they are the folders
`<local_root>/<repository>/dist/release-X.Y.Z/` (or `<local_root>/<repository>/release-X.Y.Z/`, a copy on a share or a server) and nothing is asked of
the network; with `github`, the releases of the repositories. The files are checked in the same way wherever they come from.

What each release publishes decides what can be done, and nothing is assumed:

* the monitor publishes its zip, its own updater (monitor_updater.py), SHA256SUMS and an Ed25519 signature of SHA256SUMS. The signature is checked against the key pinned
  here, then the SHA-256 of every file that is used. A first install unpacks the zip; an update is done by the published monitor_updater.py, which keeps a copy, migrates
  the configuration and goes back if it fails. On top of that, the new version must start (rollback.py) before the updater runs and again after it; if it
  does not, what was there is put back, also after a run that was cut;
* an Android app publishes an APK and SHA256SUMS: the APK is downloaded, checked and kept here. Nothing is installed on a phone from this computer. A
  signature of SHA256SUMS must be there and be right. Only when `require_apk_signature` is set to off is a release without one accepted, with a warning.
  The certificate the APK declares must also be that of the releases, unless `require_apk_certificate` is set to off;
* a release with nothing like that is shown as publishing nothing installable.

The programs go to a folder of their own (~/ElectroHobby3D/tools, `tools_folder` in the settings, or --workspace), never into a source checkout. Standard library only."""
from __future__ import annotations

import argparse
import base64
import hashlib
import http.client
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from dataclasses import dataclass
from pathlib import Path

from . import apk_certificate, local, rollback
from .children import child_environment, print_whatever_the_console_holds
from .pins import version_tuple

OWNER = "JuanenRac"
MONITOR = "TOOLS-GITHUB-ACTIONS-MONITOR"
#: The TOOLS repositories, in the order they are shown.
PROJECTS = (MONITOR, f"{MONITOR}-ANDROID", f"{MONITOR}-WATCH")

ZIP_NAME = "github_actions_monitor.zip"
MONITOR_UPDATER = "monitor_updater.py"
SUMS_NAME = "SHA256SUMS"
SIGNATURE_NAME = "SHA256SUMS.ed25519.sig"
#: The public keys (raw Ed25519, hex) that sign a release of the monitor; the same ones its own updater holds.
MONITOR_RELEASE_KEYS = ("380c75210e444f71bc4fe4b9aa7cb451aad5ef2592711f7dc6ba2fd7adc3d272",)
# SHA256SUMS of an Android release is signed with the same release keys as the monitor.
_OFF = ("0", "false", "no", "off")

SETTINGS_PATH = Path.home() / ".electro_hobby_3d_updater_settings.json"
RECORD_NAME = "installed.json"
DOWNLOAD_HOSTS = ("github.com", "githubusercontent.com", "api.github.com")
MAX_FILE = 300 * 1024 * 1024
MAX_UNPACKED = 600 * 1024 * 1024
MAX_FILES = 20000
EXIT_FAILED = 1
EXIT_USAGE = 64
#: The list of releases of a repository is kept: asked again after this many seconds, and then only whether it changed.
CACHE_PATH = Path.home() / ".electro_hobby_3d_updater_releases.json"
CACHE_SECONDS = 180
#: Free space asked for beyond what is about to be written.
SPARE_BYTES = 50 * 1024 * 1024
LOG_NAME = "actions.log"
MAX_LOG_BYTES = 256 * 1024


class ToolsError(Exception):
    """Something could not be read, downloaded, verified or written; nothing was installed by the step that raised it."""


@dataclass(frozen=True)
class Release:
    version: str
    prerelease: bool
    #: file name -> download address
    assets: dict[str, str]


# --- Ed25519 verification (RFC 8032), standard library only ------------------------------------------------------------------------------------------------------------
_P = 2 ** 255 - 19
_Q = 2 ** 252 + 27742317777372353535851937790883648493
_D = -121665 * pow(121666, _P - 2, _P) % _P
_SQRT_MINUS_ONE = pow(2, (_P - 1) // 4, _P)


def _add(a, b):
    x1, y1, z1, t1 = a
    x2, y2, z2, t2 = b
    e_left, e_right = (y1 - x1) * (y2 - x2) % _P, (y1 + x1) * (y2 + x2) % _P
    c, d = 2 * t1 * t2 * _D % _P, 2 * z1 * z2 % _P
    e, f, g, h = e_right - e_left, d - c, d + c, e_right + e_left
    return (e * f % _P, g * h % _P, f * g % _P, e * h % _P)


def _multiply(scalar, point):
    result = (0, 1, 1, 0)
    while scalar > 0:
        if scalar & 1:
            result = _add(result, point)
        point = _add(point, point)
        scalar >>= 1
    return result


def _x_of(y, sign):
    if y >= _P:
        return None
    square = (y * y - 1) * pow(_D * y * y + 1, _P - 2, _P) % _P
    if square == 0:
        return None if sign else 0
    x = pow(square, (_P + 3) // 8, _P)
    if (x * x - square) % _P:
        x = x * _SQRT_MINUS_ONE % _P
    if (x * x - square) % _P:
        return None
    return _P - x if (x & 1) != sign else x


def _point(data):
    y = int.from_bytes(data, "little")
    sign, y = y >> 255, y & ((1 << 255) - 1)
    x = _x_of(y, sign)
    return None if x is None else (x, y, 1, x * y % _P)


_BASE_Y = 4 * pow(5, _P - 2, _P) % _P
_BASE = (_x_of(_BASE_Y, 0), _BASE_Y, 1, _x_of(_BASE_Y, 0) * _BASE_Y % _P)


def ed25519_verify(public: bytes, message: bytes, signature: bytes) -> bool:
    """True only for a valid signature; malformed input is False, never an error."""
    if len(public) != 32 or len(signature) != 64:
        return False
    key, commitment = _point(public), _point(signature[:32])
    s = int.from_bytes(signature[32:], "little")
    if key is None or commitment is None or s >= _Q:
        return False
    h = int.from_bytes(hashlib.sha512(signature[:32] + public + message).digest(), "little") % _Q
    left, right = _multiply(s, _BASE), _add(commitment, _multiply(h, key))
    return (left[0] * right[2] - right[0] * left[2]) % _P == 0 and (left[1] * right[2] - right[1] * left[2]) % _P == 0


# --- the releases ------------------------------------------------------------------------------------------------------------------------------------------------------
def _allowed(address: str) -> bool:
    found = re.match(r"^https://([^/:]+)(?::443)?/", address or "")
    host = found.group(1).lower() if found else ""
    return any(host == name or host.endswith("." + name) for name in DOWNLOAD_HOSTS)


class GitHub:
    """The public releases of a repository and the download of their files. Nothing else of GitHub is asked."""

    where = "GitHub"

    def __init__(self, cache: Path | None = None) -> None:
        self.cache = cache

    def _open(self, address: str, accept: str, headers: dict[str, str] | None = None):
        if not _allowed(address):
            raise ToolsError(f"address not allowed: {address[:80]}")
        request = urllib.request.Request(address, headers={"User-Agent": "electro-hobby-3d-updater", "Accept": accept, **(headers or {})})
        try:
            reply = urllib.request.urlopen(request, timeout=30)   # noqa: S310  (https and a GitHub host, checked above)
        except urllib.error.HTTPError as error:
            reached = _limit_reached(error)
            if reached:
                raise ToolsError(reached) from None
            raise
        if not _allowed(reply.geturl()):
            reply.close()
            raise ToolsError("redirected to a host that is not allowed")
        return reply

    def releases(self, project: str) -> list:
        address = f"https://api.github.com/repos/{OWNER}/{project}/releases?per_page=100"
        kept = local.read_settings(self.cache).get(project) if self.cache is not None else None
        kept = kept if isinstance(kept, dict) and isinstance(kept.get("items"), list) else None
        if kept is not None and 0 <= time.time() - float(kept.get("at") or 0) < CACHE_SECONDS:
            return kept["items"]
        asked = {"If-None-Match": kept["etag"]} if kept is not None and kept.get("etag") else {}
        try:
            with self._open(address, "application/vnd.github+json", asked) as reply:
                items = json.loads(reply.read(8 << 20).decode("utf-8", "replace"))
                etag = reply.headers.get("ETag") if getattr(reply, "headers", None) is not None else None
        except urllib.error.HTTPError as error:
            if error.code != 304 or kept is None:
                raise
            items, etag = kept["items"], kept.get("etag")
        if self.cache is not None and isinstance(items, list):
            self._keep(project, items, etag)
        return items

    def _keep(self, project: str, items: list, etag: str | None) -> None:
        """Only what is read later is kept. A cache that cannot be written is no cache."""
        small = [{"tag_name": item.get("tag_name"), "draft": item.get("draft"), "prerelease": item.get("prerelease"),
                  "assets": [{"name": a.get("name"), "browser_download_url": a.get("browser_download_url")} for a in item.get("assets") or []]}
                 for item in items if isinstance(item, dict)]
        try:
            rollback.write_json(self.cache, {**local.read_settings(self.cache), project: {"at": time.time(), "etag": etag, "items": small}})
        except OSError:
            pass

    def download(self, address: str, target: Path, limit: int) -> None:
        with self._open(address, "application/octet-stream") as reply, open(target, "wb") as out:
            size = 0
            for block in iter(lambda: reply.read(1 << 20), b""):
                size += len(block)
                if size > limit:
                    raise ToolsError(f"{target.name} is larger than allowed")
                out.write(block)


def _limit_reached(error: urllib.error.HTTPError) -> str | None:
    """The message for an answer that says the hourly limit of GitHub is used up, with the time it is lifted; None for any other answer."""
    headers = error.headers or {}
    if error.code not in (403, 429) or not (headers.get("Retry-After") or headers.get("X-RateLimit-Remaining") == "0"):
        return None
    wait, reset = headers.get("Retry-After"), headers.get("X-RateLimit-Reset")
    when = None
    if wait and wait.isdigit():
        when = time.time() + int(wait)
    elif reset and reset.isdigit():
        when = int(reset)
    text = time.strftime("%H:%M", time.localtime(when)) if when else "later"
    return f"GitHub has answered as many questions as it allows from this address for now: try again after {text} (or set update_source to local)"


# the plain name is preferred; the monitor also leaves the copy of what it publishes as `release-X.Y.Z-github`
_RELEASE_FOLDER = re.compile(r"release-(\d{1,9}(?:\.\d{1,9}){1,3})(-github)?")


_USE_GITHUB = "to read the releases of GitHub set `update_source` to `github` in the settings file or in ELECTRO_HOBBY_3D_UPDATER_UPDATE_SOURCE"


class LocalReleases:
    """The release folders of the repositories under `root`, in the shape `GitHub` gives them. A folder does not record whether a release is preliminary."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.where = f"local releases in {root}"

    def releases(self, project: str) -> list:
        if not self.root.is_dir():
            raise OSError(f"the folder of releases {self.root} is not there")
        found: dict[tuple[int, ...], tuple[str, Path]] = {}
        repository = self.root / project
        if not repository.is_dir():
            raise OSError(f"the folder {repository} is not there; {_USE_GITHUB}")
        # a version found in both shapes is taken from `dist`, and a plain folder before a `-github` one
        for base in (repository / "dist", repository):
            try:
                children = sorted(base.iterdir())
            except (FileNotFoundError, NotADirectoryError):
                continue
            for child in children:
                match = _RELEASE_FOLDER.fullmatch(child.name)
                if match and child.is_dir():
                    found.setdefault(version_tuple(match.group(1)), (match.group(1), child))
        if not found:
            raise OSError(f"there is no release-X.Y.Z folder in {repository} or {repository / 'dist'}; {_USE_GITHUB}")
        return [{"tag_name": f"v{version}", "assets": [{"name": item.name, "browser_download_url": str(item)} for item in folder.iterdir() if item.is_file() and not item.is_symlink()]}
                for version, folder in found.values()]

    def download(self, address: str, target: Path, limit: int) -> None:
        with open(address, "rb") as reader, open(target, "wb") as out:
            size = 0
            for block in iter(lambda: reader.read(1 << 20), b""):
                size += len(block)
                if size > limit:
                    raise ToolsError(f"{target.name} is larger than allowed")
                out.write(block)


def release_source():
    """The releases folder or GitHub, chosen by the same settings as the other ecosystems (`update_source`, `local_root`)."""
    from .main import default_workspace_root

    settings = local.read_settings(SETTINGS_PATH)
    if local.update_source(settings) == local.SOURCE_GITHUB:
        return GitHub(CACHE_PATH)
    return LocalReleases(local.local_root(settings, default_workspace_root()))


def latest_release(source, project: str) -> Release | None:
    """The highest published version of a repository (a preliminary one counts and is said to be one), or None when it has none."""
    try:
        items = source.releases(project)
        found = []
        for item in items:
            version = str(item.get("tag_name") or "").lstrip("vV")
            if item.get("draft") or not re.fullmatch(r"\d+(\.\d+){1,3}", version):
                continue
            assets = {str(a.get("name")): str(a.get("browser_download_url")) for a in item.get("assets") or []}
            found.append(Release(version, bool(item.get("prerelease")), assets))
    except (OSError, http.client.HTTPException, ValueError, AttributeError, TypeError) as error:   # HTTPException: the answer was cut
        raise ToolsError(f"the releases of {project} cannot be read: {error}") from None
    return max(found, key=lambda release: version_tuple(release.version), default=None)


def apk_name(release: Release) -> str | None:
    names = sorted(name for name in release.assets if re.fullmatch(r"[A-Za-z0-9._-]+\.apk", name) and "unsigned" not in name)
    return names[0] if len(names) == 1 else None


def kind_of(project: str, release: Release | None) -> str | None:
    """`monitor`, `apk` or None (nothing that can be installed and verified)."""
    if release is None:
        return None
    if project == MONITOR:
        needed = (ZIP_NAME, MONITOR_UPDATER, SUMS_NAME, SIGNATURE_NAME)
        return "monitor" if all(name in release.assets for name in needed) else None
    return "apk" if SUMS_NAME in release.assets and apk_name(release) else None


def checksum(sums: str, name: str) -> str | None:
    for line in sums.splitlines():
        found = re.match(r"^\s*([0-9a-fA-F]{64})\s+\*?(.+?)\s*$", line)
        if found and found.group(2) == name:
            return found.group(1).lower()
    return None


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def fetch_verified(source, release: Release, names: tuple[str, ...], folder: Path, *, keys: tuple[str, ...] = ()) -> None:
    """Downloads SHA256SUMS and `names` into `folder`. With `keys`, SHA256SUMS must carry a valid signature of one of them. Every file must have the SHA-256 it names."""
    try:
        source.download(release.assets[SUMS_NAME], folder / SUMS_NAME, 1 << 20)
        data = (folder / SUMS_NAME).read_bytes()
        if keys:
            source.download(release.assets[SIGNATURE_NAME], folder / SIGNATURE_NAME, 1024)
            try:
                signature = base64.b64decode((folder / SIGNATURE_NAME).read_bytes().strip(), validate=True)
            except ValueError:
                signature = b""
            if not any(ed25519_verify(bytes.fromhex(key), data, signature) for key in keys):
                raise ToolsError("the signature of SHA256SUMS is not valid: nothing was installed")
        sums = data.decode("utf-8", "replace")
        for name in names:
            expected = checksum(sums, name)
            if expected is None:
                raise ToolsError(f"SHA256SUMS does not name {name}: nothing was installed")
            source.download(release.assets[name], folder / name, MAX_FILE)
            if sha256_of(folder / name) != expected:
                raise ToolsError(f"the SHA-256 of {name} is not the published one: nothing was installed")
    except (OSError, http.client.HTTPException) as error:
        raise ToolsError(f"the files of the release could not be fetched: {error}") from None


# --- settings of the checks -----------------------------------------------------------------------------------------------------------------------------------------
def apk_signature_required() -> bool:
    """`require_apk_signature` in the settings, or ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_SIGNATURE. On unless one of them holds a clear "no"
    (0, false, no, off)."""
    value = os.environ.get("ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_SIGNATURE")
    if not value:
        value = local.read_settings(SETTINGS_PATH).get("require_apk_signature")
    return value is None or str(value).strip().lower() not in _OFF


def apk_certificate_required() -> bool:
    """`require_apk_certificate` in the settings, or ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_CERTIFICATE. On unless one of them holds a clear "no"
    (0, false, no, off)."""
    value = os.environ.get("ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_CERTIFICATE")
    if not value:
        value = local.read_settings(SETTINGS_PATH).get("require_apk_certificate")
    return value is None or str(value).strip().lower() not in _OFF


def expected_apk_certificate() -> str:
    """The SHA-256 asked for (`apk_certificate_sha256` or ELECTRO_HOBBY_3D_UPDATER_APK_CERTIFICATE_SHA256), else that of the releases. A value that is
    not a fingerprint matches nothing, so it refuses."""
    value = os.environ.get("ELECTRO_HOBBY_3D_UPDATER_APK_CERTIFICATE_SHA256") or local.read_settings(SETTINGS_PATH).get("apk_certificate_sha256")
    if value is None or value == "":
        return apk_certificate.RELEASE_CERTIFICATE_SHA256
    return str(value).replace(":", "").replace(" ", "").strip().lower()


def check_apk_certificate(apk: Path) -> None:
    """Raises ToolsError when the certificate of the APK is required and is not the one asked for."""
    if not apk_certificate_required():
        return
    wanted = expected_apk_certificate()
    found = apk_certificate.fingerprints(apk)
    if not found or any(item != wanted for item in found):
        other = next((item for item in found if item != wanted), "none")
        raise ToolsError(f"{apk.name} is not signed with the certificate of the releases (found: {other}): nothing was installed")


def start_timeout() -> float:
    value = local.read_settings(SETTINGS_PATH).get("start_timeout_seconds")
    ok = isinstance(value, (int, float)) and not isinstance(value, bool) and 0 < value < 3600
    return float(value) if ok else rollback.DEFAULT_START_TIMEOUT


def start_problem(product: Path, version: str, root: Path) -> str | None:
    """Why the monitor in `product` does not start, or None."""
    with tempfile.TemporaryDirectory(prefix=".start-", dir=root) as scratch:
        return rollback.monitor_start_problem(product, version, Path(scratch), timeout=start_timeout())


# --- what is installed -------------------------------------------------------------------------------------------------------------------------------------------------
def tools_folder(chosen: str | None = None) -> Path:
    if chosen:
        return Path(chosen).expanduser().resolve()
    text = local.chosen("ELECTRO_HOBBY_3D_UPDATER_TOOLS_FOLDER", local.read_settings(SETTINGS_PATH), "tools_folder")
    return Path(text).expanduser().resolve() if text else Path.home() / "ElectroHobby3D" / "tools"


def monitor_version(folder: Path) -> str | None:
    try:
        text = (folder / "src" / "github_actions_monitor" / "tool_version.py").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    found = re.search(r'^TOOL_VERSION\s*=\s*"([^"]+)"', text, re.MULTILINE)
    return found.group(1) if found else None


def installed_version(folder: Path, project: str) -> str | None:
    """The version installed in the folder of a project, or None. An APK counts only while the file is there with the SHA-256 it was checked with."""
    if (folder / ".git").exists():
        return None
    if project == MONITOR:
        return monitor_version(folder)
    record = local.read_settings(folder / RECORD_NAME)
    try:
        kept = folder / str(record["version"]) / str(record["file"])
        return str(record["version"]) if sha256_of(kept) == record["sha256"] else None
    except (KeyError, OSError):
        return None


def folder_size(folder: Path) -> int:
    total = 0
    for parent, _folders, files in os.walk(folder):
        for name in files:
            try:
                total += os.lstat(os.path.join(parent, name)).st_size
            except OSError:
                pass
    return total


def need_space(folder: Path, needed: int) -> None:
    """Raises ToolsError, before anything is written, when the disk of `folder` does not have `needed` bytes and something to spare."""
    free = shutil.disk_usage(folder).free
    if free < needed + SPARE_BYTES:
        raise ToolsError(f"not enough space in {folder}: {(needed + SPARE_BYTES) // (1 << 20)} MB are needed and {free // (1 << 20)} MB are free; nothing was changed")


def extract_monitor(archive: Path, destination: Path, version: str) -> Path:
    """Unpacks the zip into `destination` and returns its single top folder, after checking every member."""
    try:
        with zipfile.ZipFile(archive) as zf:
            members = zf.infolist()
            if len(members) > MAX_FILES or sum(info.file_size for info in members) > MAX_UNPACKED:
                raise ToolsError("the zip is larger than allowed")
            need_space(destination.parent, sum(info.file_size for info in members))
            tops = set()
            for info in members:
                parts = [part for part in info.filename.replace("\\", "/").split("/") if part]
                unsafe = not parts or info.filename.startswith(("/", "\\")) or any(":" in part or part in (".", "..") or part.rstrip(" .") != part for part in parts)
                if unsafe or stat.S_ISLNK(info.external_attr >> 16):
                    raise ToolsError(f"unsafe path in the zip: {info.filename[:80]!r}")
                tops.add(parts[0])
            if len(tops) != 1:
                raise ToolsError("the zip must hold one top folder")
            zf.extractall(destination)   # noqa: S202  (every member was checked above)
    except (zipfile.BadZipFile, OSError) as error:
        raise ToolsError(f"the zip cannot be unpacked: {error}") from None
    product = destination / tops.pop()
    if monitor_version(product) != version:
        raise ToolsError(f"the zip is not the monitor {version}: nothing was installed")
    return product


def monitor_update_command(downloads: Path, target: Path, *, yes: bool) -> list[str]:
    """The published updater of the monitor over the installation, with the verified zip. Without --yes it shows its plan and asks."""
    command = [sys.executable, "-I", str(downloads / MONITOR_UPDATER), "apply", "--dir", str(target), "--zip", str(downloads / ZIP_NAME), "--sha256", sha256_of(downloads / ZIP_NAME)]
    return command + (["--yes"] if yes else [])


def recover(project: str, root: Path, *, check) -> None:
    """Undoes an update of the monitor that an earlier run did not finish."""
    journal = rollback.read_journal(root, project)
    if journal is None:
        return
    target = root / project
    there = monitor_version(target)
    if journal["phase"] != rollback.PHASE_RESTORING and there is not None:
        # a version that neither side of this update wrote was put there by the person; after a finished updater only the start check was left
        if (there not in (journal["from"], journal["to"]) or journal["phase"] == rollback.PHASE_UPDATED) and check(target, there, root) is None:
            rollback.close(root, project)
            return
    # the new version may have been in use since the cut: what was written into its folders since then goes back with the person
    since = None
    if journal["phase"] == rollback.PHASE_UPDATING and there == journal["to"]:
        since = rollback.journal_path(root, project).stat().st_mtime_ns
    back = rollback.restore(root, project)
    print(f"  {project}: an update to {journal['to']} did not finish; {back} is installed again (what it left is in {root / rollback.FAILED})", flush=True)
    if since is not None:
        carried = rollback.carry_newer(root, project, journal["to"], since)
        if carried:
            shown = ", ".join(carried[:5]) + (f" and {len(carried) - 5} more" if len(carried) > 5 else "")
            print(f"  {project}: kept what was written after that update began: {shown} (an older file it replaced is beside it, ending in .before-update)", flush=True)


def _go_back(project: str, root: Path, why: str, *, check) -> ToolsError:
    """Puts the previous version back and gives the error that says so."""
    back = rollback.restore(root, project)
    still = check(root / project, back, root)
    note = f"; it does not start either: {still}" if still else ""
    return ToolsError(f"{why}. {back} was put back{note}")


def _update_monitor(project: str, release: Release, target: Path, root: Path, downloads: Path, *, have: str, yes: bool, runner, check) -> None:
    # the whole installation is copied aside before the updater touches it
    need_space(root, folder_size(target))
    rollback.keep_previous(root, project, have, release.version)
    try:
        code = runner(monitor_update_command(downloads, target, yes=yes), check=False, env=child_environment(captured=False)).returncode
    except Exception as error:   # the updater could not be run or was stopped
        raise _go_back(project, root, f"the updater of the monitor failed: {error}", check=check) from None
    if code == 0:
        rollback.set_phase(root, project, rollback.PHASE_UPDATED)
    there = monitor_version(target)
    problem = "its version cannot be read" if there is None else check(target, there, root)
    if code != 0:
        stopped = f"the updater of the monitor stopped with exit code {code}"
        if there == have and problem is None:   # it declined or went back by itself
            rollback.close(root, project, drop_copy=True)
            raise ToolsError(stopped)
        raise _go_back(project, root, stopped, check=check)
    if problem is not None:
        raise _go_back(project, root, f"{there or release.version} does not start: {problem}", check=check)
    if there == have:
        rollback.close(root, project, drop_copy=True)
        raise ToolsError(f"the updater of the monitor ended without changing anything: {have} is still installed, not {release.version}")
    if there != release.version:
        raise _go_back(project, root, f"the updater of the monitor left {there} and not {release.version}", check=check)
    rollback.close(root, project)


def _put_monitor(source, release: Release, target: Path, root: Path, *, have: str | None, yes: bool, runner, keys, check) -> None:
    if have is None and target.exists() and any(target.iterdir()):
        raise ToolsError(f"{target} is not empty and holds no installation of the monitor: nothing was changed")
    names = (ZIP_NAME,) if have is None else (ZIP_NAME, MONITOR_UPDATER)
    with tempfile.TemporaryDirectory(prefix=".download-", dir=root) as temporary:
        downloads = Path(temporary)
        fetch_verified(source, release, names, downloads, keys=keys)
        # the new version is tried out of the zip first: one that does not start touches nothing
        product = extract_monitor(downloads / ZIP_NAME, downloads / "unpacked", release.version)
        problem = check(product, release.version, root)
        if problem is not None:
            raise ToolsError(f"{release.version} does not start: {problem}. Nothing was changed")
        if have is None:
            if target.exists():
                target.rmdir()
            product.rename(target)
            return
        _update_monitor(target.name, release, target, root, downloads, have=have, yes=yes, runner=runner, check=check)


def _put_apk(source, release: Release, target: Path, root: Path, *, keys) -> None:
    name = apk_name(release)
    signed = SIGNATURE_NAME in release.assets
    if not signed and apk_signature_required():
        raise ToolsError(f"{release.version} has no {SIGNATURE_NAME} and require_apk_signature is on: nothing was installed")
    with tempfile.TemporaryDirectory(prefix=".download-", dir=root) as temporary:
        downloads = Path(temporary)
        fetch_verified(source, release, (name,), downloads, keys=keys if signed else ())
        check_apk_certificate(downloads / name)
        inside = apk_certificate.version_name(downloads / name)
        if inside is None or version_tuple(inside) != version_tuple(release.version):
            raise ToolsError(f"{name} says it is version {inside or 'unknown'}, not {release.version}: nothing was installed")
        kept = target / release.version
        kept.mkdir(parents=True, exist_ok=True)
        os.replace(downloads / name, kept / name)
        record = {"version": release.version, "file": name, "sha256": sha256_of(kept / name), "signed": signed}
        # written aside and moved into place: a write that fails leaves the record of the version that was there
        written = downloads / RECORD_NAME
        written.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        os.replace(written, target / RECORD_NAME)
    if not signed:
        print("  WARNING: this release is not signed; only the SHA-256 was checked, which finds a damaged file but not a replaced one")
    print(f"  {kept / name}: copy it to the phone and install it there (nothing is installed on a phone from here)")


def note(root: Path, project: str, action: str, before: str | None, after: str | None, done: bool) -> None:
    """One line of what was done in the folder of the programs: no addresses, no paths, nothing of the person. Writing never stops an action."""
    if not root.is_dir():
        return
    path = root / LOG_NAME
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {action} {project} {before or '-'} -> {after or '-'} {'done' if done else 'FAILED'}\n"
    try:
        if path.is_file() and path.stat().st_size > MAX_LOG_BYTES:
            os.replace(path, path.with_name(LOG_NAME + ".1"))
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(line)
    except OSError:
        pass


def _kept(root: Path, project: str) -> list[tuple[str, Path]]:
    """The earlier versions kept for a project, the oldest first: the copies of `.previous/`, or for an app the version folders not in use."""
    if project == MONITOR:
        found = []
        for folder in (root / rollback.PREVIOUS).glob(f"{project}-*"):
            match = re.fullmatch(rf"{re.escape(project)}-(\d+(?:\.\d+){{1,3}})-(\d+)", folder.name)
            if match and folder.is_dir():
                found.append((version_tuple(match.group(1)), int(match.group(2)), match.group(1), folder))
        return [(version, folder) for _key, _number, version, folder in sorted(found)]
    target = root / project
    have = local.read_settings(target / RECORD_NAME).get("version")
    found = [folder for folder in target.glob("*") if folder.is_dir() and re.fullmatch(r"\d+(\.\d+){1,3}", folder.name) and folder.name != have]
    return [(folder.name, folder) for folder in sorted(found, key=lambda item: version_tuple(item.name))]


def restore_backup(project: str, root: Path, *, name: str | None = None, only_list: bool = False, check=start_problem) -> int:
    """Puts a kept earlier version back: the newest, or the one named. The one in use is kept too; nothing is deleted."""
    kept = _kept(root, project)
    if only_list:
        for _version, folder in reversed(kept):
            print(folder.name)
        return 0
    chosen_one = next(((version, folder) for version, folder in reversed(kept) if name is None or folder.name == name), None)
    if chosen_one is None:
        print(f"{project}: no kept earlier version to restore" + (f" named {name}" if name else ""), file=sys.stderr)
        return EXIT_FAILED
    version, folder = chosen_one
    target = root / project
    have = installed_version(target, project)
    try:
        with rollback.locked(root, project):
            if rollback.journal_path(root, project).exists():
                recover(project, root, check=check)
            if project == MONITOR:
                if monitor_version(folder) != version:
                    raise ToolsError(f"{folder.name} is not a usable copy of the monitor {version}; nothing was changed")
                problem = check(folder, version, root)
                if problem is not None:
                    raise ToolsError(f"the kept {version} does not start: {problem}. Nothing was changed")
                aside = None
                if target.exists():
                    aside = rollback._free_name(root / rollback.PREVIOUS, f"{project}-{have or 'unknown'}")
                    os.rename(target, aside)
                try:
                    os.rename(folder, target)
                except OSError:
                    if aside is not None:
                        os.rename(aside, target)
                    raise
            else:
                files = sorted(folder.glob("*.apk"))
                if len(files) != 1:
                    raise ToolsError(f"{folder} does not hold one APK; nothing was changed")
                check_apk_certificate(files[0])
                rollback.write_json(target / RECORD_NAME, {"version": version, "file": files[0].name, "sha256": sha256_of(files[0]), "signed": False})
    except (rollback.RollbackError, ToolsError, OSError) as error:
        print(f"{project}: {error}", file=sys.stderr)
        note(root, project, "restore-backup", have, version, False)
        return EXIT_FAILED
    note(root, project, "restore-backup", have, version, True)
    print(f"  {project}: {version} is in use again; the one that was there is kept")
    return 0


def clean_backups(root: Path, *, keep: int = 0, dry_run: bool = False) -> int:
    """Removes the kept earlier versions beyond the newest `keep` of each project, and for the monitor the failed ones. The version in use is never touched."""
    if keep < 0:
        print("--keep cannot be negative", file=sys.stderr)
        return EXIT_USAGE
    failed = 0
    for project in PROJECTS:
        if not root.is_dir():
            break
        try:
            with rollback.locked(root, project):
                if rollback.journal_path(root, project).exists():
                    print(f"  {project}: an update did not finish, so nothing of it is removed")
                    continue
                kept = _kept(root, project)
                old = [folder for _version, folder in (kept[:-keep] if keep else kept)]
                if project == MONITOR:
                    old += sorted((root / rollback.FAILED).glob(f"{project}-*"))
                for folder in old:
                    print(f"  {'would remove' if dry_run else 'removed'} {folder.relative_to(root).as_posix()}")
                    if not dry_run:
                        shutil.rmtree(folder)
        except (rollback.RollbackError, OSError) as error:
            print(f"{project}: {error}", file=sys.stderr)
            failed += 1
    return EXIT_FAILED if failed else 0


def put(project: str, action: str, root: Path, *, source, preview: bool = False, yes: bool = False, runner=subprocess.run, keys=MONITOR_RELEASE_KEYS,
        check=start_problem) -> int:
    """`install`, `update` or `apply` (whichever of the two is due) for one project. 0 done or nothing to do, 1 failed, 64 wrong use.

    `check(folder, version, root)` says why a monitor does not start, or None."""
    target = root / project
    if (target / ".git").exists():
        print(f"{project}: {target} is a source checkout; releases are never installed over one", file=sys.stderr)
        return EXIT_USAGE if action != "apply" else EXIT_FAILED
    options = {"source": source, "preview": preview, "yes": yes, "runner": runner, "keys": keys, "check": check}
    before = None if preview else installed_version(target, project)
    code = _guarded(project, action, root, target, preview=preview, options=options)
    after = None if preview else installed_version(target, project)
    if not preview and (code != 0 or before != after):
        note(root, project, action, before, after, code == 0)
    return code


def _guarded(project: str, action: str, root: Path, target: Path, *, preview: bool, options: dict) -> int:
    check = options["check"]
    try:
        if preview or project != MONITOR:
            if preview and rollback.journal_path(root, project).exists():
                print(f"  {project}: an update did not finish; an install or update without --preview puts the previous version back first")
            return _put(project, action, root, target, **options)
        if rollback.journal_path(root, project).exists():
            with rollback.locked(root, project):
                recover(project, root, check=check)
        return _put(project, action, root, target, **options)
    except (rollback.RollbackError, ToolsError, OSError) as error:
        print(f"{project}: {error}", file=sys.stderr)
        return EXIT_FAILED


def _put(project: str, action: str, root: Path, target: Path, *, source, preview: bool, yes: bool, runner, keys, check) -> int:
    have = installed_version(target, project)
    if action == "install" and have is not None:
        print(f"{project}: {have} is already installed in {target}; use update", file=sys.stderr)
        return EXIT_USAGE
    if action == "update" and have is None:
        print(f"{project}: not installed in {target}; use install", file=sys.stderr)
        return EXIT_USAGE
    try:
        release = latest_release(source, project)
        kind = kind_of(project, release)
        if kind is None:
            what = "has no published release" if release is None else f"{release.version} publishes nothing installable"
            print(f"  {project}: {what}")
            return 0 if action == "apply" else EXIT_FAILED
        note = " (preliminary release)" if release.prerelease else ""
        if have is not None and version_tuple(have) >= version_tuple(release.version):
            print(f"  {project}: {have} is already the latest{note}")
            return 0
        step = "install" if have is None else f"update {have} ->"
        signed = kind == "monitor" or SIGNATURE_NAME in release.assets
        if not signed and apk_signature_required():
            print(f"{project}: {release.version} has no {SIGNATURE_NAME} and require_apk_signature is on: nothing was installed", file=sys.stderr)
            return EXIT_FAILED
        checked = "signature and SHA-256" if signed else "SHA-256"
        if preview:
            print(f"  {project}: would {step} {release.version}{note} in {target}, after checking the {checked}; nothing was changed")
            return 0
        print(f"  {project}: {step} {release.version}{note} in {target}", flush=True)
        root.mkdir(parents=True, exist_ok=True)
        if kind == "monitor":
            with rollback.locked(root, project):
                _put_monitor(source, release, target, root, have=have, yes=yes, runner=runner, keys=keys, check=check)
        else:
            _put_apk(source, release, target, root, keys=keys)
    except (ToolsError, rollback.RollbackError, OSError, http.client.HTTPException) as error:
        print(f"{project}: {error}", file=sys.stderr)
        return EXIT_FAILED
    print(f"  {project}: {release.version} ready ({checked} checked)")
    return 0


def show_status(root: Path, *, source, offline: bool = False) -> int:
    failed = 0
    print(f"folder: {root}")
    for project in PROJECTS:
        folder = root / project
        have = installed_version(folder, project)
        line = f"  {project:<42} " + ("source checkout, not touched" if (folder / ".git").exists() else f"installed {have}" if have else "not installed")
        if not offline:
            try:
                release = latest_release(source, project)
            except ToolsError as error:
                line += "  (latest release unknown)"
                print(f"{project}: {error}", file=sys.stderr)
                failed += 1
            else:
                if release is None:
                    line += "  no published release"
                else:
                    line += f"  latest {release.version}" + (" (preliminary)" if release.prerelease else "")
                    if kind_of(project, release) is None:
                        line += "  publishes nothing installable"
                    elif project != MONITOR and SIGNATURE_NAME not in release.assets and apk_signature_required():
                        line += "  not signed: it will not be installed"
                    else:
                        if project != MONITOR and SIGNATURE_NAME not in release.assets:
                            line += "  (not signed)"
                        if have and version_tuple(have) < version_tuple(release.version):
                            line += "  <- update available"
        if rollback.journal_path(root, project).exists():
            line += "  (an update did not finish: run update to put the previous version back)"
        print(line)
    return EXIT_FAILED if failed else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="electro-hobby-3d-updater (TOOLS)", description="Installs and updates the TOOLS programs from their latest releases.")
    parser.add_argument("--cli", action="store_true", help="accepted for symmetry with the other updaters")
    actions = parser.add_subparsers(dest="action", required=True)
    status = actions.add_parser("status")
    status.add_argument("--offline", action="store_true")
    status.add_argument("--workspace", help="the folder the programs are installed in")
    for name in ("install", "update", "apply"):
        action = actions.add_parser(name)
        if name != "apply":
            action.add_argument("project")
        action.add_argument("--workspace", help="the folder the programs are installed in")
        action.add_argument("--preview", action="store_true")
        action.add_argument("--no-build", action="store_true", help="accepted and without effect: a release needs no build")
        action.add_argument("--yes", action="store_true", help="do not ask before updating the monitor")
    restore = actions.add_parser("restore-backup")
    restore.add_argument("project")
    restore.add_argument("--list", action="store_true")
    restore.add_argument("--backup")
    restore.add_argument("--workspace", help="the folder the programs are installed in")
    clean = actions.add_parser("clean-backups")
    clean.add_argument("--keep", type=int, default=0)
    clean.add_argument("--dry-run", action="store_true")
    clean.add_argument("--workspace", help="the folder the programs are installed in")
    return parser


def main(argv: list[str] | None = None, *, source=None) -> int:
    print_whatever_the_console_holds(sys.stdout, sys.stderr)
    args = build_parser().parse_args(argv)
    root = tools_folder(args.workspace)
    if args.action == "clean-backups":
        return clean_backups(root, keep=args.keep, dry_run=args.dry_run)
    if args.action == "restore-backup":
        if args.project not in PROJECTS:
            print(f"{args.project!r} is not a TOOLS project; they are: {', '.join(PROJECTS)}", file=sys.stderr)
            return EXIT_USAGE
        return restore_backup(args.project, root, name=args.backup, only_list=args.list)
    source = source or release_source()
    if not getattr(args, "offline", False):
        print(f"releases: {getattr(source, 'where', 'GitHub')}", flush=True)
    if args.action == "status":
        return show_status(root, source=source, offline=args.offline)
    if args.action == "apply":
        codes = [put(project, "apply", root, source=source, preview=args.preview, yes=args.yes) for project in PROJECTS]
        return EXIT_FAILED if any(codes) else 0
    if args.project not in PROJECTS:
        print(f"{args.project!r} is not a TOOLS project; they are: {', '.join(PROJECTS)}", file=sys.stderr)
        return EXIT_USAGE
    return put(args.project, args.action, root, source=source, preview=args.preview, yes=args.yes)


if __name__ == "__main__":
    raise SystemExit(main())
