"""Building only some of a world's maps.

A world's maps all live on one big map, far apart, and building every one of
them -- and the bots' graph over them -- takes a while.  The tools that look
at one place (tools/mapcheck.py, tools/shots.py, the test suites) name it in
``BLOCKHAVEN_ONLY_AREAS`` and only that place is built, standing exactly where
it stands on the whole map.  The game itself never sets this.
"""
from __future__ import annotations

import importlib
import os
from typing import Any, List, Optional, Set, Tuple

from ...models import areas

ENV = "BLOCKHAVEN_ONLY_AREAS"


def wanted() -> Optional[Set[str]]:
    """The map ids to build, or None for all of them."""
    text = os.environ.get(ENV, "")
    names = {part.strip() for part in text.split(",") if part.strip()}
    return names or None


def skip(area_id: str) -> bool:
    only = wanted()
    return only is not None and area_id not in only


def more(world_id: str, package: str) -> List[Tuple[str, str, str]]:
    """The maps of ``world_id`` that bring files of their own (app/models/
    areas/): ``(id, module name, name)`` for each whose place is built, in
    order.  The module is named rather than imported, so nothing is loaded
    that is not going to be played."""
    out = []
    names = {area_id: module.AREA["name"] for area_id, module in areas.modules(world_id)}
    for area_id in areas.ORDER.get(world_id, []):
        module = "%s.%s" % (package, area_id)
        if area_id in names and areas.exists(module):
            out.append((area_id, module, names[area_id]))
    return out


def load(module: Any) -> Any:
    return importlib.import_module(module) if isinstance(module, str) else module
