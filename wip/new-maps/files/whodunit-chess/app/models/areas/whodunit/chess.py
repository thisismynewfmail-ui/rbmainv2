"""Chateau d'Echecs: what the web side knows of it."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA: Dict[str, Any] = {
    "name": "Chateau d'Echecs",
    "blurb": "January 1911, the Loire under snow, and an eccentric count's chateau that is a chess set: one wing ivory, "
             "one wing ebony, a rook at every corner, and in the courtyard a board with pieces the size of houses, his "
             "last game still standing on it. Twin throne rooms, a chapel, a library with ladders, the Pawns' Kitchen "
             "underneath, a maze, a frozen moat -- and when the great clock is struck, guests are castled.",
}

TWIST: Dict[str, Any] = {
    "kind": "castling",
    "line": "The great clock has been struck: castling! Pairs of guests change places, wherever they are.",
    "mind": "mind who turns up beside you",
    "says": "the great clock is struck and pairs of guests change places in a puff of smoke",
    "place": "an eccentric count's chateau on the Loire in the snow of January 1911, one half ivory and the other "
             "ebony, with a giant chessboard for a courtyard",
}

BADGES: List[Tuple[Any, ...]] = [
    ("wd_castled_out", "Castled Out", "wd_castle", [1, 3, 10, 25],
     ["Woodpusher", "Club Player", "Castled Out", "Grandmaster"],
     "Caught the murderer within moments of a castling.", "em_wd_chess", "castling catches"),
    ("wd_zeitnot", "Zeitnot", "wd_struck", [1, 5, 20, 60],
     ["Touch Move", "Flag Fall", "Zeitnot", "Master of the Clock"],
     "Struck the count's great clock and called a castling.", "em_wd_chess_clock", "clocks struck"),
]

SPEECH: List[Tuple[str, str, int, str]] = [
    ("wd_castle", "Castled", 40, "Chateau d'Echecs: two guests have just changed places."),
    ("wd_struck", "The great clock", 45, "Chateau d'Echecs: somebody has struck the great clock and called a castling."),
    ("wd_mate", "Mate on the board", 35, "Chateau d'Echecs: the count's last game has played itself out to mate."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    by = str(event.get("by") or "somebody")
    if kind == "wd_castle":
        other = str(event.get("other") or "somebody else")
        if by == name or other == name:
            return ("You have just been castled: you are suddenly somewhere else in the chateau.", "actor")
        return ("%s and %s have just changed places." % (by, other), "neutral")
    if kind == "wd_struck":
        if by == name:
            return ("You struck the great clock: a castling is on its way.", "actor")
        return ("%s struck the great clock: a castling is on its way." % by, "neutral")
    if kind == "wd_mate":
        return ("Out on the great board the count's last game has played itself to mate.", "neutral")
    return None


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("wd_castle", "actor"): ["where am i", "i was JUST in the kitchen", "whoa", "ok im somewhere else now",
                             "who did i swap with??", "castled again"],
    ("wd_castle", "neutral"): ["they swapped", "wait who is where", "someone just poofed", "this house lol"],
    ("wd_struck", "actor"): ["sorry had to press it", "castling time", "couldnt resist the big button"],
    ("wd_struck", "neutral"): ["who hit the clock", "castling incoming", "dont stand next to me when it goes"],
    ("wd_mate", "neutral"): ["the board just mated itself", "gg white", "mate in 2, he was right", "poor black king"],
}
