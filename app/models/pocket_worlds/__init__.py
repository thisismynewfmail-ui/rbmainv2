"""The Pocket Worlds: the phone's and the tablet's own game worlds.

The desktop worlds (app/models/worlds.py) need a keyboard, a mouse and a
round full of people.  These are what a phone gets in their place: short,
touch-first games drawn with the same avatars, the same plastic and the same
light, each a server world of its own with a rotation of maps -- everybody's
phone is on the same *live map* at the same moment, and it changes every
eight minutes -- and boards, stars, badges and saves on the account.

Each world is one module here holding everything the *site* needs to know,
as plain data:

``WORLD``    its entry: name, genre, tagline, description, colours, the
             scripts that run it, how to play, what a parent should know, and
             its maps -- id, name, blurb, twist, difficulty and the three
             scores that earn its stars
``FAMILY``   (name, colours) of the plate its badges are struck on
``BADGES``   its badge ladders, as ``badges._badge`` arguments
``DERIVED``  stats counted from other stats

The game itself is ``static/js/pocket/worlds/<id>.js`` with its maps beside
it, on the engine in ``static/js/pocket/``; the server's half (runs, scores,
play time, the pages) is ``app/pocket/``.  ``howto_readmes/pocket_worlds.txt``
walks through building one.

These worlds are deliberately *not* in ``worlds.WORLDS``: that list starts a
game host for every entry and the bot director indexes it by position.
Anything that may be handed either kind asks ``worlds.find``.
"""
from __future__ import annotations

import hashlib
import importlib
import importlib.util
import random
import sys
import threading
import time
import traceback
from typing import Any, Dict, List, Optional, Tuple

from ... import db

#: In the order they are listed.
MODULES: List[str] = [
    "page_turner",
    "take_two",
    "conga",
    "cloud_angler",
    "dust_bunny",
    "deep_time",
    "loud",
    "tall_order",
    "fair_share",
    "spell_it_out",
    "no_strings",
    "big_bang_bakery",
    "make_way",
]

#: How long a map stays the live one, in seconds.
ROTATE = 480

_read: Optional[Tuple[List[Any], List[Dict[str, Any]]]] = None     # (modules, entries)
_by_id: Dict[str, Dict[str, Any]] = {}
_reading = threading.RLock()


def _load() -> Tuple[List[Any], List[Dict[str, Any]]]:
    """Every world's module, in order, and the entries made of them.

    One that has not been written yet is simply not there, and one that will
    not import, or is not whole enough to show (see ``_define``), is left out
    with its traceback on the console: a slip in one game's data must not
    take the whole site down with it (``tools/pockettests.py`` does fail on it)."""
    global _read, _by_id
    with _reading:
        if _read is not None:
            return _read
        found: List[Any] = []
        entries: List[Dict[str, Any]] = []
        for name in MODULES:
            path = "%s.%s" % (__name__, name)
            if importlib.util.find_spec(path) is None:
                continue
            try:
                module = importlib.import_module(path)
                entry = _define(module, len(found))
            except Exception:
                print("[pocket] %s.py is left out until this is mended:" % name, file=sys.stderr)
                traceback.print_exc()
                continue
            found.append(module)
            if not entry.get("hidden"):
                entries.append(entry)
        entries.sort(key=lambda w: w["display_order"])
        _by_id = {w["id"]: w for w in entries}
        _read = (found, entries)
        return _read


def modules() -> List[Any]:
    """Every pocket world's module, in order: the ones the site can show."""
    return (_read or _load())[0]


def _define(module: Any, order: int) -> Dict[str, Any]:
    """A module's entry made whole: what may be left out is filled in, and
    what no page can do without -- its id and name, a map or more, each with
    an id and a name -- raises here rather than on somebody's page."""
    entry = dict(module.WORLD)
    world_id = entry["id"]
    if not world_id or not entry["name"] or not entry.get("maps"):
        raise ValueError("a pocket world needs an id, a name and maps: %r" % world_id)
    entry.setdefault("platform", "pocket")
    entry.setdefault("creator", "BLOCKHAVEN")
    entry.setdefault("genre", "Pocket World")
    entry.setdefault("tagline", "")
    entry.setdefault("description", "")
    entry["colors"] = (list(entry.get("colors") or []) + ["#5b8cff", "#8b6cff", "#ffc845"])[:3]
    entry["guide"] = dict(entry.get("guide") or {})
    entry.setdefault("features", [])
    entry.setdefault("howto", [])
    entry.setdefault("needs", [])
    entry["display_order"] = int(entry.get("display_order", 10 + order))
    entry.setdefault("scripts", ["/static/js/pocket/worlds/%s.js" % world_id])
    # points a second nobody can honestly pass, over a burst for a good start
    entry["score_rate"] = float(entry.get("score_rate", 2000))
    entry["score_burst"] = float(entry.get("score_burst", 20000))
    # what templates written for the desktop worlds may look at
    entry.setdefault("max_players", 1)
    entry.setdefault("team_count", 1)
    entry.setdefault("mode", "pocket")
    entry.setdefault("round_label", "One run")
    entry.setdefault("thumb", "")            # no live diorama: a picture or nothing
    maps = []
    for spec in entry["maps"]:
        spec = dict(spec)
        if not spec["id"] or not spec["name"]:
            raise ValueError("%s: every map needs an id and a name" % world_id)
        spec.setdefault("blurb", "")
        spec.setdefault("twist", "")
        spec.setdefault("difficulty", 2)
        spec["stars"] = [int(s) for s in spec.get("stars") or (1000, 3000, 8000)]
        maps.append(db.AttrDict(spec))
    entry["maps"] = maps
    entry["areas"] = maps            # the same list under the desktop worlds' name for it
    return db.AttrDict(entry)


