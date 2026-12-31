"""The obstacles Sky Sprint's newer courses bring with them.

A course whose machinery is its own keeps it here, in a module named after the
course::

    MACHINES = [Drum(), Bubble()]     kinds of obstacle only it has
                                      (app/game/worlds/sky_machines.py, Machine)
    RULES = MyRules()                 anything else it does to a race there
                                      (sky_machines.CourseRules); optional

A course built only of the machinery there is already needs no module at all.
"""
from __future__ import annotations

import importlib
from typing import Any, Optional


def load(area_id: str) -> Optional[Any]:
    """The course's own module, imported the first time a race is set up on it
    (or its route is proved); None for a course that has none."""
    name = "%s.%s" % (__name__, area_id)
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError as exc:
        # (only the module itself may be missing: something it imports that is
        # not there is a mistake, and says so)
        if exc.name != name:
            raise
        return None
