"""Seven Hills (Rail Rivals): a tiled city on a river mouth, so steep that
its line has to be hauled up by water.  What the website and the bots' chat
know about it; the place is app/game/maps/events/rail_rivals/sevenhills.py,
its rules app/game/worlds/area_rules/rail_rivals/sevenhills.py."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA: Dict[str, Any] = {
    "name": "Seven Hills",
    "blurb": "A sun-washed city of painted tiles, piled up seven hills above a river mouth on the day of "
             "its sardine festival: yellow funiculars, washing across the stairways, an iron lift tower "
             "with a bridge in the sky, a station hall where the walls tell the story of every railroad -- "
             "and wine cellars and an old cistern under the streets. The lines are so steep that they are "
             "worked by water: hold E at the valve at the top of a lift to fill your counterweight and "
             "your cart is hauled up on it, nobody pushing. Pull the plug on theirs from the galleries "
             "below and they climb it at a crawl.",
}

TWIST: Dict[str, str] = {
    "kind": "waterlift",
    "line": "city of tiles: two water lifts on every line -- fill our counterweight before the cart gets "
            "there, and drain theirs from the galleries",
    "mind": "mind the counterweights",
    "says": "a cart is hauled up the steep streets by a counterweight full of water, if its company fills "
            "the tank in time and the other lot do not pull the plug",
    "place": "a hill city of painted tiles above a river mouth, at its sardine festival",
}

BADGES: List[Tuple[Any, ...]] = [
    ("rr_waterworks", "Waterworks", "rr_tanks_filled", [1, 5, 15, 40, 100],
     ["Water Carrier", "Valve Hand", "Lift Keeper", "Master of the Cistern", "Eighth Hill"],
     "Filled a counterweight at Seven Hills -- and your company's cart was hauled up the lift on it.",
     "em_rr_waterlift", "carts hauled up"),
    ("rr_plug_puller", "Plug Puller", "rr_tanks_drained", [1, 5, 15, 40, 100],
     ["Drip", "Leak", "Plug Puller", "Gallery Rat", "The Great Drought"],
     "Drained the other company's counterweight at Seven Hills from the galleries under the lift, "
     "before their cart could ride up on it.",
     "em_rr_plug", "tanks drained"),
]

SPEECH: List[Tuple[str, str, int, str]] = [
    ("rr_tank_full", "Counterweight full", 40,
     "Seven Hills: a company fills the counterweight of one of its lifts; its cart will be hauled up."),
    ("rr_tank_drained", "Plug pulled", 40,
     "Seven Hills: somebody drains the other company's counterweight from the galleries."),
    ("rr_hauled", "Hauled up", 30,
     "Seven Hills: a cart rides a water lift all the way to the top."),
    ("rr_lift_tug", "Pulled back", 30,
     "Seven Hills: one company's full tank tugs the other company's climbing cart back down a bit."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How an event of the water lifts reads from one bot's side."""
    by = str(event.get("by") or "somebody")
    me = by == name
    mine = bool(team) and str(event.get("by_team") or "") == team
    cart = bool(team) and str(event.get("team") or "") == team
    what = str(event.get("what") or "the lift")
    company = str(event.get("company") or "the other company")
    if kind == "rr_tank_full":
        if me:
            return ("You filled the counterweight at %s: get the cart onto the lift before the water "
                    "leaks away and it is hauled straight up." % what, "actor")
        if cart:
            return ("%s filled your counterweight at %s: your cart will be hauled up it. Guard the "
                    "valve and the drain below." % (by, what), "ally")
        return ("%s filled their counterweight at %s; drain it from the gallery underneath before "
                "their cart gets there." % (by, what), "victim")
    if kind == "rr_tank_drained":
        if me:
            return ("You pulled the plug on %s's counterweight at %s: their cart has to crawl up now."
                    % (company, what), "actor")
        if cart:
            return ("%s drained YOUR counterweight at %s from the gallery; somebody fill it again at "
                    "the valve." % (by, what), "victim")
        if mine:
            return ("Your teammate %s drained the other cart's counterweight at %s." % (by, what), "ally")
        return ("%s drained a counterweight at %s." % (by, what), "neutral")
    if kind == "rr_hauled":
        if cart:
            return ("Your cart was hauled right up %s on its counterweight." % what, "ally")
        return ("%s's cart was hauled right up %s on its counterweight." % (company, what), "victim")
    if kind == "rr_lift_tug":
        if me:
            return ("Your tank filled up and its weight tugged %s's cart back down the lift." % company, "actor")
        if cart:
            return ("%s filled their tank and the wheel tugged your cart back down the lift a bit." % by,
                    "victim")
        return ("%s's full tank tugged the other cart back down the lift." % by, "ally")
    return None


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("rr_tank_full", "actor"): ["tank's full, bring the cart", "water's on", "filled it", "going up"],
    ("rr_tank_full", "ally"): ["nice, push to the lift", "tank's full go go", "ride the water", "guard the drain"],
    ("rr_tank_full", "victim"): ["drain it", "someone pull their plug", "theirs is full", "get to the gallery"],
    ("rr_tank_drained", "actor"): ["pulled the plug lol", "glug glug", "enjoy the climb", "drained em"],
    ("rr_tank_drained", "victim"): ["they drained us", "tank's empty, refill", "who let them in the gallery", "ugh"],
    ("rr_tank_drained", "ally"): ["nice drain", "crawl lol", "good one"],
    ("rr_tank_drained", "neutral"): ["glug", "there goes the water"],
    ("rr_hauled", "ally"): ["wheee", "going up", "love that lift", "easy"],
    ("rr_hauled", "victim"): ["they rode it up", "drain the next one", "ugh the lift"],
    ("rr_lift_tug", "actor"): ["tug", "back down you go", "lol physics"],
    ("rr_lift_tug", "victim"): ["we're sliding back", "hey", "the wheel pulled us back"],
    ("rr_lift_tug", "ally"): ["lol", "pulled them back", "nice"],
}
