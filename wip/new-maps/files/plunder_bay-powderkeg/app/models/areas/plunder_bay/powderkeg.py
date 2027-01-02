"""Powderkeg Point (app/game/maps/events/plunder_bay/powderkeg.py): what the
website and the bots' chat know about it."""
from __future__ import annotations

AREA = {
    "name": "Powderkeg Point",
    "blurb": "A gunpowder works that is also a bank: a strongbox as big as a castle on a red rock, a "
             "twenty-high waterwheel, a cooperage of ten thousand kegs, yellow brimstone terraces, a white "
             "saltpetre cathedral under it all -- and a fuse running to the vault door. Stamp the spark "
             "out, or let it get there: then the door comes off, rolls down the stair, and the bank is open.",
}

TWIST = {
    "kind": "fuse",
    "line": "Somebody's lit the fuse to the vault! Stamp it out -- or let it burn and rob the bank!",
    "mind": "mind the kegs along the fuse",
    "says": "a lit fuse races for the door of a bank, and either somebody stamps it out or the vault "
            "blows open",
    "place": "a gunpowder works on a red volcanic rock whose vault is a treasure chest the size of a castle",
}

BADGES = [
    ("pb_dampsquib", "Damp Squib", "pb_snuffed", [1, 5, 15, 40, 100],
     ["Wet Thumb", "Spark Stamper", "Damp Squib", "Fire Warden", "Human Bucket"],
     "Stamped out the fuse on Powderkeg Point before it reached the vault.", "em_pb_dampsquib",
     "fuses stamped out"),
    ("pb_bankjob", "The Bank Job", "pb_vault", [1, 5, 15, 40, 100],
     ["Lookout", "Bagman", "Safecracker", "Vault Breaker", "The Whole Bank"],
     "Carried off what the blown vault of Powderkeg Point threw out -- or walked in and took it.",
     "em_pb_bankjob", "pieces out of the bank"),
]
