"""Rang Mahal: what the web side, the badges and the bots' chat know of it."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA: Dict[str, Any] = {
    "name": "Rang Mahal",
    "blurb": "The Palace of Colours, Rajasthan, on the day of Holi, 1911: a river that runs down a marble "
             "water-stair into the Court of Colours and out to the lake. The Durbar Hall and its peacock throne, "
             "a hall of a thousand mirrors, stone lace to watch from unseen, a pavilion where it always rains, "
             "elephants at the gate, a silver train that brings the sweets -- and under it all the cool rooms, "
             "the dye engine behind the waterfall and a glass road out beneath the lake. When the drums call, "
             "everybody is dusted in colour, and the murderer's hand leaves its own colour on their victim.",
}

TWIST: Dict[str, Any] = {
    "kind": "powder",
    "says": "the drums call Holi, everybody is dusted in colour, and each body bears a handprint in its murderer's",
    "place": "a maharani's garden palace in Rajasthan on the day of Holi, 1911",
}

# (badge id, name, stat, thresholds, a rank for each, what for, emblem, unit)
BADGES: List[Tuple[Any, ...]] = [
    ("wd_rangmahal", "Red-Handed", "wd_powder", [1, 3, 10, 25],
     ["Dusted", "Palm Reader", "Red-Handed", "Keeper of the Six Colours"],
     "Caught the murderer still wearing the colour of the handprint they left.", "em_wd_rangmahal",
     "caught red-handed"),
]

# (event kind, label, chance in a hundred that a bot has something to say, help)
SPEECH: List[Tuple[str, str, int, str]] = [
    ("wd_rangmahal_holi", "Holi begins", 40, "Rang Mahal: the drums have called Holi and the colours are flying."),
    ("wd_rangmahal_print", "A handprint", 70, "Rang Mahal: a body was found with a handprint in its murderer's "
                                              "colour."),
    ("wd_rangmahal_dip", "Hands in a bowl", 35, "Rang Mahal: a guest was seen changing the colour of their hands."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How one of SPEECH reads from bot ``name``'s side."""
    who = str(event.get("by") or "")
    colour = str(event.get("colour") or "some colour")
    if kind == "wd_rangmahal_holi":
        return ("The drums have called Holi: colour is bursting over the courts.", "neutral")
    if kind == "wd_rangmahal_print":
        victim = str(event.get("victim") or "somebody")
        return ("The handprint on %s is %s: whoever did it had %s hands." % (victim, colour, colour), "neutral")
    if kind == "wd_rangmahal_dip":
        if who == name:
            return ("You dipped your hands: they are %s now." % colour, "actor")
        return ("%s was just seen dipping their hands: they are %s now." % (who or "Somebody", colour), "neutral")
    return None


# stock lines, by (event kind, relation), for when there is no language model
CANNED: Dict[Tuple[str, str], List[str]] = {
    ("wd_rangmahal_holi", "neutral"): ["HOLI HAI!!", "my good shirt", "i cant see anything", "who threw that",
                                       "colour in my eyes lol", "bura na mano its holi"],
    ("wd_rangmahal_print", "neutral"): ["check everyones hands", "show me your hands", "wrong colour, not me",
                                        "who else is that colour??", "look at the print", "hands up everyone"],
    ("wd_rangmahal_dip", "actor"): ["just washing up", "felt like a change", "this one suits me better"],
    ("wd_rangmahal_dip", "neutral"): ["why change now??", "hm. suspicious", "saw that", "washing something off?"],
}
