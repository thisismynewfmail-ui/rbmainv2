"""The Constellation Walk: what the website and the bots' chat know of it."""
from __future__ import annotations

from typing import Any, Dict, Tuple

AREA = {
    "name": "The Constellation Walk",
    "blurb": "At night the constellations come down as animals of light, and there is a path between the "
             "stars, if you can remember it. Run in at the Great Bear's mouth while it yawns, jump its "
             "heartbeat, ride a swan, tip the Scales, go round on Saturn's ring, step up the phases of the "
             "moon (it is a bakery) and catch the Archer's arrow to the Pole Star. Meteor shower!",
}

TWIST = {
    "kind": "meteors",
    "line": "Meteor shower! Get off the rings -- then run through the stardust!",
    "mind": "mind the falling stars",
    "says": "a meteor shower comes down on marked rings and leaves drifts of stardust that make you fast",
    "place": "a path of stars over a turning galaxy, out by the constellations",
}

BADGES = [
    ("ss_cn_heart", "By Heart", "ss_cn_heart", [1, 10, 40, 120, 300],
     ["Stargazer", "Pathfinder", "Navigator", "Astronomer", "Knows the Way"],
     "Crossed a path of dark stars without a single wrong one.", "em_ss_cn_heart", "dark paths crossed"),
    ("ss_cn_dust", "Stardust", "ss_cn_dust", [1, 15, 60, 200, 600],
     ["A Pinch", "A Pocketful", "A Bucketful", "Glittering", "Made of Stars"],
     "Ran through the stardust a falling star had left.", "em_ss_cn_dust", "handfuls of stardust"),
]

SPEECH = [
    ("ss_cn_eaten", "Eaten by the Bear", 30,
     "The Great Bear shut its mouth on a racer and blew them out again."),
]

CANNED: Dict[Tuple[str, str], list] = {
    ("ss_cn_eaten", "actor"): ["it ATE me", "bear breath", "ew ew ew", "i was IN there", "rude bear"],
    ("ss_cn_eaten", "ally"): ["lol the bear got you", "wait for the yawn", "spat out", "gross"],
    ("ss_cn_eaten", "enemy"): ["good bear", "haha eaten", "good boy", "not tasty"],
}


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Tuple[str, str]:
    """How one of the course's own events reads from a bot's side."""
    by = str(event.get("by") or "somebody")
    if event.get("by") and by == name:
        return ("The Great Bear shut its mouth on you and spat you out.", "actor")
    ours = bool(team) and event.get("team") == team
    return ("The Great Bear spat %s out." % by, "ally" if ours else "enemy")
