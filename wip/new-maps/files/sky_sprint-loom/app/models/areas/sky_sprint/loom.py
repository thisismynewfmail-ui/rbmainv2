"""The Great Loom: what the website, the badges and the bots' chat know about it.

(The place is app/game/maps/events/sky_sprint/loom.py, its machines and its
twist app/game/worlds/area_rules/sky_sprint/loom.py, its moving scenery
static/js/worlds/sky_sprint/loom.js.)
"""
from __future__ import annotations

AREA = {
    "name": "The Great Loom",
    "blurb": "Every morning the sunrise is woven on a loom the size of a cathedral, and today the race "
             "runs across it while it is still being made. Ride the Spinning Wheel, hop the yarn balls in "
             "the dye, catch the wave through the heddles, cross on the shuttle as the Weaver throws it "
             "from hand to hand, fly through a needle's eye and climb the Tapestry. Follow the red "
             "thread -- it's yours. Double time!",
}

TWIST = {
    "kind": "double_time",
    "line": "Double time! The Weaver's thrown the lever -- the whole loom's running at twice the pace!",
    "mind": "mind the golden shuttles",
    "says": "the Weaver throws the lever and the whole loom runs in double time, golden shuttles and all",
    "place": "a loom the size of a cathedral, high in the clouds at dawn, weaving the morning's sunrise",
}

BADGES = [
    ("ss_loom_shuttle", "Hand to Hand", "ss_loom_shuttle", [1, 5, 20, 60, 150],
     ["Thrown", "Caught", "Passenger", "Weft Rider", "The Weaver's Favourite"],
     "Rode the Great Loom's shuttle from one of the Weaver's hands to the other.", "em_ss_loom_shuttle",
     "crossings"),
    ("ss_loom_stitch", "A Stitch in Time", "ss_loom_stitch", [1, 5, 20, 60],
     ["Quick Fingers", "Nimble", "Double Quick", "Saved Nine"],
     "Reached a checkpoint on the Great Loom while it was running in double time.", "em_ss_loom_stitch",
     "stitches"),
]
