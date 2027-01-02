"""What the rules know about Prize Studio 5: where everybody starts, where the
bots hide and look, which rooms the Wheel can light, and the postcards.
"""
from __future__ import annotations

import math

from ..kit import ArenaArea, rect
from .gameshow_plan import (
    CANTEEN, CITY, COMPUTER, CONTROL, COSTUMES, D1, F, FOYER, GREEN, HALL, KITCHEN, MAKEUP, NOBODY, NOISE, ORANGE, PLAZA, PLAZA_Y, PUPPETS,
    REHEARSAL, STAGE, STAR, SUNDECK, TWINS, UB, WALK, WAREHOUSE, WEATHER)
from .gameshow_sets import CASTLE, JUNGLE, MOON
from .grounds import Spots, room

# (level, x, z): where the bots hide, a room at a time -- always beside real props
HIDES = [
    # Stage One, the stage, the stores under the seats
    (F, -33.0, -7.0), (F, 40.0, -8.0), (F, 49.0, 6.0), (STAGE, -51.0, -24.0), (STAGE, -25.4, -25.0), (STAGE, 25.0, -26.0), (STAGE, 31.8, -43.0), (STAGE, 39.4, -43.0),
    (STAGE, 46.6, -46.0), (F, 26.0, 46.0), (F, -26.0, 46.0),
    # the ground floor
    (F, -46.0, 69.0), (F, 46.0, 69.0), (F, -25.0, 63.0), (F, 50.0, 57.4), (F, -86.0, -45.4), (F, -83.0, -5.0), (F, -62.4, -2.0), (F, -87.0, 34.0), (F, -61.0, 47.4), (F, -85.4, 8.4),
    (F, -62.0, 7.4), (F, -86.4, 79.4), (F, -60.0, 74.0), (F, -66.0, 80.0), (F, -68.0, 61.0), (F, 58.6, 17.0), (F, 63.8, 44.6), (F, 70.6, 8.0), (F, 111.0, 7.0), (F, 107.6, -32.6),
    (F, 92.4, -9.4), (F, 131.4, -28.4), (F, 146.0, 6.4), (F, 125.6, 5.0), (F, 102.6, 18.0), (F, 131.0, 19.0), (F, 131.0, 50.0), (F, 70.6, 51.0), (F, 146.4, 34.0), (F, 70.6, 78.0),
    (F + 1.2, 101.0, 69.6), (F + 1.2, 91.0, 73.6), (F, 104.6, 59.4), (F, 114.6, 66.4), (F, 137.0, 62.6), (F, 146.0, 78.4), (F, 121.0, 78.0),
    # the warehouse, the dock and its three sets
    (F, 60.4, -118.0), (F, 73.0, -127.6), (F, 86.0, -127.0), (F, 104.0, -92.0), (F, 117.0, -128.0), (F, 131.0, -127.0), (F, 145.6, -118.0), (F, 60.6, -44.4), (F, 129.4, -48.6),
    (F, 96.4, -56.0), (F, 141.0, -70.0), (F, -86.4, -58.0), (F, -40.0, -70.0), (F, 9.0, -68.0), (F, 50.0, -71.0), (F, -58.0, -127.4), (F, -20.0, -127.2), (F, 26.0, -127.2),
    (F + 0.3, -86.4, -82.0), (F + 0.3, -51.4, -87.4), (5.4, -53.0, -119.0), (F + 0.3, -62.0, -96.6), (3.0, -35.0, -121.0), (3.0, -1.0, -116.4), (1.7, -4.6, -94.4), (D1, -28.0, -114.6),
    (F, 13.6, -89.0), (F, 34.0, -107.0), (F, 50.4, -86.0), (11.6, 15.0, -111.4), (11.6, 33.0, -110.0),
    # upstairs
    (D1, -51.0, 58.4), (D1, 50.0, 57.8), (D1, -23.6, 69.4), (D1, 23.8, 68.8), (D1 + 1.2, -88.0, 58.6), (D1, -60.4, 60.6), (D1 + 1.2, -66.0, 80.6), (D1, -74.0, 13.8), (D1, -86.4, 8.0),
    (D1, -62.6, 45.0), (D1 + 1.2, -86.4, 41.4), (D1, -86.0, -44.0), (D1, -66.4, -45.4), (D1, -62.6, -2.6), (D1, 92.0, 4.0), (D1 + 2.4, 93.6, -31.4), (D1 + 1.2, 78.0, -30.0), (D1, 60.0, -11.4),
    (D1, 92.4, 50.0), (D1, 92.0, 19.0), (D1, 66.0, 50.4), (D1, 102.0, -31.0), (D1, 113.0, -14.0), (D1, 145.0, -9.0), (D1, 122.0, -30.4), (D1, 112.0, 13.0), (D1, 146.6, 13.0),
    (D1, 113.6, 46.6), (D1, 132.0, 51.0), (D1, 145.0, 36.6), (D1 + 0.1, 60.6, 78.0), (D1 + 0.1, 89.0, 78.0), (D1 + 0.1, 146.0, 78.4), (D1 + 0.1, 110.0, 79.0), (D1, 64.0, -43.0),
    (D1, 92.6, -42.4), (D1, 136.0, -43.0), (D1, -78.0, -59.0), (D1, 26.0, -59.0), (WALK, -52.2, 14.0), (WALK, 52.2, -9.0),
    # the ducts
    (UB, -72.0, -84.0), (UB, -70.0, 20.0), (UB, -46.0, -29.0), (UB, 62.0, -29.0), (UB, 95.0, -50.0), (UB, 95.0, 16.0), (UB, 95.0, 78.0), (UB, 50.0, 65.0), (UB, -50.0, 65.0),
    (UB, -18.0, -43.6), (UB, 17.0, -38.0), (UB, -15.0, 74.6), (UB, 14.4, 57.4), (UB, -38.0, 72.0),
    # outside
    (PLAZA_Y, -23.0, 127.4), (PLAZA_Y, 24.0, 110.4), (PLAZA_Y, 38.0, 130.4), (0.34, -50.0, 96.0), (0.34, 49.0, 95.0), (0.18, 80.4, 95.4), (0.18, 103.0, 101.4), (0.34, -92.0, 128.0),
    (0.18, -143.0, 99.0), (0.18, -150.0, 125.0), (1.6, 113.6, 108.0), (8.0, 141.0, 117.0), (1.6, 154.6, 119.6), (0.3, -98.0, 48.0), (0.24, -126.0, 2.4), (0.3, -98.0, -12.0),
    (1.6, -146.0, 35.6), (0.24, -136.0, -53.0), (0.24, -121.0, -71.0), (0.24, -154.0, -66.0), (8.0, -138.0, -113.0), (0.3, -98.0, -108.0), (0.2, 156.6, -28.0), (0.2, 156.6, 20.0),
    (0.2, 100.0, -136.0), (0.2, -30.0, -136.0),
]

