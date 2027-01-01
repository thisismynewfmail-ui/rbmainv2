"""Leonardo's Skyworks (app/game/maps/events/sky_sprint/davinci.py): what the
website and the bots' chat know about it."""
from __future__ import annotations

from typing import Any, Dict, Optional, Tuple

AREA = {
    "name": "Leonardo's Skyworks",
    "blurb": "Every flying machine in the old inventor's notebooks works. Fly a canvas wing over the town, "
             "cross the mill on its turning gears, ride an aerial screw, be shot out of the great crossbow at "
             "a figure nobody has told to stand still, run on steps of ink as the quill draws them -- and then "
             "up the back of the great bird, between the beats of its wings, to the top of the dome. Eureka!",
}

TWIST = {
    "kind": "eureka",
    "line": "EUREKA! The sketches are coming alive -- take the golden steps!",
    "mind": "mind the gears, they have doubled their pace",
    "says": "a stroke of genius sets the screws and the gears racing and draws golden steps across the sky",
    "place": "an old inventor's workshop and a cathedral dome in the Tuscan morning",
}

BADGES = [
    ("ss_davinci_bells", "Through the Bells", "ss_davinci_bells", [1, 5, 20, 60],
     ["Lucky", "Ding", "Dong", "Campanologist"],
     "Flew a canvas wing clean through the belfry in Leonardo's Skyworks.", "em_ss_davinci_bells", "times"),
    ("ss_davinci_beats", "Between the Beats", "ss_davinci_beats", [1, 5, 20, 60],
     ["Fledgling", "Wing-Walker", "Bird-Rider", "Old Friend of the Bird"],
     "Ran the whole back of the great bird without once being blown down it.", "em_ss_davinci_beats", "runs"),
]

SPEECH = [
    ("ss_davinci_bells", "Through the belfry", 45,
     "A racer flew a canvas wing clean through the bell tower's belfry, bells and all."),
]

CANNED = {
    ("ss_davinci_bells", "actor"): ["DING", "did anyone see that", "ding dong", "meant to do that"],
    ("ss_davinci_bells", "ally"): ["through the BELLS??", "ok that was good", "lol ding", "show off"],
    ("ss_davinci_bells", "enemy"): ["how", "they flew through it", "ok wow", "my ears"],
}


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How one of these reads from a bot's side."""
    if kind != "ss_davinci_bells":
        return None
    by = str(event.get("by") or "somebody")
    if event.get("by") and by == name:
        return ("You flew your wing clean through the belfry.", "actor")
    ours = bool(team) and event.get("team") == team
    return ("%s flew a canvas wing clean through the belfry%s." % (by, ", one of ours" if ours else ""),
            "ally" if ours else "enemy")
