"""The Doll's House (Prop Panic): what the web side knows about it."""
from __future__ import annotations

AREA = {
    "name": "The Doll's House",
    "blurb": "Three pastel floors with the front swung open, on a nursery rug the size of a town. The "
             "somebody it belongs to is sitting right there, and wants to play. With you.",
}

TWIST = {
    "kind": "hand",
    "mind": "keep out of the ring, or take the ride",
    "says": "a toddler's enormous hand reaches in, picks things up and puts them down in rooms they do not "
            "belong in, hiders and all",
    "line": "Playtime! The Little One is reaching in -- keep out of the ring, and see what turns up where it "
            "does not belong.",
    "hide": "Playtime! The hand is coming in: get out of the ring, or sit tight and let it carry you off "
            "somewhere else.",
    "place": "a grand old doll's house, its front swung open, on the floor of a sunny nursery; everybody is "
             "four centimetres tall and a toddler as big as a hill sits in the front garden",
}

DISGUISES = 51

BADGES = [
    ("pp_lost_property", "Lost Property", "pp_hand", [1, 5, 15, 40, 100],
     ["Finder", "Keeper", "Nursery Nurse", "Lost Property Officer", "Everything in Its Place"],
     "At the Doll's House, found a hider the giant hand had just put down.", "em_pp_hand", "finds put back"),
    ("pp_free_ride", "Taxi!", "pp_hand_ride", [1, 5, 15, 40, 100],
     ["Hitcher", "Passenger", "Frequent Flyer", "Season Ticket", "Hand Luggage"],
     "At the Doll's House, was carried off by the giant hand and was still not found half a minute later.",
     "em_pp_taxi", "rides survived"),
]

SPEECH = [
    ("pp_hand_drop", "The hand puts something down", 25,
     "The Doll's House: the giant hand has just put things down in another room."),
]


def describe(kind, event, name, team):
    """How it reads from one bot's side: (text, "actor" | "ally" | "victim" | "neutral")."""
    where = str(event.get("where") or "another room")
    by = str(event.get("by") or "")
    if by and by == name:
        return ("The giant hand has picked you up and put you down in %s." % where, "victim")
    if team and str(event.get("team") or "") == team:
        return ("The giant hand has just put some things down in %s -- one of them may be a hider!" % where, "ally")
    return ("The giant hand has just put some things down in %s." % where, "neutral")


CANNED = {
    ("pp_hand_drop", "victim"): ["wheee", "put me DOWN", "free taxi", "i dont even belong in here"],
    ("pp_hand_drop", "ally"): ["check what it dropped", "something new in there", "that wasnt there before"],
    ("pp_hand_drop", "neutral"): ["lol the hand", "bye", "it took the ham"],
}