# (level, x, z, what the bots call it)
SEARCHES = [
    (STAGE, 0.0, -28.0, "the stage"), (F, 20.0, -6.0, "the studio floor"), (F, 0.0, 61.4, "the foyer"), (F, -80.0, -24.0, "the kitchen quiz"), (F, -80.0, 28.0, "the weather corner"),
    (F, -72.0, 70.0, "the noise room"), (F, 61.0, 20.0, "the star corridor"), (F, 96.0, -8.0, "the canteen"), (F, 140.0, -4.0, "the servery"), (F, 112.0, 34.0, "the tiny city"),
    (F, 72.0, 70.0, "the computer"), (F, 129.0, 70.0, "the puppet studio"), (F, 76.0, -78.0, "the warehouse"), (F, 131.0, -100.0, "the racks"), (F, 73.0, -100.0, "the prize shelves"),
    (F + 0.3, -62.0, -82.0, "the moon"), (F + 0.4, -18.0, -88.0, "the castle"), (F, 34.0, -112.0, "the jungle cave"), (F, 17.0, -80.0, "the jungle"), (F, -6.0, -127.4, "behind the scenery"),
    (F, 0.0, -66.0, "the Works"), (D1, 0.0, 61.4, "the Golden Toaster"), (D1, -72.0, 64.0, "the Green Room"), (D1, -72.0, 27.0, "the costume store"), (D1, -72.0, -22.0, "the rehearsal room"),
    (D1, 70.0, -14.0, "the control gallery"), (D1, 72.0, 24.0, "make-up"), (D1, 118.0, -20.0, "the goat's dressing room"), (D1, 129.4, 9.0, "the Twins' room"), (D1, 124.0, 41.0, "nobody's room"),
    (D1 + 0.1, 86.0, 66.0, "the sun deck"), (D1, 108.0, -43.4, "the gift gallery"), (WALK, 0.0, 11.0, "the catwalks"), (D1, -30.0, -59.0, "the scenery walkway"),
    (UB, -71.0, -30.0, "the west ducts"), (UB, 0.0, -30.0, "the trap room"), (UB, 95.0, -20.0, "the east ducts"), (UB, 0.0, 65.0, "the old Wheels"),
    (PLAZA_Y, 0.0, 132.0, "the plaza"), (0.34, -12.0, 92.0, "the queue"), (0.18, 80.0, 114.0, "the car park"), (4.8, 126.0, 112.0, "transmitter hill"), (0.34, -104.0, 128.6, "the prize car"),
    (0.3, -130.0, 78.0, "the foam mountain"), (0.3, -100.0, 6.0, "the boot"), (0.3, -128.0, -44.0, "the custard"), (0.24, -132.0, -72.0, "the goats"), (0.2, 156.0, -60.0, "the back alley"),
]


