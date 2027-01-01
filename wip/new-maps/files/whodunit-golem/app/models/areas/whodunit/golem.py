"""Golem Lane: what the web side knows of it."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA: Dict[str, Any] = {
    "name": "Golem Lane",
    "blurb": "Prague on a snowy evening in 1590, six levels of crooked lanes from the frozen mill race "
             "up to the castle: Clock Square under the great astronomical clock, the painted little "
             "houses of Alchemists' Row, the Clockmaker's floors of turning gears, the Old Library, the "
             "inn At the Two Suns, a puppet theatre, the Glassblower, the mill with its wheel in the ice, "
             "the Royal Cabinet of Curiosities -- and under the square the alchemists' laboratories. "
             "When the great bell tolls, the golem gets up out of its attic and walks. It has never "
             "hurt anybody. It does not like people who run.",
}

TWIST: Dict[str, Any] = {
    "kind": "golem",
    "line": "The bell! The golem is walking -- don't run near it",
    "mind": "mind the golem",
    "says": "the golem gets up and walks the lanes, picking up whoever runs",
    "place": "the alchemists' quarter of Prague on a snowy evening in 1590",
}

BADGES: List[Tuple[Any, ...]] = [
    ("wd_feet_of_clay", "Feet of Clay", "wd_golem", [1, 3, 10, 25],
     ["Potter's Hand", "Clay Walker", "Feet of Clay", "Friend of the Giant"],
     "Caught the murderer while the golem was walking.", "em_wd_golem", "golem catches"),
    ("wd_put_me_down", "Put Me Down", "wd_golem_ride", [1, 5, 20, 60],
     ["Passenger", "Frequent Flyer", "Carried Away", "Put Me Down"],
     "Were picked up by the golem and set down at the well, unhurt.", "em_wd_golem_ride",
     "rides in its hand"),
]

SPEECH: List[Tuple[str, str, int, str]] = [
    ("wd_golem_grab", "The golem", 45,
     "Golem Lane: the golem has picked somebody up for running."),
    ("wd_golem_knife", "The golem's catch", 60,
     "Golem Lane: the golem picked up a guest, and there was a knife in their hand."),
    ("wd_golem_points", "The golem looks", 40,
     "Golem Lane: the golem stopped by a body and looked towards the murderer."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    who = str(event.get("by") or "somebody")
    where = str(event.get("where") or "")
    if kind == "wd_golem_grab":
        if who == name:
            return ("You were running, and the golem has picked you up. It is carrying you to the well.",
                    "victim")
        return ("The golem has picked %s up for running." % who, "neutral")
    if kind == "wd_golem_knife":
        if who == name:
            return ("The golem has picked you up -- and everybody can see the knife in your hand.",
                    "victim")
        return ("The golem has picked %s up, and there is a knife in their hand." % who, "neutral")
    if kind == "wd_golem_points":
        return ("The golem has stopped by a body%s, and it is looking towards the murderer." % (
            " in " + where if where else ""), "neutral")
    return None


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("wd_golem_grab", "victim"): ["PUT ME DOWN", "ok ok im walking", "it got me lol", "hello big guy",
                                  "nice view actually"],
    ("wd_golem_grab", "neutral"): ["walk dont run!!", "told you not to run", "lol", "bye", "its so gentle"],
    ("wd_golem_knife", "victim"): ["its a butter knife", "i can explain", "not mine", "noooo"],
    ("wd_golem_knife", "neutral"): ["LOOK AT ITS HAND", "a KNIFE", "its them!!", "thank you golem"],
    ("wd_golem_points", "neutral"): ["where is it looking", "follow its eyes", "the golem knows",
                                     "good golem"],
}
