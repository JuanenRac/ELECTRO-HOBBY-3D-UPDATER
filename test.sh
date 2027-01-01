#!/usr/bin/env bash
# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - test.sh
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER test launcher: the tests and the checks of build-test, shown in a live panel; like build-test it installs into .venv first; the version is never changed. GPL-3.0-or-later.
PRETTY_MODE=test exec bash "$(dirname "$0")/build-test.sh" "$@"
