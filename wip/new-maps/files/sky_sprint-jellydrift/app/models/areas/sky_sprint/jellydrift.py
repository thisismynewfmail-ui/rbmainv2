"""Jellyfish Drift: what the website and the bots' chat know of it."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA = {
    "name": "Jellyfish Drift",
    "blurb": "A sea hung in the night sky, and moons with tentacles swimming up into it: leap from jelly to "
             "jelly, dive the Trench, run an octopus' xylophone and climb the ribbons of the great one to its "
             "crown.",
}
TWIST = {
    "kind": "bloom",
    "line": "The Bloom! Every jelly's wide open -- ride them!",
    "mind": "ride the jellies while they're open",
    "says": "every jellyfish in the sky blooms at once, the bells throwing higher, the moons flinging faster and "
            "the currents racing",
    "place": "a glowing reef adrift in the night sky, half way between two seas",
}
BADGES: List[Tuple[Any, ...]] = [
    ("ss_jd_diver", "Pearl Diver", "ss_jd_diver", [1, 5, 20, 60],
     ["Paddler", "Snorkeller", "Deep Diver", "Child of the Trench"],
     "Dived the Trench in Jellyfish Drift through every one of its rings.", "em_ss_jd_diver", "clean dives"),
    ("ss_jd_bloom", "In Full Bloom", "ss_jd_bloom", [1, 5, 15, 40],
     ["Bud", "Blossom", "Moonflower", "Eternal Spring"],
     "Came out on the crown of the great jelly while the Bloom was on.", "em_ss_jd_bloom", "finishes in bloom"),
]
SPEECH: List[Tuple[str, str, int, str]] = [
    ("ss_jd_dive", "A clean dive", 25,
     "A racer in Jellyfish Drift dived the Trench through every one of its rings."),
    ("ss_jd_bloom", "Home in bloom", 25,
     "A racer in Jellyfish Drift crossed the line on the great jelly's crown while the Bloom was on."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How one of these reads from a bot's side."""
    by = str(event.get("by") or "somebody")
    ours = bool(team) and event.get("team") == team
    side = "ally" if ours else "enemy"
    if kind == "ss_jd_dive":
        if by == name:
            return ("You dived the Trench through every ring.", "actor")
        return ("%s dived the Trench through every ring." % by, side)
    if kind == "ss_jd_bloom":
        if by == name:
            return ("You came out on the great jelly's crown with the whole sky in bloom.", "actor")
        return ("%s came out on the crown with the whole sky in bloom." % by, side)
    return None


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("ss_jd_dive", "actor"): ["every ring!", "clean dive", "smooth", "did you see that"],
    ("ss_jd_dive", "ally"): ["nice dive", "smooth", "wow ok", "like a fish"],
    ("ss_jd_dive", "enemy"): ["show off", "they dived that clean", "how", "ok that was nice"],
    ("ss_jd_bloom", "actor"): ["so pretty up here", "in bloom!!", "what a view", "perfect timing"],
    ("ss_jd_bloom", "ally"): ["go team", "in the bloom too", "beautiful", "nice!"],
    ("ss_jd_bloom", "enemy"): ["they caught the bloom", "hurry", "aaah", "pretty though"],
}
