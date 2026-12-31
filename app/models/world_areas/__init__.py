"""The newer maps' cards: what the platform knows about a map, kept with it.

A world's first maps are listed where the world is (app/models/worlds.py,
app/models/event_worlds/<id>.py, and its map package).  Every map built since
brings a *card* of its own, so adding one touches files that belong to it and
one line that puts it in the rotation::

    app/models/world_areas/<world>/__init__.py   ORDER: the ids, in the order
                                                 the world page lists them.
                                                 A map is in the rotation (the
                                                 random roll when a round ends,
                                                 the join shuffle, the world
                                                 page, the sleeping rounds)
                                                 exactly when it is in here.
    app/models/world_areas/<world>/<map>.py      its card (below)
    app/game/maps/.../<map>.py                   the map itself
    static/js/worlds/<world>/<map>.js            its moving scenery, arrival
                                                 scene and world-page picture

A card is a module of plain data (it imports no game code, because the
website, the bot director and the game hosts all read it):

``AREA``      the map's entry in the world registry: ``id``, ``name``,
              ``blurb`` and whatever else the world's entries carry.
              ``script`` is filled in when it is the usual one.
``SPEECH``    the speech events its twist raises, as the event worlds list
              theirs: (kind id, label, default chance, help).
``CANNED``    their stock lines: {(kind, relation): [lines]}.
``describe``  (kind, event, name, team) -> (text, relation) or None, for
              those kinds.

Only ``AREA`` is required.  Append to an ORDER, never reorder it: a map's
place on the world's grid comes from its position.
"""
from __future__ import annotations

import importlib
from typing import Any, Dict, List, Optional, Tuple

_cards: Dict[str, List[Any]] = {}


def order(world_id: str) -> List[str]:
    """The ids of the world's newer maps, in order ([] when it has none)."""
    try:
        package = importlib.import_module("%s.%s" % (__name__, world_id))
    except ModuleNotFoundError as exc:
        if exc.name != "%s.%s" % (__name__, world_id):
            raise
        return []
    return list(package.ORDER)


def card(world_id: str, area_id: str) -> Any:
    """One map's card module, whether or not it is in the rotation yet."""
    return importlib.import_module("%s.%s.%s" % (__name__, world_id, area_id))


def modules(world_id: str) -> List[Any]:
    """Every newer map's card, in order."""
    found = _cards.get(world_id)
    if found is None:
        found = _cards[world_id] = [card(world_id, a) for a in order(world_id)]
    return found


def entry(world_id: str, module: Any) -> Dict[str, Any]:
    """A card's registry entry, its script filled in."""
    area = dict(module.AREA)
    area.setdefault("script", "/static/js/worlds/%s/%s.js" % (world_id, area["id"]))
    return area


def entries(world_id: str) -> List[Dict[str, Any]]:
    """The registry entries of the world's newer maps, in order."""
    return [entry(world_id, m) for m in modules(world_id)]


def names(world_id: str) -> List[Tuple[str, str]]:
    """(id, name) of the world's newer maps, for its map package."""
    return [(m.AREA["id"], m.AREA["name"]) for m in modules(world_id)]


# ------------------------------------------------------------ speech events
def speech(world_id: str) -> List[Tuple[Any, ...]]:
    """The speech events the world's newer maps raise, each kind once."""
    out: List[Tuple[Any, ...]] = []
    seen = set()
    for module in modules(world_id):
        for row in getattr(module, "SPEECH", None) or []:
            if row[0] not in seen:
                seen.add(row[0])
                out.append(tuple(row))
    return out


def canned(world_id: str) -> Dict[Tuple[str, str], List[str]]:
    out: Dict[Tuple[str, str], List[str]] = {}
    for module in modules(world_id):
        out.update(getattr(module, "CANNED", None) or {})
    return out


def describe(world_id: str, kind: str, event: Dict[str, Any], name: str,
             team: str) -> Optional[Tuple[str, str]]:
    """What a newer map's speech event reads like from one bot's side."""
    for module in modules(world_id):
        mine = getattr(module, "describe", None)
        if mine is None:
            continue
        told = mine(kind, event, name, team)
        if told:
            return told
    return None
