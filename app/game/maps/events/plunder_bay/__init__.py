"""Plunder Bay -- a treasure haul between two pirate crews, on twenty islands.

Each area is an island with a crew's galleon moored off each end
(app/game/maps/events/plunder_bay/common.py): the ``hold`` mark on each
ship's deck is where treasure is carried in, ``dig`` marks are where X
marks the spot, ``loot`` marks where loose treasure turns up, and ``idol``
the cursed idol's altar.  Each place's twist is in ``extra["twist"]`` with
its own marks: the tide's ``sunken`` treasure, the kraken's ``tentacle``
spots, the redcoats' (and the ghosts') ``patrol`` routes, the eruption's
``rain`` (and the volcano's crater, ``extra["vent"]``, where it is thrown
out of), the maelstrom's ``rim``, the geysers' ``geyser`` marks.  A place
can dress a twist for itself (``extra["style"]``, ``extra["twist_text"]``):
the Company's marines for redcoats, a frost kraken, a fireworks barge for
the volcano.  The newer islands' own twists (app/game/worlds/
plunder_twists.py) read theirs: the T-Rex's ``rex`` trail, the crabs'
``perch``es, the monkeys' ``monkey_den`` and ``monkey_hoard``, the sirens'
``siren`` seats, the meteors' ``crater`` marks, the waterspouts' ``spout``
marks, the launch's ``extra["slip"]`` and the hull it takes away and puts back.
"""
from __future__ import annotations

from typing import Any, Dict

from ... import solo
from ..kit import build_world
from . import (crabcay, doubloon, frostfang, ghostfleet, glowtide, islarex, jollyroger, monkeytemple, monsoon,
               reef, royale, shoals, sirenreef, skullcove, slip, starfall, sulphur, thunderhead,
               typhoon, whalebone)

AREAS = [
    ("skullcove", skullcove, "Skull Cove"),
    ("reef", reef, "Coral Reef"),
    ("royale", royale, "Port Royale"),
    ("doubloon", doubloon, "Doubloon Isle"),
    ("whalebone", whalebone, "Whalebone Atoll"),
    ("thunderhead", thunderhead, "Thunderhead Rock"),
    ("sulphur", sulphur, "Sulphur Springs"),
    ("ghostfleet", ghostfleet, "Ghost Fleet Cove"),
    ("glowtide", glowtide, "Glowtide Lagoon"),
    ("frostfang", frostfang, "Frostfang Floe"),
    ("monsoon", monsoon, "Monsoon Bazaar"),
    ("jollyroger", jollyroger, "Jolly Roger Fair"),
    ("islarex", islarex, "Isla Rex"),
    ("crabcay", crabcay, "Crab Cay"),
    ("monkeytemple", monkeytemple, "Monkey King's Temple"),
    ("sirenreef", sirenreef, "Siren's Reef"),
    ("typhoon", typhoon, "Typhoon Stilts"),
    ("starfall", starfall, "Starfall Key"),
    ("shoals", shoals, "Waterspout Shoals"),
    ("slip", slip, "Shipwright's Slip"),
] + solo.more("plunder_bay", __name__)     # ... and the maps that bring files of their own


def build() -> Dict[str, Any]:
    return build_world("Plunder Bay", "treasure_haul", AREAS)
