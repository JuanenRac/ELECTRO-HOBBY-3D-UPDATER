# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - Qt Quick window over the dispatcher: qt_gui.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The visual window of this tool, in the same family as the HYDRA-UMC, URTC, A.R.M.O.R. and EH3D updaters.

It is still only a dispatcher: it shows the ecosystems, opens the window of the updater each one has, and asks each updater's own command line for its status (the same
`python -m <module> --cli status` that main.py runs). An ecosystem that has published nothing yet is marked as such on its card and in the log.
TOOLS has no window of its own: its card installs or updates its programs after a confirmation. Nothing here installs or updates anything by itself.

PySide6 is imported only when the window is opened; the command line keeps needing nothing but the standard library.
"""
from __future__ import annotations

import ctypes
import os
import subprocess
import sys
import threading
from importlib.util import find_spec
from pathlib import Path

from PySide6.QtCore import Property, QCoreApplication, QEvent, QObject, QUrl, Signal, Slot
from PySide6.QtGui import QGuiApplication, QIcon
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle

from . import __version__, local, rollback, tools_ecosystem
from . import main as main_module
from .children import CAPTURED_TEXT, child_environment, module_command, neutral_folder
from .ecosystems import ECOSYSTEMS, ECOSYSTEMS_BY_KEY
from .i18n import LANGUAGES, text
from .main import CHANGE_TIMEOUT, run_with_tree_timeout, workspace_arguments

ACCENTS = {"hydra-umc": "#ff8a3d", "urtc": "#43db9b", "armor": "#38d4e6", "eh3d": "#b48cff", "tools": "#f3ba55"}
DEFAULT_ACCENT = "#38d4e6"


def accent_of(ecosystem) -> str:
    return ecosystem.accent or ACCENTS.get(ecosystem.key, DEFAULT_ACCENT)


def installed(module: str) -> bool:
    """Is the updater's package importable in this Python? (checked without importing it)"""
    try:
        return find_spec(module.split(".")[0]) is not None
    except (ImportError, ValueError):
        return False


