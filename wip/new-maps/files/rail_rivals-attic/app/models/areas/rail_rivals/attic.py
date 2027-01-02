"""The Attic Layout (Rail Rivals): what the web side knows about it.

The place is app/game/maps/events/rail_rivals/attic.py, its cat
app/game/worlds/area_rules/rail_rivals/attic.py and its moving things
static/js/worlds/rail_rivals/attic.js.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA: Dict[str, Any] = {
    "name": "The Attic Layout",
    "blurb": "You are the size of a matchstick on Gran's model railway, up in the attic on a wet night. The lines climb a "
             "patchwork quilt, tunnel through a papier-mache mountain and a shoebox full of stars, and leave the table over "
             "bridges of rulers -- if Biscuit, who is enormous, is not asleep on the rails.",
}

TWIST: Dict[str, Any] = {
    "kind": "cat",
    "line": "The Attic Layout: the cat likes to sleep on the warm rails",
    "mind": "mind the cat",
    "says": "an enormous cat curls up on one line's warm rails, unless she is called off with the treats tin or led onto the "
            "other line with a laser pen",
    "place": "a grandmother's model railway in a cluttered attic on a rainy night, everybody on it matchstick-sized",
}

BADGES: List[Tuple[Any, ...]] = [
    ("rr_attic_treats", "Cat Whisperer", "rr_attic_treats", [1, 5, 15, 40, 100],
     ["Tin Rattler", "Biscuit's Friend", "Lap Warmer", "Cat Whisperer", "Biscuit's Favourite"],
     "Shook the treats tin and called Biscuit off your company's line on The Attic Layout.", "em_rr_treats", "times called off"),
    ("rr_attic_dots", "Red Dot", "rr_attic_dots", [1, 5, 15, 40, 100],
     ["Pen Clicker", "Dot Chaser's Friend", "Point Taken", "Laser Shepherd", "Nobody Ever Catches It"],
     "Led Biscuit onto the other company's line with a laser pen, and she lay down in front of their cart, on The Attic "
     "Layout.", "em_rr_reddot", "carts napped on"),
]

SPEECH: List[Tuple[str, str, int, str]] = [
    ("rr_cat_nap", "Cat on the line", 40,
     "The Attic Layout: Biscuit the enormous cat lies down on a company's rails and its cart has to stop."),
    ("rr_cat_treat", "Cat called off", 35,
     "The Attic Layout: a company shakes the treats tin and Biscuit gets up off its line."),
    ("rr_cat_dot", "Red dot!", 40,
     "The Attic Layout: somebody points a laser pen at the other company's line and Biscuit goes after the dot."),
    ("rr_cat_stroke", "Cat stroked", 25,
     "The Attic Layout: somebody strokes the sleeping cat so that she stays on the other company's line."),
    ("rr_cat_beaten", "Beat the cat", 35,
     "The Attic Layout: a cart is pushed past a warm patch before the cat gets there to lie on it."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How one of these reads from one bot's side."""
    by = str(event.get("by") or "somebody")
    me = bool(event.get("by")) and by == name
    mine = bool(team) and str(event.get("by_team") or "") == team
    cart = bool(team) and str(event.get("team") or "") == team
    company = str(event.get("company") or "the other company")
    where = str(event.get("what") or "the line")
    if kind == "rr_cat_nap":
        if cart:
            return ("Biscuit the enormous cat has lain down on YOUR rails at %s and your cart is stuck behind her. Hold E at the "
                    "treats tin beside her to call her off." % where, "victim")
        return ("Biscuit has gone to sleep on %s's line, right in front of their cart." % company, "ally")
    if kind == "rr_cat_treat":
        if me:
            return ("You shook the treats tin and Biscuit got up off your company's line.", "actor")
        if cart:
            return ("%s shook the treats tin: the cat is off your line, push!" % by, "ally")
        return ("%s have called the cat off their line." % company, "victim")
    if kind == "rr_cat_dot":
        if me:
            return ("You put the laser pen's red dot on %s's line and Biscuit is running after it." % company, "actor")
        if cart:
            return ("%s put a red dot on YOUR line and the cat is coming after it. Get past the warm patch, or get to the "
                    "treats tin." % by, "victim")
        if mine:
            return ("Your teammate %s has the cat chasing a red dot onto the other line." % by, "ally")
        return ("%s has the cat chasing a red dot." % by, "neutral")
    if kind == "rr_cat_stroke":
        if me:
            return ("You are stroking Biscuit so that she stays asleep on %s's line." % company, "actor")
        if cart:
            return ("%s is stroking the cat so that she stays asleep on YOUR line." % by, "victim")
        if mine:
            return ("Your teammate %s is stroking the cat to keep her on the other line." % by, "ally")
        return ("%s is stroking the cat." % by, "neutral")
    if kind == "rr_cat_beaten":
        if cart:
            return ("Your cart got past the warm patch just before the cat could lie down on it.", "ally")
        return ("%s pushed their cart past before the cat got there." % company, "victim")
    return None


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("rr_cat_nap", "victim"): ["CAT", "shes on our line", "treats tin!!", "someone shake the tin", "biscuit no", "move the cat"],
    ("rr_cat_nap", "ally"): ["good kitty", "cat on their line lol", "stay there biscuit", "push while shes asleep"],
    ("rr_cat_treat", "actor"): ["psst psst psst", "cats off", "good girl", "treats work", "go go go"],
    ("rr_cat_treat", "ally"): ["ty", "cat gone, push", "nice", "go go"],
    ("rr_cat_treat", "victim"): ["they called her off", "get the pen", "aw she was asleep", "dot her back"],
    ("rr_cat_dot", "actor"): ["red dot lol", "go get it biscuit", "cat incoming", "fetch"],
    ("rr_cat_dot", "victim"): ["they used the pen", "cats coming", "push past it!!", "RED DOT", "get to the tin"],
    ("rr_cat_dot", "ally"): ["nice dot", "lol the cat", "get em biscuit"],
    ("rr_cat_dot", "neutral"): ["red dot", "cat zoomies"],
    ("rr_cat_stroke", "actor"): ["whos a good cat", "purr purr", "stay there", "so soft"],
    ("rr_cat_stroke", "victim"): ["get off our cat", "theyre stroking her", "someone stop them", "tin!!"],
    ("rr_cat_stroke", "ally"): ["keep stroking lol", "she likes it", "nice"],
    ("rr_cat_stroke", "neutral"): ["cat", "aww"],
    ("rr_cat_beaten", "ally"): ["beat the cat", "made it", "too slow biscuit", "go go"],
    ("rr_cat_beaten", "victim"): ["they got past", "too slow", "next one", "cmon biscuit"],
}
