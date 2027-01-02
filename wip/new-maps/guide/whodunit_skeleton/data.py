"""The Clay House: what the web side, the badges and the bots' chat know of it."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA: Dict[str, Any] = {                   # (id, script and thumbnail are filled in)
    "name": "The Clay House",
    "blurb": "A potter's house on a walled yard, 1590: the parlour, the workshop, the kitchen, a cellar "
             "under a trapdoor -- and out in the lane something of clay, walking.",
}

TWIST: Dict[str, Any] = {
    "kind": "MYTWIST",                     # = the rules' class, = extra["twist"] of the place
    # no capital, no full stop, no place name: "each place has its twist: ..., SAYS and ..."
    "says": "a clay golem walks the lane and takes hold of whoever runs",
    # what kind of place it is, the same way (only the language model reads it)
    "place": "a potter's house in Prague, 1590",
}

# (badge id, name, stat, thresholds, a rank for each, what for, emblem, unit)
BADGES: List[Tuple[Any, ...]] = [
    ("wd_MYPLACE", "Feet of Clay", "wd_MYTWIST", [1, 3, 10, 25],
     ["Potter", "Kiln Master", "Feet of Clay", "The Word on Its Brow"],
     "Caught the murderer while the golem was walking.", "em_wd_MYPLACE", "golem catches"),
]

# (event kind, label, chance in a hundred that a bot has something to say, help)
SPEECH: List[Tuple[str, str, int, str]] = [
    ("wd_MYPLACE_grab", "The golem", 45, "The Clay House: the golem has taken hold of somebody."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How one of SPEECH reads from bot ``name``'s side: (text, relation), the
    relation "actor", "victim", "ally", "enemy" or "neutral"."""
    who = str(event.get("by") or "somebody")
    if kind == "wd_MYPLACE_grab":
        if who == name:
            return ("The golem has got you.", "victim")
        return ("The golem has got hold of %s." % who, "neutral")
    return None


# stock lines, by (event kind, relation), for when there is no language model
CANNED: Dict[Tuple[str, str], List[str]] = {
    ("wd_MYPLACE_grab", "victim"): ["PUT ME DOWN", "help", "ok i walked into that"],
    ("wd_MYPLACE_grab", "neutral"): ["dont run!!", "walk, dont run", "it only takes runners"],
}
