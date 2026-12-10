"""A placeholder for a map of the rotation that is still being built.

A new map is registered (areas.ORDER, the world page's list, its script)
before it is drawn, so that several can be built side by side; until its
module is written it stands in as this -- a small, fair, valid map: the
relay hall in the middle, a flag at each end, two outposts a side.  Nothing
in the finished rotation uses it.
"""
from __future__ import annotations

from . import kit
from .kit import halves, rect, room_walls

HALF = (150.0, 90.0)
SKY = {"top": "#6fa8dc", "horizon": "#cfe3f5", "sun": [0.4, 0.72, 0.35],
       "clouds": 0.55, "tint": "#ffffff"}
AMBIENT = "#8f9fb5"
GROUND = "#4b974b"
FOG = 700.0


def build(b: kit.RelayArea) -> None:
    b.relay("the relay", 30.0)
    b.intro = ["A map still being built."]
    b.extra.update({"accent": "#ffd27a"})
    kit.ground(b, GROUND)
    hx, hz, m = HALF[0], HALF[1], b.margin
    room_walls(b, rect(-hx - m, hx + m, -hz - m, hz + m), m, 0.0, 20.0, "#6a6e72")
    for h in halves(b):
        kit.muster_room(h, 10.0, 40.0, -14.0, 14.0, 0.0, kit.CONCRETE, kit.CONCRETE_DARK)
        top = kit.pedestal(b, h.x(120.0), 0.0, 0.0, h.colour, h.neon)
        b.flag(h.team, h.x(120.0), top, 0.0)
        kit.outpost_room(h, 70.0, 100.0, 40.0, 70.0, 0.0, kit.CONCRETE, kit.CONCRETE_DARK)
        kit.outpost_room(h, 70.0, 100.0, -70.0, -40.0, 0.0, kit.CONCRETE, kit.CONCRETE_DARK)
