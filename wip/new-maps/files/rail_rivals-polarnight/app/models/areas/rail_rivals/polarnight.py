"""Polar Night Line: what the website and the bots' chat know about it.

The place is app/game/maps/events/rail_rivals/polarnight.py, its twist
(``thinice``) app/game/worlds/area_rules/rail_rivals/polarnight.py, its
scenery, sounds and arrival scene static/js/worlds/rail_rivals/polarnight.js.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA: Dict[str, Any] = {
    "name": "Polar Night Line",
    "blurb": "The winter railway over a frozen sea, nine weeks from the next sunrise. The sleepers are frozen "
             "straight into the ice: out of the harbour, clean through the hull of a whaler that never got home, "
             "under a wind-carved iceberg, past the ice hotel where the lines cross and up to the seed vault and the "
             "beach that is waiting for March. The ice counts heads. On the clear stretches two pairs of boots by a "
             "cart are company and four are a crowd -- crowd theirs through it, lay planks under your own, and hold "
             "E at the winch when it goes.",
}

TWIST: Dict[str, Any] = {
    "kind": "thinice",
    "line": "thin ice ahead: two on the cart, no more",
    "mind": "mind the thin ice",
    "says": "the rails are laid on sea ice and too many boots round a cart put it through",
    "place": "a frozen sea under the northern lights, with an ice hotel where the lines cross",
}

BADGES: List[Tuple[Any, ...]] = [
    ("rr_light_feet", "Light Feet", "rr_ice_clean", [1, 5, 15, 40, 100],
     ["Tiptoer", "Ice Walker", "Light Foot", "Arctic Fox", "Ghost on the Ice"],
     "Pushed your company's cart right over a stretch of thin ice on the Polar Night Line without it "
     "going through.", "em_rr_lightfeet", "stretches crossed"),
    ("rr_icebreaker", "Icebreaker", "rr_ice_breaks", [1, 5, 15, 40, 100],
     ["Cold Boots", "Stamper", "Ice Pick", "Lead Boots", "Icebreaker"],
     "Crowded the other company's cart on the Polar Night Line's thin ice until it went through.",
     "em_rr_icebreaker", "carts sunk"),
]

SPEECH: List[Tuple[str, str, int, str]] = [
    ("rr_ice_crack", "Ice cracking", 35,
     "Polar Night Line: too many people are standing round a cart on thin ice and it has started to crack."),
    ("rr_ice_break", "Through the ice", 45,
     "Polar Night Line: a cart goes through the thin ice, and everybody round it gets a cold bath."),
    ("rr_ice_out", "Winched out", 35,
     "Polar Night Line: a company winches its cart back up onto the ice."),
    ("rr_ice_planks", "Planks down", 30,
     "Polar Night Line: a company lays planks over a stretch of thin ice, so it will bear a crowd for a while."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How one of these events reads from one bot's side."""
    by = str(event.get("by") or "")
    me = bool(by) and by == name
    mine = bool(team) and str(event.get("by_team") or "") == team
    cart = bool(team) and str(event.get("team") or "") == team
    company = str(event.get("company") or "the other company")
    what = str(event.get("what") or "")
    where = " by %s" % what if what else ""
    who = by or "somebody"
    if kind == "rr_ice_crack":
        if cart:
            return ("The thin ice is cracking under YOUR cart%s: too many boots round it. Two of you push, "
                    "everybody else get back." % where, "victim")
        return ("The ice is cracking under %s's cart%s: one or two more of you on it and it goes through."
                % (company, where), "ally")
    if kind == "rr_ice_break":
        if me:
            return ("You crowded %s's cart straight through the ice%s." % (company, where), "actor")
        if cart:
            return ("YOUR cart has gone through the ice%s. Hold E beside it to winch it out." % where, "victim")
        if mine or not by:
            return ("%s's cart has gone through the ice%s and has to be winched out." % (company, where), "ally")
        return ("A cart has gone through the ice%s." % where, "neutral")
    if kind == "rr_ice_out":
        if me:
            return ("You winched your cart back up onto the ice.", "actor")
        if cart:
            return ("%s got your cart winched out; push it on." % who, "ally")
        return ("%s have their cart back up on the ice." % company, "victim")
    if kind == "rr_ice_planks":
        if me:
            return ("You laid planks over the thin ice: your cart can take a crowd there for a while.", "actor")
        if cart:
            return ("%s laid planks over the thin ice on your line; everybody can push there now." % who, "ally")
        return ("%s laid planks over the thin ice on their line, so a crowd will not sink their cart there."
                % who, "victim")
    return None


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("rr_ice_crack", "victim"): ["ICE", "get off the ice!!", "two on the cart ONLY", "its cracking",
                                 "too many people", "spread out"],
    ("rr_ice_crack", "ally"): ["one more on it", "everyone jump on their ice", "its cracking lol", "pile on"],
    ("rr_ice_break", "actor"): ["splash", "enjoy the swim", "sunk it lol", "cold one for you"],
    ("rr_ice_break", "victim"): ["we went through", "WINCH", "hold e at the cart", "who was stomping", "freezing"],
    ("rr_ice_break", "ally"): ["theyre in the water lol", "glug", "nice stomp", "push ours now"],
    ("rr_ice_break", "neutral"): ["splash", "brr"],
    ("rr_ice_out", "actor"): ["shes out", "winched", "push push"],
    ("rr_ice_out", "ally"): ["nice winch", "go go", "two on it this time"],
    ("rr_ice_out", "victim"): ["theyre out", "back on their cart", "do it again"],
    ("rr_ice_planks", "actor"): ["planks down", "everyone on the cart", "go now"],
    ("rr_ice_planks", "ally"): ["nice planks", "all push", "ty"],
    ("rr_ice_planks", "victim"): ["they planked it", "ugh wood", "wait it out"],
}
