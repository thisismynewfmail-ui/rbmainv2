"""Prize Studio 5 (Prop Panic): what the website and the bots' chat know of
it.  The place is app/game/maps/events/prop_panic/gameshow.py, the wheel's
rules app/game/worlds/area_rules/prop_panic/gameshow.py, its client half
static/js/worlds/prop_panic/gameshow.js.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA: Dict[str, Any] = {
    "name": "Prize Studio 5",
    "blurb": ("Saturday night, 1974, and you are one of the prizes. Hide among forty toasters, a "
              "mountain of gift boxes and three sets from other people's shows -- then somebody "
              "spins the Wheel, and whatever it lands on happens to everybody."),
}

DISGUISES = 48                                           # how many kinds the place brings (gameshow_props.py)

TWIST: Dict[str, Any] = {
    "kind": "wheel",
    "line": "The big wheel is spinning, and whatever it lands on happens to every hider in the studio.",
    "hide": "The big wheel is spinning, and whatever it lands on is about to happen to you.",
    "mind": "mind the wheel",
    "says": ("a giant wheel is spun and decides what happens to everybody: hiders grow, shrink, "
             "trade places, are turned into a random prize or have to freeze"),
    "place": ("a television game-show studio in 1974, all shag carpet, orange and brown stripes and "
              "gold bulbs"),
}

BADGES: List[Tuple[Any, ...]] = [
    ("pp_wheel", "Come On Down", "pp_wheel", [1, 5, 15, 40, 100],
     ["Studio Audience", "Contestant", "Finalist", "Jackpot Winner", "Undefeated Champion"],
     "Find hiders while a slice of the Wheel at Prize Studio 5 is giving them away.",
     "em_pp_wheel", "finds"),
    ("pp_lucky", "Still a Prize", "pp_lucky", [1, 8, 25, 70, 200],
     ["Consolation Prize", "Third Prize", "Second Prize", "Star Prize", "Not For Sale"],
     "Sit out a spin of the Wheel at Prize Studio 5 as a hider without being shown up.",
     "em_pp_lucky", "spins"),
]

# speech events: (id, name, chance of a remark, what it is)
SPEECH: List[Tuple[str, str, int, str]] = [
    ("pp_wheel", "The Wheel is spun", 40,
     "Prize Studio 5: the giant wheel is spinning and will decide what happens to every hider."),
]

# what each slice reads like to a bot, by the slice's id in the rules
_SLICES: Dict[str, Tuple[str, str]] = {
    # slice: (to a hider, to a seeker)
    "grow": ("the Wheel says GROW: you are about to be half as big again",
             "the Wheel says GROW: every hider is about to be far too big for where it is"),
    "shrink": ("the Wheel says SHRINK: you are about to be tiny, so slip off somewhere better",
               "the Wheel says SHRINK: the hiders are about to be tiny and hard to hit"),
    "swap": ("the Wheel says SWAP: you are about to trade places with another hider",
             "the Wheel says SWAP: the hiders are about to trade places, listen for the pops"),
    "double": ("the Wheel says DOUBLE OR NOTHING: taunts pay double, and are twice as loud",
               "the Wheel says DOUBLE OR NOTHING: every taunt is twice as loud, so follow the squeaks"),
    "freeze": ("the Wheel says FREEZE FRAME: when the camera clicks, do not move",
               "the Wheel says FREEZE FRAME: when the camera clicks, stand still and watch for "
               "anything that does not"),
    "chairs": ("the Wheel says MUSICAL CHAIRS: be in one of the lit rooms when the music stops",
               "the Wheel says MUSICAL CHAIRS: every hider is running for one of the lit rooms"),
    "dip": ("the Wheel says LUCKY DIP: you are about to be turned into a random prize",
            "the Wheel says LUCKY DIP: every hider is about to be something else, probably in the "
            "wrong place"),
    "lights": ("the Wheel says LIGHTS: do not move while a spotlight is on you",
               "the Wheel says LIGHTS: watch what moves in the spotlights"),
    "car": ("the Wheel has landed on A NEW CAR (toy)", "the Wheel has landed on A NEW CAR (toy)"),
}


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How the Wheel reads from one bot's side."""
    if kind != "pp_wheel":
        return None
    hider, seeker = _SLICES.get(str(event.get("slice") or ""), (
        "the Wheel is spinning: brace for whatever it lands on",
        "the Wheel is spinning: whatever it lands on happens to every hider"))
    seeking = bool(team) and str(event.get("team") or "") == team
    text = seeker if seeking else hider
    return text[0].upper() + text[1:] + ".", ("ally" if seeking else "victim")


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("pp_wheel", "ally"): ["spin the wheel!", "come on down", "big money", "what did it land on",
                           "watch the screens"],
    ("pp_wheel", "victim"): ["not the wheel", "please be shrink", "oh no", "brace", "no whammies lol"],
}