class Bridge(QObject):
    languageChanged = Signal()
    logChanged = Signal()
    busyChanged = Signal()
    workspaceChanged = Signal()
    # the worker thread never touches the log or the busy flag itself: it emits these, and Qt delivers
    # them to this object's own thread (queued), where the properties the window reads are changed
    _lineAdded = Signal(str)
    _busyChanging = Signal(bool)

    def __init__(self, workspace: Path) -> None:
        super().__init__()
        saved = local.read_settings(main_module.SETTINGS_PATH).get("language")
        self._language = saved if saved in {code for code, _name in LANGUAGES} else "en"
        self._log: list[str] = []
        self._busy = False
        self._workspace = str(workspace)
        #: whether the person chose the folder in this window: only then is it forced on an updater that has its own
        self._workspace_chosen = False
        self._lineAdded.connect(self._apply_line)
        self._busyChanging.connect(self._apply_busy)

    # ---- what the window shows ----
    @Property(str, notify=languageChanged)
    def language(self) -> str:
        return self._language

    @Property(str, constant=True)
    def version(self) -> str:
        return __version__

    @Property(int, notify=languageChanged)
    def languageIndex(self) -> int:
        return [code for code, _name in LANGUAGES].index(self._language)

    @Property("QVariantList", constant=True)
    def languages(self) -> list:
        return [{"code": code, "name": name} for code, name in LANGUAGES]

    @Property("QVariantList", constant=True)
    def ecosystems(self) -> list:
        return [
            {
                "key": item.key,
                "name": item.display_name,
                "manifest": item.manifest_file,
                "accent": accent_of(item),
                "stripes": list(item.stripes) or [accent_of(item)],
                "noReleases": item.no_releases,
                "builtIn": item.built_in,
                "available": installed(item.module),
            }
            for item in ECOSYSTEMS
        ]

    @Property(str, notify=logChanged)
    def log(self) -> str:
        return "\n".join(self._log[-400:])

    @Property(bool, notify=busyChanged)
    def busy(self) -> bool:
        return self._busy

    @Property(str, notify=workspaceChanged)
    def workspace(self) -> str:
        return self._workspace

    @Property(str, notify=workspaceChanged)
    def toolsFolder(self) -> str:
        return str(tools_ecosystem.tools_folder(self._workspace if self._workspace_chosen else None))

    @Slot(str, str, result=str)
    def tr(self, language: str, key: str) -> str:   # noqa: D102 - the window passes the language so its labels refresh when it changes
        ecosystem = ECOSYSTEMS_BY_KEY.get(key.removeprefix("tag_")) if key.startswith("tag_") else None
        if ecosystem is not None and ecosystem.plugin:
            tags = dict(ecosystem.tags)
            return tags.get(language) or tags.get("en") or text(language, "tag_extra" if ecosystem.extra else "tag_plugin")
        return text(language, key)

    @Slot(str)
    def setLanguage(self, code: str) -> None:
        if code in {item[0] for item in LANGUAGES} and code != self._language:
            self._language = code
            self.languageChanged.emit()
            self._remember_language(code)

    def _remember_language(self, code: str) -> None:
        """Kept in the settings file, beside what the person wrote there. A file that does not read is left alone."""
        path = main_module.SETTINGS_PATH
        settings = local.read_settings(path)
        if not settings and path.exists():
            return
        try:
            rollback.write_json(path, {**settings, "language": code})
        except OSError:
            pass

    @Slot(str)
    def setWorkspace(self, path: str) -> None:
        if self._busy:   # what is running reads the folder for each ecosystem: the ones left would go to the new one
            self._add(text(self._language, "busy_folder"))
            return
        cleaned = QUrl(path).toLocalFile() if path.startswith("file:") else path
        if cleaned and Path(cleaned).is_dir():
            self._workspace = cleaned
            self._workspace_chosen = True
            self.workspaceChanged.emit()

    @Slot()
    def clearLog(self) -> None:
        self._log.clear()
        self.logChanged.emit()

    # ---- what it does: only ever run the ecosystem's own updater ----
    @Slot(str)
    def openUpdater(self, key: str) -> None:
        ecosystem = ECOSYSTEMS_BY_KEY.get(key)
        if ecosystem is None:
            return
        if ecosystem.built_in:   # no window of its own: its card has a button that installs or updates
            return
        if not installed(ecosystem.module):
            self._add(f"{ecosystem.display_name}: {text(self._language, 'missing_extra' if ecosystem.extra else 'missing')}")
            return
        # a separate process with its own window: this one stays usable and the two never share a Qt application.
        # It starts in the chosen workspace and is told about it (most updaters read an environment variable <ECOSYSTEM>_WORKSPACE,
        # URTC-UPDATER the current folder, which is not on the module path): started from this environment without a workspace it would
        # look for the projects inside this tool's own virtual environment.
        named = {f"{item.key.upper().replace('-', '_')}_WORKSPACE": self._workspace for item in ECOSYSTEMS if item.plugin or item.key in ("hydra-umc", "armor")}
        workspace_env = {**os.environ, **named}
        try:
            subprocess.Popen(module_command(ecosystem.module), close_fds=True, cwd=self._workspace, env=workspace_env)   # noqa: S603  (its window remembers its own folder)
        except OSError as error:   # the chosen folder is gone, or the system cannot start another process
            self._add(f"{ecosystem.display_name}: {text(self._language, 'failed')}: {error}")
            return
        self._add(f"{ecosystem.display_name}: {text(self._language, 'open')}")
        if ecosystem.no_releases:
            self._add(f"{ecosystem.display_name}: {text(self._language, 'unpublished')}")

    @Slot(str, bool)
    def check(self, key: str, offline: bool) -> None:
        if self._busy:
            return
        # busy is set here, on the window's own thread, BEFORE the worker starts: two quick clicks
        # can no longer start two workers
        self._apply_busy(True)
        keys = [item.key for item in ECOSYSTEMS] if key == "all" else [key]
        threading.Thread(target=self._check, args=(keys, offline), daemon=True).start()

    @Slot(str)
    def installLatest(self, key: str) -> None:
        """Install or update the programs of a built-in ecosystem; the window has asked for confirmation before calling this."""
        ecosystem = ECOSYSTEMS_BY_KEY.get(key)
        if self._busy or ecosystem is None or not ecosystem.built_in:
            return
        self._apply_busy(True)
        threading.Thread(target=self._install, args=(ecosystem,), daemon=True).start()

    def _install(self, ecosystem) -> None:
        try:
            self._add(f"=== {ecosystem.display_name} ===")
            workspace = workspace_arguments(ecosystem.key, self._workspace if self._workspace_chosen else None)
            command = [*module_command(ecosystem.module), "--cli", "apply", "--yes", *workspace]
            self._run(command, CHANGE_TIMEOUT)
        finally:
            self._set_busy(False)

    def _run(self, command: list[str], seconds: float) -> None:
        """Runs one command line and puts what it answers in the log."""
        try:
            done = run_with_tree_timeout(command, capture_output=True, timeout=seconds, env=child_environment(captured=True), cwd=neutral_folder(), **CAPTURED_TEXT)
        except (OSError, subprocess.TimeoutExpired) as error:
            self._add(f"{text(self._language, 'failed')}: {error}")
            return
        for line in (done.stdout + done.stderr).splitlines():
            self._add(line)
        self._add(text(self._language, "done") if done.returncode == 0 else f"{text(self._language, 'failed')} ({done.returncode})")

    def _check(self, keys: list[str], offline: bool) -> None:
        try:
            for key in keys:
                ecosystem = ECOSYSTEMS_BY_KEY[key]
                self._add(f"=== {ecosystem.display_name} ===")
                if ecosystem.no_releases:
                    self._add(text(self._language, "unpublished"))
                if not installed(ecosystem.module):
                    self._add(text(self._language, "missing_extra" if ecosystem.extra else "missing"))
                    continue
                follows = key != "eh3d" and not ecosystem.own_folder   # those two keep their own install folder unless one is chosen here
                workspace = workspace_arguments(key, self._workspace if self._workspace_chosen or follows else None)
                command = [*module_command(ecosystem.module), "--cli", "status", *(["--offline"] if offline else []), *workspace]
                try:
                    done = run_with_tree_timeout(command, capture_output=True, timeout=900, env=child_environment(captured=True), cwd=neutral_folder(), **CAPTURED_TEXT)
                except (OSError, subprocess.TimeoutExpired) as error:
                    self._add(f"{text(self._language, 'failed')}: {error}")
                    continue
                for line in (done.stdout + done.stderr).splitlines():
                    self._add(line)
                self._add(text(self._language, "done") if done.returncode == 0 else f"{text(self._language, 'failed')} ({done.returncode})")
        finally:
            self._set_busy(False)

    def _add(self, line: str) -> None:
        self._lineAdded.emit(line)

    def _set_busy(self, value: bool) -> None:
        self._busyChanging.emit(value)

    @Slot(str)
    def _apply_line(self, line: str) -> None:
        self._log.append(line)
        self.logChanged.emit()

    @Slot(bool)
    def _apply_busy(self, value: bool) -> None:
        self._busy = value
        self.busyChanged.emit()


