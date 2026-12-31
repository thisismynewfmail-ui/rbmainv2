"""The rules Rail Rivals' newer lines bring with them.

A line whose twist is its own keeps it here, in a module named after the
line: a :class:`~app.game.worlds.rail_twists.Twist`, registered under the
kind the line names in ``extra["twist"]`` -- which is the line's id, so that
no two lines ever want the same name.  So does a line that puts one of the
twists that are there already in a dress of its own: something else that
sweeps down across the crossings (``rail_twists.SWEEP_STYLES``), something
else that comes down on the track (``rail_twists.DRIFT_DRESS``).  A line that
uses one just as it is needs no module at all.
"""
from __future__ import annotations

import importlib
from typing import Any, Optional


def load(area_id: str) -> Optional[Any]:
    """The line's own rules, imported (and so registered) the first time a
    race is set up on it; None for a line that has none."""
    name = "%s.%s" % (__name__, area_id)
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError as exc:
        # (only the module itself may be missing: something it imports that
        # is not there is a mistake, and says so)
        if exc.name != name:
            raise
        return None