def mark(b: ArenaArea) -> None:
    spots = Spots(b)
    # ---- the hiders, all over the place; the seekers, in the contestants' booth
    for level, x, z in ((F, -46.0, 66.0), (F, 46.0, 66.0), (F, -82.0, -14.0), (F, -84.0, 28.0), (F, -72.0, 70.0), (F, 98.0, -8.0), (F, 126.0, 34.0), (F, 72.0, 66.0), (F, 76.0, -78.0),
                        (F, -60.0, -66.0), (F, 17.0, -80.0), (D1, -72.0, 27.0), (D1, 72.0, 24.0), (D1 + 0.1, 86.0, 66.0), (UB, -71.0, 0.0), (0.34, -104.0, 128.6)):
        spot = spots.find(level, x, z) or (x, level, z)
        b.team_spawn("props", spot[0], spot[1] + 0.6, spot[2], yaw=math.pi)
    for x in (-11.5, -6.9, -2.3, 2.3, 6.9, 11.5):
        for z in (41.0, 47.0):
            b.team_spawn("hunters", x, F + 0.6, z, yaw=math.pi)
    b.mark("pen", 0.0, F + 0.6, 44.0, r=14.0)
    for level, x, z in HIDES:
        spots.mark("hide", level, x, z)
    for level, x, z, name in SEARCHES:
        spots.mark("search", level, x, z, name=name)
        b.landmark(x, z, name)
    # ---- the rooms the Wheel can light for its musical chairs
    for name, area, lo, hi, stop in (
            ("the stage", rect(-55.0, 55.0, -49.0, -18.0), 3.0, 7.0, (0.0, STAGE, -28.0)), ("the kitchen quiz", KITCHEN, 0.0, 4.0, (-80.0, F, -24.0)),
            ("the weather corner", WEATHER, 0.0, 4.0, (-80.0, F, 28.0)), ("the noise room", NOISE, 0.0, 7.0, (-72.0, F, 70.0)), ("the foyer", FOYER, 0.0, 5.0, (-20.0, F, 70.0)),
            ("the canteen", CANTEEN, 0.0, 5.0, (96.0, F, -8.0)), ("the tiny city", CITY, 0.0, 4.0, (112.0, F, 34.0)), ("the computer", COMPUTER, 0.0, 5.0, (72.0, F, 70.0)),
            ("the puppet studio", PUPPETS, 0.0, 5.0, (129.0, F, 70.0)), ("the warehouse", WAREHOUSE, 0.0, 6.0, (76.0, F, -78.0)), ("the moon", MOON, 0.0, 6.0, (-62.0, F + 0.3, -82.0)),
            ("the castle", CASTLE, 0.0, 6.0, (-18.0, F + 0.4, -88.0)), ("the jungle", JUNGLE, 0.0, 13.0, (17.0, F, -80.0)), ("the Golden Toaster", FOYER, 15.0, 20.0, (0.0, D1, 61.0)),
            ("the Green Room", GREEN, 15.0, 20.0, (-72.0, D1, 64.0)), ("the costume store", COSTUMES, 15.0, 20.0, (-72.0, D1, 27.0)), ("the rehearsal room", REHEARSAL, 15.0, 21.0, (-72.0, D1, -22.0)),
            ("the control gallery", CONTROL, 15.0, 21.0, (70.0, D1, -14.0)), ("make-up", MAKEUP, 15.0, 20.0, (72.0, D1, 24.0)), ("the goat's dressing room", STAR, 15.0, 21.0, (118.0, D1, -20.0)),
            ("the Twins' room", TWINS, 15.0, 20.0, (129.4, D1, 9.0)), ("nobody's room", NOBODY, 15.0, 20.0, (124.0, D1, 41.0)), ("the sun deck", SUNDECK, 15.0, 20.0, (86.0, D1 + 0.1, 66.0)),
            ("the trap room", rect(-24.0, 24.0, -50.0, -24.0), -14.0, -8.0, (0.0, UB, -30.0)), ("the plaza", PLAZA, -4.0, 1.0, (0.0, PLAZA_Y, 132.0))):
        room(b, name, area, lo, hi, stop)
    # ---- the postcards
    b.camera(0.0, D1 + 5.4, 50.4, 0.0, 17.0, -46.0)
    b.camera(-52.0, 14.0, 137.0, 6.0, 15.0, 84.0)
    b.camera(-28.0, 24.0, -57.0, 20.0, 5.0, -112.0)
    b.camera(69.6, 11.0, 34.0, 140.0, 4.0, 34.0)
    b.camera(-94.0, 26.0, 60.0, -140.0, 3.0, -10.0)
    b.extra.update({"accent": ORANGE, "twist": "wheel", "pen_key": "pen", "round_seconds": 250.0,
                    "wheel": b.at(0.0, 20.8, -45.0)})
    if spots.dropped:
        b.extra["dropped_spots"] = [list(d) for d in spots.dropped]
