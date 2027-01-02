"""The Midnight Mystery Hour: what the web side and the bots' chat know of it
(the place is app/game/maps/events/whodunit/onair.py, its rules app/game/
worlds/area_rules/whodunit/onair.py)."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA: Dict[str, Any] = {
    "name": "The Midnight Mystery Hour",
    "blurb": "New York, 1938, midnight, pouring rain: radio station WMMH, on top of a skyscraper, is putting out "
             "a murder mystery live when the sound-effects man trips over a real body. Studio A and its haunted "
             "staircase to the lighting bridge, Studio B and the orchestra in its glowing shell, the control booth "
             "between them, the Sound Effects Library and its tins of screams, a record archive three floors high, "
             "the newsroom, the Sponsor's Kitchen and a jelly you can bounce on, the terraces, the violet valves "
             "of the transmitter, the catwalk behind the great neon letters -- and under it all the lift engines, "
             "the echo chamber and the mail. When the ON AIR lamps burn nobody may speak, but every running step "
             "is heard, and the narrator on the wireless knows which room the killer is in.",
}

TWIST: Dict[str, Any] = {
    "kind": "onair",
    "line": "WE ARE LIVE: not a word, walk softly, and get to a wireless -- the narrator says where the killer is.",
    "mind": "mind the microphones",
    "says": "the ON AIR lamps light and nobody can say a word, every running footstep is seen as a ring of sound, "
            "and the narrator on the radios names the room the murderer is in",
    "place": "a radio station on top of a New York skyscraper in 1938, a live thriller on the air and the rain coming down",
}

BADGES: List[Tuple[Any, ...]] = [
    ("wd_live_on_air", "Live on Air", "wd_onair", [1, 3, 10, 25],
     ["Studio Guest", "Quiz Kid", "Live on Air", "The Voice of Midnight"],
     "Caught the murderer while the ON AIR lamps were burning.", "em_wd_onair", "catches on the air"),
    ("wd_dead_air", "Dead Air", "wd_deadair", [1, 5, 20, 60],
     ["Loose Wire", "Static", "Saboteur", "Dead Air"],
     "Pulled the plug on a wireless in the middle of the broadcast, as the murderer, before it could name you.",
     "em_wd_deadair", "sets silenced"),
]

SPEECH: List[Tuple[str, str, int, str]] = [
    ("wd_narrator", "The narrator", 40,
     "The Midnight Mystery Hour: the narrator has named the room the murderer is in."),
    ("wd_unplugged", "A set goes dead", 40,
     "The Midnight Mystery Hour: somebody has pulled the plug on a wireless during the broadcast."),
    ("wd_going_up", "Going up", 30,
     "The Midnight Mystery Hour: a guest who fell off the roof has come up again in the lift."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    who = str(event.get("by") or "somebody")
    mine = bool(event.get("by")) and who == name
    where = str(event.get("where") or "in one of the rooms")
    if kind == "wd_narrator":
        return ("The narrator on the wireless says the killer was %s." % where, "neutral")
    if kind == "wd_unplugged":
        return ("The wireless %s has gone dead: somebody pulled the plug." % where, "neutral")
    if kind == "wd_going_up":
        if mine:
            return ("You went over the edge of the roof -- and came up again in the lift.", "actor")
        return ("%s went over the edge of the roof and came up again in the lift." % who, "neutral")
    return None


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("wd_narrator", "neutral"): ["the radio said it", "did you hear the narrator", "the wireless knows",
                                 "nobody go in there"],
    ("wd_unplugged", "neutral"): ["who pulled the plug", "the radio just died", "somebody by that set is guilty",
                                  "thats what a murderer would do"],
    ("wd_going_up", "actor"): ["going up", "40 floors and not a scratch", "meant to do that", "the lift boy says hi"],
    ("wd_going_up", "neutral"): ["did they just come back in the LIFT", "going up!", "lol the lift", "how"],
}
