"""Hundred Lamps Key: what the website and the bots' chat know about it.

The place is app/game/maps/events/plunder_bay/lamps.py, its twist (the
merchantman) app/game/worlds/area_rules/plunder_bay/lamps.py, its moving
scenery, arrival scene and picture static/js/worlds/plunder_bay/lamps.js.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA: Dict[str, Any] = {
    "name": "Hundred Lamps Key",
    "blurb": "A wreckers' key at dead of night: a hundred lamps and thirteen lighthouses -- a striped "
             "one, a leaning one, one that is a teapot, one built upside down, a tiny one for shrimps "
             "-- crowded round the ruined Pharos with the idol in its fire. Then the bells ring: the "
             "merchantman Prudence is sighted, steering by the lights. The crew with the most Great "
             "Lamps lit brings her aground on its own beach, gold and all.",
}

TWIST: Dict[str, str] = {
    "kind": "merchantman",
    "line": "The merchantman's been sighted -- light the Great Lamps, and bring her in on our side!",
    "mind": "mind the merchantman's bows",
    "says": "the merchantman Prudence steers by the lamps and runs aground for whichever crew has lit "
            "the most",
    "place": "a wreckers' island of a hundred lamps and thirteen lighthouses, at night",
}

BADGES: List[Tuple[Any, ...]] = [
    ("pb_lamplighter", "Lamplighter", "pb_lamps_lit", [1, 10, 40, 120, 300],
     ["Match", "Taper", "Lamplighter", "Lightkeeper", "Pharos"],
     "Lit one of Hundred Lamps Key's Great Lamps in your crew's colour while the merchantman was "
     "in sight (or took one over).", "em_pb_lamplighter", "lamps lit"),
    ("pb_wrecker", "Wrecker", "pb_wrecks", [1, 5, 15, 40, 100],
     ["False Friend", "Moon Curser", "Wrecker", "Siren of the Rocks", "Bane of the Prudence"],
     "Brought the merchantman Prudence aground on your own crew's beach, with a lamp of your own "
     "lighting among the ones that did it.", "em_pb_wrecker", "ships brought ashore"),
]

SPEECH: List[Tuple[str, str, int, str]] = [
    ("pb_prudence", "The Prudence strikes", 45,
     "The merchantman Prudence ran aground on one crew's beach (or sailed safely by)."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How the Prudence's end reads from one bot's side."""
    if kind != "pb_prudence":
        return None
    if event.get("safe"):
        return ("The merchantman sailed safely by -- the lamps were even.", "neutral")
    if bool(team) and event.get("team") == team:
        return ("The Prudence ran aground on our beach -- her gold is all over the sand!", "ally")
    return ("The Prudence ran aground on their beach -- go and rob it before they bank it!", "enemy")


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("pb_prudence", "ally"): ["she's ours", "gold on the beach!", "grab it all", "told you, more lamps", "ez ship"],
    ("pb_prudence", "enemy"): ["they got the ship", "rob the beach", "get their lamps next time", "ugh, more lamps"],
    ("pb_prudence", "neutral"): ["she got away", "one more lamp...", "bye Prudence", "so close"],
}
