"""The Olympus Storeroom (Prop Panic) -- what the web side knows about it."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA = {"name": "The Olympus Storeroom",
        "blurb": "Where the gods keep the stuff: a marble self-storage on a cloud, crammed with every "
                 "object out of every myth -- and one crate that should never have been opened."}

TWIST = {
    "kind": "gaze",
    "mind": "mind the gorgon",
    "says": "Medusa walks the rooms, and whoever is in her green gaze with nothing in between turns to stone",
    "line": "Medusa is loose! When she turns her head, get behind something -- and watch for anything marble white.",
    "hide": "Medusa is loose! When she turns her head, get something between you and her, or you are a very white statue.",
    "place": "a self-storage the gods run on a cloud, all marble, gold and lost property",
}

DISGUISES = 46                      # the kinds of thing this place brings with it

BADGES: List[Tuple[Any, ...]] = [
    ("pp_stone_faced", "Stone Faced", "pp_gaze", [1, 5, 15, 40, 100],
     ["Chiselled", "Heart of Stone", "Gorgon Spotter", "Monument", "Hall of Statues"],
     "At the Olympus Storeroom, found a hider Medusa had just turned to stone.",
     "em_pp_gorgon", "statues found"),
    ("pp_do_not_look", "Do Not Look", "pp_mirror", [1, 3, 10, 25, 50],
     ["Quick Glance", "Polished", "Mirror Bearer", "Gorgon's Bane", "Perseus"],
     "At the Olympus Storeroom, held a mirror shield up to Medusa while she was looking.",
     "em_pp_mirror", "looks sent back"),
]

SPEECH: List[Tuple[str, str, int, str]] = [
    ("pp_stoned", "Turned to stone", 28,
     "The Olympus Storeroom: Medusa looks at a hider or a seeker, and they are stone for a while."),
    ("pp_mirrored", "Held up a mirror", 45,
     "The Olympus Storeroom: somebody faces Medusa with a mirror shield and she is the one who turns to stone."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How this place's own events read from one bot's side."""
    who = str(event.get("by") or "somebody")
    where = str(event.get("what") or "the storeroom")
    ours = bool(team) and str(event.get("by_team") or "") == team
    if kind == "pp_mirrored":
        if who == name:
            return ("You held a mirror shield up to Medusa near %s and turned her to stone." % where, "actor")
        if ours:
            return ("Your teammate %s held a mirror up to Medusa near %s: she is stone now." % (who, where), "ally")
        return ("%s held a mirror up to Medusa near %s: she is stone now." % (who, where), "neutral")
    if who == name:
        return ("Medusa looked straight at you near %s: you are a marble statue for a few seconds." % where, "victim")
    if ours:
        return ("Medusa has turned your teammate %s to stone near %s." % (who, where), "victim")
    return ("Medusa has turned %s of the other team to stone near %s." % (who, where), "ally")


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("pp_stoned", "victim"): ["i cant move", "she looked at me", "nooo im a statue", "ok i have marble legs", "HELP im a vase but WHITE"],
    ("pp_stoned", "ally"): ["medusa got one", "nice statue", "ty medusa", "that one is very white go look", "lol stone"],
    ("pp_mirrored", "actor"): ["LOOK AT YOURSELF", "mirror beats snakes", "perseus who", "no you"],
    ("pp_mirrored", "ally"): ["MIRROR", "omg that worked", "she turned herself to stone lol", "carry that shield forever pls"],
    ("pp_mirrored", "neutral"): ["ok medusa is out", "she looked in the mirror lol", "safe for a bit"],
}
