# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - tests/test_tools.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The TOOLS ecosystem against made-up releases: what is verified, what is installed and what is refused. No network, no real program is run and nothing outside
the folder of each test is written."""
from __future__ import annotations

import base64
import hashlib
import io
import json
import os
import struct
import sys
import zipfile

import pytest

from electro_hobby_3d_updater.children import module_command
from electro_hobby_3d_updater import tools_ecosystem as tools
from electro_hobby_3d_updater.main import build_parser, dispatch, workspace_arguments

MONITOR, ANDROID, WATCH = tools.PROJECTS
APK = "APP-release.apk"


def _compress(point):
    x, y, z, _ = point
    inverse = pow(z, tools._P - 2, tools._P)
    x, y = x * inverse % tools._P, y * inverse % tools._P
    return (y | ((x & 1) << 255)).to_bytes(32, "little")


def _sign(secret: bytes, message: bytes) -> tuple[bytes, bytes]:
    """(public key, signature): RFC 8032 signing, only for the tests."""
    digest = hashlib.sha512(secret).digest()
    scalar = (int.from_bytes(digest[:32], "little") & ((1 << 254) - 8)) | (1 << 254)
    public = _compress(tools._multiply(scalar, tools._BASE))
    nonce = int.from_bytes(hashlib.sha512(digest[32:] + message).digest(), "little") % tools._Q
    commitment = _compress(tools._multiply(nonce, tools._BASE))
    challenge = int.from_bytes(hashlib.sha512(commitment + public + message).digest(), "little") % tools._Q
    return public, commitment + ((nonce + challenge * scalar) % tools._Q).to_bytes(32, "little")


SECRET = bytes(range(32))
KEYS = (_sign(SECRET, b"")[0].hex(),)


def _sums(files: dict[str, bytes]) -> bytes:
    return "".join(f"{hashlib.sha256(data).hexdigest()}  {name}\n" for name, data in files.items()).encode()


def _zip(version: str, extra: str | None = None) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as zf:
        zf.writestr("github_actions_monitor/src/github_actions_monitor/tool_version.py", f'TOOL_VERSION = "{version}"\n')
        if extra:
            zf.writestr(extra, "x")
    return buffer.getvalue()


def _monitor_files(version: str, *, zip_bytes: bytes | None = None) -> dict[str, bytes]:
    files = {tools.ZIP_NAME: zip_bytes or _zip(version), tools.MONITOR_UPDATER: b"# the published updater\n"}
    files[tools.SUMS_NAME] = _sums(files)
    files[tools.SIGNATURE_NAME] = base64.b64encode(_sign(SECRET, files[tools.SUMS_NAME])[1]) + b"\n"
    return files


CERTIFICATE = b"certificate of the releases"


def _prefixed(data: bytes) -> bytes:
    return struct.pack("<I", len(data)) + data


def _chunk(kind: int, header: bytes, body: bytes) -> bytes:
    return struct.pack("<HHI", kind, 8 + len(header), 8 + len(header) + len(body)) + header + body


def _manifest(version: str) -> bytes:
    """A compiled AndroidManifest.xml that says only its versionName."""
    strings = ("versionName", "manifest", version)
    offsets, pool = b"", b""
    for text in strings:
        offsets += struct.pack("<I", len(pool))
        pool += struct.pack("<H", len(text)) + text.encode("utf-16-le") + b"\0\0"
    pool += b"\0" * (-len(pool) % 4)
    strings_chunk = _chunk(0x0001, struct.pack("<IIIII", len(strings), 0, 0, 28 + len(offsets), 0), offsets + pool)
    attribute = struct.pack("<IIIHBBI", 0xFFFFFFFF, 0, 2, 8, 0, 3, 2)
    element = _chunk(0x0102, struct.pack("<II", 1, 0xFFFFFFFF), struct.pack("<IIHHHHHH", 0xFFFFFFFF, 1, 20, 20, 1, 0, 0, 0) + attribute)
    body = strings_chunk + element
    return struct.pack("<HHI", 0x0003, 8, 8 + len(body)) + body


def _app(content: bytes = b"apk", *certificates: bytes, schemes: tuple[int, ...] = (0x7109871A,), version: str = "0.1.4") -> bytes:
    """A zip with an APK Signing Block that declares the certificates; its signatures are not real."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as zf:
        zf.writestr(zipfile.ZipInfo("classes.dex"), content)  # fixed date: two calls give the same bytes
        zf.writestr(zipfile.ZipInfo("AndroidManifest.xml"), _manifest(version))
    data = buffer.getvalue()
    signers = b"".join(_prefixed(_prefixed(_prefixed(b"") + _prefixed(_prefixed(item)) + _prefixed(b""))) for item in certificates or (CERTIFICATE,))
    pairs = b"".join(struct.pack("<QI", len(signers) + 8, scheme) + _prefixed(signers) for scheme in schemes)
    size = struct.pack("<Q", len(pairs) + 24)
    block = size + pairs + size + b"APK Sig Block 42"
    at = data.rfind(b"PK\x05\x06")
    directory = struct.unpack_from("<I", data, at + 16)[0]
    end = data[at:at + 16] + struct.pack("<I", directory + len(block)) + data[at + 20:]
    return data[:directory] + block + data[directory:at] + end


