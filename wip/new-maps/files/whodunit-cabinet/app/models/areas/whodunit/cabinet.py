"""The Vanishing Cabinet: what the web side, the badges and the bots' chat
know of the White Glove Club."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA: Dict[str, Any] = {
    "name": "The Vanishing Cabinet",
    "blurb": "London, a foggy night in 1926, and the annual dinner of the White Glove Club, whose house is "
             "one long conjuring trick: fifty-two steps, ace to king, round a well the whole pack flies up; a "
             "library with a bookcase that turns, a card room floored with cards, a table laid for thirteen, "
             "an upside-down parlour, a flea circus, the Great Theatre and what is under it, the rabbits' own "
             "club in the burrows -- and for a roof a top hat, with the rabbit still in it. Eight vanishing "
             "cabinets stand about in pairs: walk into one and out of its twin. Then the Great Shuffle, when "
             "every guest wears another's face and answers to another's name.",
}

TWIST: Dict[str, Any] = {
    "kind": "shuffle",
    "says": "in the Great Shuffle every guest wears another's face and answers to another's name",
    "place": "a conjurers' club in London, 1926: vanishing cabinets that work, and a playing card pinned to "
             "every guest, which is the one thing about them that never changes",
}

BADGES: List[Tuple[Any, ...]] = [
    ("wd_cabinet", "Now You See Me", "wd_vanish", [5, 25, 100, 400, 1000],
     ["Volunteer from the Audience", "Assistant", "Escapologist", "The Vanishing Guest", "Nobody at All"],
     "Went in at one vanishing cabinet and came out of its twin.", "em_wd_cabinet", "vanishings"),
    ("wd_shuffled", "Is This Your Card?", "wd_shuffle", [1, 3, 10, 25, 60],
     ["Stooge", "Conjurer's Apprentice", "Card Sharp", "Illusionist", "Grand Master of the White Glove"],
     "Caught the murderer in the middle of the Great Shuffle.", "em_wd_shuffled", "shuffle catches"),
]

SPEECH: List[Tuple[str, str, int, str]] = [
    ("wd_cabinet_shuffled", "The Great Shuffle", 45,
     "The Vanishing Cabinet: the pack is shuffled, and every guest wears another's face."),
    ("wd_cabinet_vanished", "A vanishing", 22,
     "The Vanishing Cabinet: a guest has walked into a cabinet and out of its twin."),
    ("wd_cabinet_card", "The murderer's card", 40,
     "The Vanishing Cabinet: a clue has said something about the card the murderer carries."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How one of SPEECH reads from bot ``name``'s side: (text, relation)."""
    who = str(event.get("by") or "somebody")
    what = str(event.get("what") or "")
    if kind == "wd_cabinet_shuffled":
        return ("The Great Shuffle: every guest is wearing somebody else's face and name. Only the card "
                "pinned to each of them is their own.", "neutral")
    if kind == "wd_cabinet_vanished":
        if who == name:
            return ("You walked into a vanishing cabinet and came out of its twin, somewhere else.", "actor")
        return ("%s walked into a vanishing cabinet and was gone." % who, "neutral")
    if kind == "wd_cabinet_card":
        return ("A clue says that the murderer's card is %s." % (what or "a red one"), "neutral")
    return None


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("wd_cabinet_shuffled", "neutral"): ["wait who am i", "thats not my face", "check the cards!!", "who is who??",
                                         "look at the card not the name", "ok this is confusing"],
    ("wd_cabinet_vanished", "actor"): ["whoa", "ok where am i now", "ta da", "it works!!"],
    ("wd_cabinet_vanished", "neutral"): ["where did they go", "they went in the cabinet", "poof", "how"],
    ("wd_cabinet_card", "neutral"): ["everybody show your card", "whats your card", "check their pin",
                                     "mine isnt that one", "show me your card"],
}
