"""Maps that bring everything of their own.

A world's first maps are written into the world's own modules.  A map built
since is a handful of files, all named after it, and nothing else has to be
edited to add one but its line in :data:`ORDER`:

``app/models/areas/<world>/<id>.py``           what the web side knows about it (this package)
``app/game/maps/.../<id>.py``                  the place itself (beside the world's other maps)
``app/game/worlds/area_rules/<world>/<id>.py`` the rules it brings: its twist, its obstacles
``static/js/worlds/<world>/<id>.js``           its moving scenery, its arrival scene, its
                                               world-page picture and its twist's client half
``tools/thumbstudio/sets/<world>/<id>.js``     its set for the thumbnail studio

A map's module here has, as plain data (no game code is imported):

``AREA``      ``{"name", "blurb"}`` -- its id, script and thumbnail are filled in from
              where it lives; a Blackout Relay map may add ``captures`` and ``minutes``
``TWIST``     for an event world's map, the twist it brings: ``kind`` (its id in the
              rules), ``line`` (what a bot hears as it starts), ``mind`` (what to mind, in
              a few words: "mind the gulls"), ``says`` (what happens, a short clause with
              no capital, no full stop and no place name -- the world's description strings
              them together: "the gulls snatch any small hider in the open"); it may add
              ``place`` (what kind of place it is, the same way: "a hotel in the Alps,
              snowed in for New Year 1927"), which the language model is told, and in
              Prop Panic ``hide`` (``line`` as the hiders hear it: "keep moving!")
``DISGUISES`` for a Prop Panic map, how many kinds of thing to hide as it adds to the
              world's (the world page counts them all)
``BADGES``    badge ladders of its own (``badges._badge`` arguments, as the world's)
``SPEECH``    speech events of its own, ``describe(kind, event, name, team)`` how one
              reads from a bot's side, and ``CANNED`` the stock lines for them

A world picks its maps up with the helpers below (:func:`entries`,
:func:`badges`, :func:`speech`...).  Order matters: the event worlds' and Last
Light's maps are placed on their big map by their position in the list, so a
new one goes on the end.
"""
from __future__ import annotations

import importlib
import importlib.util
from typing import Any, Dict, List, Optional, Tuple

ORDER: Dict[str, List[str]] = {
    "blackout_relay": ["popup", "hourglass", "trolls", "tulou", "glassorchard", "antfarm",
                       "mosaic", "totora"],
    "last_light": ["icederby", "bigthings", "boneyard", "popcorn", "yuletown", "ufo",
                   "whirligig", "parade"],
    "rail_rivals": ["circus", "windwagon", "attic", "ghosttrain", "redwood", "sevenhills",
                    "polarnight", "magnet"],
    "prop_panic": ["postoffice", "penguins", "olympus", "gameshow", "yokai", "dollhouse",
                   "airport", "seaside"],
    "whodunit": ["palais", "cabinet", "chess", "onair", "edelweiss", "rangmahal", "golem",
                 "lair"],
    "sky_sprint": ["loom", "skywhales", "owls", "ministry", "jellydrift", "fridge", "davinci",
                   "constellations"],
    "plunder_bay": ["bathtub", "inkwell", "toadstool", "hulltown", "powderkeg", "serpent",
                    "xochi", "lamps"],
}

_loaded: Dict[str, List[Tuple[str, Any]]] = {}


def exists(module: str) -> bool:
    """Is there a module by this name (without importing it)?"""
    try:
        return importlib.util.find_spec(module) is not None
    except (ImportError, ValueError):
        return False


def modules(world_id: str) -> List[Tuple[str, Any]]:
    """``(map id, its module)`` for every map of ``world_id`` that is written,
    in order."""
    found = _loaded.get(world_id)
    if found is None:
        found = []
        for area_id in ORDER.get(world_id, []):
            name = "%s.%s.%s" % (__name__, world_id, area_id)
            if exists(name):
                found.append((area_id, importlib.import_module(name)))
        _loaded[world_id] = found
    return found


def entries(world_id: str, **defaults: Any) -> List[Dict[str, Any]]:
    """The maps' registry entries (the ``areas`` list the world page, the join
    shuffle and the game hosts' catalogues read)."""
    out = []
    for area_id, module in modules(world_id):
        entry: Dict[str, Any] = {"id": area_id}
        entry.update(defaults)
        entry.update(module.AREA)
        entry["script"] = "/static/js/worlds/%s/%s.js" % (world_id, area_id)
        out.append(entry)
    return out


def badges(world_id: str) -> List[Tuple[Any, ...]]:
    return [spec for _, m in modules(world_id) for spec in getattr(m, "BADGES", ())]


def speech(world_id: str) -> List[Tuple[str, str, int, str]]:
    return [spec for _, m in modules(world_id) for spec in getattr(m, "SPEECH", ())]


def canned(world_id: str) -> Dict[Tuple[str, str], List[str]]:
    out: Dict[Tuple[str, str], List[str]] = {}
    for _, m in modules(world_id):
        out.update(getattr(m, "CANNED", None) or {})
    return out


def describe(world_id: str, kind: str, event: Dict[str, Any], name: str, team: str
             ) -> Optional[Tuple[str, str]]:
    """How an event one of these maps brought reads from a bot's side, or None
    if it is none of theirs."""
    for _, m in modules(world_id):
        if any(spec[0] == kind for spec in getattr(m, "SPEECH", ())):
            return m.describe(kind, event, name, team)
    return None


def twists(world_id: str) -> List[Tuple[str, str, Dict[str, Any]]]:
    """``(map id, map name, TWIST)`` for the maps that bring a twist."""
    return [(area_id, m.AREA["name"], m.TWIST) for area_id, m in modules(world_id)
            if getattr(m, "TWIST", None)]


def lines(world_id: str) -> Dict[str, str]:
    """Twist kind -> what a bot hears as it starts."""
    return {tw["kind"]: tw["line"] for _, _, tw in twists(world_id) if tw.get("line")}


def happens(world_id: str) -> List[str]:
    """What happens on each of these maps, a clause each, for the world's
    description."""
    return [tw["says"] for _, _, tw in twists(world_id)]


def said(world_id: str) -> List[str]:
    """Every one of these maps with what happens there -- "The Vanishing
    Cabinet (every guest's name is shuffled)" -- for the language model's
    picture of the world."""
    out = []
    for _, name, tw in twists(world_id):
        place = "%s: " % tw["place"] if tw.get("place") else ""
        out.append("%s (%s%s)" % (name, place, tw["says"]))
    return out


def listed(items: List[str], before: str = "", after: str = "") -> str:
    """``items`` as a sentence says them, or nothing at all when there are
    none (so that a text reads right before the first of them is written)."""
    if not items:
        return ""
    return before + (", ".join(items[:-1]) + " and " + items[-1] if len(items) > 1 else items[0]) + after


_SAID = ("no one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
         "fifteen sixteen seventeen eighteen nineteen").split()
_TENS = "zero ten twenty thirty forty fifty sixty seventy eighty ninety".split()


def spelled(n: int) -> str:
    """``n`` as the texts say it: 22 -> "twenty-two"."""
    if n < 20:
        return _SAID[max(0, n)]
    if n >= 100:
        return str(n)
    return _TENS[n // 10] + ("-" + _SAID[n % 10] if n % 10 else "")


def ladder(rungs: List[int], n: int) -> List[int]:
    """A "won on every map" badge's thresholds for ``n`` maps: the rungs it
    always had below ``n``, then ``n`` itself -- nobody who earned a rung
    loses it, and the top one is every map there is."""
    return [r for r in rungs if r < n] + [n]