@pytest.fixture(autouse=True)
def the_test_certificate(monkeypatch):
    monkeypatch.delenv("ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_CERTIFICATE", raising=False)
    monkeypatch.setenv("ELECTRO_HOBBY_3D_UPDATER_APK_CERTIFICATE_SHA256", hashlib.sha256(CERTIFICATE).hexdigest())


def _apk_files(content: bytes = b"apk", *, signed: bool = True, version: str = "0.1.4") -> dict[str, bytes]:
    content = _app(content, version=version)
    files = {APK: content, tools.SUMS_NAME: _sums({APK: content})}
    if signed:
        files[tools.SIGNATURE_NAME] = base64.b64encode(_sign(SECRET, files[tools.SUMS_NAME])[1]) + b"\n"
    return files


class Source:
    """Releases held in memory: {project: [(version, {file: bytes}, prerelease)]}."""

    def __init__(self, releases):
        self.data = releases
        self.downloaded: list[str] = []

    def releases(self, project):
        return [{"tag_name": f"v{version}", "prerelease": pre, "draft": False,
                 "assets": [{"name": name, "browser_download_url": f"{project}|{version}|{name}"} for name in files]}
                for version, files, pre in self.data.get(project, [])]

    def download(self, address, target, limit):
        project, version, name = address.split("|")
        data = next(files[name] for found, files, _pre in self.data[project] if found == version)
        assert len(data) <= limit
        self.downloaded.append(name)
        target.write_bytes(data)


class Runner:
    def __init__(self, code=0, *, writes=None):
        self.code, self.calls, self.writes = code, [], writes

    def __call__(self, command, **_kwargs):
        self.calls.append(command)
        if self.writes:   # what the published updater would do: the new version is in the folder afterwards
            folder = command[command.index("--dir") + 1]
            with open(os.path.join(folder, "src", "github_actions_monitor", "tool_version.py"), "w", encoding="utf-8") as handle:
                handle.write(f'TOOL_VERSION = "{self.writes}"\n')
        outer = self

        class Result:
            returncode = outer.code

        return Result()


def _put(project, action, root, source, **kwargs):
    kwargs.setdefault("runner", Runner())
    kwargs.setdefault("check", lambda *_: None)   # the made-up zip has no program to start (test_rollback.py starts one)
    return tools.put(project, action, root, source=source, keys=KEYS, **kwargs)


def test_the_signature_check_passes_the_rfc_8032_vector_and_a_real_release_and_nothing_altered():
    public = bytes.fromhex("d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a")
    signature = bytes.fromhex("e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b")
    assert tools.ed25519_verify(public, b"", signature)
    assert not tools.ed25519_verify(public, b"x", signature)
    assert not tools.ed25519_verify(public, b"", signature[:-1])


