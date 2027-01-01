# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - tests/conftest.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The tests see the same ecosystems on every computer: no plugin that happens to be installed here is taken."""
import os

os.environ["ELECTRO_HOBBY_3D_UPDATER_PLUGINS"] = "0"
# nor the list of extra updaters of the person who runs them
os.environ["ELECTRO_HOBBY_3D_UPDATER_EXTRAS_FILE"] = os.path.join(os.path.dirname(__file__), "no-such-extras.json")
# no test stops to ask: the ones about the question take this away
os.environ["ELECTRO_HOBBY_3D_UPDATER_ASSUME_YES"] = "1"
