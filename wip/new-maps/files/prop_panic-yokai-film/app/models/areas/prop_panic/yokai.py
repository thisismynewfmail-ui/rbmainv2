"""The Hundred-Year Inn (Prop Panic): what the web side knows about it."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA = {
    "name": "The Hundred-Year Inn",
    "blurb": "An old hot-spring inn stepped up a mountainside on an autumn night: paper lanterns and "
             "steam, a red bridge over a gorge, a bath house, a banquet hall, a room of umbrellas, "
             "gardens on every floor and a hundred little gates up the hill. Things here wake up on "
             "their hundredth birthday. When the great drum beats the hour, everything old opens one "
             "eye -- open yours too, or be the only thing asleep.",
}

TWIST = {
    "kind": "hundred",
    "mind": "open an eye when the drum beats",
    "says": "the old things open an eye and hop about for a while, and any hider that does not press "
            "E to open one too is the only thing asleep",
    "line": "The Hour of the Old Things! Everything is waking up -- look for whatever is still asleep.",
    "hide": "The Hour of the Old Things! Open an eye with everything else, quickly, or you will be the "
            "only thing asleep.",
    "place": "an old hot-spring inn on a mountainside in autumn, where things that reach their hundredth "
             "birthday wake up",
}

DISGUISES = 41                          # how many kinds the place brings (cat.extend)

BADGES = [
    ("pp_sleeping_thing", "Let Sleeping Things Lie", "pp_hundred", [1, 5, 15, 40, 100],
     ["Night Porter", "Early Riser", "Light Sleeper", "Keeper of the Hour", "A Hundred Years Old"],
     "At The Hundred-Year Inn, found a hider who had slept through the Hour of the Old Things.",
     "em_pp_oldeye", "sleepers found"),
    ("pp_one_eye_open", "One Eye Open", "pp_wink", [1, 5, 20, 50, 120],
     ["Ninety-Six", "Ninety-Seven", "Ninety-Eight", "Ninety-Nine", "One Hundred"],
     "At The Hundred-Year Inn, winked back at the old things with a seeker right there -- and got away with it.",
     "em_pp_wagasa", "winks"),
]

# speech events of its own, on top of the twist starting (which every place has)
SPEECH: List[Tuple[str, str, int, str]] = [
    ("pp_asleep", "Caught asleep", 40,
     "The Hundred-Year Inn: a hider is seen fast asleep while every old thing is awake."),
    ("pp_bow", "Bowed to an old thing", 18,
     "The Hundred-Year Inn: a seeker bows to an old thing, and it looks towards a hider."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How it reads from one bot's side: (text, "actor" | "ally" | "victim" | "neutral")."""
    by = str(event.get("by") or "somebody")
    mine = by == name
    ours = bool(team) and str(event.get("by_team") or "") == team
    if kind == "pp_asleep":
        if mine:
            return ("You slept through the Hour of the Old Things and everybody can see it.", "victim")
        if ours:
            return ("Your teammate %s is still asleep with a seeker looking." % by, "victim")
        return ("Everything at the inn is awake but one thing -- that is a hider, asleep!", "ally")
    what = str(event.get("what") or "old thing").lower()
    if mine:
        return ("You bowed to a %s and it glanced towards a hider." % what, "actor")
    if ours:
        return ("%s bowed to a %s, and it looked towards a hider." % (by, what), "ally")
    return ("%s bowed to a %s. It may have told on somebody." % (by, what), "neutral")


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("pp_asleep", "victim"): ["i was having a nap", "five more minutes", "ok who woke me", "zzz"],
    ("pp_asleep", "ally"): ["that ones asleep", "wakey wakey", "its snoring lol", "found the sleeper"],
    ("pp_bow", "actor"): ["thank you kettle", "it looked that way", "much obliged", "so polite"],
    ("pp_bow", "ally"): ["ask the furniture", "what did it say", "follow its eye"],
    ("pp_bow", "neutral"): ["traitor teapot", "dont look at me", "snitch"],
}