def test_a_first_install_of_the_monitor_checks_signature_and_sums_and_unpacks_it(tmp_path, capsys):
    source = Source({MONITOR: [("2.2.4", _monitor_files("2.2.4"), False)]})
    runner = Runner()
    assert _put(MONITOR, "install", tmp_path, source, runner=runner) == 0
    assert tools.installed_version(tmp_path / MONITOR, MONITOR) == "2.2.4"
    assert runner.calls == []   # nothing is run for a first install
    assert [path.name for path in tmp_path.iterdir() if not path.name.startswith(".lock-") and path.name != tools.LOG_NAME] == [MONITOR]   # the downloads are gone
    assert "signature and SHA-256 checked" in capsys.readouterr().out


@pytest.mark.parametrize("broken", (tools.ZIP_NAME, tools.SUMS_NAME, tools.SIGNATURE_NAME))
def test_a_file_that_does_not_match_installs_nothing(tmp_path, broken, capsys):
    files = _monitor_files("2.2.4")
    files[broken] = base64.b64encode(bytes(64)) if broken == tools.SIGNATURE_NAME else files[broken] + b"#"
    assert _put(MONITOR, "install", tmp_path, Source({MONITOR: [("2.2.4", files, False)]})) == 1
    assert not (tmp_path / MONITOR).exists()
    assert "nothing was installed" in capsys.readouterr().err


@pytest.mark.parametrize("member", ("../out.txt", "other/x.txt", "github_actions_monitor/../x", "C:/x"))
def test_a_zip_with_an_unsafe_member_is_refused(tmp_path, member):
    files = _monitor_files("2.2.4", zip_bytes=_zip("2.2.4", member))
    assert _put(MONITOR, "install", tmp_path / "tools", Source({MONITOR: [("2.2.4", files, False)]})) == 1
    assert not (tmp_path / "tools" / MONITOR).exists() and not (tmp_path / "out.txt").exists()


def test_an_older_zip_offered_as_a_newer_release_is_refused(tmp_path):
    files = _monitor_files("2.2.4", zip_bytes=_zip("2.2.0"))
    assert _put(MONITOR, "install", tmp_path, Source({MONITOR: [("2.2.4", files, False)]})) == 1


def test_an_update_hands_the_verified_zip_to_the_published_updater(tmp_path):
    source = Source({MONITOR: [("2.2.3", _monitor_files("2.2.3"), False)]})
    assert _put(MONITOR, "install", tmp_path, source) == 0
    source.data[MONITOR].append(("2.2.4", _monitor_files("2.2.4"), False))
    runner = Runner(writes="2.2.4")
    assert _put(MONITOR, "update", tmp_path, source, runner=runner) == 0
    (command,) = runner.calls
    assert command[:2] == [sys.executable, "-I"] and command[2].endswith(tools.MONITOR_UPDATER)
    assert command[3:6] == ["apply", "--dir", str(tmp_path / MONITOR)] and "--zip" in command and "--sha256" in command
    assert "--yes" not in command   # its own confirmation is left to it
    source.data[MONITOR].append(("2.2.5", _monitor_files("2.2.5"), False))
    assert _put(MONITOR, "update", tmp_path, source, runner=Runner(5)) == 1
    runner = Runner(writes="2.2.5")
    assert _put(MONITOR, "update", tmp_path, source, runner=runner, yes=True) == 0 and runner.calls[-1][-1] == "--yes"


def test_install_update_and_already_latest(tmp_path, capsys):
    source = Source({ANDROID: [("0.1.4", _apk_files(), True)]})
    assert _put(ANDROID, "update", tmp_path, source) == 64
    assert _put(ANDROID, "install", tmp_path, source) == 0
    assert (tmp_path / ANDROID / "0.1.4" / APK).read_bytes() == _app()
    out = capsys.readouterr().out
    assert "preliminary" in out and "nothing is installed on a phone" in out
    assert _put(ANDROID, "install", tmp_path, source) == 64
    assert _put(ANDROID, "update", tmp_path, source) == 0 and "already the latest" in capsys.readouterr().out
    source.data[ANDROID].append(("0.1.5", _apk_files(b"new", version="0.1.5"), False))
    assert _put(ANDROID, "update", tmp_path, source) == 0
    assert tools.installed_version(tmp_path / ANDROID, ANDROID) == "0.1.5"
    assert (tmp_path / ANDROID / "0.1.4" / APK).is_file()   # the earlier one is kept
    (tmp_path / ANDROID / "0.1.5" / APK).write_bytes(b"damaged")
    assert tools.installed_version(tmp_path / ANDROID, ANDROID) is None