def _set_windows_app_id() -> None:
    """Gives the process its own identity on Windows, so the taskbar shows this window's icon and not the one of Python."""
    if sys.platform == "win32":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("ElectroHobby3D.Updater")
        except (AttributeError, OSError):
            pass


def launch_qt_gui(workspace: Path) -> int:
    _set_windows_app_id()
    QQuickStyle.setStyle("Basic")   # the window paints its own buttons; the native style refuses to be customised
    app = QGuiApplication.instance() or QGuiApplication(sys.argv)
    app.setApplicationName("ELECTRO-HOBBY-3D-UPDATER")
    app.setApplicationDisplayName("Electro Hobby 3D Updater")
    # The window carries the icon of the Electro Hobby 3D emblem: the .ico (several sizes, made from the SVG) when it is there, the SVG otherwise.
    images = Path(__file__).with_name("assets")   # inside the package, so it is there also when the package is installed and not run from its folder
    icon = images / "ELECTRO_HOBBY_3D_ICON.ico"
    if not icon.is_file():
        icon = images / "ELECTRO_HOBBY_3D_ICON.svg"
    app.setWindowIcon(QIcon(str(icon)))
    engine = QQmlApplicationEngine()
    bridge = Bridge(workspace)
    engine.rootContext().setContextProperty("backend", bridge)
    engine.load(QUrl.fromLocalFile(str(Path(__file__).with_name("qml") / "Main.qml")))
    if not engine.rootObjects():
        return 1
    for window in engine.rootObjects():
        if hasattr(window, "setIcon"):
            window.setIcon(app.windowIcon())
    code = app.exec()
    # The windows go first, while the bridge their bindings read still exists: the other way round every binding of the window reads a null `backend` while it closes and the
    # console fills with "Cannot read property ... of null".
    for window in engine.rootObjects():
        window.deleteLater()
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    del engine
    del bridge
    return code
