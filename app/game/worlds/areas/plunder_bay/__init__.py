"""The rules Plunder Bay's newer islands bring with them.

An island whose twist is its own keeps it here, in a module named after the
island: a :class:`~app.game.worlds.plunder_twists.Twist`, registered under
the kind the island names in ``extra["twist"]`` -- which is the island's id,
so that no two islands ever want the same name.  An island that dresses one
of the twists that are there already needs no module at all.
"""
from __future__ import annotations

import importlib
from typing import Any, Optional


def load(area_id: str) -> Optional[Any]:
    """The island's own rules, imported (and so registered) the first time a
    haul is set up on it; None for an island that has none."""
    name = "%s.%s" % (__name__, area_id)
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError as exc:
        # (only the module itself may be missing: something it imports that
        # is not there is a mistake, and says so)
        if exc.name != name:
            raise
        return None