def test_an_apk_with_the_wrong_sum_is_not_kept(tmp_path):
    files = _apk_files()
    files[APK] = b"other"
    assert _put(ANDROID, "install", tmp_path, Source({ANDROID: [("0.1.4", files, False)]})) == 1
    assert not (tmp_path / ANDROID).exists()


def test_what_publishes_nothing_installable_is_said_and_nothing_is_downloaded(tmp_path, capsys):
    source = Source({WATCH: [("0.0.2", {}, False)], ANDROID: [("0.1.0", {APK: b"a"}, False)]})
    assert tools.show_status(tmp_path, source=source) == 0
    out = capsys.readouterr().out
    assert "latest 0.0.2  publishes nothing installable" in out and "latest 0.1.0  publishes nothing installable" in out and "no published release" in out
    assert _put(WATCH, "install", tmp_path, source) == 1
    assert tools.main(["apply", "--workspace", str(tmp_path)], source=source) == 0
    assert source.downloaded == [] and [path for path in tmp_path.iterdir() if path.name != tools.LOG_NAME] == []


def test_a_preview_and_an_offline_status_change_and_ask_nothing(tmp_path, capsys):
    source = Source({ANDROID: [("0.1.4", _apk_files(), False)]})
    assert tools.main(["install", ANDROID, "--preview", "--workspace", str(tmp_path / "t")], source=source) == 0
    assert "would install 0.1.4" in capsys.readouterr().out and source.downloaded == [] and not (tmp_path / "t").exists()
    source.releases = lambda _project: pytest.fail("nothing is asked offline")
    assert tools.main(["status", "--offline", "--workspace", str(tmp_path)], source=source) == 0


def test_a_source_checkout_is_never_installed_over(tmp_path, capsys):
    (tmp_path / MONITOR / ".git").mkdir(parents=True)
    source = Source({MONITOR: [("2.2.4", _monitor_files("2.2.4"), False)]})
    assert _put(MONITOR, "install", tmp_path, source) == 64 and source.downloaded == []
    assert "source checkout" in capsys.readouterr().err


def test_a_folder_with_other_files_is_left_alone(tmp_path):
    (tmp_path / MONITOR).mkdir()
    (tmp_path / MONITOR / "mine.txt").write_text("mine", encoding="utf-8")
    assert _put(MONITOR, "install", tmp_path, Source({MONITOR: [("2.2.4", _monitor_files("2.2.4"), False)]})) == 1
    assert (tmp_path / MONITOR / "mine.txt").read_text(encoding="utf-8") == "mine"


def test_an_unknown_project_and_unreadable_releases(tmp_path, capsys):
    assert tools.main(["install", "OTHER", "--workspace", str(tmp_path)], source=Source({})) == 64

    class Offline:
        def releases(self, _project):
            raise OSError("no network")

    assert tools.main(["status", "--workspace", str(tmp_path)], source=Offline()) == 1
    assert "latest release unknown" in capsys.readouterr().out


def test_the_folder_is_chosen_by_option_environment_or_settings(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "SETTINGS_PATH", tmp_path / "settings.json")
    monkeypatch.delenv("ELECTRO_HOBBY_3D_UPDATER_TOOLS_FOLDER", raising=False)
    assert tools.tools_folder().parts[-2:] == ("ElectroHobby3D", "tools")
    (tmp_path / "settings.json").write_text(json.dumps({"tools_folder": str(tmp_path / "s")}), encoding="utf-8")
    assert tools.tools_folder() == (tmp_path / "s").resolve()
    monkeypatch.setenv("ELECTRO_HOBBY_3D_UPDATER_TOOLS_FOLDER", str(tmp_path / "e"))
    assert tools.tools_folder() == (tmp_path / "e").resolve()
    assert tools.tools_folder(str(tmp_path / "o")) == (tmp_path / "o").resolve()


def test_downloads_only_from_github():
    for address in ("http://github.com/a", "https://example.com/a", "https://github.com.example.com/a", "file:///etc/passwd"):
        with pytest.raises(tools.ToolsError):
            tools.GitHub()._open(address, "*/*")


