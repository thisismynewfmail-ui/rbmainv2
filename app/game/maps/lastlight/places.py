"""Last Light's places beyond the first four, in the order the world page
lists them.

Each entry is a module of this package (``build(area)``, ``HALF``, ``SKY``
and ``AMBIENT``), the place's name, its ground colour and how far its fog
lets you see.  They are laid out round the first four on a grid
(:data:`SLOTS`), each 2,400 units from its neighbours, so no place is ever
in sight of another.  The web side's list of the same places (names,
blurbs) is the world's registry entry in app/models/worlds.py;
tools/lltests.py holds the two to each other.

This list is closed: the places built since are known by their cards
(app/models/world_areas/last_light/), which are both lists at once, and take
the slots after these in the order of the cards.
"""
from __future__ import annotations

ORDER = [
    ("drivein", "Starlite Drive-In", "#3f5a34", 640.0),
    ("zoo", "Harrow County Zoo", "#5a7a3a", 720.0),
    ("aquarium", "Harrow Point Aquarium", "#c8b48a", 600.0),
    ("backlot", "Silver Screen Studios", "#4a6438", 700.0),
    ("fair", "Harrow County Fair", "#5a7a38", 720.0),
    ("bogs", "Redwater Cranberry Bogs", "#4a5a34", 560.0),
    ("mill", "Kettle Falls Mill", "#5a6a34", 680.0),
    ("launchpad", "Launch Complex 9", "#5a6a3a", 760.0),
    ("cistern", "The Underneath", "#3a3a3a", 420.0),
    ("rooftops", "Rooftops of Harrow Heights", "#5a5e66", 640.0),
    ("gardens", "Glasshouse Gardens", "#3a6a32", 600.0),
    ("fireworks", "Blackpowder Fireworks Co.", "#4a5a30", 640.0),
    ("mount", "St. Bride's Mount", "#c8b48a", 620.0),
    ("waterpark", "Splash Kingdom", "#4a7a3a", 640.0),
    ("caverns", "Lumen Caverns", "#4a4640", 460.0),
    ("riverboat", "The Delta Belle", "#5a7a3a", 640.0),
    ("renfaire", "Harrowshire Faire", "#6a9a3a", 680.0),
    ("tvstation", "WHRW Channel 6", "#3e5a34", 560.0),
]

# where each new place sits, in units of the spacing, in the order above
SLOTS = [(-1, -1), (1, -1), (-1, 1), (1, 1), (-2, 0), (2, 0), (0, -2), (0, 2),
         (-2, -1), (2, -1), (-2, 1), (2, 1), (-1, -2), (1, -2), (-1, 2), (1, 2),
         (-2, -2), (2, -2), (-2, 2), (2, 2),
         # the third ring, for the places added after the first twenty
         (-3, 0), (3, 0), (0, -3), (0, 3), (-3, -1), (3, -1), (-3, 1), (3, 1),
         (-1, -3), (1, -3), (-1, 3), (1, 3), (-3, -2), (3, -2), (-3, 2), (3, 2),
         (-2, -3), (2, -3), (-2, 3), (2, 3), (-3, -3), (3, -3), (-3, 3), (3, 3)]
