"""Sandcastle Bay (Prop Panic): what the web side knows about it."""
from __future__ import annotations

AREA = {
    "name": "Sandcastle Bay",
    "blurb": "A faded, joyful seaside resort on the one hot day of the year: a pier, a grand hotel, a "
             "city of sandcastles, a smugglers' cave. Hold on to your chips. The gulls are the size "
             "of dogs, and they are looking at you.",
}

TWIST = {
    "kind": "gulls",
    "mind": "mind the gulls",
    "says": "the gulls carry off any small hider with nothing over it",
    "line": "GULLS! Watch what they pick up, and where they drop it.",
    "hide": "GULLS! Get under something, or be something too big to carry.",
    "place": "a faded British seaside resort on the hottest day of the year",
}

DISGUISES = 56

BADGES = [
    ("pp_gull_supper", "Gull's Leavings", "pp_gulls", [1, 5, 15, 40, 100],
     ["Paddler", "Beachcomber", "Chip Guard", "Harbour Master", "The Admiral's Equal"],
     "At Sandcastle Bay, found a hider the gulls had carried off.", "em_pp_gull", "gull finds"),
    ("pp_gull_airways", "Gull Airways", "pp_airmail", [1, 5, 15, 40, 100],
     ["Day Tripper", "Window Seat", "Frequent Flyer", "Silver Wings", "The Admiral's Own"],
     "At Sandcastle Bay, was carried off by a gull while hiding.", "em_pp_airmail", "flights"),
]


SPEECH = [
    ("pp_gull_lift", "Carried off", 30, "Sandcastle Bay: a gull picks a small hider up and flies away with it."),
    ("pp_gull_mug", "Mugged for chips", 25, "Sandcastle Bay: a gull knocks a seeker over and has their chips."),
]


def describe(kind, event, name, team):
    """One of SPEECH from the side of the bot called ``name``: (text, actor | ally | victim | neutral)."""
    who = str(event.get("by") or "somebody")
    where = str(event.get("what") or "the seafront")
    ours = bool(team) and str(event.get("by_team") or "") == team
    if kind == "pp_gull_lift":
        if who == name:
            return ("A gull has picked you up at %s and is flying off with you." % where, "victim")
        if ours:
            return ("A gull has carried off your teammate %s from %s." % (who, where), "victim")
        return ("A gull has carried off a hider from %s: see where it lands." % where, "ally")
    if who == name:
        return ("A gull has knocked you over and taken your chips at %s." % where, "victim")
    if ours:
        return ("A gull has knocked your teammate %s over and taken their chips." % who, "victim")
    return ("A gull has just robbed the seeker %s of their chips." % who, "ally")


CANNED = {
    ("pp_gull_lift", "victim"): ["put me DOWN", "a gull has got me", "aaaaa im flying", "not again", "it had one of ours"],
    ("pp_gull_lift", "ally"): ["a gull has got one!", "follow that gull", "ha, airborne", "watch where it lands"],
    ("pp_gull_mug", "victim"): ["my chips!!", "it took my chips", "that gull is a criminal", "chips gone"],
    ("pp_gull_mug", "ally"): ["good gull", "ha, no chips for you", "the gull did us a favour", "never trust a chip"],
}
