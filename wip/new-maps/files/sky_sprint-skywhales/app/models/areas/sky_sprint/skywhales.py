"""The Sky Whales, for the web side and the bots' chat (the place itself:
app/game/maps/events/sky_sprint/skywhales.py; the machines and the twist it brings:
app/game/worlds/area_rules/sky_sprint/skywhales.py)."""
from __future__ import annotations

from typing import Any, Dict, Optional, Tuple

AREA = {
    "name": "The Sky Whales",
    "blurb": "A pod of whales the size of islands, swimming home through the clouds at sunset with a "
             "fishing village on one back and a lighthouse on another. Run through the windmill, ride the "
             "calves, let a sleeper's snore throw you up, cross the ribs of Old Bones, ride the jet stream "
             "through a whale made of thunder and be slapped off the Diver's tail into the Old One's mouth "
             "-- then leave by the blowhole. And then they sing.",
}

TWIST = {
    "kind": "song",
    "line": "The whales are singing -- they all dive and rise together!",
    "mind": "mind the dive",
    "says": "the whales sing, and dive and rise together on one long note",
    "place": "a pod of colossal whales swimming home through the sunset clouds, a village on one back "
             "and a lighthouse on another",
}

BADGES = [
    ("ss_whale_rider", "Whale Rider", "ss_whales", [1, 25, 100, 300, 800],
     ["Stowaway", "Deckhand", "Pod Member", "Calf Whisperer", "Friend of the Old One"],
     "Rode the calves of the sky whales.", "em_ss_whales", "rides"),
    ("ss_swallowed", "Swallowed Whole", "ss_swallowed", [1, 10, 50, 200],
     ["Morsel", "Mouthful", "Regular Guest", "Indigestible"],
     "Got slapped off the Diver's tail into the Old One's mouth.", "em_ss_swallowed", "times swallowed"),
]

SPEECH = [
    ("ss_skywhales_gulp", "Swallowed whole", 22,
     "A racer was slapped off a whale's tail into another whale's mouth."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How it reads from one bot's side that somebody went in at the Old One's mouth."""
    if kind != "ss_skywhales_gulp":
        return None
    by = str(event.get("by") or "somebody")
    if event.get("by") and by == name:
        return ("A whale's tail slapped you into another whale's mouth.", "actor")
    ours = bool(team) and event.get("team") == team
    return ("A whale's tail slapped %s into another whale's mouth." % by, "ally" if ours else "enemy")


CANNED = {
    ("ss_skywhales_gulp", "actor"): ["i am inside a whale", "wheeee", "it smells of fish in here", "gulp"],
    ("ss_skywhales_gulp", "ally"): ["and down they go", "say hi to mr pocket", "nice landing, mind the tongue"],
    ("ss_skywhales_gulp", "enemy"): ["eaten, lol", "chew properly", "one less to worry about.. oh wait"],
}
