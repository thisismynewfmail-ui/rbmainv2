"""Palais des Illusions: what the web side, the badges and the bots' chat know
of it."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA: Dict[str, Any] = {
    "name": "Palais des Illusions",
    "blurb": "The great exhibition of 1900, by night: a palace of mirrors lit by three thousand electric "
             "lamps, a maze of glass with a floor of glass over it, dynamos in the cellar and a balloon on the "
             "roof. Every mirror is a real one. Not everybody in them is.",
}

TWIST: Dict[str, Any] = {
    "kind": "phantoms",
    "says": "phantoms walk out of the mirrors, each the very image of a guest who is really there",
    "place": "a palace of mirrors at the Paris exhibition of 1900",
}

BADGES: List[Tuple[Any, ...]] = [
    ("wd_palais", "Through the Looking-Glass", "wd_phantoms", [1, 3, 10, 25],
     ["Reflection", "Silver Side", "Through the Looking-Glass", "The Real One"],
     "Caught the murderer while phantoms walked.", "em_wd_palais", "phantom catches"),
    ("wd_palais_shatter", "Seven Years' Bad Luck", "wd_shattered", [1, 7, 21, 49],
     ["Clumsy", "Seven Years", "Twenty-One Years", "Seven Times Seven"],
     "Phantoms shattered, with a shot or with a blade.", "em_wd_palais_shatter", "phantoms"),
]

SPEECH: List[Tuple[str, str, int, str]] = [
    ("wd_palais_out", "The phantoms", 40, "Palais des Illusions: phantoms have come out of the mirrors."),
    ("wd_palais_shatter", "A phantom in pieces", 50, "Palais des Illusions: somebody has shattered a phantom."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How one of these reads from bot ``name``'s side."""
    where = str(event.get("where") or "the palace")
    if kind == "wd_palais_out":
        return ("Phantoms have walked out of the mirrors: some of the guests you see are not there. "
                "They have no shadow and no reflection.", "neutral")
    if kind == "wd_palais_shatter":
        if str(event.get("by") or "") == name:
            return ("You went for somebody in %s and it was a phantom: it broke like a glass." % where, "actor")
        if event.get("how") == "shot":
            return ("Somebody shot a phantom in %s. It broke like a glass; nobody was there." % where, "neutral")
        return ("A phantom was knifed in %s and broke like a glass: the murderer was there." % where, "enemy")
    return None


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("wd_palais_out", "neutral"): ["check the mirrors!! no reflection = not real", "which one of you is real", "there are two of me??",
                                   "look for shadows", "nobody trust anybody", "oh no not again"],
    ("wd_palais_shatter", "actor"): ["ok that was a mirror", "oops", "it was GLASS", "well thats embarrassing"],
    ("wd_palais_shatter", "neutral"): ["what broke", "seven years bad luck", "lol nice shot", "they shot a mirror"],
    ("wd_palais_shatter", "enemy"): ["somebody just stabbed a mirror", "the killer is over there!!", "did you hear that crash", "found them"],
}
