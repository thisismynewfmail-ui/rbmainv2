"""Penguin Station Zero (Prop Panic): what the web side knows about it."""
from __future__ import annotations

AREA = {
    "name": "Penguin Station Zero",
    "blurb": "A research hut at the bottom of the world: bunks, a galley, a radio that only "
             "gets penguins. The locals are curious -- stand still too long and they gather round.",
}

TWIST = {
    "kind": "huddle",                                   # the rules' Twist.kind and extra["twist"]
    "mind": "keep moving or be huddled",                # website: "Penguin Station Zero (keep moving...)"
    "says": "the penguins huddle round any hider who has kept still too long",
    "line": "The penguins are gathering -- watch what they huddle round!",       # the seekers' bots
    "hide": "The penguins are gathering -- keep moving, or they will huddle round you.",
    "place": "an Antarctic research station",
}

DISGUISES = 3                                           # how many kinds the place brings (cat.extend)

BADGES = [
    ("pp_huddle_up", "Huddle Up", "pp_huddle", [1, 5, 15, 40, 100],
     ["Chick", "Waddler", "Emperor", "Colony Leader", "The Marching Order"],
     "At Penguin Station Zero, found a hider the penguins had huddled round.",
     "em_pp_penguin", "huddles broken up"),
]

# speech events of its own (optional: pp_twist already says TWIST's line)
SPEECH = [
    ("pp_huddle", "Huddled", 30, "Penguin Station Zero: the penguins huddle round a hider."),
]


def describe(kind, event, name, team):
    """How it reads from one bot's side: (text, "actor" | "ally" | "victim" | "neutral")."""
    by = str(event.get("by") or "somebody")
    if by == name:
        return ("The penguins have huddled round you. Everybody can see.", "victim")
    if team and str(event.get("by_team") or "") == team:
        return ("The penguins have huddled round your teammate %s." % by, "victim")
    return ("The penguins are huddled round something -- that is a hider!", "ally")


CANNED = {
    ("pp_huddle", "victim"): ["shoo", "go away", "not me", "ugh penguins"],
    ("pp_huddle", "ally"): ["follow the penguins", "theyve got one", "huddle!"],
}
