# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - Text of the child processes: children.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""How the Python processes this tool starts are run, how they write their text, and how it is read.

``python -m`` looks for modules in the current folder first, and that folder may be one that holds downloaded projects: a module put there would run instead of the
updater. Every module is therefore started without the current folder on its path, and the command line runs it from the home folder of the person.

A Python child writing to a pipe uses the code page of the system: a project or file name that it cannot hold ends the child with an error. Captured output is asked for in
UTF-8 and read as UTF-8; output that goes straight to the console keeps the encoding of the console and only replaces what it cannot hold. A byte that cannot be decoded is
replaced, never an error."""
from __future__ import annotations

import os
import sys
from pathlib import Path

#: Keyword arguments to read captured text.
CAPTURED_TEXT = {"encoding": "utf-8", "errors": "replace"}


#: For a Python without -P (3.10): `-c` puts the current folder first on the path; it is taken off before anything that is not built in is imported.
_WITHOUT_CURRENT_FOLDER = "import sys; sys.path.pop(0); import runpy; runpy.run_module(sys.argv.pop(1), run_name='__main__', alter_sys=True)"


def module_command(module: str, *, version: tuple[int, ...] = tuple(sys.version_info)) -> list[str]:
    """The command that runs `module` with the Python of this tool and never takes it, or what it imports, from the current folder."""
    if version >= (3, 11):
        return [sys.executable, "-P", "-m", module]
    return [sys.executable, "-c", _WITHOUT_CURRENT_FOLDER, module]


def neutral_folder() -> str:
    """The folder the updaters and pip are run from: the home folder of the person, never a workspace of downloaded code. A relative path in a setting is read from here."""
    return str(Path.home())


def child_environment(*, captured: bool, base: dict[str, str] | None = None) -> dict[str, str]:
    environment = dict(os.environ if base is None else base)
    if captured:
        environment["PYTHONIOENCODING"] = "utf-8:replace"
    else:
        environment.setdefault("PYTHONIOENCODING", ":replace")   # a choice of the person is kept
    return environment


def print_whatever_the_console_holds(*streams) -> None:
    """A character the console cannot hold is shown with a replacement mark instead of ending the command."""
    for stream in streams:
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(errors="replace")
