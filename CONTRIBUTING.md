# Contributing to ELECTRO-HOBBY-3D-UPDATER 🛠️

This tool is one command line and one window over the updaters of the ecosystems, and it installs the releases of the TOOLS programs itself. A change here therefore touches the machine of whoever uses it: the most useful contributions keep every action explicit, reversible and verified.

## Technology Stack
- **Language**: Python 3.10+, with PySide6 / Qt Quick for the window; the command line uses the standard library only.
- **Tests**: pytest; no network and no board are needed.

## Guidelines
1. **Nothing happens by itself.** `install` and `update` ask first; checking is read-only. Do not add a background update.
2. **Do not copy an updater into this tool.** Finding, installing and updating the projects of an ecosystem belongs to its own updater, run as a separate process.
3. **A TOOLS program is replaced only after its release has been checked**, and the previous version is kept. Keep that order.
4. **The window's texts are in eight languages** (`i18n.py`: English, Spanish, German, French, Italian, Japanese, Chinese and European Portuguese). A test refuses a missing one.
5. **No secrets, no private paths** in messages or files.
6. **Tests.** `python -m pytest tests -q` (with `PYTHONPATH=src`) must pass, and a change needs a test that fails without it. Use `test.sh` / `test.bat` or `build-test.sh` / `build-test.bat`; none of the build scripts changes the version.
7. **Documentation.** A change to the behaviour is written in the README (eight languages), in `docs/` and in `CHANGELOG.md` in the same commit.
