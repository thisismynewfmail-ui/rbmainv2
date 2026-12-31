"""The rules Last Light's newer places bring with them: their set pieces.

A place that does something of its own -- floods, buries, crushes, runs a
train through itself -- keeps it here, in a module named after the place with
a class called ``Rules`` in it, built on
:class:`~app.game.worlds.set_pieces.SetPiece` (which explains itself).  A
place without a module here has its lure, like the first twenty-two.
"""
from __future__ import annotations

import importlib
from typing import Any, Optional


def load(area_id: str) -> Optional[Any]:
    """The place's ``Rules``, imported the first time a round is set up
    there; None for a place that has none."""
    name = "%s.%s" % (__name__, area_id)
    try:
        module = importlib.import_module(name)
    except ModuleNotFoundError as exc:
        # (only the module itself may be missing: something it imports that
        # is not there is a mistake, and says so)
        if exc.name != name:
            raise
        return None
    return module.Rules
