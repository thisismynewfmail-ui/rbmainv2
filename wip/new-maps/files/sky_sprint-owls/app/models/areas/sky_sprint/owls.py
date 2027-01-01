"""Parliament of Owls: what the website and the bots' chat know of it."""
from __future__ import annotations

from typing import Any, Dict, Optional, Tuple

AREA = {
    "name": "Parliament of Owls",
    "blurb": "An ancient wood at midnight, and the owls are sitting. Run while their eyes are shut, freeze when "
             "they open, ride a clockwork moth round its lantern, hop the falling feathers, cross the pool on the "
             "moon's reflection and climb the Judge's own wig to the crown. Full moon!",
}

TWIST = {
    "kind": "full_moon",
    "line": "Full moon! Every owl in the wood is wide awake!",
    "mind": "mind the eyes, and get under a leaf",
    "says": "the moon comes out full and every owl's eyes open twice as often, while glowing leaves drift down to hide "
            "under",
    "place": "an ancient forest at midnight where giant owls in wigs sit in judgement",
}

# (badge id, name, the counter it climbs, rungs, ranks, what it is for, emblem, unit)
BADGES = [
    ("ss_owls_unseen", "Not a Feather", "ss_owls_unseen", [1, 5, 15, 40, 100],
     ["Statue", "Church Mouse", "Shadow", "Night Whisper", "Unseen"],
     "Raced past the whole Parliament of Owls without being caught moving once.", "em_ss_owls_unseen",
     "unseen runs"),
    ("ss_owls_fullmoon", "By the Light", "ss_owls_fullmoon", [1, 10, 40, 120, 300],
     ["Moth", "Moonwalker", "Night Owl", "Moonstruck", "Full Moon"],
     "Stood stock still under an owl's eyes while the moon was full.", "em_ss_owls_moon", "freezes"),
]

SPEECH = [
    ("ss_owls_caught", "Caught moving", 25,
     "An owl opened its eyes on a racer who was still running, and puffed them back."),
    ("ss_owls_acquitted", "Acquitted", 35,
     "A racer reached the crown of the Parliament of Owls without an owl ever catching them."),
]

CANNED: Dict[Tuple[str, str], list] = {
    ("ss_owls_caught", "actor"): ["it blinked first!", "I wasn't moving", "objection!", "owl saw me"],
    ("ss_owls_caught", "ally"): ["freeze when they open", "don't move!!", "statue mode"],
    ("ss_owls_caught", "enemy"): ["lol caught", "guilty", "whooo's back at the start"],
    ("ss_owls_acquitted", "actor"): ["not guilty!", "never saw me", "case dismissed"],
    ("ss_owls_acquitted", "ally"): ["not a feather, wow", "clean run!"],
    ("ss_owls_acquitted", "enemy"): ["how did they not see that one", "I demand a retrial"],
}


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How this course's own events read from one bot's side."""
    by = str(event.get("by") or "somebody")
    me = bool(event.get("by")) and by == name
    ours = bool(team) and event.get("team") == team
    side = "actor" if me else ("ally" if ours else "enemy")
    if kind == "ss_owls_caught":
        return ("An owl caught you moving." if me else "An owl caught %s moving." % by, side)
    if kind == "ss_owls_acquitted":
        return ("You got past every owl unseen." if me else "%s got past every owl unseen." % by, side)
    return None
