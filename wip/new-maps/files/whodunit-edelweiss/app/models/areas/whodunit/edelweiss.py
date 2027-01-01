"""Hotel Edelweiss: what the web side knows of it."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA: Dict[str, Any] = {
    "name": "Hotel Edelweiss",
    "blurb": "New Year's Eve 1927 in a palace hotel in the Alps, the pass already shut: waltzes in the "
             "ballroom, palms in the winter garden, a cuckoo clock five storeys high, thermal baths dug into "
             "the mountain, curling on the lake by lantern light, a chapel, an ice grotto behind the frozen "
             "falls, and a staff tunnel joining it all up underneath. Then the mountain lets go: an avalanche "
             "fills five of the hotel's doorways with snow, and everybody finds out who they are shut in with.",
}

TWIST: Dict[str, Any] = {
    "kind": "avalanche",
    "line": "AVALANCHE! Snow has filled some of the hotel's doorways: go round another way, or dig one out.",
    "mind": "mind the avalanche",
    "says": "an avalanche buries the hotel, shuts half its doorways with snow and sweeps whoever is "
            "outside down to the garden",
    "place": "a palace hotel in the Alps, snowed in for New Year 1927",
}

BADGES: List[Tuple[Any, ...]] = [
    ("wd_snowbound", "Snowbound", "wd_snowbound", [1, 3, 10, 25],
     ["Snowed In", "Cabin Fever", "Cold Case", "Nobody Leaves the Hotel"],
     "Caught the murderer while Hotel Edelweiss was snowed in.", "em_wd_edelweiss", "snowed-in catches"),
    ("wd_dug_out", "Shovel Ready", "wd_dug", [1, 10, 40, 120],
     ["Holding the Shovel", "Porter's Friend", "Snow Plough", "The Thaw"],
     "Dug a doorway out of the snow at Hotel Edelweiss.", "em_wd_dug", "doorways dug out"),
]

SPEECH: List[Tuple[str, str, int, str]] = [
    ("wd_dug", "Digging out", 35, "Hotel Edelweiss: somebody has dug a snowed-in doorway open."),
    ("wd_swept", "Swept away", 45, "Hotel Edelweiss: the avalanche has carried somebody down to the garden."),
    ("wd_yodel", "Yodelling", 25, "Hotel Edelweiss: somebody is yodelling at the echo point."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    who = str(event.get("by") or "somebody")
    if kind == "wd_dug":
        if who == name:
            return ("You dug %s out of the snow." % (event.get("where") or "a doorway"), "self")
        return ("%s has dug %s out of the snow." % (who, event.get("where") or "a doorway"), "neutral")
    if kind == "wd_swept":
        if who == name:
            return ("The avalanche has carried you off your feet and down to the garden.", "victim")
        return ("The avalanche has carried %s down to the garden." % who, "neutral")
    if kind == "wd_yodel":
        if who == name:
            return ("You have just yodelled at the mountain. It yodelled back.", "self")
        return ("%s is yodelling at the mountain, which has a slope full of loose snow on it." % who,
                "neutral")
    return None


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("wd_dug", "self"): ["dug it out", "door's open again", "somebody give me a hand next time", "phew"],
    ("wd_dug", "neutral"): ["who's digging", "door's open", "i heard digging", "careful who you let out"],
    ("wd_swept", "victim"): ["WHEEE", "ow. im in the garden", "i am made of snow now", "again! again!"],
    ("wd_swept", "neutral"): ["lol bye", "there they go", "stay INSIDE", "who just flew past the window"],
    ("wd_yodel", "self"): ["yodel-ay-hee-hoo", "it answered!", "holla-di-oh"],
    ("wd_yodel", "neutral"): ["STOP YODELLING", "youll bring the mountain down", "who is yodelling",
                              "read the sign"],
}