def _folder(root, project, version, files, *, under_dist=True):
    folder = root / project / ("dist" if under_dist else "") / f"release-{version}"
    folder.mkdir(parents=True)
    for name, data in files.items():
        (folder / name).write_bytes(data)


def test_the_local_releases_are_installed_with_the_same_checks(tmp_path, capsys):
    repos, target = tmp_path / "repos", tmp_path / "tools"
    _folder(repos, MONITOR, "2.2.3", _monitor_files("2.2.3"), under_dist=False)
    _folder(repos, MONITOR, "2.2.4", _monitor_files("2.2.4"))
    _folder(repos, MONITOR, "9.0.0-unsigned", {})   # not a release folder
    _folder(repos, ANDROID, "0.1.4", _apk_files())
    source = tools.LocalReleases(repos)
    assert _put(MONITOR, "install", target, source) == 0 and tools.installed_version(target / MONITOR, MONITOR) == "2.2.4"
    assert _put(ANDROID, "install", target, source) == 0 and (target / ANDROID / "0.1.4" / APK).read_bytes() == _app()
    capsys.readouterr()


@pytest.mark.parametrize("layout, said", (((), "is not there"), ((".",), "no release-X.Y.Z folder"), (("dist/release-0.1.4-draft",), "no release-X.Y.Z folder")))
def test_local_releases_that_cannot_be_found_are_a_failure_that_says_where_it_looked(tmp_path, capsys, layout, said):
    repos, target = tmp_path / "repos", tmp_path / "tools"
    repos.mkdir()
    for path in layout:
        (repos / ANDROID / path).mkdir(parents=True, exist_ok=True)
    source = tools.LocalReleases(repos)
    for arguments in (["status"], ["apply"], ["install", ANDROID]):
        assert tools.main([*arguments, "--workspace", str(target)], source=source) == 1
        streams = capsys.readouterr()
        assert said in streams.err and str(repos / ANDROID) in streams.err and "github" in streams.err
        assert "no published release" not in streams.out
    assert not (target / ANDROID).exists()


def test_the_copy_of_a_published_release_is_found_and_the_plain_folder_wins(tmp_path):
    repos, target = tmp_path / "repos", tmp_path / "tools"
    _folder(repos, MONITOR, "2.2.6-github", _monitor_files("2.2.6"))
    source = tools.LocalReleases(repos)
    assert tools.latest_release(source, MONITOR).version == "2.2.6"
    assert _put(MONITOR, "install", target, source) == 0 and tools.installed_version(target / MONITOR, MONITOR) == "2.2.6"
    _folder(repos, MONITOR, "2.2.6", {})
    assert tools.latest_release(source, MONITOR).assets == {}


@pytest.mark.parametrize("broken", (tools.ZIP_NAME, tools.SUMS_NAME, tools.SIGNATURE_NAME))
def test_an_altered_local_release_installs_nothing(tmp_path, broken, capsys):
    files = _monitor_files("2.2.4")
    files[broken] = base64.b64encode(bytes(64)) if broken == tools.SIGNATURE_NAME else files[broken] + b"#"
    _folder(tmp_path / "repos", MONITOR, "2.2.4", files)
    assert _put(MONITOR, "install", tmp_path / "tools", tools.LocalReleases(tmp_path / "repos")) == 1
    assert not (tmp_path / "tools" / MONITOR).exists() and "nothing was installed" in capsys.readouterr().err


