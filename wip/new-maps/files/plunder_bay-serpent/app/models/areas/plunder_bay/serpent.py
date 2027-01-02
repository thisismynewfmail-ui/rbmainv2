"""Serpent's Coil: what the website, the badges and the bots' chat know about
it (app/models/areas/; the place is app/game/maps/events/plunder_bay/serpent.py)."""
from __future__ import annotations

AREA = {
    "name": "Serpent's Coil",
    "blurb": "Nine green islets in a storm-green sea, and the bridges between them are the back of a "
             "sea serpent, fast asleep. Run along her humps to a hall roofed with a longship, gardens "
             "planted with her stained-glass scales, a lighthouse in the ribs of her grandmother and the "
             "road through her shed skin; her head lies in the middle, breathing on the eggs in the "
             "glowing grotto underneath, with the idol in the biggest nest. Then the drums start: she "
             "stirs, half her humps go under and others come up somewhere else.",
}

TWIST = {
    "kind": "coils",
    "line": "The serpent's stirring! Her humps are moving -- get off the ones that shake, or ride one up!",
    "mind": "mind the humps",
    "says": "the bridges of Serpent's Coil are the back of a sleeping sea serpent until she stirs and moves them",
    "place": "nine norse islets in warm seas, joined by the humps of a sleeping sea serpent",
}

BADGES = [
    ("pb_wyrm_rider", "Wyrm Rider", "pb_coilrides", [1, 5, 15, 40, 100],
     ["Stowaway", "Barnacle", "Hump Hopper", "Wyrm Rider", "Friend of the Serpent"],
     "Rode one of the great serpent's humps up out of the sea on Serpent's Coil.",
     "em_pb_wyrm", "rides"),
    ("pb_bless_you", "Bless You", "pb_sneezes", [1, 5, 15, 40, 100],
     ["Sniffle", "Tickler", "Feather Hand", "Gale Maker", "Gesundheit"],
     "Tickled the great serpent's nose on Serpent's Coil until she sneezed out her gold.",
     "em_pb_sneeze", "sneezes"),
]
