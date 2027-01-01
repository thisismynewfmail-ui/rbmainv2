"""Magnet Yard: what the website, the badges and the bots' chat know of it
(the place is app/game/maps/events/rail_rivals/magnet.py, its rules
app/game/worlds/area_rules/rail_rivals/magnet.py)."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA: Dict[str, Any] = {
    "name": "Magnet Yard",
    "blurb": "A scrapyard city at golden hour, still dripping after the rain: cliffs of crushed cars, a village "
             "of old buses, a river of bottles, a cathedral welded together out of everything anybody ever threw "
             "away -- and on its roof the great crane, whose magnet sees iron. Your cart is iron. Climb to a "
             "control cab and it picks up THEIR cart and puts it down back up the line; pull the degauss chain in "
             "time and all it gets is a car. Under a roof, a cart is safe.",
}

TWIST: Dict[str, Any] = {
    "kind": "magnet",
    "line": "The great crane picks a cart up every minute or so and drops it back up the line -- take a cab and aim "
            "it at theirs, and pull the degauss chain on ours.",
    "mind": "mind the magnet",
    "says": "a great crane's magnet picks a cart up and sets it down back along its line, unless its crew pull the "
            "degauss chain in time",
    "place": "a scrapyard city at golden hour, with a cathedral built of junk under a giant crane",
}

BADGES: List[Tuple[Any, ...]] = [
    ("rr_crane_driver", "Crane Driver", "rr_magnet_grabs", [1, 5, 15, 40, 100],
     ["Button Presser", "Hook Hand", "Crane Driver", "Yard Boss", "Heavy Lifter"],
     "Worked a control cab at Magnet Yard -- and the great crane picked up the other company's cart and put it "
     "down back along its line.", "em_rr_magnet", "carts picked up"),
    ("rr_non_stick", "Non-Stick", "rr_degauss", [1, 5, 15, 40, 100],
     ["Fridge Door", "Tin Foil Hat", "Slippery Customer", "Non-Stick", "Totally Unattractive"],
     "Pulled your own cart's degauss chain in time at Magnet Yard, and the magnet dropped a crushed car instead.",
     "em_rr_degauss", "magnets fooled"),
]

SPEECH: List[Tuple[str, str, int, str]] = [
    ("rr_magnet_power", "Magnet powering up", 35,
     "Magnet Yard: the klaxon goes, the great crane powers up and its ring starts closing on a cart."),
    ("rr_magnet_aimed", "Crane aimed", 40,
     "Magnet Yard: somebody in a control cab aims the crane at the other company's cart."),
    ("rr_magnet_grab", "Cart picked up", 45,
     "Magnet Yard: the magnet picks a cart up off its rails and carries it back along its line."),
    ("rr_magnet_fooled", "Magnet fooled", 40,
     "Magnet Yard: a crew degauss their cart in time and the magnet drops a crushed car beside it instead."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How one of these reads from a bot's side."""
    by = str(event.get("by") or "somebody")
    me = bool(event.get("by")) and by == name
    mine = bool(team) and str(event.get("by_team") or "") == team
    cart = bool(team) and str(event.get("team") or "") == team
    company = str(event.get("company") or "the other company")
    if kind == "rr_magnet_power":
        if cart:
            return ("The great crane is powering up and its ring is closing on YOUR cart. Get it under a roof, aim the "
                    "crane at theirs from a control cab (hold E), or pull the cart's degauss chain (hold E at the "
                    "cart) just before it fires.", "victim")
        return ("The great crane is powering up over %s's cart. Keep hold of the control cabs." % company, "ally")
    if kind == "rr_magnet_aimed":
        if me:
            return ("You swung the great crane round at %s's cart." % company, "actor")
        if cart:
            return ("%s aimed the great crane at YOUR cart. Take a control cab and aim it back, or be ready with the "
                    "degauss chain." % by, "victim")
        if mine:
            return ("Your teammate %s aimed the great crane at the other cart." % by, "ally")
        return ("%s swung the great crane round." % by, "neutral")
    if kind == "rr_magnet_grab":
        if me:
            return ("The magnet you aimed just picked %s's cart up off its rails and is carrying it back along "
                    "their line." % company, "actor")
        if cart:
            return ("The magnet has picked YOUR cart up and is putting it down back along the line. Get back to it "
                    "and push.", "victim")
        return ("The magnet has picked %s's cart up and is carrying it back along their line." % company, "ally")
    if kind == "rr_magnet_fooled":
        if me:
            return ("You pulled the degauss chain just in time: the magnet dropped a crushed car and your cart rolls "
                    "on.", "actor")
        if cart:
            return ("%s degaussed your cart in time; the magnet only got a crushed car. Keep pushing." % by, "ally")
        return ("%s pulled their cart's degauss chain in time, and the magnet missed it." % by, "victim")
    return None


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("rr_magnet_power", "victim"): ["MAGNET", "its on us!!", "get to a cab", "chain!!", "get it under the roof"],
    ("rr_magnet_power", "ally"): ["magnets on them lol", "hold the cabs", "bye bye cart"],
    ("rr_magnet_aimed", "actor"): ["aimed it", "magnet on them", "say cheese"],
    ("rr_magnet_aimed", "victim"): ["they took the crane", "aim it back!!", "cab!!", "ugh the magnet"],
    ("rr_magnet_aimed", "ally"): ["nice aim", "hold that cab", "lol"],
    ("rr_magnet_aimed", "neutral"): ["magnet", "crane's moving"],
    ("rr_magnet_grab", "actor"): ["got it lol", "up you go", "fetch", "claw machine champion"],
    ("rr_magnet_grab", "victim"): ["OUR CART", "it took the cart", "noooo", "put it down", "wheres our cart"],
    ("rr_magnet_grab", "ally"): ["LOL", "their cart is flying", "push push", "go go while its up"],
    ("rr_magnet_fooled", "actor"): ["not today", "chain pulled", "it took a hatchback lol", "non stick"],
    ("rr_magnet_fooled", "ally"): ["nice chain", "ty", "push push", "saved"],
    ("rr_magnet_fooled", "victim"): ["they pulled the chain", "ugh it missed", "again"],
}