def test_the_source_of_the_releases_follows_the_settings(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(tools, "SETTINGS_PATH", tmp_path / "settings.json")
    for name in ("UPDATE_SOURCE", "LOCAL_ROOT", "SOURCE_BASE"):
        monkeypatch.delenv(f"ELECTRO_HOBBY_3D_UPDATER_{name}", raising=False)
    (tmp_path / "settings.json").write_text(json.dumps({"local_root": str(tmp_path)}), encoding="utf-8")
    assert isinstance(tools.release_source(), tools.LocalReleases) and tools.release_source().root == tmp_path
    monkeypatch.setattr(tools.GitHub, "_open", lambda *_args: pytest.fail("the local source asks nothing of the network"))
    assert tools.main(["status", "--workspace", str(tmp_path / "t")]) == 1
    assert f"releases: local releases in {tmp_path}" in capsys.readouterr().out
    monkeypatch.setenv("ELECTRO_HOBBY_3D_UPDATER_UPDATE_SOURCE", "github")
    assert isinstance(tools.release_source(), tools.GitHub)
    monkeypatch.setenv("ELECTRO_HOBBY_3D_UPDATER_UPDATE_SOURCE", "local")
    monkeypatch.setenv("ELECTRO_HOBBY_3D_UPDATER_LOCAL_ROOT", str(tmp_path / "missing"))
    assert tools.main(["status", "--workspace", str(tmp_path / "t")]) == 1
    assert "is not there" in capsys.readouterr().err


def test_the_dispatcher_runs_the_tools_module_without_forcing_the_checkout_folder():
    calls = []

    def runner(command, **_kwargs):
        calls.append(command)

        class Result:
            returncode = 0

        return Result()

    args = build_parser().parse_args(["install", "--ecosystem", "tools", ANDROID, "--preview"])
    assert dispatch(args, runner=runner) == 0
    assert calls[0] == [*module_command("electro_hobby_3d_updater.tools_ecosystem"), "--cli", "install", ANDROID, "--preview"]
    assert workspace_arguments("tools", "/chosen") == ["--workspace", os.path.abspath("/chosen")]
    # what the dispatcher builds is what the module reads
    assert tools.build_parser().parse_args(calls[0][calls[0].index("--cli") + 1:]).project == ANDROID
    with pytest.raises(SystemExit):
        build_parser().parse_args(["install-updaters", "--ecosystem", "tools"])


@pytest.mark.parametrize("app", [_app(b"apk", b"certificate of someone else"), _app(b"apk", CERTIFICATE, b"another"), b"apk"])
def test_an_apk_without_the_certificate_of_the_releases_is_not_kept(tmp_path, capsys, app):
    files = {APK: app, tools.SUMS_NAME: _sums({APK: app})}
    files[tools.SIGNATURE_NAME] = base64.b64encode(_sign(SECRET, files[tools.SUMS_NAME])[1]) + b"\n"
    source = Source({ANDROID: [("0.1.4", files, False)]})
    assert _put(ANDROID, "install", tmp_path, source) == 1
    assert "certificate of the releases" in capsys.readouterr().err
    assert not (tmp_path / ANDROID / "0.1.4" / APK).exists() and tools.installed_version(tmp_path / ANDROID, ANDROID) is None


def test_the_certificate_can_be_switched_off_and_only_by_a_clear_no(tmp_path, monkeypatch):
    for value, asked in (("0", False), ("no", False), ("off", False), ("false", False), ("1", True), ("maybe", True)):
        monkeypatch.setenv("ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_CERTIFICATE", value)
        assert tools.apk_certificate_required() is asked, value
    monkeypatch.setenv("ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_CERTIFICATE", "0")
    path = tmp_path / "app.apk"
    path.write_bytes(b"not an app")
    tools.check_apk_certificate(path)


def test_the_certificate_asked_for_is_the_published_one_unless_another_is_named(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "SETTINGS_PATH", tmp_path / "settings.json")
    monkeypatch.delenv("ELECTRO_HOBBY_3D_UPDATER_APK_CERTIFICATE_SHA256")
    assert tools.expected_apk_certificate() == tools.apk_certificate.RELEASE_CERTIFICATE_SHA256
    tools.SETTINGS_PATH.write_text(json.dumps({"apk_certificate_sha256": "AB:" * 31 + "AB"}), encoding="utf-8")
    assert tools.expected_apk_certificate() == "ab" * 32


def test_every_signature_scheme_is_read(tmp_path):
    path = tmp_path / "app.apk"
    path.write_bytes(_app(schemes=(0x7109871A, 0xF05368C0, 0x1B93AD61)))
    assert tools.apk_certificate.fingerprints(path) == [hashlib.sha256(CERTIFICATE).hexdigest()] * 3
    path.write_bytes(_app()[:-30])
    assert tools.apk_certificate.fingerprints(path) == []
