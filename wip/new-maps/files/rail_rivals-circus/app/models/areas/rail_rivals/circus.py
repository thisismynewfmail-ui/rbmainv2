"""Big Top Junction: the web side of it (see app/models/areas/__init__.py).

The place is app/game/maps/events/rail_rivals/circus.py, its twist -- Marguerite
the elephant, her peanuts and the clockwork mice -- app/game/worlds/area_rules/
rail_rivals/circus.py, and everything the client draws for it
static/js/worlds/rail_rivals/circus.js.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA: Dict[str, Any] = {
    "name": "Big Top Junction",
    "blurb": "The circus has come to a railway town, under a sky the colour of candy floss. Both lines climb "
             "Circus Hill and roll straight through the Big Top -- in at one corner, across each other in the "
             "ring under the trapeze, out at the other -- past the menagerie, the midway and the great wheel. "
             "The best shunting engine on either line is Marguerite the elephant: fetch a sack of peanuts, "
             "feed her, and she walks behind YOUR cart and pushes. They can lure her away with a sack of their "
             "own, or wind up a clockwork mouse, and she bolts for home. Mind the star traps, and try the cannon.",
}

TWIST: Dict[str, str] = {
    "kind": "elephant",
    "line": "Marguerite the elephant is loose in the Big Top: fetch peanuts from a barrel, feed her (hold E by "
            "her), and she pushes your cart. If she is pushing theirs, feed her yourself or wind up a clockwork "
            "mouse.",
    "mind": "mind the elephant",
    "says": "a circus elephant pushes the cart of whichever company feeds her peanuts, until somebody winds up a "
            "clockwork mouse",
    "place": "a circus going up over a railway junction at candy-floss dusk, both lines running through the ring "
             "of the Big Top",
}

BADGES: List[Tuple[Any, ...]] = [
    ("rr_mahout", "Mahout", "rr_peanuts", [1, 5, 15, 40, 100],
     ["Peanut Boy", "Bucket Hand", "Mahout", "Elephant Whisperer", "Marguerite's Favourite"],
     "Fed Marguerite a sack of peanuts at Big Top Junction -- and she put her shoulder to your company's cart.",
     "em_rr_mahout", "carts she pushed for you"),
    ("rr_clockwork", "Clockwork Menace", "rr_mice", [1, 5, 15, 40, 100],
     ["Squeaker", "Key Turner", "Prankster", "Clockwork Menace", "Terror of the Big Top"],
     "Wound up a clockwork mouse at Big Top Junction while Marguerite was working for the other company -- and "
     "she bolted for home.", "em_rr_clockwork", "elephants scared off"),
]

SPEECH: List[Tuple[str, str, int, str]] = [
    ("rr_elephant_fed", "Marguerite hired", 40,
     "Big Top Junction: somebody feeds Marguerite the elephant a sack of peanuts and she goes to push their "
     "company's cart."),
    ("rr_elephant_lured", "Marguerite lured away", 45,
     "Big Top Junction: somebody feeds Marguerite while she is working for the other company, and she changes "
     "sides."),
    ("rr_elephant_mouse", "Clockwork mouse!", 45,
     "Big Top Junction: somebody winds up a clockwork mouse and Marguerite bolts for home, leaving the cart she "
     "was pushing."),
    ("rr_cannonball", "Human cannonball", 20,
     "Big Top Junction: somebody has themselves shot out of the circus cannon, over the wall and into the ring."),
]


def _side(event: Dict[str, Any], name: str, team: str) -> Tuple[bool, bool, bool]:
    """(the bot did it, its team did it, it is the bot's own cart)."""
    by = str(event.get("by") or "")
    me = bool(by) and by == name
    mine = bool(team) and str(event.get("by_team") or "") == team
    cart = bool(team) and str(event.get("team") or "") == team
    return me, mine, cart


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How one of these events reads from one bot's side."""
    me, mine, cart = _side(event, name, team)
    by = str(event.get("by") or "somebody")
    company = str(event.get("company") or "the other company")
    if kind == "rr_elephant_fed":
        if me:
            return ("You fed Marguerite a sack of peanuts: she is on her way to push your company's cart.", "actor")
        if cart:
            return ("%s fed Marguerite: she is coming to push YOUR cart. Keep them away from her." % by, "ally")
        return ("%s fed Marguerite: she is going to push %s's cart. Lure her away with a sack of peanuts, or wind up "
                "a clockwork mouse." % (by, company), "victim")
    if kind == "rr_elephant_lured":
        if me:
            return ("You lured Marguerite away from the other company with a sack of peanuts: she is yours now.",
                    "actor")
        if cart:
            return ("%s lured Marguerite over to your company with a sack of peanuts." % by, "ally")
        return ("%s fed Marguerite and she has left YOUR cart for %s's. Get her back: peanuts, or a clockwork mouse."
                % (by, company), "victim")
    if kind == "rr_elephant_mouse":
        if me:
            return ("You wound up a clockwork mouse and Marguerite has bolted: %s's cart has lost its elephant."
                    % company, "actor")
        if cart:
            return ("%s set a clockwork mouse on Marguerite and she has bolted for home: your cart has lost its "
                    "elephant." % by, "victim")
        if mine:
            return ("Your teammate %s scared Marguerite off the other cart with a clockwork mouse." % by, "ally")
        return ("%s wound up a clockwork mouse and the elephant bolted." % by, "neutral")
    if kind == "rr_cannonball":
        if me:
            return ("You just had yourself shot out of the circus cannon into the ring.", "actor")
        if mine:
            return ("Your teammate %s was just shot out of the circus cannon into the ring." % by, "ally")
        return ("%s was just shot out of the circus cannon into the ring." % by, "neutral")
    return None


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("rr_elephant_fed", "actor"): ["shes ours", "good girl marguerite", "elephant power", "peanuts work lol"],
    ("rr_elephant_fed", "ally"): ["ELEPHANT", "go marguerite", "shes pushing", "guard the elephant", "good girl"],
    ("rr_elephant_fed", "victim"): ["they got the elephant", "mouse!! wind the mouse", "get peanuts", "lure her off them"],
    ("rr_elephant_fed", "neutral"): ["marguerite!", "elephant lol"],
    ("rr_elephant_lured", "actor"): ["mine now", "come here girl", "yoink", "better peanuts lol"],
    ("rr_elephant_lured", "ally"): ["stole the elephant LOL", "nice", "shes ours now"],
    ("rr_elephant_lured", "victim"): ["they stole our elephant", "traitor elephant", "marguerite no", "get her back"],
    ("rr_elephant_lured", "neutral"): ["elephant changed sides", "lol"],
    ("rr_elephant_mouse", "actor"): ["squeak", "eek a mouse", "bye elephant", "run marguerite"],
    ("rr_elephant_mouse", "victim"): ["who wound the mouse", "she ran off", "elephants gone", "more peanuts"],
    ("rr_elephant_mouse", "ally"): ["LOL the mouse", "nice", "elephant down"],
    ("rr_elephant_mouse", "neutral"): ["mouse!", "poor marguerite"],
    ("rr_cannonball", "actor"): ["WHEEE", "human cannonball", "im flying", "do it again"],
    ("rr_cannonball", "ally"): ["lol who was that", "nice shot", "ten out of ten"],
    ("rr_cannonball", "victim"): ["did somebody just fly past", "duck"],
    ("rr_cannonball", "neutral"): ["BOOM", "cannon lol", "somebody just flew over"],
}
