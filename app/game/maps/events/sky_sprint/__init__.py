"""Sky Sprint -- an obstacle-course race in one place after another in the sky.

Each area is one course (app/game/maps/events/sky_sprint/common.py): a
start deck with a gate for each team, checkpoints (``cp`` marks, in order,
the last one the finish), the line the bots run (``route`` marks), jump
pads, speed strips and power-up spots as marks, and everything that moves
-- belts, sweepers, hammers, lasers, wind, blinking and crumbling tiles --
described in ``extra`` for app/game/worlds/sky_sprint.py and the client.

The first twenty courses are listed here.  Every course built since is a
module of its own beside them that nothing here names: its card
(app/models/world_areas/sky_sprint/<course>.py) says what it is called, the
ORDER beside the card puts it in the rotation -- on the web and here alike --
and the obstacles only it has are in app/game/worlds/areas/sky_sprint/
<course>.py (see app/game/worlds/sky_machines.py).
"""
from __future__ import annotations

import importlib
from typing import Any, Dict, List, Tuple

from .....models import world_areas
from ..kit import build_world
from . import (airships, balloons, beanstalk, candy, clockwork, dragonroost, foundry, gamenight, honeycomb,
               icepalace, jade, moonbase, musicbox, neon, pinball, snowball, spookspire, suntemple, timberfalls,
               weatherworks)

AREAS = [
    ("foundry", foundry, "The Foundry"),
    ("candy", candy, "Candy Clouds"),
    ("neon", neon, "Neon Grid"),
    ("jade", jade, "Jade Temple"),
    ("pinball", pinball, "Pinball Palace"),
    ("clockwork", clockwork, "Clockwork Tower"),
    ("balloons", balloons, "Balloon Fiesta"),
    ("moonbase", moonbase, "Luna-7"),
    ("suntemple", suntemple, "Sun Temple"),
    ("dragonroost", dragonroost, "Dragon's Roost"),
    ("timberfalls", timberfalls, "Timber Falls"),
    ("snowball", snowball, "Snowball Summit"),
    # the newest (the courses of the newest kit: app/game/worlds/sky_obstacles.py)
    ("airships", airships, "Airship Armada"),
    ("musicbox", musicbox, "Music Box Symphony"),
    ("spookspire", spookspire, "Spook Spire"),
    ("icepalace", icepalace, "Aurora Ice Palace"),
    ("honeycomb", honeycomb, "Honeycomb Meadow"),
    ("gamenight", gamenight, "Game Night"),
    ("beanstalk", beanstalk, "The Giant's Beanstalk"),
    ("weatherworks", weatherworks, "The Weatherworks"),
]


def newer() -> List[Tuple[str, Any, str]]:
    """The courses built since, as AREAS lists the others.  Each module is
    found by its name, and only now that the map is being built, so one that
    is half written is nobody's trouble but its own."""
    return [(area_id, importlib.import_module("%s.%s" % (__name__, area_id)), name)
            for area_id, name in world_areas.names("sky_sprint")]


def build() -> Dict[str, Any]:
    return build_world("Sky Sprint", "obby_race", AREAS + newer())
