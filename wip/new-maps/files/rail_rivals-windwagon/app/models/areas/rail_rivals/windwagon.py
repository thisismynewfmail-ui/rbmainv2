"""Windwagon Flats: a railway with sails across a mirror.

What the website, the badges and the bots' chat know about the line; the
place is app/game/maps/events/rail_rivals/windwagon.py, the wind and the
sails are app/game/worlds/area_rules/rail_rivals/windwagon.py.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA: Dict[str, Any] = {
    "name": "Windwagon Flats",
    "blurb": "Morning on an endless mirror: a salt flat under a film of water, sky above and sky below, and "
             "a railway that runs on the wind. Every cart carries a mast. The wind swings round every half a "
             "minute -- the harps sing just before it does -- so hold E by your cart to set the sail when it "
             "is behind you and furl it when it is ahead, and trim THEIRS all wrong. Through the coral island "
             "and its cacti, under the glass globe of Mirror Station, down the lobby of a hotel carved from "
             "salt (please do not lick the walls) to the far shore.",
}

TWIST: Dict[str, Any] = {
    "kind": "sails",
    "line": "On Windwagon Flats the carts have sails and the wind keeps swinging round: hold E by your own cart to "
            "set its sail when the wind is behind it and furl it when the wind is ahead -- and trim theirs wrong.",
    "mind": "mind the wind",
    "says": "the carts carry sails and the wind keeps swinging round, so whoever trims them right runs free",
    "place": "a salt flat under a film of water that mirrors the whole sky, with a hotel carved from salt",
}

BADGES: List[Tuple[Any, ...]] = [
    ("rr_wind_reader", "Wind Reader", "rr_trims", [1, 5, 15, 40, 100],
     ["Deck Hand", "Reefer", "Wind Reader", "Sailing Master", "Friend of Every Wind"],
     "Set your company's sail with the wind behind it, or furled it with the wind ahead, on Windwagon Flats.",
     "em_rr_trims", "sails trimmed"),
    ("rr_taken_aback", "Taken Aback", "rr_abacks", [1, 5, 15, 40, 100],
     ["Knot Fiddler", "Rope Thief", "Wind Stealer", "Squall Bringer", "The Doldrums"],
     "Turned the other company's sail against them on Windwagon Flats: set into a headwind, or furled with a "
     "fair wind blowing.",
     "em_rr_abacks", "sails spoiled"),
]

SPEECH: List[Tuple[str, str, int, str]] = [
    ("rr_wind_shift", "The wind shifts", 30,
     "Windwagon Flats: the harps have sung and the wind swings round to a new quarter."),
    ("rr_sail_trim", "Sail trimmed", 30,
     "Windwagon Flats: somebody trims their own company's sail to suit the wind."),
    ("rr_sail_aback", "Sail spoiled", 40,
     "Windwagon Flats: somebody turns the other company's sail against them."),
    ("rr_wind_whistle", "Whistled up a wind", 40,
     "Windwagon Flats: somebody blows the great whistle and calls the next wind round behind their own cart."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How a thing that happens with the wind reads from one bot's side."""
    by = str(event.get("by") or "somebody")
    me = bool(event.get("by")) and by == name
    mine = bool(team) and str(event.get("by_team") or "") == team
    cart = bool(team) and str(event.get("team") or "") == team
    company = str(event.get("company") or "the other company")
    what = str(event.get("what") or "")
    if kind == "rr_wind_shift":
        fair = event.get("fair") or {}
        good = fair.get(team) if isinstance(fair, dict) else None
        tail = {1: " It is behind your cart now: get the sail set.",
                -1: " It is dead ahead of your cart now: get the sail furled."}.get(good, "")
        return ("The wind has swung round to blow from the %s.%s" % (what or "other side", tail), "neutral")
    if kind == "rr_sail_trim":
        done = "set" if event.get("set") else "furled"
        if me:
            return ("You just %s your cart's sail, exactly right for the wind." % done, "actor")
        if cart:
            return ("%s %s your cart's sail: it is trimmed right for the wind again." % (by, done), "ally")
        return ("%s have their sail trimmed right for the wind again." % company, "victim")
    if kind == "rr_sail_aback":
        done = "set their sail into the wind" if event.get("set") else "furled their sail in a fair wind"
        if me:
            return ("You just %s: %s's cart is in trouble until they put it right." % (done, company), "actor")
        if cart:
            return ("%s has been at YOUR sail: it is %s. Somebody hold E by the cart and put it right."
                    % (by, "set into a headwind and dragging the cart back" if event.get("set")
                       else "furled with a fair wind blowing"), "victim")
        if mine:
            return ("Your teammate %s spoiled the other cart's sail." % by, "ally")
        return ("%s spoiled a cart's sail." % by, "neutral")
    if kind == "rr_wind_whistle":
        if me:
            return ("You blew the great whistle: the next wind comes round behind your own cart. Get its sail "
                    "set.", "actor")
        if mine:
            return ("%s blew the great whistle: the wind is coming round behind your cart. Get the sail set."
                    % by, "ally")
        if cart:
            return ("%s blew the great whistle and called the wind round for THEIR cart. Look to your own sail."
                    % by, "victim")
        return ("%s blew the great whistle and the wind is coming round." % by, "neutral")
    return None


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("rr_wind_shift", "neutral"): ["wind's turning", "check the sail", "sail!!", "winds changed", "feel that"],
    ("rr_sail_trim", "actor"): ["sail's good", "trimmed it", "running free", "fair wind lads"],
    ("rr_sail_trim", "ally"): ["nice sail", "ty", "look at her go", "push push"],
    ("rr_sail_trim", "victim"): ["they fixed the sail", "furl it again", "ugh their sail"],
    ("rr_sail_aback", "actor"): ["fixed your sail for you", "wrong way lol", "enjoy the headwind"],
    ("rr_sail_aback", "victim"): ["OUR SAIL", "who touched the sail", "furl it!!", "someone get the sail"],
    ("rr_sail_aback", "ally"): ["lol their sail", "nice", "theyre going backwards"],
    ("rr_sail_aback", "neutral"): ["sail", "wind lol"],
    ("rr_wind_whistle", "actor"): ["whistled one up", "heres our wind", "set the sail!!"],
    ("rr_wind_whistle", "ally"): ["set the sail", "nice whistle", "our wind"],
    ("rr_wind_whistle", "victim"): ["they called the wind", "furl ours", "check our sail"],
    ("rr_wind_whistle", "neutral"): ["who whistled", "wind"],
}
