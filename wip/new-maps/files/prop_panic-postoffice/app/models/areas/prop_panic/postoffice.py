"""The Dead Letter Office (Prop Panic): what the web side knows about it."""
from __future__ import annotations

AREA = {
    "name": "The Dead Letter Office",
    "blurb": "The palace of the post where everything nobody could deliver ends up: a tower of belts and "
             "stairs, giant pigeonholes, a sea of letters with its own lighthouse. Tonight the office has "
             "decided to deliver something. It might be you.",
}

TWIST = {
    "kind": "deliver",
    "mind": "deliver yourself on time",
    "says": "the great stamp comes down on one hider, who must reach the room on its label in time or be "
            "returned for all to see",
    "line": "A parcel is out for delivery -- somebody has to get to that address!",
    "hide": "The great stamp is coming down: one of us is about to be addressed to somewhere else.",
    "place": "a palace of a sorting office for undeliverable post, on a snowy night in the nineteen thirties",
}

DISGUISES = 45

BADGES = [
    ("pp_first_class", "First Class", "pp_delivered", [1, 5, 15, 40, 100],
     ["Second Class", "First Class", "Express", "Registered", "By Royal Pigeon"],
     "At the Dead Letter Office, stamped with an address and got there in time.",
     "em_pp_firstclass", "deliveries made"),
    ("pp_return_to_sender", "Return to Sender", "pp_deliver", [1, 5, 15, 40, 100],
     ["Clerk", "Sorter", "Inspector", "Chief Inspector", "Postmaster General"],
     "At the Dead Letter Office, found a hider the great stamp had sent out.",
     "em_pp_returned", "parcels returned"),
]

SPEECH = [
    ("pp_stamped", "Out for delivery", 30,
     "The Dead Letter Office: the great stamp addresses a hider to a room."),
    ("pp_delivered", "Delivered", 30,
     "The Dead Letter Office: the stamped hider reaches the address in time."),
    ("pp_returned", "Returned to sender", 30,
     "The Dead Letter Office: the stamped hider runs out of time and is shown up."),
]


def describe(kind, event, name, team):
    """How it reads from one bot's side: (text, "actor" | "ally" | "victim" | "neutral")."""
    by = str(event.get("by") or "somebody")
    where = str(event.get("what") or "somewhere")
    mine = bool(team) and str(event.get("by_team") or "") == team
    if kind == "pp_stamped":
        if by == name:
            return ("The great stamp has come down on you: you are addressed to %s. Get there in time." % where,
                    "victim")
        if mine:
            return ("Your teammate %s has been stamped and has to get to %s." % (by, where), "victim")
        return ("A parcel is out for delivery to %s -- that is a hider on the move!" % where, "ally")
    if kind == "pp_delivered":
        if by == name:
            return ("You delivered yourself to %s in time." % where, "actor")
        if mine:
            return ("Your teammate %s made it to %s in time." % (by, where), "ally")
        return ("The parcel for %s was delivered. You missed it." % where, "victim")
    if by == name:
        return ("Too late: you have been returned to sender and everybody can see you.", "victim")
    if mine:
        return ("Your teammate %s ran out of time and is shown to everybody." % by, "victim")
    return ("RETURNED TO SENDER: the late parcel is lit up near %s!" % where, "ally")


CANNED = {
    ("pp_stamped", "victim"): ["im a parcel now", "first class or bust", "delivering myself brb", "why me"],
    ("pp_stamped", "ally"): ["parcel on the move", "camp the address", "sign for it", "someones getting delivered"],
    ("pp_delivered", "actor"): ["signed for", "delivered lol", "first class", "ding"],
    ("pp_delivered", "ally"): ["nice one", "delivered!", "told you", "special delivery"],
    ("pp_delivered", "victim"): ["missed the post", "lost in the post", "who was guarding that"],
    ("pp_returned", "victim"): ["return to sender", "wrong address", "lost in the post", "oh no"],
    ("pp_returned", "ally"): ["return to sender!", "got one", "its lit up", "unpaid postage lol"],
}