def defs() -> List[Dict[str, Any]]:
    """Every pocket world's registry entry, in display order."""
    return (_read or _load())[1]


def reload() -> None:
    """Forget what was read, so that whoever asks next reads it again (the
    development server, after an edit).  A module that will not import any
    more is left out then like any other: somebody else's half-typed line is
    no reason for this page not to open."""
    global _read
    with _reading:
        for name in MODULES:
            sys.modules.pop("%s.%s" % (__name__, name), None)
        importlib.invalidate_caches()
        _read = None


def get(world_id: str) -> Optional[Dict[str, Any]]:
    defs()
    return _by_id.get(str(world_id or ""))


def module_of(world_id: str) -> Optional[Any]:
    for module in modules():
        if module.WORLD["id"] == world_id:
            return module
    return None


def ids() -> List[str]:
    return [w["id"] for w in defs()]


def map_of(world: Any, map_id: str) -> Optional[Dict[str, Any]]:
    if not isinstance(world, dict):
        world = get(world)
    for spec in (world or {}).get("maps") or []:
        if spec["id"] == map_id:
            return spec
    return None


def stars_for(spec: Optional[Dict[str, Any]], score: int) -> int:
    """How many of a map's three stars a score earns."""
    return sum(1 for goal in (spec or {}).get("stars") or [] if int(score) >= goal)


# ------------------------------------------------------------ the live map
def _bag(world_id: str, cycle: int, n: int) -> List[int]:
    seed = int.from_bytes(hashlib.sha256(("%s:%d" % (world_id, cycle)).encode()).digest()[:8], "big")
    order = list(range(n))
    random.Random(seed).shuffle(order)
    return order


def live(world_id: str, now: Optional[float] = None) -> Optional[Dict[str, Any]]:
    """The map this world is on right now, for everybody, and the one after.

    Worked out from the clock alone, so there is nothing to keep, nothing to
    restart and every page agrees.  The maps are dealt like a shuffled deck:
    all of them once before any comes round again, and never the same one
    twice running.  Worlds turn over at different moments.
    """
    world = get(world_id)
    if not world or not world["maps"]:
        return None
    now = time.time() if now is None else float(now)
    n = len(world["maps"])
    offset = int(hashlib.sha256(world_id.encode()).hexdigest()[:6], 16) % ROTATE
    slot = int((now + offset) // ROTATE)

    def at(k: int) -> Dict[str, Any]:
        cycle, i = divmod(k, n)
        order = _bag(world_id, cycle, n)
        if n > 1 and order[0] == _bag(world_id, cycle - 1, n)[-1]:
            order[0], order[1] = order[1], order[0]
        return world["maps"][order[i]]

    here, after = at(slot), at(slot + 1)
    return {"map": here["id"], "name": here["name"], "ends": (slot + 1) * ROTATE - offset,
            "next": after["id"], "next_name": after["name"], "slot": slot}


def map_count() -> int:
    return sum(len(w["maps"]) for w in defs())


# ------------------------------------------------------------------ the page
#: The engine every world runs on, in loading order.
ENGINE: List[str] = [
    "/static/js/engine/gl.js", "/static/js/engine/geometry.js", "/static/js/engine/shapes.js",
    "/static/js/engine/textures.js", "/static/js/engine/world_emblems.js",
    "/static/js/engine/pocket_emblems.js", "/static/js/engine/avatar.js",
    "/static/js/engine/pet.js", "/static/js/engine/particles.js",
    "/static/js/game/rigs.js", "/static/js/game/fauna.js", "/static/js/game/mannequin.js",
    "/static/js/pocket/core.js", "/static/js/pocket/gfx.js", "/static/js/pocket/fx.js",
    "/static/js/pocket/actors.js", "/static/js/pocket/touch.js", "/static/js/pocket/ui.js",
    "/static/js/pocket/sound.js", "/static/js/pocket/kit.js",
    "/static/js/pocket/kit_places.js", "/static/js/pocket/kit_things.js",
]


def scripts(world: Dict[str, Any]) -> List[str]:
    """Every script the game view loads for a world, in order.  A world asks
    for the parts only some of them use by name (``needs``: ``phys2d``)."""
    extra = ["/static/js/pocket/%s.js" % name for name in world.get("needs") or []]
    return ENGINE + extra + ["/static/js/pocket/app.js"] + list(world["scripts"])
