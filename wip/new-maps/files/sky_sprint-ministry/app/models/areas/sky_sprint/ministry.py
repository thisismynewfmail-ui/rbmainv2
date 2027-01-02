"""The Ministry of Paperwork (app/game/maps/events/sky_sprint/ministry.py):
what the website and the bots' chat know about it."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA = {
    "name": "The Ministry of Paperwork",
    "blurb": "Race a form from Floor 0 to the Minister's desk before the largest bureaucracy in the sky shuts at five: "
             "climb the filing drawers, run a typewriter's keys while it types, be standing in the box cut out of the "
             "regulation, get past the rubber stamps, go by pneumatic post and by paper plane -- and sign on the line.",
}

TWIST = {
    "kind": "deadline",
    "line": "It's five to five! The whole Ministry is panicking -- mind the stamps!",
    "mind": "mind the stamps",
    "says": "the clock gets to five to five and every stamp, key and form in the building goes half as fast again",
    "place": "an office tower on a pile of ledgers in a summer sky, hollow down the middle, two hundred clerks stamping "
             "in time",
}

BADGES: List[Tuple[Any, ...]] = [
    ("ss_ministry_five", "Before Five", "ss_ministry_five", [1, 3, 8, 20, 50],
     ["Clerk", "Senior Clerk", "Under-Secretary", "Permanent Secretary", "Minister"],
     "Signed on the Minister's line at the Ministry of Paperwork while it was five to five.",
     "em_ss_ministry_five", "forms signed in time"),
    ("ss_ministry_bell", "Mind the Bell", "ss_ministry_bell", [1, 10, 40, 120, 300],
     ["Hunt and Peck", "Two Fingers", "Touch Typist", "Shorthand", "Sixty Words a Minute"],
     "Jumped the carriage return as it came across the keys of the Ministry's typewriter.",
     "em_ss_ministry_bell", "carriage returns"),
]

SPEECH: List[Tuple[str, str, int, str]] = [
    ("ss_ministry_shredded", "Into the shredder", 30,
     "A racer went down the Ministry of Paperwork's shredder."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    by = str(event.get("by") or "somebody")
    if event.get("by") and by == name:
        return ("You went down the Ministry's shredder.", "actor")
    ours = bool(team) and event.get("team") == team
    return ("%s went down the Ministry's shredder." % by, "ally" if ours else "enemy")


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("ss_ministry_shredded", "actor"): ["im confetti", "nooo", "wrong tray", "ow ow ow", "that belt"],
    ("ss_ministry_shredded", "ally"): ["rip", "jump the gap!", "recycled", "unlucky"],
    ("ss_ministry_shredded", "enemy"): ["shredded lol", "denied", "filed under bye", "confetti"],
}
