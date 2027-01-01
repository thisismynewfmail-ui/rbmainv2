"""Wraithwood Halt (Rail Rivals): what the website and the bots know about it."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA = {
    "name": "Wraithwood Halt",
    "blurb": "A haunted branch line at moonlit midnight, where it is always very nearly 3:33: a wood of trees "
             "with lantern faces and houses up in them, the crooked village of Little Hobbling, a hill of tombs "
             "made of railway carriages, a ruined abbey on top of an underground platform for the departed, and a "
             "black mirror of a tarn with a wreck glowing in it. The train that went into that tarn a hundred years "
             "ago still runs. When the bells toll it comes down the middle of your line: have your cart under a "
             "lych-gate, or it goes straight through it.",
}

TWIST = {
    "kind": "ghosttrain",
    "line": "3:33 in the morning at Wraithwood Halt: when the bells toll, get the cart under a lych-gate",
    "mind": "mind the 3:33",
    "says": "a ghost train comes screaming down one of the two lines every minute or so, and a cart that is not "
            "standing under a lych-gate is thrown back up the line and frozen white",
    "place": "a haunted forest branch line at moonlit midnight, fairy-tale spooky, with a crooked village, a hill of "
             "railway-carriage tombs, a ruined abbey and a black tarn with a wreck glowing at the bottom",
}

BADGES: List[Tuple[Any, ...]] = [
    ("rr_medium", "The Medium", "rr_seances", [1, 5, 15, 40, 100],
     ["Table Rapper", "Sensitive", "The Medium", "Voice from Beyond", "Keeper of the 3:33"],
     "Struck the seance bell at Wraithwood Halt -- and the ghost train went straight through the other company's cart.",
     "em_rr_medium", "carts haunted"),
    ("rr_season_ticket", "Season Ticket", "rr_ghost_rides", [1, 5, 15, 40, 100],
     ["Fare Dodger", "Day Tripper", "Season Ticket Holder", "Commuter", "The Late Passenger"],
     "Swept up by the 3:33 at Wraithwood Halt and put off, quite unhurt, at The Last Stop.",
     "em_rr_ticket", "rides taken"),
]

SPEECH: List[Tuple[str, str, int, str]] = [
    ("rr_ghost_called", "Seance bell struck", 40,
     "Wraithwood Halt: somebody strikes the seance bell in the abbey and the next ghost train will come down the "
     "other company's line."),
    ("rr_ghost_toll", "The bells toll", 25,
     "Wraithwood Halt: the bells toll and in ten seconds the ghost train comes down one company's line."),
    ("rr_ghost_hit", "Hit by the ghost train", 45,
     "Wraithwood Halt: the ghost train goes straight through a company's cart: it is thrown back and frozen white."),
    ("rr_ghost_ride", "Taken for a ride", 30,
     "Wraithwood Halt: somebody standing on the rails is swept up by the ghost train and put off at The Last Stop."),
]


def _side(event: Dict[str, Any], name: str, team: str) -> Tuple[bool, bool, bool]:
    """(the bot did it, its team did it, it is the bot's own cart)."""
    by = str(event.get("by") or "")
    return (bool(by) and by == name, bool(team) and str(event.get("by_team") or "") == team,
            bool(team) and str(event.get("team") or "") == team)


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How what happens at Wraithwood Halt reads from one bot's side."""
    me, mine, cart = _side(event, name, team)
    by = str(event.get("by") or "somebody")
    company = str(event.get("company") or "the other company")
    if kind == "rr_ghost_called":
        if me:
            return ("You struck the seance bell: the next 3:33 comes down %s's line, not yours." % company, "actor")
        if cart:
            return ("%s struck the seance bell: the next ghost train comes down YOUR line. Get the cart under a lych-gate "
                    "before it does, or strike the bell in the abbey yourselves." % by, "victim")
        if mine:
            return ("Your teammate %s struck the seance bell: the next ghost train is going down the other company's line."
                    % by, "ally")
        return ("%s struck the seance bell in the abbey." % by, "neutral")
    if kind == "rr_ghost_toll":
        if cart:
            return ("The bells are tolling: in ten seconds the ghost train comes down YOUR line. The cart has to be under a "
                    "lych-gate, and nobody should be standing on the rails.", "victim")
        return ("The bells are tolling: the ghost train is about to come down %s's line, not yours." % company, "ally")
    if kind == "rr_ghost_hit":
        if me:
            return ("The ghost train you rang for went straight through %s's cart: it is back up the line and frozen white."
                    % company, "actor")
        if cart:
            return ("The ghost train went straight through YOUR cart: it was thrown back up the line and is frozen white for a "
                    "few seconds.", "victim")
        if mine:
            return ("The ghost train %s rang for went straight through the other company's cart." % by, "ally")
        return ("The ghost train went straight through %s's cart: they have been thrown back up the line." % company, "ally")
    if kind == "rr_ghost_ride":
        if me:
            return ("You were standing on the rails when the 3:33 came: it took you for a ride and put you off, unhurt, on an "
                    "underground platform called The Last Stop.", "actor")
        if mine:
            return ("Your teammate %s was standing on the rails and the ghost train took them for a ride to The Last Stop." % by,
                    "ally")
        return ("%s was standing on the rails and the ghost train took them for a ride to The Last Stop." % by, "neutral")
    return None


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("rr_ghost_called", "actor"): ["rang it, its yours now lol", "ding ding", "is there anybody there"],
    ("rr_ghost_called", "ally"): ["nice, ghost train on them", "good ring", "its going down theirs"],
    ("rr_ghost_called", "victim"): ["they rang the bell", "its coming down ours", "get to a gate", "ring it back"],
    ("rr_ghost_called", "neutral"): ["who rang that", "ding"],
    ("rr_ghost_toll", "victim"): ["OFF THE RAILS", "get it under the gate", "its 3:33", "here it comes"],
    ("rr_ghost_toll", "ally"): ["not ours lol", "its on their line", "push push"],
    ("rr_ghost_hit", "actor"): ["got them", "all aboard lol", "straight through it"],
    ("rr_ghost_hit", "ally"): ["it got them lol", "push now", "theyre frozen"],
    ("rr_ghost_hit", "victim"): ["it went right through us", "our cart is white", "nooo the ghost train", "cold"],
    ("rr_ghost_ride", "actor"): ["i got on a train by accident", "where am i", "mind the gap", "they punched my ticket"],
    ("rr_ghost_ride", "ally"): ["lol it took you", "off the rails next time", "bon voyage"],
    ("rr_ghost_ride", "neutral"): ["lol bye", "all aboard", "there they go"],
}
