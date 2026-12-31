"""Sky Sprint -- an obstacle-course race in twenty places in the sky.

Each area is one course (app/game/maps/events/sky_sprint/common.py): a
start deck with a gate for each team, checkpoints (``cp`` marks, in order,
the last one the finish), the line the bots run (``route`` marks), jump
pads, speed strips and power-up spots as marks, and everything that moves
-- belts, sweepers, hammers, lasers, wind, blinking and crumbling tiles --
described in ``extra`` for app/game/worlds/sky_sprint.py and the client.
"""
from __future__ import annotations

from typing import Any, Dict

from ... import solo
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
] + solo.more("sky_sprint", __name__)     # ... and the maps that bring files of their own


def build() -> Dict[str, Any]:
    return build_world("Sky Sprint", "obby_race", AREAS)
