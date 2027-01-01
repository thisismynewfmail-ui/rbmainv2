"""The Unfinished Map: an island that is still being drawn while two crews
fight over it.

The place is app/game/maps/events/plunder_bay/inkwell.py, the quill's rules
app/game/worlds/area_rules/plunder_bay/inkwell.py, and what moves, sounds and
is drawn in the browser static/js/worlds/plunder_bay/inkwell.js.
"""
from __future__ import annotations

AREA = {
    "name": "The Unfinished Map",
    "blurb": "An island on a cartographer's desk, and the ink is still wet: the north is finished in "
             "every colour in the paintbox, the south is only lines, and the last of it is pencil. The "
             "map is folded in three, with ink lying deep in the folds; Mount Blot is exactly what it "
             "sounds like; white rooms full of doodles run under the title -- and the colossal "
             "cartographer bent over it all keeps changing their mind. The quill inks in new bridges "
             "and fresh X's, and scratches the old ones out. Mind the nib.",
}

TWIST = {
    "kind": "quill",
    "line": "The quill's coming down! It's inking in new bridges and fresh X's -- and it'll scratch the "
            "old ones out from under you!",
    "mind": "mind the nib",
    "says": "the cartographer's giant quill inks new bridges into the Unfinished Map and scratches the "
            "old ones out from under whoever is on them",
    "place": "an island on a map that is still being drawn, on a cartographer's desk: half of it "
             "watercolours, half of it only ink lines",
}

BADGES = [
    ("pb_quill", "Drawn to Gold", "pb_quill_x", [1, 5, 15, 40, 100],
     ["Doodler", "Draughtsman", "Surveyor", "Cartographer", "Master of the Map"],
     "Dug up an X on the Unfinished Map while the quill's ink on it was still wet.",
     "em_pb_quill", "wet X's dug up"),
    ("pb_nib", "Pen Pal", "pb_quill_snap", [1, 3, 10, 25, 60],
     ["Smudge", "Blotter", "Inkslinger", "Nib Breaker", "Mightier Than the Pen"],
     "Landed the blow that broke the cartographer's quill and saved a bridge from being scratched out.",
     "em_pb_nib", "quills broken"),
]
