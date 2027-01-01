"""The Olympus Storeroom -- where the gods keep the stuff.

A marble self-storage on a cloud, open since Chaos: twelve bays for a hero's
twelve labours, twelve units let to the famous, lightning racked by size on
the roof, a wave held in the air with a ship parked on it, a maze with an
armchair at its heart, a cellar that belongs to somebody else -- and in
Pandora's Aisle one crate that should never have been opened.  Medusa is
loose, and she looks at people.

Layout (north is -z; the cloud everything stands on is 0)::

    z -150 ======== the cloud bank; Atlas kneeling beyond it with the sky on his back ========
           |  THE MUSES' STAGE    |  DIONYSUS'S TERRACE (18)    |  HEPHAESTUS'S       |
           |  (an open theatre:   |  over the wine undercroft   |  REPAIR SHOP        |
           |   tiers 1..12, the   |------- a bridge ------------|  (a forge in a crag |
           |   box at 18)         |  THE HEAP                   |   of basalt, half a |
    z  -46 |======================|   4  the Hall of Labours    |   bronze giant)     |
           |  APHRODITE'S SALON   |  18  the galleries: Athena, |=====================|
           |  (a pink parlour, a  |      the Fates, Ares, Hypnos|  POSEIDON'S WET     |
           |   scallop as big as  |  32  Zeus's Bolt Rack, a    |  ROOM (the wave,    |
           |   a house, a sun     |      temple on the summit   |   the Argo parked   |
    z   36 |   deck at 18)        |=== the double stair ========|   on its back)      |
           |======================|  THE AGORA (4): the gate,   |=====================|
           |  THE LABYRINTH ANNEX |  the horse, the fountain,   |  PANDORA'S AISLE    |
           |  (hedge and stone,   |  the stalls                 |  (racks of jars,    |
    z  106 |   the Minotaur's     |=============================|   the open crate,   |
           |   den)               |  HERMES' SHOES | GOODS IN   |   a gantry office)  |
    z  150 =================================== (the pen) ======================================

Under it all is Hades' Cellar (-17, fourteen high, violet): the Styx and its
punt, the waiting room for eternity, Persephone's garden.  Three ways down:
the pit on the Agora's west side, the stair in the Minotaur's den, the back
stair behind the Hall of Labours.

Ways up the Heap: the double stair on the Agora (4 to 18) and the summit
flight over the gate (18 to 32); the back stair inside (4 to 18); the hoard
in the nave, for climbers; the north stair (18 to 32).  Bridges at 18 join
its terrace walk to the Muses' box, the salon's sun deck, the forge's gantry,
the wave's shoulder and Dionysus's terrace, so the whole ring can be walked
upstairs as well as down on the cloud.

The twist is the gaze (area_rules/prop_panic/olympus.py): Medusa walks a round
of the rooms and every few seconds turns her head and looks; whoever is in the
green fan with nothing in between is stone for a while.  Columns, racks and
shutters are what saves you; three mirror shields hang where Perseus left them.

Columns, arches, pots, statues and clouds are shapes of the place's own
(``ol_...``, static/js/worlds/prop_panic/olympus.js); wherever one is
something to walk into, a plain part nobody sees stands in it (``unseen``).
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..kit import (ArenaArea, Surfaces, carve, flight, letters, plate, rect, room_walls,
                   sign_decal, slab)
from . import catalogue as cat
from . import furniture as fx
from .catalogue import B, C, K, M, R, S, place, stamp
from .grounds import Layer, Spots, flat, rig, room
from .rooms import covering, pen_door

Rect = Tuple[float, float, float, float]

HALF = (176.0, 150.0)
SKY = {"top": "#6cb4fa", "horizon": "#ffe6d2", "sun": [0.36, 0.70, 0.62], "clouds": 0.55,
       "tint": "#fff6ea"}
AMBIENT = "#ffffff"
GROUND = "#dfeafa"
FOG = 1000.0

# ---------------------------------------------------------------- palette
CLOUD = "#fff6ea"
CLOUD_HI = "#fffaf2"
CLOUD_LO = "#c3d8f2"
CLOUD_PINK = "#fbe3ea"
MARBLE = "#fff6e2"
MARBLE_2 = "#f6e9d0"
MARBLE_3 = "#dccfb8"
MARBLE_BLUE = "#d9e5f1"
GOLD = "#f2b92a"
GOLD_DARK = "#c48c1e"
BRONZE = "#d68f3e"
VERDIGRIS = "#4aa89a"
AEGEAN = "#1c72d2"
AEGEAN_DARK = "#134f9c"
AEGEAN_LIGHT = "#74bdf4"
TERRA = "#de6b3a"
TERRA_DARK = "#b34d26"
TERRA_LIGHT = "#f09a66"
GRASS = "#5cbc4c"
GRASS_DARK = "#48a03e"
LEAF = "#3f9c42"
LEAF_DARK = "#2c7a34"
OLIVE = "#93b06a"
OLIVE_DARK = "#7a9a58"
WINE = "#7c2b60"
GRAPE = "#8a45b8"
WOOD = "#9a6538"
WOOD_DARK = "#6a4224"
WOOD_LIGHT = "#c89458"
INK = "#241a1c"
PAPER = "#fbf4e2"
RED = "#d8382c"
ROSE = "#f58fb6"
ROSE_LIGHT = "#fbc7d8"
ROSE_DARK = "#d9588c"
CREAM = "#fbeed6"
SEA = "#17a3b8"
SEA_DARK = "#0d6f9a"
SEA_DEEP = "#0b4f86"
FOAM = "#f2fcff"
SAND = "#f0dca6"
BASALT = "#72677f"
BASALT_DARK = "#574d64"
BASALT_LIGHT = "#968aa2"
EMBER = "#ff7a1e"
FLAME = "#ffd24a"
NIGHT = "#40357e"
NIGHT_DARK = "#2c2460"
NIGHT_LIGHT = "#6152b0"
VIOLET = "#b27aff"
SOUL = "#66ffd0"
GAZE = "#5dff6a"
STONE = "#f4dcb4"
STONE_DARK = "#dcb888"
IRON = "#4c4f58"
STEEL = "#aab2bd"
LAMP = "#ffe2a8"

# ---------------------------------------------------------------- the plan
F1, F2, F3 = 4.0, 18.0, 32.0            # the Agora and the Hall; the terrace walk; the summit
C1, C2 = 17.0, 31.0                     # their ceilings (the undersides of the floors over them)
HADES, HADES_C = -17.0, -3.0            # the cellar: the cloud over it is three thick
T, P = 1.6, 1.0                         # an outside wall, an inside one
HX, HZ = HALF

HEAP = rect(-60.0, 60.0, -88.0, 36.0)   # its foot: the terrace walk's outer edge
CORE_X = 36.0                           # the Hall's block at 4 (the stoas are outside it)
HALL_N = -68.0                          # the Hall's north wall; the back corridor is behind it
UP = rect(-50.0, 50.0, -70.0, 26.0)     # the upper storey; its roof is the summit
NAVE = 14.0                             # the nave's half width; the bays are beyond
VOID = rect(-14.0, 14.0, -60.0, -2.0)   # where the nave is open to the upper storey's ceiling
CROSS = (-21.4, -10.6)                  # the cross passage between the bays
BAYS = [(19.4, 34.4), (4.4, 19.4), (-10.6, 4.4), (-36.4, -21.4), (-51.4, -36.4), (-66.4, -51.4)]
SLOT = rect(-9.2, 9.2, -2.0, 26.0)      # the summit flight, cut into the upper storey
PORCH = rect(-16.0, 16.0, 36.0, 50.0)   # the landing over the gate
AGORA = rect(-60.0, 60.0, 36.0, 106.0)
HERMES = rect(-50.0, 50.0, 106.0, 146.0)
PIT = rect(-58.0, -50.0, 70.0, 100.0)   # Hades' stair, down from the Agora
POOL = rect(-44.0, -26.0, 76.0, 92.0)   # Narcissus's
DEN_STAIR = rect(-104.0, -82.0, 95.0, 105.0)
HALL_DOWN = rect(4.0, 34.0, -86.4, -78.0)
HALL_UP = rect(-34.4, -16.4, -86.4, -78.0)
VAULT = rect(-58.0, 56.0, -6.0, 62.0)   # the cellar's big room
STYX = rect(-22.0, -4.0, -6.0, 62.0)
WEST_WAY = rect(-76.0, -62.0, 40.0, 106.0)
NORTH_WAY = rect(44.0, 56.0, -88.0, -6.0)

MUSES = rect(-172.0, -78.0, -144.0, -48.0)
SALON = rect(-166.0, -92.0, -34.0, 42.0)
MAZE = rect(-164.0, -80.0, 58.0, 142.0)
FORGE = rect(80.0, 168.0, -142.0, -56.0)
WAVE = rect(80.0, 172.0, -44.0, 44.0)
AISLE = rect(80.0, 166.0, 60.0, 142.0)
TERRACE = rect(-56.0, 56.0, -146.0, -100.0)     # Dionysus's, at 18
STREAM = rect(66.0, 73.0, -128.0, 118.0)        # nectar, down the east side


# ================================================ the things that belong here
def _pot(mesh: str, w: float, h: float, clay: str, dec: str, ears: bool = True, y: float = 0.0) -> List[cat.Part]:
    """A painted pot, with a pair of handles if it has them."""
    parts = [M(mesh, 0.0, y, 0.0, w, h, w, clay, dec=dec, wrap=True)]
    if ears:
        parts.append(M("ol_ears", 0.0, y + h * 0.56, 0.0, w * 0.98, h * 0.38, 0.22, INK))
    return parts


def _bunch(x: float, y: float, z: float, r: float, colours: Sequence[str]) -> List[cat.Part]:
    """A heap of round things: grapes, apples."""
    at = [(0.0, 0.0, 0.0), (-r, 0.0, 0.1), (r, 0.05, -0.05), (0.1, 0.0, r), (-0.1, 0.02, -r), (0.0, r * 0.95, 0.05)]
    return [S(x + dx, y + dy, z + dz, r * 1.7, r * 1.7, r * 1.7, colours[i % len(colours)])
            for i, (dx, dy, dz) in enumerate(at)]


cat.extend("olympus", {
    # ---- the pots
    "runners_amphora": cat.thing("Runners' amphora", (1.8, 3.4, 1.8), 50, _pot("ol_amphora", 1.7, 3.4, TERRA, "ol_pot_red"), tags=["vase"]),
    "black_hydria": cat.thing("Black hydria", (2.0, 2.8, 2.0), 50, _pot("ol_hydria", 1.9, 2.8, "#2a1e20", "ol_pot_black"), tags=["vase"]),
    "sea_krater": cat.thing("Sea krater", (2.2, 2.3, 2.2), 55, _pot("ol_krater", 2.2, 2.3, CREAM, "ol_pot_sea", ears=False), tags=["vase"]),
    "nectar_jug": cat.thing("Jug of nectar", (1.3, 2.2, 1.3), 30, [
        M("ol_hydria", 0.0, 0.0, 0.0, 1.3, 2.1, 1.3, GOLD, m="metal"), M("ol_ears", 0.0, 1.1, 0.0, 1.3, 0.8, 0.16, GOLD_DARK, m="metal"),
        C(0.0, 2.05, 0.0, 0.42, 0.1, 0.42, "#ffd86a", m="neon", ghost=True)], speed=1.1, tags=["small", "table", "metal"]),
    "pandora_jar": cat.thing("Pandora's jar", (2.0, 3.0, 2.0), 60, [
        M("ol_pithos", 0.0, 0.0, 0.0, 2.0, 2.5, 2.0, "#2c7a5a", dec="ol_scale", wrap=True),
        C(0.0, 2.44, 0.0, 1.36, 0.1, 1.36, GAZE, m="neon", ghost=True), C(0.0, 2.54, 0.0, 1.5, 0.22, 1.5, GOLD, m="metal"),
        S(0.0, 2.7, 0.0, 0.34, 0.3, 0.34, GOLD_DARK, m="metal"), B(0.0, 1.0, 0.92, 0.9, 0.62, 0.08, "#ffc81e", dec=sign_decal("DO NOT", "#ffc81e", INK, 1.45))],
        tags=["vase"]),
    "obol_urn": cat.thing("Urn of obols", (1.7, 2.1, 1.7), 45, [
        M("ol_pithos", 0.0, 0.0, 0.0, 1.7, 1.8, 1.7, NIGHT_LIGHT), C(0.0, 1.7, 0.0, 1.1, 0.12, 1.1, GOLD, m="metal"),
        M("doubloon", 0.0, 1.62, 0.1, 0.46, 0.46, 0.1, FLAME, m="metal"), S(-0.24, 1.7, -0.1, 0.4, 0.2, 0.4, FLAME, m="metal"),
        S(0.26, 1.72, -0.12, 0.36, 0.2, 0.36, GOLD, m="metal")], tags=["small"]),
    # ---- music and the stage
    "lyre": cat.thing("Lyre", (2.0, 2.9, 1.0), 40, [
        B(0.0, 0.0, 0.0, 1.7, 0.26, 1.0, WOOD_DARK), M("ol_lyre", 0.0, 0.26, 0.0, 2.0, 2.64, 0.66, GOLD, m="metal"),
        *[B(x, 0.86, 0.2, 0.05, 1.7, 0.05, CREAM) for x in (-0.3, -0.1, 0.1, 0.3)]], speed=1.1, tags=["small"]),
    "harp": cat.thing("Harp", (2.6, 4.4, 0.9), 55, [
        M("ol_harp", 0.0, 0.0, 0.0, 2.6, 4.4, 0.72, GOLD_DARK, m="metal"),
        *[B(-0.62 + k * 0.3, 0.86 + k * 0.42, 0.0, 0.05, 2.9 - k * 0.42, 0.05, FOAM) for k in range(5)]], tags=["tall"]),
    "mask_stand": cat.thing("Comedy and tragedy", (2.2, 3.8, 1.0), 40, [
        B(0.0, 0.0, 0.0, 1.5, 0.22, 1.0, WOOD_DARK), C(0.0, 0.22, 0.0, 0.2, 1.8, 0.2, WOOD),
        B(0.0, 1.9, 0.0, 2.2, 1.9, 0.24, WINE), B(0.0, 1.98, 0.13, 2.04, 1.74, 0.06, WINE, dec="ol_masks")], tags=["tall"]),
    # ---- arms, sports and labours
    "helmet_stand": cat.thing("Helmet on its stand", (1.5, 3.9, 1.9), 55, [
        B(0.0, 0.0, 0.0, 1.3, 0.24, 1.3, WOOD_DARK), C(0.0, 0.24, 0.0, 0.3, 1.7, 0.3, WOOD),
        R(0.0, 1.8, 0.0, 1.3, 1.34, 1.42, BRONZE, m="metal"), B(0.0, 1.84, 0.7, 0.24, 0.8, 0.06, INK), B(0.0, 2.34, 0.7, 0.96, 0.26, 0.07, INK),
        B(0.0, 2.3, 0.75, 0.16, 0.6, 0.06, BRONZE, m="metal"), M("ol_crest", 0.0, 2.5, -0.1, 0.42, 1.4, 1.7, RED)], tags=["metal", "tall"]),
    "shield_stand": cat.thing("Shield on its stand", (2.5, 3.0, 1.0), 60, [
        B(-0.6, 0.0, -0.1, 0.22, 1.5, 0.8, WOOD_DARK), B(0.6, 0.0, -0.1, 0.22, 1.5, 0.8, WOOD_DARK),
        M("disc", 0.0, 0.5, 0.1, 2.5, 2.5, 0.34, GOLD_DARK, m="metal"), M("disc", 0.0, 0.76, 0.24, 1.98, 1.98, 0.3, RED, dec="ol_mos_gorgon")],
        tags=["metal"]),
    "discus_rack": cat.thing("Rack of discuses", (2.8, 2.4, 1.4), 60, [
        B(0.0, 0.0, 0.0, 2.8, 0.24, 1.4, WOOD), B(-1.28, 0.24, 0.0, 0.24, 1.3, 1.2, WOOD_DARK), B(1.28, 0.24, 0.0, 0.24, 1.3, 1.2, WOOD_DARK),
        B(0.0, 1.3, -0.52, 2.3, 0.2, 0.2, WOOD), *[M("disc", 0.0, 0.3 + k * 0.04, -0.34 + k * 0.32, 1.9 - k * 0.1, 1.9 - k * 0.1, 0.18,
                                                     (BRONZE, STEEL, GOLD, TERRA)[k], m="metal") for k in range(4)]], tags=["metal"]),
    "laurel_pot": cat.thing("Potted laurel", (1.9, 3.8, 1.9), 45, [
        M("ol_pithos", 0.0, 0.0, 0.0, 1.5, 1.3, 1.5, AEGEAN, dec="ol_dog_white", wrap=True), C(0.0, 1.2, 0.0, 0.26, 1.2, 0.26, WOOD_DARK),
        S(0.0, 2.0, 0.0, 1.9, 1.8, 1.9, LEAF, dec="ol_hedge", wrap=True), S(-0.6, 2.7, 0.6, 0.26, 0.26, 0.26, RED), S(0.7, 2.6, 0.4, 0.26, 0.26, 0.26, RED)],
        tags=["plant"]),
    "chariot_wheel": cat.thing("Chariot wheel", (3.0, 3.2, 0.9), 60, [
        B(0.0, 0.0, 0.0, 1.6, 0.3, 0.9, WOOD_DARK), M("ol_wheel", 0.0, 0.2, 0.0, 3.0, 3.0, 0.7, GOLD, m="metal"), M("disc", 0.0, 1.4, 0.36, 0.6, 0.6, 0.16, RED)],
        tags=["metal"]),
    "fleece": cat.thing("Golden fleece on a hanger", (2.8, 5.2, 1.2), 70, [
        B(0.0, 0.0, 0.0, 1.8, 0.24, 1.2, WOOD_DARK), C(0.0, 0.24, -0.3, 0.24, 4.6, 0.24, WOOD), B(0.0, 4.5, -0.1, 2.2, 0.2, 0.24, WOOD),
        R(0.0, 0.9, 0.0, 2.6, 3.7, 0.5, "#ffcf3a", dec="ol_fleece", wrap=True), R(-1.12, 0.7, 0.0, 0.5, 0.8, 0.42, "#f2b92a"), R(1.12, 0.7, 0.0, 0.5, 0.8, 0.42, "#f2b92a"),
        R(0.0, 3.9, 0.22, 0.9, 1.0, 0.7, "#ffe08a"), M("ol_horn", -0.72, 4.1, 0.24, 0.7, 0.8, 0.26, CREAM, turn=2), M("ol_horn", 0.72, 4.1, 0.24, 0.7, 0.8, 0.26, CREAM)],
        speed=0.92, tags=["tall"]),
    "trident": cat.thing("Trident on its stand", (1.8, 5.6, 1.1), 50, [
        B(0.0, 0.0, 0.0, 1.5, 0.3, 1.1, SEA_DARK), C(0.0, 0.3, 0.0, 0.26, 4.0, 0.26, SEA, m="metal"), B(0.0, 4.1, 0.0, 1.7, 0.24, 0.28, GOLD, m="metal"),
        *[B(x, 4.3, 0.0, 0.2, 0.84, 0.22, GOLD, m="metal") for x in (-0.74, 0.0, 0.74)], *[K(x, 5.1, 0.0, 0.34, 0.5, 0.34, GOLD, m="metal") for x in (-0.74, 0.0, 0.74)]],
        tags=["metal", "tall"]),
    "bolt_stand": cat.thing("Thunderbolts in an umbrella stand", (1.7, 4.4, 1.4), 45, [
        C(0.0, 0.0, 0.0, 1.3, 1.9, 1.3, AEGEAN, dec="ol_key_white", wrap=True), C(0.0, 1.86, 0.0, 1.4, 0.16, 1.4, GOLD, m="metal"),
        M("bolt", -0.3, 1.4, 0.1, 0.9, 2.8, 0.24, "#ffe14a", m="neon"), M("bolt", 0.36, 1.3, -0.16, 0.8, 2.5, 0.22, "#8ae8ff", m="neon")], tags=["tall"]),
    "anvil": cat.thing("Anvil", (2.6, 2.4, 1.5), 90, [
        C(0.0, 0.0, 0.0, 1.5, 1.1, 1.5, WOOD_DARK), B(0.0, 1.1, 0.0, 1.2, 0.36, 0.9, IRON, m="metal"), B(0.0, 1.46, 0.0, 0.8, 0.3, 0.7, IRON, m="metal"),
        B(0.1, 1.76, 0.0, 1.8, 0.6, 1.0, "#5c606a", m="metal"), B(-1.0, 1.9, 0.0, 0.6, 0.4, 0.6, "#5c606a", m="metal"), B(0.3, 2.36, 0.0, 0.9, 0.04, 0.3, EMBER, m="neon", ghost=True)],
        speed=0.88, tags=["metal"]),
    "hydra_plush": cat.thing("Plush hydra", (2.6, 3.0, 2.4), 60, [
        R(0.0, 0.0, -0.2, 2.0, 1.3, 1.9, "#4ab85a"), R(0.0, 0.14, 0.62, 1.2, 0.9, 0.5, "#c8f07a"),
        *[q for i, (x, h, z) in enumerate(((-0.9, 1.0, 0.1), (-0.42, 1.36, 0.36), (0.04, 0.96, 0.6), (0.48, 1.4, 0.3), (0.94, 0.96, 0.08)))
          for q in (R(x, 1.0, z - 0.1, 0.36, h, 0.36, "#4ab85a"), R(x, 0.96 + h, z, 0.52, 0.5, 0.76, "#6cd46a"), B(x, 1.24 + h, z + 0.37, 0.34, 0.12, 0.06, INK))]],
        tags=["plush"]),
    # ---- marble and gold
    "column_stump": cat.thing("Column stump", (2.4, 2.8, 2.4), 85, [
        B(0.0, 0.0, 0.0, 2.4, 0.4, 2.4, MARBLE_2), M("ol_base", 0.0, 0.4, 0.0, 2.2, 0.5, 2.2, MARBLE), M("ol_shaft", 0.0, 0.8, 0.0, 1.9, 1.5, 1.9, MARBLE),
        B(-0.3, 2.2, 0.1, 0.9, 0.44, 1.1, MARBLE), B(0.4, 2.2, -0.2, 0.6, 0.24, 0.9, MARBLE)], speed=0.9, tags=["statue"]),
    "poet_bust": cat.thing("Bust of a poet", (1.7, 4.2, 1.7), 60, [
        B(0.0, 0.0, 0.0, 1.5, 0.3, 1.5, MARBLE_2), B(0.0, 0.3, 0.0, 1.1, 1.5, 1.1, MARBLE_BLUE, dec="ol_marble", wrap=True), B(0.0, 1.8, 0.0, 1.4, 0.24, 1.4, MARBLE_2),
        M("ol_bust", 0.0, 2.04, 0.0, 1.6, 2.16, 1.2, MARBLE)], tags=["statue", "tall"]),
    "owl_statue": cat.thing("Athena's owl", (1.5, 2.8, 1.5), 45, [
        B(0.0, 0.0, 0.0, 1.4, 0.4, 1.4, MARBLE_2), R(0.0, 0.4, 0.0, 1.2, 1.4, 1.1, GOLD, m="metal"), R(0.0, 1.66, 0.04, 1.3, 1.0, 1.14, GOLD, m="metal"),
        B(-0.44, 2.6, 0.1, 0.3, 0.2, 0.3, GOLD_DARK, m="metal"), B(0.44, 2.6, 0.1, 0.3, 0.2, 0.3, GOLD_DARK, m="metal"),
        M("disc", -0.31, 1.94, 0.6, 0.52, 0.52, 0.1, MARBLE), M("disc", 0.31, 1.94, 0.6, 0.52, 0.52, 0.1, MARBLE), B(-0.31, 2.1, 0.66, 0.18, 0.18, 0.06, INK), B(0.31, 2.1, 0.66, 0.18, 0.18, 0.06, INK),
        B(0.0, 1.8, 0.64, 0.16, 0.26, 0.14, TERRA), B(-0.62, 0.6, 0.0, 0.16, 1.1, 0.9, GOLD_DARK, m="metal"), B(0.62, 0.6, 0.0, 0.16, 1.1, 0.9, GOLD_DARK, m="metal")],
        tags=["statue", "metal"]),
    "sphinx_cub": cat.thing("Sphinx cub", (1.7, 2.9, 3.0), 65, [
        B(0.0, 0.0, 0.0, 1.7, 0.36, 3.0, STONE_DARK), B(0.0, 0.36, -0.2, 1.3, 1.0, 2.2, STONE), B(-0.4, 0.36, 1.1, 0.4, 0.36, 0.7, STONE), B(0.4, 0.36, 1.1, 0.4, 0.36, 0.7, STONE),
        B(0.0, 1.2, 0.56, 1.0, 0.7, 0.8, STONE), R(0.0, 1.8, 0.6, 1.1, 1.0, 1.0, STONE), B(0.0, 1.7, 0.44, 1.4, 0.9, 0.5, AEGEAN), B(0.0, 2.68, 0.6, 1.16, 0.16, 1.04, GOLD),
        B(-0.76, 1.1, -0.4, 0.16, 1.0, 1.3, GOLD), B(0.76, 1.1, -0.4, 0.16, 1.0, 1.3, GOLD), B(0.0, 2.02, 1.09, 0.5, 0.1, 0.06, INK)], tags=["statue"]),
    "throne": cat.thing("A spare throne", (2.8, 5.0, 2.6), 100, [
        B(0.0, 0.0, 0.0, 2.8, 0.4, 2.6, GOLD_DARK, m="metal"), B(0.0, 0.4, 0.1, 2.2, 1.0, 2.0, MARBLE), R(0.0, 1.4, 0.2, 2.0, 0.4, 1.8, WINE),
        B(0.0, 1.4, -0.95, 2.4, 2.8, 0.4, GOLD, m="metal"), R(0.0, 1.8, -0.7, 1.8, 2.0, 0.26, WINE), B(-1.15, 1.4, 0.1, 0.36, 1.1, 1.9, GOLD, m="metal"), B(1.15, 1.4, 0.1, 0.36, 1.1, 1.9, GOLD, m="metal"),
        M("ol_acro", 0.0, 4.1, -0.95, 1.5, 0.9, 0.3, GOLD, m="metal"), S(-1.1, 4.1, -0.95, 0.4, 0.4, 0.4, FLAME, m="metal"), S(1.1, 4.1, -0.95, 0.4, 0.4, 0.4, FLAME, m="metal")],
        speed=0.86, tags=["sit"]),
    "sundial": cat.thing("Sundial", (2.0, 2.6, 2.0), 60, [
        B(0.0, 0.0, 0.0, 1.6, 0.36, 1.6, MARBLE_2), M("ol_shaft", 0.0, 0.3, 0.0, 1.0, 1.4, 1.0, MARBLE), C(0.0, 1.66, 0.0, 2.0, 0.24, 2.0, MARBLE_BLUE),
        C(0.0, 1.9, 0.0, 1.6, 0.05, 1.6, GOLD, m="metal"), M("wedge", 0.0, 1.94, 0.0, 0.12, 0.66, 1.1, VERDIGRIS), *[B(x, 1.94, z, 0.16, 0.04, 0.16, INK) for x, z in ((0.0, 0.66), (0.6, 0.2), (-0.6, 0.2))]],
        tags=["garden"]),
    "marble_foot": cat.thing("Foot of a colossus", (1.9, 2.8, 3.4), 85, [
        B(0.0, 0.0, 0.0, 1.9, 0.3, 3.4, MARBLE_BLUE), M("ol_foot", 0.0, 0.3, 0.0, 1.6, 2.5, 3.1, MARBLE)], speed=0.9, tags=["statue"]),
    "brazier": cat.thing("Tripod brazier", (2.0, 3.6, 2.0), 55, [
        B(-0.66, 0.0, 0.5, 0.2, 2.0, 0.2, BRONZE, m="metal"), B(0.66, 0.0, 0.5, 0.2, 2.0, 0.2, BRONZE, m="metal"), B(0.0, 0.0, -0.7, 0.2, 2.0, 0.2, BRONZE, m="metal"),
        C(0.0, 0.7, 0.0, 1.3, 0.12, 1.3, GOLD_DARK, m="metal"), M("bowl", 0.0, 1.6, 0.0, 2.0, 0.8, 2.0, GOLD, m="metal"), C(0.0, 2.24, 0.0, 1.6, 0.1, 1.6, "#5a2a14"),
        M("flame", 0.0, 2.3, 0.0, 1.0, 1.3, 0.5, EMBER, m="neon", ghost=True), M("flame", 0.1, 2.3, 0.1, 0.6, 0.9, 0.5, FLAME, m="neon", ghost=True)], tags=["metal"]),
    # ---- the shops
    "sandal_box": cat.thing("Box of winged sandals", (2.4, 1.9, 1.7), 35, [
        B(0.0, 0.0, 0.0, 2.0, 0.8, 1.6, AEGEAN_LIGHT), B(0.0, 0.8, -0.72, 2.1, 0.9, 0.16, AEGEAN, dec="ol_dog_white"), B(0.0, 0.8, 0.1, 1.7, 0.08, 1.2, FOAM),
        R(-0.42, 0.84, 0.16, 0.44, 0.26, 1.0, GOLD), R(0.42, 0.84, 0.16, 0.44, 0.26, 1.0, GOLD), M("wing", -0.8, 0.96, 0.0, 0.8, 0.6, 0.14, MARBLE, turn=2), M("wing", 0.8, 0.96, 0.0, 0.8, 0.6, 0.14, MARBLE)],
        speed=1.15, tags=["small"]),
    "left_sandal": cat.thing("The other sandal", (1.4, 1.5, 3.0), 30, [
        R(0.0, 0.0, 0.0, 1.3, 0.3, 3.0, WOOD), R(0.0, 0.28, 0.0, 1.16, 0.12, 2.8, "#e8b87a"), M("ol_archring", 0.0, 0.3, 0.6, 1.3, 0.8, 0.4, RED), M("ol_archring", 0.0, 0.3, -0.3, 1.3, 1.0, 0.36, RED),
        B(0.0, 0.3, -1.3, 1.1, 1.1, 0.2, RED), M("doubloon", 0.0, 1.0, 0.66, 0.4, 0.4, 0.1, GOLD, m="metal")], speed=1.1, tags=["small", "floor"]),
    "wax_wings": cat.thing("Wax wings, second-hand", (3.4, 4.2, 1.1), 50, [
        B(0.0, 0.0, 0.0, 1.4, 0.24, 1.1, WOOD_DARK), C(0.0, 0.24, 0.0, 0.24, 3.0, 0.24, WOOD), M("wing", -0.95, 1.5, 0.0, 1.5, 2.6, 0.3, FOAM, dec="ol_feathers", turn=2),
        M("wing", 0.95, 1.5, 0.0, 1.5, 2.6, 0.3, FOAM, dec="ol_feathers"), B(0.0, 2.2, 0.16, 0.9, 1.0, 0.2, WOOD), B(0.0, 2.6, 0.2, 0.7, 0.16, 0.24, GOLD, m="metal"), C(-0.4, 0.24, 0.3, 0.3, 0.6, 0.3, CREAM)],
        speed=1.15, tags=["tall"]),
    "shell_mirror": cat.thing("Shell mirror", (2.6, 3.8, 1.0), 40, [
        B(0.0, 0.0, 0.0, 1.5, 0.24, 1.0, ROSE_DARK), C(0.0, 0.24, 0.0, 0.26, 1.2, 0.26, GOLD, m="metal"), M("ol_scallop", 0.0, 1.3, -0.1, 2.6, 2.4, 0.6, ROSE),
        M("disc", 0.0, 1.9, 0.26, 1.4, 1.4, 0.16, GOLD, m="metal"), M("disc", 0.0, 2.02, 0.32, 1.16, 1.16, 0.16, "#dff2ff", m="glass")], tags=["small"]),
    "golden_apples": cat.thing("Golden apples", (2.0, 2.0, 2.0), 35, [
        C(0.0, 0.0, 0.0, 1.8, 0.9, 1.8, WOOD_LIGHT, dec="wicker", wrap=True), *_bunch(0.0, 0.8, 0.0, 0.44, [GOLD, FLAME]), B(0.3, 1.5, 0.2, 0.3, 0.06, 0.2, LEAF)], tags=["small", "table"]),
    "grapes_bowl": cat.thing("Bowl of grapes", (2.0, 1.9, 2.0), 30, [
        M("ol_kylix", 0.0, 0.0, 0.0, 2.0, 1.1, 2.0, INK), *_bunch(0.0, 0.7, 0.0, 0.4, [GRAPE, "#6a2a96", "#a86ad8"]), B(0.2, 1.5, 0.1, 0.5, 0.06, 0.4, LEAF)], tags=["small", "table"]),
    "cornucopia": cat.thing("Horn of plenty", (2.4, 2.0, 3.0), 45, [
        M("ol_plenty", 0.0, 0.0, -0.3, 1.9, 1.9, 2.4, "#c8924a", dec="wicker", wrap=True), S(-0.5, 0.0, 1.0, 0.8, 0.8, 0.8, RED), S(0.4, 0.0, 1.06, 0.8, 0.8, 0.8, GOLD), S(0.0, 0.5, 0.96, 0.7, 0.7, 0.7, GRAPE),
        S(0.8, 0.0, 0.7, 0.7, 0.7, 0.7, LEAF)], tags=["small"]),
    "quiver": cat.thing("Quiver of arrows", (1.4, 3.6, 1.2), 35, [
        C(0.0, 0.0, 0.0, 1.0, 2.0, 1.0, ROSE_DARK, dec="ol_key_gold", wrap=True), C(0.0, 1.96, 0.0, 1.1, 0.16, 1.1, GOLD, m="metal"), *[B(x, 1.9, z, 0.1, 1.3, 0.1, WOOD_LIGHT) for x, z in ((-0.24, 0.1), (0.1, -0.2), (0.28, 0.16))],
        M("heart", -0.24, 2.9, 0.1, 0.6, 0.6, 0.16, RED), M("heart", 0.1, 3.0, -0.2, 0.56, 0.56, 0.16, ROSE), M("heart", 0.32, 2.8, 0.2, 0.56, 0.56, 0.16, RED)], speed=1.1, tags=["small"]),
    "thread_ball": cat.thing("Ariadne's thread", (1.8, 1.8, 1.8), 35, [
        S(0.0, 0.0, 0.0, 1.8, 1.8, 1.8, RED), M("torus", 0.0, 0.76, 0.0, 1.8, 0.3, 1.8, "#ff6a5a", ghost=True), B(0.6, 0.0, 0.6, 0.5, 0.12, 0.12, "#ff6a5a")], speed=1.1, tags=["small"]),
    "life_spool": cat.thing("Spool of somebody's life", (1.6, 2.6, 1.6), 40, [
        C(0.0, 0.0, 0.0, 1.6, 0.3, 1.6, WOOD_DARK), C(0.0, 0.3, 0.0, 1.2, 1.9, 1.2, "#8ae8ff"), C(0.0, 2.2, 0.0, 1.6, 0.3, 1.6, WOOD_DARK), C(0.0, 0.9, 0.0, 1.28, 0.2, 1.28, FOAM), C(0.0, 1.5, 0.0, 1.28, 0.2, 1.28, FOAM),
        C(0.0, 2.5, 0.0, 0.4, 0.1, 0.4, GOLD)], tags=["small"]),
    "scroll_basket": cat.thing("Basket of scrolls", (1.8, 3.2, 1.8), 40, [
        C(0.0, 0.0, 0.0, 1.7, 1.5, 1.7, WOOD_LIGHT, dec="wicker", wrap=True), *[C(x, 0.4, z, 0.42, h, 0.42, PAPER) for x, z, h in ((-0.4, 0.2, 2.3), (0.3, -0.3, 2.7), (0.36, 0.38, 2.0), (-0.2, -0.42, 2.1))],
        *[C(x, y, z, 0.5, 0.2, 0.5, c) for x, z, y, c in ((-0.4, 0.2, 2.0, RED), (0.3, -0.3, 2.3, AEGEAN), (0.36, 0.38, 1.8, GOLD))]], tags=["small"]),
    "mystery_crate": cat.thing("Crate, contents mythical", (2.4, 2.4, 2.4), 70, [
        B(0.0, 0.0, 0.0, 2.3, 2.3, 2.3, WOOD_LIGHT, dec="ol_crate_eye", wrap=True), *[B(x, 0.0, z, 0.3, 2.4, 0.3, WOOD) for x in (-1.05, 1.05) for z in (-1.05, 1.05)]], tags=["box"]),
    "thunder_crate": cat.thing("Crate of thunder", (2.8, 2.0, 2.0), 70, [
        B(0.0, 0.0, 0.0, 2.7, 1.8, 1.9, "#d8b070", dec="ol_crate_bolt", wrap=True), B(0.0, 1.8, 0.0, 2.8, 0.2, 2.0, WOOD), B(0.0, 1.66, 0.0, 2.76, 0.1, 1.96, "#ffe14a", m="neon", ghost=True)], tags=["box"]),
    "toy_horse": cat.thing("Horse, wooden, small", (1.5, 3.4, 3.2), 60, [
        B(0.0, 0.0, 0.0, 1.5, 0.3, 2.8, WOOD_DARK), *[M("disc", x, 0.0, z, 0.7, 0.7, 0.2, RED, turn=1) for x in (-0.64, 0.64) for z in (-0.9, 0.9)], *[B(x, 0.3, z, 0.36, 1.1, 0.36, WOOD) for x in (-0.4, 0.4) for z in (-0.8, 0.8)],
        B(0.0, 1.3, 0.0, 1.2, 1.0, 2.2, WOOD_LIGHT, dec="ol_wood", wrap=True), B(0.0, 1.9, 1.0, 0.7, 1.3, 0.7, WOOD_LIGHT), B(0.0, 2.7, 1.2, 0.6, 0.6, 0.8, WOOD_LIGHT), B(0.0, 2.2, 0.62, 0.3, 1.2, 0.2, RED), B(0.0, 1.5, -1.3, 0.3, 0.8, 0.3, RED)], tags=["plush"]),
    # ---- downstairs, and the sea's
    "dog_bowl": cat.thing("Cerberus's bowl", (2.2, 1.0, 2.2), 30, [
        C(0.0, 0.0, 0.0, 2.2, 0.8, 2.2, RED), C(0.0, 0.76, 0.0, 1.8, 0.1, 1.8, "#6a4224"), B(0.0, 0.2, 1.02, 1.2, 0.44, 0.1, MARBLE, dec=sign_decal("CERB", "#fcf8ee", INK, 2.7)), B(-0.3, 0.74, 0.0, 0.9, 0.22, 0.24, CREAM), B(-0.7, 0.72, 0.0, 0.28, 0.28, 0.44, CREAM)],
        speed=1.1, tags=["small", "floor"]),
    "sleepy_sheep": cat.thing("Sheep number forty", (1.7, 2.2, 2.6), 55, [
        *[B(x, 0.0, z, 0.3, 0.7, 0.3, INK) for x in (-0.4, 0.4) for z in (-0.6, 0.6)], R(0.0, 0.5, -0.1, 1.7, 1.4, 2.1, FOAM, dec="fa_wool", wrap=True), R(0.0, 1.2, 0.94, 0.8, 0.8, 0.7, INK), R(0.0, 1.8, 0.8, 0.8, 0.4, 0.5, FOAM),
        B(0.0, 0.9, 0.98, 0.7, 0.3, 0.6, "#b27aff")], tags=["plush"]),
    "poppy_pot": cat.thing("Pot of poppies", (1.8, 2.9, 1.8), 30, [
        M("ol_pithos", 0.0, 0.0, 0.0, 1.4, 1.2, 1.4, NIGHT_LIGHT), *[C(x, 1.0, z, 0.1, h, 0.1, LEAF_DARK) for x, z, h in ((-0.4, 0.2, 1.1), (0.4, 0.1, 1.4), (0.0, -0.4, 1.2))],
        *[M("petalcup", x, y, z, 0.8, 0.56, 0.8, RED) for x, z, y in ((-0.44, 0.2, 2.0), (0.42, 0.1, 2.3), (0.0, -0.44, 2.1))]], tags=["plant", "small"]),
    "triton_conch": cat.thing("Triton's conch", (2.4, 2.0, 1.8), 45, [
        B(0.0, 0.0, 0.0, 1.8, 0.3, 1.4, SEA_DARK), M("ol_conch", 0.0, 0.26, 0.0, 2.4, 1.74, 1.7, "#ffb48a")], tags=["small"]),
    "coral": cat.thing("Potted coral", (2.2, 3.0, 1.6), 40, [
        C(0.0, 0.0, 0.0, 1.4, 0.7, 1.4, SAND), M("ol_antler", 0.0, 0.6, 0.0, 2.2, 2.4, 0.9, "#ff6a6a"), M("ol_antler", 0.0, 0.6, 0.3, 1.4, 1.7, 0.8, "#ff9a7a")], tags=["plant"]),
})


# ==================================================== how everything is built
FACING = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


def bx(b, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, c: str, **kw: Any) -> Dict[str, Any]:
    """A box from corner to corner."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y1 - y0, z1 - z0], c, **kw)


def wrap(b, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, c: str, dec: str, **kw: Any) -> Dict[str, Any]:
    """A box with a print on every side of it."""
    part = bx(b, x0, x1, y0, y1, z0, z1, c, decal=dec, **kw)
    part["dw"] = 1
    return part


def unseen(b, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> None:
    """Something to walk into that nobody sees: it stands inside a shape the
    engine takes no notice of (a column, a statue, a cloud)."""
    bx(b, x0, x1, y0, y1, z0, z1, MARBLE, alpha=0.0)


def shape(b, kind: str, x: float, y0: float, z: float, w: float, h: float, d: float, c: str, yaw: float = 0.0,
          dec: str = "", wrapped: bool = False, m: str = "", solid: float = 0.0, alpha: float = 1.0) -> Dict[str, Any]:
    """One of the place's own shapes standing on ``y0``.  ``solid`` puts an
    unseen block in it, that much of its width."""
    part = b.add(kind, [x, y0 + h / 2.0, z], [w, h, d], c, r=[0.0, yaw, 0.0], collide=False, decal=dec, material=m, alpha=alpha)
    if wrapped:
        part["dw"] = 1
    if solid:
        quarter = int(round(yaw / (math.pi / 2.0))) % 2
        hw, hd = (d if quarter else w) * solid / 2.0, (w if quarter else d) * solid / 2.0
        unseen(b, x - hw, x + hw, y0, y0 + h, z - hd, z + hd)
    return part


def column(b, x: float, z: float, y0: float, y1: float, w: float = 2.6, shaft: str = MARBLE, trim: str = GOLD,
           ionic: bool = False, yaw: float = 0.0) -> None:
    """A fluted column between two floors: plinth, base, shaft, capital."""
    cap = w * (0.62 if ionic else 0.42)
    b.box([x, y0 + 0.2, z], [w * 1.4, 0.4, w * 1.4], MARBLE_2)
    shape(b, "ol_base", x, y0 + 0.4, z, w * 1.3, w * 0.3, w * 1.3, trim)
    top = y1 - 0.4
    shape(b, "ol_shaft", x, y0 + 0.4 + w * 0.26, z, w, top - cap - (y0 + 0.4 + w * 0.26) + 0.1, w, shaft)
    if ionic:
        shape(b, "ol_ionic", x, top - cap, z, w * 1.5, cap, w * 1.3, trim, yaw=yaw)
    else:
        shape(b, "ol_doric", x, top - cap, z, w * 1.24, cap, w * 1.24, trim)
    b.box([x, y1 - 0.2, z], [w * 1.42, 0.4, w * 1.42], MARBLE_2, collide=False)
    k = w * 0.42
    unseen(b, x - k, x + k, y0 + 0.4, y1 - 0.4, z - k, z + k)


def frieze(b, facing: str, at: float, lo: float, hi: float, y0: float, y1: float, dec: str, colour: str = MARBLE,
           depth: float = 0.14, solid: bool = False) -> None:
    """A painted band on the face at ``at`` that looks ``facing``: as many
    prints side by side as it takes, each four times as long as it is high."""
    h = y1 - y0
    n = max(1, int(round((hi - lo) / ((4.0 if h > 1.7 else 6.0) * h))))
    step = (hi - lo) / n
    ox, oz = OUT[facing]
    for k in range(n):
        u = lo + step * (k + 0.5)
        x, z = (u, at + oz * depth / 2.0) if facing[0] == "z" else (at + ox * depth / 2.0, u)
        b.box([x, (y0 + y1) / 2.0, z], [step, h, depth], colour, r=[0.0, FACING[facing], 0.0], decal=dec, collide=solid)


def board(b, facing: str, at: float, u: float, y0: float, w: float, h: float, text: str = "", back: str = MARBLE, ink: str = INK,
          dec: str = "", depth: float = 0.3, frame: str = "", solid: bool = True) -> None:
    """A sign on the face at ``at`` (its foot at ``y0``), framed if asked."""
    ox, oz = OUT[facing]

    def put(ww: float, hh: float, y: float, d0: float, d1: float, c: str, decal: str) -> None:
        mid = (d0 + d1) / 2.0
        x, z = (u, at + oz * mid) if facing[0] == "z" else (at + ox * mid, u)
        b.box([x, y, z], [ww, hh, d1 - d0], c, r=[0.0, FACING[facing], 0.0], decal=decal, collide=solid)
    if frame:
        put(w + 0.6, h + 0.6, y0 + h / 2.0, 0.0, depth * 0.7, frame, "")
    put(w, h, y0 + h / 2.0, depth * 0.7 if frame else 0.0, depth, back, dec or sign_decal(text, back, ink, w / h))


def balustrade(b, axis: str, at: float, lo: float, hi: float, y: float, colour: str = MARBLE, first: bool = True, last: bool = True,
               ball: str = GOLD, every: float = 15.0) -> None:
    """A run of balusters between posts with a ball on each: ``axis`` is the
    way it runs.  What stops a body is one unseen rail."""
    length = hi - lo
    if length < 1.0:
        return
    bays = max(1, int(round(length / every)))
    for k in range(bays + 1):
        if (k == 0 and not first) or (k == bays and not last):
            continue
        u = lo + length * k / bays
        u = min(hi - 0.55, max(lo + 0.55, u))
        x, z = (u, at) if axis == "x" else (at, u)
        b.box([x, y + 1.75, z], [1.1, 3.5, 1.1], colour)
        b.sphere([x, y + 3.9, z], [0.95, 0.95, 0.95], ball, collide=False, material="metal")
    kind, piece = ("ol_rail12", 12.0) if length > 10.0 else (("ol_rail8", 8.0) if length > 6.0 else ("ol_rail", 4.0))
    n = max(1, int(round(length / piece)))
    step = length / n
    for k in range(n):
        u = lo + step * (k + 0.5)
        x, z = (u, at) if axis == "x" else (at, u)
        b.add(kind, [x, y + 1.5, z], [step, 3.0, 0.8], colour, r=[0.0, 0.0 if axis == "x" else math.pi / 2.0, 0.0], collide=False)
    if axis == "x":
        unseen(b, lo, hi, y, y + 3.0, at - 0.3, at + 0.3)
    else:
        unseen(b, at - 0.3, at + 0.3, y, y + 3.0, lo, hi)


def arch(b, axis: str, at: float, t: float, a: float, c: float, spring: float, colour: str, ring: str = GOLD, rise: float = 0.0) -> float:
    """The round head of an opening from ``a`` to ``c`` in a wall ``t`` thick:
    the stone that fills the corners over the curve, and a ring on each face.
    Returns how high the wall over it starts."""
    w = c - a
    h = rise or w * 0.58
    mid = (a + c) / 2.0
    x, z = (mid, at) if axis == "x" else (at, mid)
    yaw = 0.0 if axis == "x" else math.pi / 2.0
    b.add("ol_arch", [x, spring + h / 2.0, z], [w, h, t], colour, r=[0.0, yaw, 0.0], collide=False)
    if ring:
        for side in (-1, 1):
            off = side * (t / 2.0 + 0.05)
            b.add("ol_archring", [x + (off if axis == "z" else 0.0), spring + h * 0.862 * 0.6, z + (off if axis == "x" else 0.0)], [w * 1.2, h * 0.862 * 1.2, 0.4], ring,
                  r=[0.0, yaw, 0.0], collide=False)
    return spring + h


def pierced(b, axis: str, at: float, t: float, lo: float, hi: float, y0: float, y1: float, colour: str,
            doors: Sequence[Tuple[float, float, float]] = (), windows: Sequence[Tuple[float, float, float, float]] = (), ring: str = GOLD,
            glass: str = "", dec: str = "", **kw: Any) -> None:
    """A wall with arched doorways (from, to, where the arch springs) and
    arched windows (from, to, sill, spring), glazed if ``glass``.  The wall
    is cut into upright strips, so its pieces tile it."""
    holes = [(a, c, y0, s, s + (c - a) * 0.58) for a, c, s in doors] + [(a, c, sill, s, s + (c - a) * 0.58) for a, c, sill, s in windows]

    def piece(a: float, c: float, ya: float, yb: float) -> None:
        if c - a < 1e-6 or yb - ya < 1e-6:
            return
        part = bx(b, a, c, ya, yb, at - t / 2.0, at + t / 2.0, colour, **kw) if axis == "x" else \
            bx(b, at - t / 2.0, at + t / 2.0, ya, yb, a, c, colour, **kw)
        if dec:
            part["dec"], part["dw"] = dec, 1
    cursor = lo
    for a, c, sill, spring, head in sorted(holes):
        piece(cursor, a, y0, y1)
        piece(a, c, y0, sill)
        piece(a, c, head, y1)
        arch(b, axis, at, t, a, c, spring, colour, ring)
        if sill > y0 + 0.01:
            if glass:
                (bx(b, a, c, sill, head, at - 0.1, at + 0.1, glass, material="glass", alpha=0.36) if axis == "x" else
                 bx(b, at - 0.1, at + 0.1, sill, head, a, c, glass, material="glass", alpha=0.36))
            over = 0.5
            if axis == "x":
                bx(b, a - 0.4, c + 0.4, sill - 0.5, sill, at - t / 2.0 - over, at + t / 2.0 + over, MARBLE_2)
            else:
                bx(b, at - t / 2.0 - over, at + t / 2.0 + over, sill - 0.5, sill, a - 0.4, c + 0.4, MARBLE_2)
        cursor = c
    piece(cursor, hi, y0, y1)


GRAIN = 1.3                              # how much bigger than asked a tile is laid


def tiled(b, area: Rect, y: float, colour: str, dec: str = "ol_marble", size: float = 8.0) -> None:
    """A floor covering in squares of about ``size``, a print to each."""
    x0, x1, z0, z1 = area
    nx, nz = max(1, int(round((x1 - x0) / (size * GRAIN)))), max(1, int(round((z1 - z0) / (size * GRAIN))))
    for i in range(nx):
        for j in range(nz):
            covering(b, (x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz), y, colour, dec)


# a wall seen from inside a room: (the way its face looks, where the face is,
# from, to, the arched openings in it as (from, to, sill, spring))
Wall = Tuple[str, float, float, float, Sequence[Tuple[float, float, float, float]]]


def coat(b, wall: Wall, y0: float, y1: float, colour: str, dec: str = "") -> None:
    """Paint on a wall between ``y0`` and ``y1``, cut round its openings."""
    facing, at, lo, hi, openings = wall
    holes = [(a - 0.13 * (c - a), c + 0.13 * (c - a), sill - (0.0 if sill <= y0 + 0.1 else 0.6), spring + 0.62 * (c - a)) for a, c, sill, spring in openings]
    ox, oz = OUT[facing]
    for u0, u1, v0, v1 in carve((lo, hi, y0, y1), [(h[0], h[1], min(h[2], y0) if h[2] <= y0 + 0.1 else h[2], h[3]) for h in holes]):
        if u1 - u0 < 0.08 or v1 - v0 < 0.08:
            continue
        u, v = (u0 + u1) / 2.0, (v0 + v1) / 2.0
        x, z = (u, at + oz * 0.035) if facing[0] == "z" else (at + ox * 0.035, u)
        b.box([x, v, z], [u1 - u0, v1 - v0, 0.07], colour, r=[0.0, FACING[facing], 0.0], collide=False, decal=dec)


def paint(b, walls: Sequence[Wall], y: float, top: float, colour: str, dado: str, band: str, dec: str, rail: str = GOLD) -> None:
    """A room's walls: a dado with a gilt rail, the coat itself, a painted band
    under the ceiling."""
    for wall in walls:
        coat(b, wall, y, y + 2.5, dado)
        coat(b, wall, y + 2.5, top - 1.9, colour)
        facing, at, lo, hi, openings = wall
        frieze(b, facing, at, lo, hi, top - 1.9, top - 0.1, dec, band, depth=0.1)
        gaps = [(a - 0.13 * (c - a), c + 0.13 * (c - a)) for a, c, sill, _ in openings if sill < y + 2.6]
        cursor, runs = lo, []
        for a, c in sorted(gaps):
            runs.append((cursor, a))
            cursor = c
        runs.append((cursor, hi))
        ox, oz = OUT[facing]
        for a, c in runs:
            if c - a > 0.3:
                x, z = ((a + c) / 2.0, at + oz * 0.09) if facing[0] == "z" else (at + ox * 0.09, (a + c) / 2.0)
                b.box([x, y + 2.55, z], [c - a, 0.24, 0.18], rail, r=[0.0, FACING[facing], 0.0], collide=False, material="metal")


def shutters(b, facing: str, at: float, a: float, c: float, sill: float, spring: float, colour: str = AEGEAN) -> None:
    """A pair of shutters folded back either side of a window."""
    ox, oz = OUT[facing]
    w = (c - a) * 0.3
    for side, edge in ((-1, a - 0.13 * (c - a)), (1, c + 0.13 * (c - a))):
        u = edge + side * (w / 2.0 + 0.1)
        x, z = (u, at + oz * 0.16) if facing[0] == "z" else (at + ox * 0.16, u)
        b.box([x, (sill + spring) / 2.0 + 0.7, z], [w, spring - sill + 1.8, 0.32], colour, r=[0.0, FACING[facing], 0.0], collide=False, decal="ol_shutter")


def skull(b, x: float, y: float, z: float, yaw: float, w: float = 1.5, c: str = CREAM) -> None:
    """A skull on a wall, looking back."""
    b.add("skullface", [x, y, z], [w, w * 1.15, w * 0.24], c, r=[0.0, yaw, 0.0], collide=False)
    s, k = math.sin(yaw), math.cos(yaw)
    for side in (-1, 1):
        b.box([x + k * side * w * 0.2 + s * w * 0.13, y + w * 0.1, z - s * side * w * 0.2 + k * w * 0.13], [w * 0.24, w * 0.27, w * 0.06], INK, r=[0.0, yaw, 0.0], collide=False)
    b.box([x + s * w * 0.13, y - w * 0.2, z + k * w * 0.13], [w * 0.12, w * 0.14, w * 0.06], INK, r=[0.0, yaw, 0.0], collide=False)


def floor_of(b, area: Rect, y: float, colour: str, dec: str, size: float = 8.0, border: str = "", key: str = "", wide: float = 2.0) -> None:
    """A floor's covering, with a key pattern round its edge if asked."""
    x0, x1, z0, z1 = area
    if border:
        for facing, r in (("z", (x0, x1, z0, z0 + wide)), ("z", (x0, x1, z1 - wide, z1)), ("x", (x0, x0 + wide, z0 + wide, z1 - wide)),
                          ("x", (x1 - wide, x1, z0 + wide, z1 - wide))):
            long = (r[1] - r[0]) if facing == "z" else (r[3] - r[2])
            n = max(1, int(round(long / (5.4 * wide))))
            for k in range(n):
                q = (r[0] + long * k / n, r[0] + long * (k + 1) / n, r[2], r[3]) if facing == "z" else (r[0], r[1], r[2] + long * k / n, r[2] + long * (k + 1) / n)
                mid = ((q[0] + q[1]) / 2.0, (q[2] + q[3]) / 2.0)
                part = b.box([mid[0], y + 0.03, mid[1]], [long / n, 0.06, wide], border, r=[0.0, 0.0 if facing == "z" else math.pi / 2.0, 0.0], collide=False, decal=key)
                if key:
                    part["dw"] = 1
        x0, x1, z0, z1 = x0 + wide, x1 - wide, z0 + wide, z1 - wide
    tiled(b, (x0, x1, z0, z1), y, colour, dec, size)


def ceiling(b, area: Rect, y: float, colour: str, dec: str, size: float = 8.0) -> None:
    """Coffers on the underside of a floor whose underside is ``y``."""
    x0, x1, z0, z1 = area
    nx, nz = max(1, int(round((x1 - x0) / (size * GRAIN)))), max(1, int(round((z1 - z0) / (size * GRAIN))))
    for i in range(nx):
        for j in range(nz):
            wrap(b, x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, y - 0.08, y, z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz,
                 colour, dec, collide=False)


def mosaic(b, x: float, z: float, y: float, size: float, dec: str, ring: str = GOLD) -> None:
    """A picture in the floor, in a rim of gold."""
    slab(b, rect(x - size / 2.0 - 0.6, x + size / 2.0 + 0.6, z - size / 2.0 - 0.6, z + size / 2.0 + 0.6), y + 0.1, 0.1, ring)
    wrap(b, x - size / 2.0, x + size / 2.0, y + 0.1, y + 0.16, z - size / 2.0, z + size / 2.0, MARBLE, dec, collide=False)


def statue(b, kind: str, x: float, z: float, y: float, h: float, colour: str = MARBLE, yaw: float = 0.0, plinth: float = 2.0, m: str = "") -> None:
    """A figure ``h`` tall on a plinth."""
    k = h / {"ol_goddess": 6.4, "ol_hero": 6.3, "ol_caryatid": 6.2, "ol_seated": 5.1, "ol_bust": 2.9}.get(kind, 6.0)
    w, d = {"ol_goddess": (3.4, 1.9), "ol_hero": (4.6, 3.0), "ol_caryatid": (3.4, 2.0), "ol_seated": (3.0, 3.6), "ol_bust": (1.7, 1.6)}[kind]
    side = max(w, d) * k * 0.86
    if plinth > 0:
        b.box([x, y + 0.25, z], [side + 1.0, 0.5, side + 1.0], MARBLE_2)
        part = b.box([x, y + plinth / 2.0 + 0.1, z], [side, plinth - 0.6, side], MARBLE_BLUE, decal="ol_marble")
        part["dw"] = 1
        b.box([x, y + plinth - 0.1, z], [side + 0.5, 0.4, side + 0.5], MARBLE_2)
        y += plinth + 0.1
    shape(b, kind, x, y, z, w * k, h, d * k, colour, yaw=yaw, m=m)
    r = 1.0 * k
    unseen(b, x - r, x + r, y, y + h * 0.86, z - r * 0.8, z + r * 0.8)


def olive(b, x: float, z: float, y: float, s: float = 1.0, seed: int = 0, leaf: str = OLIVE, dark: str = OLIVE_DARK) -> None:
    """An olive tree: a trunk with a twist in it, a crown of silvery blocks."""
    rng = random.Random(seed * 131 + int(x * 3 + z * 7))
    b.box([x, y + 1.6 * s, z], [1.5 * s, 3.2 * s, 1.4 * s], WOOD)
    b.box([x + 0.3 * s, y + 4.6 * s, z - 0.2 * s], [1.2 * s, 3.0 * s, 1.1 * s], WOOD)
    b.box([x - 0.7 * s, y + 5.7 * s, z + 0.5 * s], [0.8 * s, 1.8 * s, 0.8 * s], WOOD_DARK)
    for dx, dy, dz, w, c in ((0.0, 6.0, 0.0, 9.0, leaf), (-2.8, 5.6, 1.4, 5.6, dark), (2.6, 6.6, -1.6, 6.0, dark), (0.6, 8.6, 0.6, 5.4, leaf)):
        shape(b, "ol_crown", x + dx * s, y + dy * s, z + dz * s, w * s * rng.uniform(0.9, 1.1), w * 0.62 * s, w * s * rng.uniform(0.9, 1.1), c, yaw=rng.uniform(0, 6.2))


def cypress(b, x: float, z: float, y: float, h: float = 15.0, w: float = 4.2, c: str = LEAF_DARK) -> None:
    b.cyl([x, y + 0.7, z], [1.0, 1.4, 1.0], WOOD_DARK)
    shape(b, "ol_cypress", x, y + 1.0, z, w, h - 1.0, w, c, yaw=x * 0.7 + z)
    unseen(b, x - w * 0.3, x + w * 0.3, y + 1.0, y + h * 0.8, z - w * 0.3, z + w * 0.3)


def blossom(b, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, seed: int = 0, dec: str = "ol_boug", c: str = "#e0287a") -> None:
    """Bougainvillea spilling over an edge: three lumps of it, one in another."""
    rng = random.Random(seed + int(x0 * 13 + z0 * 5 + y0))
    for k in range(3):
        u0, u1 = k * 0.3, k * 0.3 + 0.42
        dx, dz = (x1 - x0), (z1 - z0)
        along = dx >= dz
        a0, a1 = (x0 + dx * u0, x0 + dx * u1) if along else (x0, x1)
        c0, c1 = (z0, z1) if along else (z0 + dz * u0, z0 + dz * u1)
        drop, up = rng.uniform(0.0, 0.3) * (y1 - y0), rng.uniform(0.0, 0.2) * (y1 - y0)
        part = b.add("rbox", [(a0 + a1) / 2.0, (y0 + drop + y1 - up) / 2.0, (c0 + c1) / 2.0], [a1 - a0, y1 - up - y0 - drop, c1 - c0 + 0.07 * k], c, collide=False, decal=dec)
        part["dw"] = 1


def puff(b, x: float, z: float, y: float, w: float, h: float, d: float, c: str = CLOUD_HI, which: int = 1, yaw: float = 0.0, solid: bool = False) -> None:
    """A lump of cloud."""
    shape(b, "ol_puff%d" % which, x, y, z, w, h, d, c, yaw=yaw, m="glass")
    if solid:
        unseen(b, x - w * 0.36, x + w * 0.36, y, y + h * 0.7, z - d * 0.3, z + d * 0.3)


def tuft(b, x0: float, x1: float, z0: float, z1: float, top: float, y: float = 0.0, c: str = CLOUD_HI) -> None:
    """A step of cloud: a soft-edged slab to stand on."""
    part = b.add("rbox", [(x0 + x1) / 2.0, (y + top) / 2.0, (z0 + z1) / 2.0], [x1 - x0, top - y, z1 - z0], c, decal="ol_cloud")
    part["dw"] = 1


def planter(b, x0: float, x1: float, z0: float, z1: float, y: float, h: float = 1.6, wall: str = MARBLE_2, key: str = "ol_key_blue", soil: str = GRASS) -> None:
    """A raised bed in a marble trough with a key pattern round it."""
    bx(b, x0, x1, y, y + h, z0, z1, wall)
    bx(b, x0 + 0.5, x1 - 0.5, y + h, y + h + 0.3, z0 + 0.5, z1 - 0.5, soil, studs=True, material="grass")
    if key and h >= 1.2:
        for facing, at, lo, hi in (("z+", z1, x0, x1), ("z-", z0, x0, x1), ("x+", x1, z0, z1), ("x-", x0, z0, z1)):
            frieze(b, facing, at, lo + 0.1, hi - 0.1, y + 0.3, y + h - 0.2, key, wall, depth=0.07)


def strip(b, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, c: str) -> None:
    """A line of light let into something."""
    bx(b, x0, x1, y0, y1, z0, z1, c, material="neon", collide=False)


def lamp(b, x: float, z: float, y: float, h: float = 9.0, light: str = LAMP, post: str = GOLD_DARK) -> None:
    """A bronze lamp stand with a flame-shaped glass on it."""
    b.cyl([x, y + 0.2, z], [2.0, 0.4, 2.0], MARBLE_2)
    b.cyl([x, y + h / 2.0, z], [0.6, h, 0.6], post, material="metal")
    b.add("bowl", [x, y + h + 0.3, z], [2.2, 0.9, 2.2], post, collide=False, material="metal")
    b.add("flame", [x, y + h + 1.4, z], [1.5, 2.0, 0.9], light, collide=False, material="neon")


def lantern_on(b, x: float, y: float, z: float, drop: float, light: str = LAMP, metal: str = GOLD_DARK, w: float = 1.8) -> None:
    """A lamp on a chain from a ceiling at ``y``."""
    b.cyl([x, y - drop / 2.0, z], [0.14, drop, 0.14], metal, collide=False, material="metal")
    b.add("bell", [x, y - drop - 0.3, z], [w, 0.7, w], metal, collide=False, material="metal")
    b.sphere([x, y - drop - 0.9, z], [w * 0.6, w * 0.6, w * 0.6], light, collide=False, material="neon")


def rack(b, axis: str, at: float, lo: float, hi: float, y: float, levels: Sequence[float], depth: float = 3.4, post: str = AEGEAN, shelf: str = WOOD_LIGHT,
         back: bool = False, bay: float = 9.0) -> None:
    """Warehouse racking: posts, beams and a deck at each of ``levels``."""
    n = max(1, int(round((hi - lo) / bay)))
    top = max(levels) + 1.4
    for k in range(n + 1):
        u = lo + 0.3 + (hi - lo - 0.6) * k / n
        for side in (-1, 1):
            v = at + side * (depth / 2.0 - 0.3)
            x, z = (u, v) if axis == "x" else (v, u)
            b.box([x, y + top / 2.0, z], [0.6, top, 0.6], post, material="metal")
    for h in levels:
        if axis == "x":
            bx(b, lo + 0.6, hi - 0.6, y + h - 0.4, y + h, at - depth / 2.0 + 0.1, at + depth / 2.0 - 0.1, shelf, decal="ol_wood")
        else:
            bx(b, at - depth / 2.0 + 0.1, at + depth / 2.0 - 0.1, y + h - 0.4, y + h, lo + 0.6, hi - 0.6, shelf)
    if back:
        if axis == "x":
            bx(b, lo + 0.6, hi - 0.6, y, y + top - 0.4, at - 0.1, at + 0.1, post)
        else:
            bx(b, at - 0.1, at + 0.1, y, y + top - 0.4, lo + 0.6, hi - 0.6, post)


# ================================================= the cloud, and what is past it
CELLAR = [VAULT, WEST_WAY, NORTH_WAY, rect(-58.0, -50.0, 62.0, 70.0), rect(-62.0, -58.0, 44.0, 54.0),
          rect(-82.0, -76.0, 95.0, 105.0), rect(34.0, 44.0, -86.4, -78.0)]


def _deck(b: ArenaArea) -> None:
    """The cloud: three thick, with the ways down to the cellar and the
    stream's bed let into it.  Over the cellar its underside is night."""
    m = b.margin
    whole = rect(-HX - m, HX + m, -HZ - m, HZ + m)
    holes = [PIT, DEN_STAIR, HALL_DOWN, STREAM]
    plate(b, carve(whole, holes), 0.0, 0.6, CLOUD)
    plate(b, carve(whole, holes + CELLAR), -0.6, 2.4, CLOUD_LO)
    for r in CELLAR:
        plate(b, carve(r, holes), -0.6, 2.4, NIGHT_DARK)
    x0, x1, z0, z1 = STREAM
    slab(b, STREAM, -1.7, 1.3, "#e0a43a")
    bx(b, x0, x1, -0.62, -0.5, z0, z1, "#ffc94a", material="glass", alpha=0.72, collide=False)


def _podium(b: ArenaArea) -> None:
    """The white platform the Agora and the Heap stand on, stepped all round
    like a temple's."""
    top = rect(-60.0, 60.0, -88.0, 106.0)
    plate(b, carve(top, [PIT, HALL_DOWN, POOL]), F1, F1, MARBLE_2)
    inner = top
    for i, h in enumerate((3.0, 2.0, 1.0)):
        g = 1.4 * (i + 1)
        outer = rect(-60.0 - g, 60.0 + g, -88.0 - g, 106.0 + g)
        plate(b, carve(outer, [inner, HERMES]), h, h, (MARBLE, MARBLE_2, MARBLE)[i])
        inner = outer


def _bank(b: ArenaArea, rng: random.Random) -> None:
    """The edge of the world: a bank of cloud too steep to climb, and an
    unseen wall over it for anybody who comes flying off the Heap."""
    m = b.margin
    room_walls(b, rect(-HX - m, HX + m, -HZ - m, HZ + m), m, 0.0, 13.0, CLOUD_HI)
    for x0, x1, z0, z1 in ((-HX - m, -HX - m + 2.0, -HZ - m, HZ + m), (HX + m - 2.0, HX + m, -HZ - m, HZ + m),
                           (-HX - m + 2.0, HX + m - 2.0, -HZ - m, -HZ - m + 2.0), (-HX - m + 2.0, HX + m - 2.0, HZ + m - 2.0, HZ + m)):
        unseen(b, x0, x1, 13.0, 84.0, z0, z1)
    tints = [CLOUD_HI, CLOUD_HI, "#f4f8ff", CLOUD_PINK, "#eaf2ff"]
    for side in ("x-", "x+", "z-", "z+"):
        along_x = side[0] == "z"
        span = (HX if along_x else HZ) + 10.0
        sign = -1.0 if side[1] == "-" else 1.0
        n = int(2 * span // 19)
        for i in range(n):
            u = -span + (i + 0.5) * 2 * span / n
            for row, (y, h, w, back) in enumerate(((-1.6, 13.0, 30.0, 1.6), (6.0, 14.0, 34.0, 6.0))):
                at = sign * ((HZ if along_x else HX) + back + rng.uniform(-1.0, 1.0))
                uu = u + (10.0 if row else 0.0) + rng.uniform(-3.0, 3.0)
                x, z = (uu, at) if along_x else (at, uu)
                puff(b, x, z, y + rng.uniform(-1.0, 1.0), w * rng.uniform(0.9, 1.15), h * rng.uniform(0.85, 1.2), 15.0 + 4.0 * row, rng.choice(tints), 1 + (i + row) % 3,
                     yaw=(0.0 if along_x else math.pi / 2.0) + rng.choice((0.0, math.pi)))


def _beyond(b: ArenaArea, rng: random.Random) -> None:
    """What stands on the horizon: towers of cloud, islands with temples of
    their own, and the hill Sisyphus is on."""
    for i in range(26):
        a = i / 26.0 * math.tau + rng.uniform(-0.08, 0.08)
        r = rng.uniform(300.0, 430.0)
        x, z = math.sin(a) * r * 1.12, math.cos(a) * r
        if abs(x) < 130.0 and z < 0.0:                     # (Atlas kneels here)
            continue
        w = rng.uniform(110.0, 190.0)
        y = rng.uniform(-46.0, -26.0)
        c = rng.choice([CLOUD_HI, "#fff2ee", "#f4f8ff", CLOUD_PINK])
        puff(b, x, z, y, w, w * rng.uniform(0.42, 0.66), w * 0.62, c, 1 + i % 3, yaw=a)
        puff(b, x + 30.0, z - 16.0, y + 10.0, w * 0.6, w * 0.4, w * 0.4, CLOUD_HI, 1 + (i + 1) % 3, yaw=a + 1.0)
    for i in range(22):
        a = i / 22.0 * math.tau + 0.1
        r = rng.uniform(520.0, 760.0)
        w = rng.uniform(220.0, 330.0)
        x, z = math.sin(a) * r, math.cos(a) * r
        puff(b, x, z, rng.uniform(-90.0, -60.0), w, w * 0.4, w * 0.6, rng.choice([CLOUD_HI, CLOUD_PINK, "#ffe9dc"]), 1 + i % 3, yaw=a)
        puff(b, x + w * 0.3, z + w * 0.2, -70.0, w * 0.7, w * 0.36, w * 0.5, CLOUD_HI, 1 + (i + 1) % 3, yaw=a + 2.0)
    for x, y, z, s, turn in ((286.0, 34.0, -210.0, 1.3, 0), (330.0, 6.0, 40.0, 1.0, 1), (-262.0, 30.0, -196.0, 1.2, 1), (236.0, 22.0, 262.0, 1.0, 0), (-90.0, 40.0, 330.0, 1.4, 0)):
        _isle(b, x, y, z, s, turn)
    # Sisyphus's hill, west: shelf on shelf of turf, a worn stair up its south
    # ridge (he goes up that), and nothing at all at the top
    for k in range(15):
        top = -8.0 + k * 7.0
        x0, x1 = -410.0 + k * 5.6 + rng.uniform(-3.0, 3.0), -240.0 - k * 4.0 + rng.uniform(-3.0, 3.0)
        z0, z1 = -160.0 + k * 10.0 + rng.uniform(-4.0, 4.0), 162.0 - k * 11.0
        bx(b, x0, x1, top - 7.0, top - 1.4, z0, z1, (STONE, STONE_DARK)[k % 2], collide=False)
        bx(b, x0 - 0.8, x1 + 0.8, top - 1.4, top, z0 - 0.8, z1 + 0.8, (GRASS, GRASS_DARK)[k % 2], studs=True, material="grass", collide=False)
        bx(b, -326.0, -306.0, top - 7.0, top + 0.1, z1 - 0.5, z1 + 11.0, "#e8cc98" if k % 2 else "#d8b880", collide=False)
        for j in range(3):                              # trees and rocks on the shelves
            z = z0 + (z1 - z0) * rng.uniform(0.08, 0.92)
            if j < 2 and k < 13:
                shape(b, "ol_cypress", x1 - 1.6, top, z, 7.0, rng.uniform(15.0, 24.0), 7.0, (LEAF_DARK, LEAF)[j])
            elif k % 2:
                b.add("rbox", [x1 - 2.0, top + 2.0, z], [8.0, 6.0, 9.0], STONE_DARK, collide=False, r=[0.0, rng.uniform(0.0, 1.5), 0.0])
    puff(b, -330.0, 40.0, -44.0, 210.0, 44.0, 150.0, CLOUD_HI, 1, yaw=1.5)
    puff(b, -262.0, 120.0, -30.0, 90.0, 30.0, 60.0, CLOUD_PINK, 2, yaw=0.4)


def _isle(b: ArenaArea, x: float, y: float, z: float, s: float, turn: int) -> None:
    """An island in the air with a round lawn and a little temple."""
    b.cone([x, y - 21.0 * s, z], [62.0 * s, 42.0 * s, 62.0 * s], "#b8a68a", r=[math.pi, 0.0, 0.0], collide=False)
    b.cone([x + 9.0 * s, y - 17.0 * s, z - 7.0 * s], [36.0 * s, 32.0 * s, 36.0 * s], "#a08e74", r=[math.pi, 0.4, 0.0], collide=False)
    b.cyl([x, y + 1.0 * s, z], [64.0 * s, 4.0 * s, 64.0 * s], GRASS, collide=False)
    w, d = (30.0, 20.0) if turn == 0 else (20.0, 30.0)
    b.box([x, y + 4.0 * s, z], [w * s, 3.0 * s, d * s], MARBLE_2, collide=False)
    for i in range(4):
        for j in range(3):
            if i in (0, 3) or j in (0, 2):
                b.cyl([x + (i / 3.0 - 0.5) * (w - 4.0) * s, y + 11.0 * s, z + (j / 2.0 - 0.5) * (d - 4.0) * s], [2.4 * s, 11.0 * s, 2.4 * s], MARBLE, collide=False)
    b.box([x, y + 17.6 * s, z], [w * s, 2.4 * s, d * s], AEGEAN_LIGHT, collide=False)
    b.add("ol_gable", [x, y + 21.8 * s, z], [(w if turn else d) * 1.08 * s, 6.0 * s, (d if turn else w) * 1.06 * s], TERRA, r=[0.0, 0.0 if turn else math.pi / 2.0, 0.0], collide=False)
    shape(b, "ol_cypress", x + 20.0 * s, y + 3.0 * s, z + 12.0 * s, 6.0 * s, 20.0 * s, 6.0 * s, LEAF_DARK)
    shape(b, "ol_cypress", x - 21.0 * s, y + 3.0 * s, z - 8.0 * s, 6.0 * s, 17.0 * s, 6.0 * s, LEAF_DARK)
    puff(b, x - 10.0 * s, z + 8.0 * s, y - 14.0 * s, 74.0 * s, 20.0 * s, 44.0 * s, CLOUD_HI, 2)


# ============================================================ the Heap: its bones
OCULUS = rect(-6.0, 6.0, -44.0, -32.0)          # the glass in the temple's floor, over the nave
STOA_Z = [33.4, 22.6, 11.6, 0.6, -10.0, -22.0, -33.0, -44.0, -55.0, -66.0, -80.0]
HOARD_GAP = (-36.0, -28.0)                       # where the hoard reaches the gallery, west side
N_STAIR = (14.0, 42.0, -77.4, -71.0)             # the floating flight up the north face


def _heap(b: ArenaArea) -> None:
    _hall_walls(b)
    _terrace_walk(b)
    _porch(b)
    _upper_walls(b)
    _summit_deck(b)


def _hall_walls(b: ArenaArea) -> None:
    """The Hall of Labours at 4: a nave with six bays a side, a passage
    across between them, a back corridor with the stairs."""
    inn = CORE_X - T
    for sx in (-1, 1):
        pierced(b, "z", sx * (CORE_X - T / 2.0), T, -88.0, 36.0, F1, C1, MARBLE, doors=[(-20.0, -12.0, F1 + 6.4), (-77.0, -69.0, F1 + 6.4), (8.4, 15.4, F1 + 6.4)])
    pierced(b, "x", 36.0 - T / 2.0, T, -inn, inn, F1, C1, MARBLE, doors=[(-6.0, 6.0, F1 + 5.0)])
    pierced(b, "x", -88.0 + T / 2.0, T, -inn, inn, F1, C1, MARBLE, doors=[(-10.0, -2.0, F1 + 6.4)], windows=[(-28.0, -22.0, F1 + 4.0, F1 + 7.0), (12.0, 18.0, F1 + 4.0, F1 + 7.0), (24.0, 30.0, F1 + 4.0, F1 + 7.0)], glass="#bfe4ff")
    pierced(b, "x", HALL_N + T / 2.0, T, -inn, inn, F1, C1, MARBLE, doors=[(-5.0, 5.0, F1 + 5.6)])
    # the walls between the bays, and a pier on the end of each
    cuts = [19.4, 4.4, -10.6, -21.4, -36.4, -51.4]
    for sx in (-1, 1):
        for z in cuts:
            a, c = sorted((sx * 15.2, sx * inn))
            bx(b, a, c, F1, C1, z - P / 2.0, z + P / 2.0, MARBLE_2)
            _pier(b, sx * NAVE, z)
        for z in (34.4 - 0.6, HALL_N + T + 0.6):
            bx(b, sx * NAVE - 1.2, sx * NAVE + 1.2, F1, C1, z - 0.6, z + 0.6, MARBLE)
        edges = [34.4 - 1.2] + [v for z in cuts for v in (z + 1.2, z - 1.2)] + [HALL_N + T + 1.2]
        for hi, lo in zip(edges[::2], edges[1::2]):
            wide = hi - lo
            spring = F1 + (5.2 if wide > 9.0 else 6.6)
            top = arch(b, "z", sx * NAVE, 1.6, lo, hi, spring, MARBLE)
            bx(b, sx * NAVE - 0.8, sx * NAVE + 0.8, top, C1, lo, hi, MARBLE)
    # the back stairs, up to the terrace walk and down to somebody else's
    flight(b, "x", HALL_UP[1], HALL_UP[0], HALL_UP[2], HALL_UP[3], F1, F2, MARBLE_2, fill=F1, rise=1.4)
    balustrade(b, "x", -77.6, HALL_DOWN[0] + 1.6, HALL_DOWN[1], F1, first=True)
    balustrade(b, "z", HALL_DOWN[1] - 0.4, HALL_DOWN[2] + 0.1, HALL_DOWN[3], F1, first=False, last=False)


def _pier(b: ArenaArea, x: float, z: float) -> None:
    b.box([x, (F1 + C1) / 2.0, z], [2.4, C1 - F1, 2.4], MARBLE)
    b.box([x, F1 + 0.5, z], [2.9, 1.0, 2.9], AEGEAN)
    b.box([x, F1 + 1.1, z], [2.7, 0.2, 2.7], GOLD, material="metal")
    b.box([x, F1 + 5.0, z], [2.8, 0.5, 2.8], GOLD, collide=False, material="metal")


def _terrace_walk(b: ArenaArea) -> None:
    """The floor at 18, the stoas that carry its edges, and its rail."""
    plate(b, carve(HEAP, [VOID, HALL_UP]), F2, 1.0, MARBLE_2)
    for sx in (-1, 1):
        x = sx * 57.4
        for z in STOA_Z:
            column(b, x, z, F1, 15.0, 2.4)
        bx(b, x - 1.4, x + 1.4, 15.0, C1, -86.4, 34.8, MARBLE)
        frieze(b, "x+" if sx > 0 else "x-", x + sx * 1.4, -86.4, 34.8, 15.1, 16.9, "ol_trig")
        # its returns, front and back
        for zz, facing in ((33.4, "z+"), (-86.4 + 1.4, "z-")):
            lo, hi = sorted((sx * 36.0, x - sx * 1.4))
            bx(b, lo, hi, 15.0, C1, zz - 1.4, zz + 1.4, MARBLE)
            frieze(b, facing, zz + (1.4 if facing == "z+" else -1.4), lo, hi, 15.1, 16.9, "ol_trig")
        column(b, sx * 46.4, 33.4, F1, 15.0, 2.4)
        column(b, sx * 46.4, -85.0, F1, 15.0, 2.4)
        column(b, x, -85.0, F1, 15.0, 2.4)
        # the walk's rail, open where the bridges come in
        for lo, hi in _between(-87.6, 35.6, BRIDGES_W if sx < 0 else BRIDGES_E):
            balustrade(b, "z", sx * 59.4, lo, hi, F2)
        lo, hi = sorted((sx * 16.4, sx * 58.8))
        balustrade(b, "x", 35.4, lo, hi, F2, first=sx > 0, last=sx < 0)
        lo, hi = sorted((sx * 6.4, sx * 58.8))
        balustrade(b, "x", -87.4, lo, hi, F2, first=sx > 0, last=sx < 0)
    # round the stair that comes up through it
    balustrade(b, "x", -77.6, HALL_UP[0], HALL_UP[1] + 0.8, F2)
    balustrade(b, "z", HALL_UP[1] + 0.4, -86.8, -78.2, F2, first=False, last=False)


# where the bridges at 18 leave its long sides (z from, to)
BRIDGES_W = [(-62.0, -54.0), (0.0, 8.0)]
BRIDGES_E = [(-72.0, -64.0), (-4.0, 4.0)]


def _between(lo: float, hi: float, gaps: Sequence[Tuple[float, float]]) -> List[Tuple[float, float]]:
    """What is left of lo..hi once the gaps are out of it."""
    out, at = [], lo
    for a, c in sorted(gaps):
        out.append((at, a))
        at = c
    out.append((at, hi))
    return [(a, c) for a, c in out if c - a > 0.6]


def _porch(b: ArenaArea) -> None:
    """The double stair and the landing over the gate."""
    x0, x1, z0, z1 = PORCH
    slab(b, PORCH, F2, 1.0, MARBLE_2)
    for x in (-13.4, -7.2, 7.2, 13.4):
        column(b, x, 47.6, F1, 15.0, 2.2)
    bx(b, x0 + 0.8, x1 - 0.8, 15.0, C1, 46.3, 48.9, MARBLE)
    frieze(b, "z+", 48.9, x0 + 0.8, x1 - 0.8, 15.1, 16.9, "ol_trig")
    for sx in (-1, 1):
        a, c = sorted((sx * 12.0, sx * 14.8))
        bx(b, a, c, 15.0, C1, 36.0, 46.3, MARBLE)
        flight(b, "x", sx * 44.0, sx * 16.0, 38.0, 48.0, F1, F2, MARBLE, fill=F1, rise=1.4)
        # a stepped wall on the stair's open side, laid in courses, gold along
        # its top and a band of people running up it
        for i in range(10):
            a, c = sorted((sx * (44.0 - 2.8 * i), sx * 16.0))
            top = F1 + 1.4 * (i + 1) + 3.0
            bx(b, a, c, F1 if i == 0 else top - 1.4, top, 48.0, 49.2, MARBLE)
            a, c = sorted((sx * (44.0 - 2.8 * i), sx * (44.0 - 2.8 * (i + 1))))
            bx(b, a, c, top, top + 0.35, 47.9, 49.3, GOLD, material="metal")
        lo, hi = sorted((sx * 43.4, sx * 16.6))
        frieze(b, "z+", 49.2, lo, hi, F1 + 0.6, F1 + 3.0, "ol_run", TERRA)
        frieze(b, "z+", 49.2, lo, hi, F1 + 3.0, F1 + 3.8, "ol_key_gold", AEGEAN)
        a, c = sorted((sx * 44.0, sx * 46.0))
        bx(b, a, c, F1, F1 + 4.4, 37.6, 38.6, MARBLE)
        bx(b, a, c, F1, F1 + 4.4, 47.6, 49.6, MARBLE)
        shape(b, "ol_pithos", sx * 45.0, F1 + 4.4, 48.6, 1.9, 2.2, 1.9, TERRA, dec="ol_pot_red", wrapped=True)
        # the trough between the stair and the Hall, roses up the wall
        a, c = sorted((sx * 16.0, sx * 36.0))
        bx(b, a, c, F1, F1 + 5.0, 36.0, 38.0, MARBLE_2)
        for i in range(3):
            u0 = sx * (17.0 + i * 6.4)
            lo, hi = sorted((u0, u0 + sx * 5.4))
            blossom(b, lo, hi, F1 + 5.0, F1 + 9.4 + i % 2, 36.2, 37.6, seed=i)
        balustrade(b, "z", sx * 15.4, 36.6, 38.0, F2, last=False)
        balustrade(b, "z", sx * 15.4, 48.0, 49.8, F2, first=False)
    balustrade(b, "x", 49.4, x0 + 1.2, x1 - 1.2, F2, first=False, last=False, every=9.8)
    bx(b, -13.4, 13.4, 17.9, 22.3, 49.95, 50.4, GOLD, material="metal")
    bx(b, -13.0, 13.0, 18.2, 22.0, 50.4, 50.5, AEGEAN)
    bx(b, -10.4, 10.4, 12.9, 15.1, 48.6, 48.92, GOLD, collide=False)
    k = Nook(b, 0.0, 50.5, 0.0, 0)
    k.build(capitals("OLYMPUS", 2.9, 24.0, 0.0, 20.1, 0.0, "#ffffff", deep=0.3))
    k.build(capitals("SELF STORAGE", 1.5, 18.6, 0.0, 14.0, -1.58, INK, deep=0.16))


def _upper_walls(b: ArenaArea) -> None:
    """The upper storey: four rooms round the open top of the nave."""
    x0, x1, z0, z1 = UP
    for sx in (-1, 1):
        pierced(b, "z", sx * (x1 - T / 2.0), T, z0, z1, F2, C2, MARBLE, doors=[(-44.0, -36.0, F2 + 6.4), (4.0, 12.0, F2 + 6.4)],
                windows=[(-62.0, -54.0, F2 + 3.4, F2 + 6.4), (-30.0, -22.0, F2 + 3.4, F2 + 6.4), (-9.0, -1.0, F2 + 3.4, F2 + 6.4), (16.0, 22.0, F2 + 3.4, F2 + 7.0)], glass="#bfe4ff")
        lo, hi = sorted((sx * 10.8, sx * (x1 - T)))
        pierced(b, "x", z1 - T / 2.0, T, lo, hi, F2, C2, MARBLE,
                windows=[(sx * 20.0 - 3.6, sx * 20.0 + 3.6, F2 + 3.4, F2 + 6.4), (sx * 37.0 - 3.6, sx * 37.0 + 3.6, F2 + 3.4, F2 + 6.4)], glass="#bfe4ff")
        # the slot's walls, and the one between north room and south
        bx(b, sx * 10.0 - 0.8, sx * 10.0 + 0.8, F2, C2, SLOT[2], SLOT[3], MARBLE)
        lo, hi = sorted((sx * NAVE, sx * (x1 - T)))
        pierced(b, "x", -12.8, P, lo, hi, F2, C2, MARBLE_2, doors=[(sx * 30.0 - 4.0, sx * 30.0 + 4.0, F2 + 6.4)])
        for z in (-60.0, -51.4, -36.4, -21.4, -3.2):
            column(b, sx * NAVE, z, F2, C2, 2.0, ionic=True, yaw=math.pi / 2.0)
        cuts = [-58.8, -52.6, -50.2, -37.6, -35.2, -22.6, -20.2, -13.4]
        if sx < 0:
            cuts = [-58.8, -52.6, -50.2, -37.6, HOARD_GAP[1], -22.6, -20.2, -13.4]
        for lo, hi in zip(cuts[::2], cuts[1::2]):
            balustrade(b, "z", sx * NAVE, lo, hi, F2, first=False, last=False)
        balustrade(b, "z", sx * NAVE, -12.2, -4.4, F2, first=False, last=False)
        a, c = sorted((sx * 10.8, sx * 13.0))
        bx(b, a, c, F2, F2 + 3.0, -2.0, -1.4, MARBLE)
    pierced(b, "x", z0 + T / 2.0, T, x0 + T, x1 - T, F2, C2, MARBLE, doors=[(-4.0, 4.0, F2 + 6.4)],
            windows=[(-42.0, -34.0, F2 + 3.4, F2 + 6.4), (-28.0, -20.0, F2 + 3.4, F2 + 6.4), (20.0, 28.0, F2 + 3.4, F2 + 6.4), (34.0, 42.0, F2 + 3.4, F2 + 6.4)], glass="#bfe4ff")
    balustrade(b, "x", -60.0, -12.8, 12.8, F2, first=False, last=False)
    flight(b, "z", SLOT[3], SLOT[2], SLOT[0], SLOT[1], F2, F3, MARBLE, fill=F2, rise=1.4)


def _summit_deck(b: ArenaArea) -> None:
    """The summit: the upper storey's roof, its cornice, rail and north stair."""
    x0, x1, z0, z1 = rect(UP[0] - 1.0, UP[1] + 1.0, UP[2] - 1.0, UP[3] + 1.0)
    slot = rect(SLOT[0], SLOT[1], SLOT[2], z1)
    plate(b, carve(rect(x0, x1, z0, z1), [slot, OCULUS]), F3, 1.0, MARBLE_2)
    for facing, at, lo, hi in (("x-", UP[0], UP[2], UP[3]), ("x+", UP[1], UP[2], UP[3]), ("z-", UP[2], UP[0], UP[1]), ("z+", UP[3], UP[0], -10.8), ("z+", UP[3], 10.8, UP[1])):
        frieze(b, facing, at, lo, hi, 28.8, 30.9, "ol_key_gold", AEGEAN)
    for sx in (-1, 1):
        balustrade(b, "z", sx * 50.4, z0 + 0.2, z1 - 0.2, F3)
        lo, hi = sorted((sx * 9.2, sx * 49.8))
        balustrade(b, "x", z1 - 0.6, lo, hi, F3, first=sx > 0, last=sx < 0)
        balustrade(b, "z", sx * 9.8, SLOT[2] + 0.2, z1 - 1.2, F3, last=False)
    balustrade(b, "x", z0 + 0.6, -49.8, N_STAIR[1], F3, first=False)
    # the flight up the north face: slabs with nothing under them but cloud
    a, c, n0, n1 = N_STAIR
    for i in range(10):
        lo = a + 2.8 * i
        top = F2 + 1.4 * (i + 1)
        bx(b, lo, lo + 2.8, top - 0.9, top, n0, n1, MARBLE)
        bx(b, lo, lo + 2.8, top - 0.5, top - 0.2, n0 - 0.08, n0, GOLD, collide=False, material="metal")
        if i % 2:
            puff(b, lo + 1.4, (n0 + n1) / 2.0, top - 3.4, 6.4, 2.7, 6.0, CLOUD_HI, 1 + i % 3)
    slab(b, rect(c, 51.0, n0, n1), F3, 1.0, MARBLE_2)
    balustrade(b, "x", n0 + 0.5, c, 50.8, F3)
    balustrade(b, "z", 50.4, n0 + 1.1, z0 + 0.2, F3, first=False, last=False)
    column(b, 46.0, -75.0, F2, C2, 2.0)


# ============================================================ bays and units
class Nook:
    """A corner of the place drawn in a frame of its own: x to the right of
    whoever looks into it, y up from its floor, z out of it towards them, the
    back wall at z = 0.  Turned a quarter at a time (0 faces +z, 1 +x, 2 -z,
    3 -x), like the props and the furniture it is filled with."""

    def __init__(self, b: ArenaArea, x: float, z: float, y: float, q: int):
        self.b, self.x, self.z, self.y, self.q = b, x, z, y, q % 4

    def at(self, lx: float, lz: float) -> Tuple[float, float]:
        yaw = self.q * math.pi / 2.0
        c, s = round(math.cos(yaw)), round(math.sin(yaw))
        return self.x + lx * c + lz * s, self.z - lx * s + lz * c

    def place(self, key: str, lx: float, lz: float, y: float = 0.0, q: int = 0) -> None:
        x, z = self.at(lx, lz)
        place(self.b, key, x, z, self.y + y, (self.q + q) % 4)

    def places(self, *things: Tuple) -> None:
        for thing in things:
            self.place(*thing)

    def build(self, parts: Sequence[cat.Part], lx: float = 0.0, lz: float = 0.0, y: float = 0.0, q: int = 0) -> None:
        x, z = self.at(lx, lz)
        stamp(self.b, parts, x, z, self.y + y, (self.q + q) % 4)

    def rect(self, x0: float, x1: float, z0: float, z1: float) -> Rect:
        ax, az = self.at(x0, z0)
        cx, cz = self.at(x1, z1)
        return rect(ax, cx, az, cz)

    def rig(self, kind: str, lx: float, y: float, lz: float, **params: Any) -> None:
        x, z = self.at(lx, lz)
        rig(self.b, kind, x, self.y + y, z, yaw=self.q * math.pi / 2.0, **params)


ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]


def text(words: str, back: str, ink: str, w: float, h: float) -> str:
    return sign_decal(words, back, ink, w / h)


# how wide each capital is on a grid fourteen high (the letters themselves are
# shapes, ol_g_A and so on, in olympus.js)
GLYPHS = {"A": 11.4, "B": 9.4, "C": 10.1, "D": 10.0, "E": 8.6, "F": 8.5, "G": 10.2, "H": 9.8, "I": 2.2, "J": 7.4, "K": 10.0, "L": 8.3, "M": 12.0, "N": 10.0,
          "O": 10.6, "P": 9.2, "Q": 10.6, "R": 9.8, "S": 9.4, "T": 9.4, "U": 9.8, "V": 10.9, "W": 13.7, "X": 10.4, "Y": 10.4, "Z": 9.5, "&": 10.6,
          "'": 2.2, ".": 2.2, "(": 3.6, ")": 3.6, " ": 5.0}


def capitals(words: str, h: float, room_: float, lx: float, y: float, z: float, ink: str, deep: float = 0.2, m: str = "") -> List[cat.Part]:
    """Raised letters ``h`` high, centred on (lx, y), on the face at ``z``;
    drawn in if they would be longer than ``room_``."""
    k = h / 14.0
    long = sum(GLYPHS[ch] + 2.4 for ch in words) - 2.4
    wide = min(k, room_ / long)
    if wide < k * 0.72:
        k = wide / 0.72
    u, parts = lx - long * wide / 2.0, []
    for ch in words:
        w = GLYPHS[ch] * wide
        if ch == "'":
            parts.append(B(u + w / 2.0, y + k * 3.4, z + deep / 2.0, w, k * 3.6, deep, ink, m=m, ghost=True))
        elif ch == ".":
            parts.append(B(u + w / 2.0, y - k * 7.0, z + deep / 2.0, w, k * 2.2, deep, ink, m=m, ghost=True))
        elif ch in "()":
            s = -1.0 if ch == "(" else 1.0
            parts.append(B(u + w / 2.0 + s * w * 0.2, y - k * 4.6, z + deep / 2.0, 2.2 * wide, k * 9.2, deep, ink, m=m, ghost=True))
            parts += [B(u + w / 2.0 - s * w * 0.2, y + e * k * 5.8 - k * 1.2, z + deep / 2.0, 2.2 * wide, k * 2.4, deep, ink, m=m, ghost=True) for e in (-1.0, 1.0)]
        elif ch != " ":
            parts.append(M("ol_g_" + ("and" if ch == "&" else ch), u + w / 2.0, y - k * 7.0, z + deep / 2.0, w, k * 14.0, deep, ink, m=m, ghost=True))
        u += w + 2.4 * wide
    return parts


def lettered(k: Nook, words: str, y: float, z: float, room_: float, h: float, lx: float = 0.0, ink: str = INK, m: str = "") -> None:
    """Words in raised letters on the face at ``z`` of a nook."""
    k.build(capitals(words, h * 0.86, room_, lx, y, z, ink, m=m))


def bay_of(b: ArenaArea, n: int) -> Nook:
    """Labour ``n``'s bay: I to VI up the west side of the nave from the
    door, VII to XII up the east."""
    side = -1 if n <= 6 else 1
    z0, z1 = BAYS[(n - 1) % 6]
    return Nook(b, side * (CORE_X - T), (z0 + z1) / 2.0, F1, 1 if side < 0 else 3)


def unit_of(b: ArenaArea, n: int) -> Nook:
    """Unit ``n``, under the terrace walk: I to VI down the west stoa from
    the north, VII to XII down the east."""
    side = -1 if n <= 6 else 1
    z0, z1 = [(-66.4, -51.4), (-51.4, -36.4), (-36.4, -21.4), (-10.6, 4.4), (4.4, 19.4), (19.4, 34.4)][(n - 1) % 6]
    return Nook(b, side * CORE_X, (z0 + z1) / 2.0, F1, 3 if side < 0 else 1)


def dress_bay(k: Nook, n: int, title: str, wall: str, floor: str, dec: str, through: bool = False, side: Optional[str] = None) -> None:
    """A bay's paint, floor, number and name."""
    w = 13.7
    if through:
        # (a way through to the unit behind it: the paint stops either side)
        for s in (-1, 1):
            k.build([B(s * 5.45, 0.0, 0.05, 2.8, 12.96, 0.1, wall), B(s * 5.45, 0.0, 0.14, 2.8, 2.4, 0.08, INK), B(s * 5.45, 2.4, 0.16, 2.8, 0.2, 0.12, GOLD, m="metal")])
        k.build([B(0.0, 11.0, 0.05, 8.0, 1.96, 0.1, wall)])
    else:
        k.build([B(0.0, 0.0, 0.05, w, 12.96, 0.1, wall), B(0.0, 0.0, 0.14, w, 2.4, 0.08, INK), B(0.0, 2.4, 0.16, w, 0.2, 0.12, GOLD, m="metal")])
        k.build([B(s * (w / 2.0 - 0.3), 2.6, 0.14, 0.6, 10.3, 0.08, GOLD) for s in (-1, 1)])
    y = 10.9 if through else 10.4
    k.build([B(0.0, y, 0.24, 12.2, 1.9, 0.3, GOLD_DARK, m="metal"), B(0.0, y + 0.15, 0.36, 11.9, 1.6, 0.1, PAPER)])
    lettered(k, title, y + 0.95, 0.4, 11.0, 1.4)
    # the side walls: a lighter coat, and people running round it
    for s in (-1, 1):
        k.build([B(s * 6.94, 0.0, 9.7, 0.07, 12.96, 19.2, floor if side is None else side), B(s * 6.88, 0.0, 9.7, 0.07, 2.4, 19.2, wall), B(s * 6.86, 2.4, 9.7, 0.1, 0.2, 19.2, GOLD, m="metal")])
        k.build([B(s * 6.86, 8.2, z, 4.7, 1.9, 0.08, TERRA, dec="ol_run", turn=1 if s < 0 else 3, ghost=True) for z in (2.5, 7.3, 12.1, 16.9)])
    r = k.rect(-6.95, 6.95, 0.0, 19.4)
    tiled(k.b, r, k.y, floor, dec, 7.0)
    # its number, on a shield over the arch
    x, z = k.at(0.0, 21.2)
    k.build([M("disc", 0.0, 9.3, 21.3, 3.2, 3.2, 0.5, GOLD, m="metal", ghost=True), M("disc", 0.0, 9.6, 21.5, 2.6, 2.6, 0.36, AEGEAN, ghost=True)])
    k.build(capitals(ROMAN[n], 1.3, 1.9, 0.0, 10.9, 21.66, "#ffffff", deep=0.12))
    for lx in (-3.6, 3.6):
        x, z = k.at(lx, 11.0)
        lantern_on(k.b, x, C1, z, 2.4)


def dress_unit(k: Nook, n: int, owner: str, line: str, shutter: str, wall: str, floor: str, dec: str, through: bool = False) -> None:
    """A unit's walls, its shutter rolled up, and whose it is."""
    for s in (-1, 1):
        k.build([B(s * 7.1, 0.0, 4.1, 0.8, 12.2, 8.2, MARBLE_2)])
        k.build([B(s * 7.1, 0.0, 8.35, 1.2, 12.2, 0.7, shutter, m="metal")])
    if through:
        for s in (-1, 1):
            k.build([B(s * 5.2, 0.0, 0.05, 3.0, 12.9, 0.1, wall)])
        k.build([B(0.0, 11.0, 0.05, 7.4, 1.9, 0.1, wall)])
    else:
        k.build([B(0.0, 0.0, 0.05, 13.4, 12.9, 0.1, wall)])
    # the box the shutter rolls into, a foot of it still showing
    k.build([B(0.0, 12.2, 7.9, 15.0, 2.2, 1.8, MARBLE), B(0.0, 10.7, 7.9, 13.2, 1.5, 0.3, shutter, dec="ol_shutter", ghost=True),
             B(0.8, 12.36, 8.85, 12.2, 1.9, 0.16, PAPER), B(3.4 if through else 0.0, 10.8 if through else 7.2, 0.16, 6.2, 2.1 if through else 2.8, 0.14, INK, dec=text(line, INK, "#ffe27a", 6.2, 2.1 if through else 2.8))])
    lettered(k, owner, 13.3, 8.93, 11.4, 1.5, lx=0.8)
    for s in (-1, 1):
        k.build([B(s * 6.66, 0.0, 4.0, 0.08, 12.0, 7.8, wall), B(s * 6.6, 0.0, 4.0, 0.08, 1.6, 7.8, shutter), B(s * 6.58, 6.6, 4.1, 5.0, 1.3, 0.08, wall, dec="ol_key_white", turn=1 if s < 0 else 3, ghost=True)])
    k.build([M("disc", -6.2, 12.2, 9.0, 2.4, 2.4, 0.3, GOLD, ghost=True)])
    k.build(capitals(ROMAN[n], 1.2, 1.8, -6.2, 13.4, 9.13, INK, deep=0.12))
    k.build([B(0.0, 12.0, 4.0, 9.0, 0.24, 0.6, LAMP, m="neon", ghost=True), B(0.0, 12.2, 4.0, 9.6, 0.3, 1.0, STEEL)])
    k.build([B(s * 6.0, 12.2, 4.0, 1.6, 0.3, 0.4, STEEL) for s in (-1, 1)])
    tiled(k.b, k.rect(-6.7, 6.7, 0.0, 8.7), k.y, floor, dec, 7.0)


# ================================================================== floors
def pave(b: ArenaArea, area: Rect, holes: Sequence[Rect], y: float, colour: str, dec: str, size: float = 8.0) -> None:
    """A floor's covering, cut round whatever is let into the floor."""
    for r in carve(area, list(holes)):
        if r[1] - r[0] > 0.3 and r[3] - r[2] > 0.3:
            tiled(b, r, y, colour, dec, size)


def _floors(b: ArenaArea) -> None:
    """What the Heap is paved and roofed with, floor by floor."""
    inn = CORE_X - T
    # the Hall: the nave, the passage across, the back corridor
    floor_of(b, rect(-12.7, 12.7, HALL_N + T, 34.4), F1, MARBLE, "ol_octagon", 8.0, border=AEGEAN, key="ol_key_gold", wide=1.8)
    for sx in (-1, 1):
        a, c = sorted((sx * 15.0, sx * inn))
        tiled(b, rect(a, c, CROSS[0] + 0.5, CROSS[1] - 0.5), F1, TERRA_LIGHT, "ol_check", 5.0)
        ceiling(b, rect(a, c, CROSS[0] + 0.5, CROSS[1] - 0.5), C1, MARBLE, "ol_coffer", 9.6)
        for z0, z1 in BAYS:
            ceiling(b, rect(a, c, z0 + 0.5, z1 - 0.5), C1, MARBLE, "ol_coffer", 9.6)
    ceiling(b, rect(-12.8, 12.8, -1.9, 34.3), C1, MARBLE, "ol_coffer", 6.4)
    pave(b, rect(-inn, inn, -86.4, HALL_N), [rect(HALL_DOWN[0] - 0.1, HALL_DOWN[1], -86.4, HALL_DOWN[3]), HALL_UP], F1, AEGEAN_LIGHT, "ol_check", 8.0)
    ceiling(b, rect(-inn, inn, -77.9, HALL_N - 0.1), C1, MARBLE, "ol_coffer", 9.8)
    for lo, hi in ((-34.2, -5.8), (5.8, 34.2)):
        frieze(b, "z-", HALL_N, lo, hi, F1 + 7.6, F1 + 9.8, "ol_run", TERRA)
    # the stoas
    for sx in (-1, 1):
        a, c = sorted((sx * 44.7, sx * 60.0))
        floor_of(b, rect(a, c, -88.0, 36.0), F1, MARBLE, "ol_octagon", 7.0, border=TERRA, key="ol_key_white", wide=1.6)
        a, c = sorted((sx * 36.0, sx * 44.7))
        for z0, z1 in ((-88.0, -66.6), (-21.2, -10.8), (34.6, 36.0)):
            tiled(b, rect(a, c, z0, z1), F1, MARBLE, "ol_octagon", 7.0)
        a, c = sorted((sx * 36.0, sx * 56.0))
        ceiling(b, rect(a, c, -83.4, 32.0), C1, MARBLE, "ol_coffer", 9.6)
        board(b, "x-" if sx < 0 else "x+", sx * 36.0, -82.8, F1 + 3.4, 6.0, 6.0, dec="ol_map" if sx < 0 else "ol_manual", frame=GOLD)
    # the terrace walk, and the landing over the gate
    pave(b, rect(HEAP[0], HEAP[1], HEAP[2], HEAP[3]), [UP, HALL_UP], F2, TERRA_LIGHT, "ol_tessera", 9.0)
    tiled(b, rect(-15.0, 15.0, 36.0, 49.0), F2, TERRA_LIGHT, "ol_tessera", 9.0)
    mosaic(b, 0.0, 42.2, F2, 9.0, "ol_mos_sun")
    mosaic(b, 0.0, -78.6, F2, 9.0, "ol_mos_compass")
    # the upper rooms
    for sx, south, north in ((-1, ("#f0d8a0", "ol_wood"), (ROSE_LIGHT, "ol_check")), (1, ("#e8b89a", "ol_check"), ("#b8a8e8", "ol_tessera"))):
        a, c = sorted((sx * 14.0, sx * 48.4))
        pave(b, rect(a, c, -12.3, 24.4), [], F2, south[0], south[1], 8.0)
        pave(b, rect(a, c, -68.4, -13.3), [], F2, north[0], north[1], 8.0)
        a, c = sorted((sx * 10.8, sx * 14.0))
        tiled(b, rect(a, c, -1.4, 24.4), F2, south[0], south[1], 8.0)
    tiled(b, rect(-14.0, 14.0, -68.4, -60.4), F2, AEGEAN_LIGHT, "ol_check", 7.0)
    for r, colour, dec in ((rect(-48.4, -14.6, -68.4, -13.4), ROSE_LIGHT, "ol_coffer_rose"), (rect(14.6, 48.4, -68.4, -13.4), "#7a6ad8", "ol_stars"), (rect(-14.5, 14.5, -68.4, -44.1), MARBLE, "ol_coffer"), (rect(-14.5, 14.5, -31.9, -2.1), MARBLE, "ol_coffer"),
                           (rect(-14.5, -6.1, -44.0, -32.0), MARBLE, "ol_coffer"), (rect(6.1, 14.5, -44.0, -32.0), MARBLE, "ol_coffer"), (rect(-48.4, -10.9, -12.2, 24.3), MARBLE, "ol_coffer"), (rect(10.9, 48.4, -12.2, 24.3), MARBLE, "ol_coffer_red")):
        ceiling(b, r, C2, colour, dec, 9.0)
    _upper_paint(b)
    # the summit
    pave(b, rect(-49.9, 49.9, -69.9, 25.9), [rect(-10.2, 10.2, -2.0, 26.0), rect(-26.0, 26.0, -66.0, -10.0)], F3, MARBLE, "ol_marble", 9.0)


def _upper_paint(b: ArenaArea) -> None:
    """The four upper rooms, each in its owner's colours; shutters outside."""
    lo, hi = F2 + 3.4, F2 + 6.4
    for sx in (-1, 1):
        side, at = ("x+", -48.4) if sx < 0 else ("x-", 48.4)
        xa, xb = sorted((sx * 14.0, sx * 48.4))
        north = [(side, at, -68.4, -13.3, [(-44.0, -36.0, F2, hi), (-62.0, -54.0, lo, hi), (-30.0, -22.0, lo, hi)]),
                 ("z+", -68.4, xa, xb, [sorted((sx * 42.0, sx * 34.0)) + [lo, hi], sorted((sx * 28.0, sx * 20.0)) + [lo, hi]]),
                 ("z-", -13.3, xa, xb, [(sx * 30.0 - 4.0, sx * 30.0 + 4.0, F2, hi)])]
        xc, xd = sorted((sx * 10.8, sx * 48.4))
        south = [(side, at, -12.3, 24.4, [(4.0, 12.0, F2, hi), (-9.0, -1.0, lo, hi), (16.0, 22.0, lo, F2 + 7.0)]),
                 ("z-", 24.4, xc, xd, [(sx * 20.0 - 3.6, sx * 20.0 + 3.6, lo, hi), (sx * 37.0 - 3.6, sx * 37.0 + 3.6, lo, hi)]),
                 ("z+", -12.3, xa, xb, [(sx * 30.0 - 4.0, sx * 30.0 + 4.0, F2, hi)]),
                 ("x-" if sx < 0 else "x+", sx * 10.8, -1.4, 24.4, [])]
        if sx < 0:
            paint(b, north, F2, C2, "#f8b4ca", "#b8447a", ROSE_DARK, "ol_palm")
            paint(b, south, F2, C2, "#a4dccc", AEGEAN_DARK, AEGEAN, "ol_key_gold")
        else:
            paint(b, north, F2, C2, "#7a6ad8", "#40357e", "#5a4fb8", "ol_key_white")
            paint(b, south, F2, C2, "#e05a40", "#5a1a14", "#8a2a1c", "ol_dog_white")
        out, face = ("x-", -50.0) if sx < 0 else ("x+", 50.0)
        for a, c, spring in ((-62.0, -54.0, hi), (-30.0, -22.0, hi), (-9.0, -1.0, hi), (16.0, 22.0, F2 + 7.0)):
            shutters(b, out, face, a, c, lo, spring)
        for mid in (20.0, 37.0):
            shutters(b, "z+", 26.0, sx * mid - 3.6, sx * mid + 3.6, lo, hi)
        for a, c in ((20.0, 28.0), (34.0, 42.0)):
            shutters(b, "z-", -70.0, *sorted((sx * a, sx * c)), lo, hi)


# ================================================== the Hall of Labours, 1 to 12
def _labours(b: ArenaArea) -> None:
    """One bay to a labour, with what was left over from it."""
    # I, the lion: its rug, and the post it sharpened its claws on
    k = bay_of(b, 1)
    dress_bay(k, 1, "NEMEAN LION", "#b8402a", TERRA_LIGHT, "ol_tessera", side="#f4cfa0")
    k.build([R(0.0, 0.02, 9.0, 5.0, 0.3, 7.4, "#d8a24a", ghost=True), *[R(sx * 3.0, 0.02, z, 2.4, 0.24, 1.6, "#d8a24a", ghost=True) for sx in (-1, 1) for z in (6.4, 11.8)],
             R(0.0, 0.02, 13.6, 3.4, 0.4, 2.2, "#8a4a1c", ghost=True), R(0.0, 0.3, 13.8, 2.0, 1.2, 2.0, "#e0b05a"), B(-0.5, 0.96, 14.82, 0.3, 0.3, 0.06, INK, ghost=True), B(0.5, 0.96, 14.82, 0.3, 0.3, 0.06, INK, ghost=True)])
    k.build([B(0.0, 0.0, 0.0, 2.8, 0.4, 2.8, WOOD_DARK), C(0.0, 0.4, 0.0, 1.7, 7.0, 1.7, "#c8a070", dec="ea_wicker", wrap=True), R(0.0, 7.4, 0.0, 2.6, 0.6, 2.6, RED)], 5.2, 3.0)
    k.build([B(0.0, 0.0, 0.0, 3.0, 2.0, 0.2, PAPER, dec=text("CLAWS OUT", PAPER, INK, 3.0, 2.0))], 5.2, 0.5, 4.0)
    k.places(("shield_stand", -5.0, 2.2), ("helmet_stand", -5.2, 6.0), ("marble_foot", -4.6, 15.4, 0.0, 1), ("golden_apples", 5.0, 16.4))
    # II, the hydra: you cut one off, two more are delivered
    k = bay_of(b, 2)
    dress_bay(k, 2, "HYDRA", "#1f7a5a", "#bfe0c0", "ol_marble", through=True)
    for s in (-1, 1):
        rx, rz = k.at(s * 5.2, 9.6)
        rack(b, "x", rz, *sorted((k.at(s * 5.2, 4.4)[0], k.at(s * 5.2, 15.0)[0])), F1, (0.5, 5.0), 2.8, post=LEAF_DARK, bay=5.0)
    k.places(("hydra_plush", -5.2, 6.4, 0.5, 1), ("hydra_plush", -5.2, 9.8, 0.5, 1), ("hydra_plush", -5.2, 13.0, 5.0, 1), ("hydra_plush", -5.2, 6.6, 5.0, 1), ("hydra_plush", 5.2, 12.8, 0.5, 3),
             ("brazier", 5.2, 6.6, 0.5), ("hydra_plush", 5.2, 9.6, 5.0, 3), ("bin", 5.4, 17.0))
    k.build([B(0.0, 0.0, 0.0, 6.0, 1.4, 0.2, RED, dec=text("GROWS BACK! 2 FOR 1", RED, "#ffffff", 6.0, 1.4), ghost=True)], 0.0, 0.52, 9.2)
    # III, the hind: antlers you could hang a cloak on
    k = bay_of(b, 3)
    dress_bay(k, 3, "GOLDEN HIND", "#2f6a34", GRASS, "ol_hedge", side="#d8ecb8")
    k.build([M("shield", 0.0, 4.6, 0.3, 3.0, 3.6, 0.4, WOOD_DARK), M("ol_antler", 0.0, 6.4, 1.0, 7.4, 4.0, 2.4, GOLD, m="metal", ghost=True), R(0.0, 5.0, 1.0, 1.5, 1.9, 1.3, "#c8843a")])
    k.build([B(0.0, 0.0, 0.0, 6.4, 0.3, 4.4, FLAME, dec="ea24_hay", wrap=True)], 0.0, 4.4)
    k.build(fx.raised_bed(5.0, 2.6, plants=LEAF, wood=MARBLE_2), -4.2, 13.0, q=1)
    k.places(("hay_bale", -4.2, 2.6), ("hay_bale", 4.8, 3.0, 0.0, 1), ("laurel_pot", 5.2, 9.4), ("milk_pail", 1.6, 4.6, 0.3), ("laurel_pot", 5.4, 17.0), ("quiver", 5.4, 6.4))
    # IV, the boar, delivered alive; the king who ordered it is in the jar
    k = bay_of(b, 4)
    dress_bay(k, 4, "ERYMANTHIAN BOAR", "#8a3a5a", "#f0c8a0", "ol_check")
    k.build([B(0.0, 0.0, 0.0, 6.4, 0.5, 6.4, WOOD_DARK), M("ol_pithos", 0.0, 0.5, 0.0, 6.0, 7.0, 6.0, TERRA, dec="ol_pot_red", wrap=True)], 0.0, 5.0)
    k.build([R(sx * 0.7, 7.0, 0.0, 1.0, 2.6, 1.0, "#3a3d42", ghost=True) for sx in (-1, 1)] + [R(sx * 0.7, 9.4, 0.2, 1.1, 0.4, 1.5, "#3a3d42", ghost=True) for sx in (-1, 1)], 0.0, 5.0)
    k.build([B(0.0, 0.0, 0.0, 5.0, 1.3, 0.2, PAPER, dec=text("IS IT GONE?", PAPER, INK, 5.0, 1.3)), B(0.0, -0.9, 0.0, 0.3, 0.9, 0.2, WOOD_DARK)], 0.0, 9.2, 0.9)
    k.places(("runners_amphora", -5.0, 3.0), ("black_hydria", -5.2, 6.2), ("runners_amphora", 5.0, 3.4), ("apple_basket", 5.2, 10.6), ("black_hydria", 5.4, 16.6), ("cornucopia", -4.8, 15.6, 0.0, 1))
    # V, the stables: a broom each, and the tap for the river
    k = bay_of(b, 5)
    dress_bay(k, 5, "AUGEAN STABLES", "#c8862a", "#d8b070", "ol_wood", side="#f6e0a8")
    k.build([M("ol_wheel", 0.0, 3.0, 0.9, 5.6, 5.6, 0.8, RED, m="metal"), C(0.0, 5.3, 0.0, 1.0, 1.0, 1.0, IRON, m="metal"), B(-4.6, 4.6, 0.4, 4.4, 1.2, 0.5, SEA, m="metal"), B(4.6, 4.6, 0.4, 4.4, 1.2, 0.5, SEA, m="metal")])
    k.build([B(0.0, 0.0, 0.0, 5.0, 1.2, 0.2, SEA_DARK, dec=text("RIVER: ON / OFF", SEA_DARK, "#ffffff", 5.0, 1.2))], 0.0, 0.3, 1.6 + 7.4)
    for s in (-1, 1):
        k.build([B(0.0, 0.0, 0.0, 5.6, 3.2, 0.4, WOOD), B(0.0, 3.2, 0.0, 5.8, 0.3, 0.6, WOOD_DARK)], s * 4.0, 10.6)
    k.places(("broomstick", -5.8, 2.6), ("broomstick", -4.2, 2.6), ("broomstick", 5.8, 2.6), ("wheelbarrow", 3.6, 6.4, 0.0, 1), ("milk_pail", -5.4, 8.6), ("washtub", -3.0, 14.4), ("hay_bale", 4.4, 13.6), ("milk_pail", 5.6, 17.0))
    # VI, the birds: bronze beaks, and the rattle that frightened them
    k = bay_of(b, 6)
    dress_bay(k, 6, "STYMPHALIAN BIRDS", "#1c62c0", AEGEAN_LIGHT, "ol_check", side="#d8ecff")
    k.build([C(0.0, 0.0, 0.0, 0.7, 10.0, 0.7, WOOD_DARK), B(0.0, 6.4, 0.0, 6.4, 0.4, 0.4, WOOD), B(0.0, 9.0, 0.0, 4.4, 0.4, 0.4, WOOD)], 0.0, 4.0)
    for i, (lx, y) in enumerate(((-2.6, 6.8), (-0.9, 6.8), (2.2, 6.8), (-1.4, 9.4), (1.3, 9.4))):
        k.build([B(0.0, 0.0, 0.0, 0.9, 1.0, 1.4, BRONZE, m="metal"), B(0.0, 0.9, 0.5, 0.7, 0.7, 0.7, GOLD_DARK, m="metal"), B(0.0, 1.0, 1.0, 0.2, 0.24, 0.6, GOLD, m="metal"), B(0.0, 0.4, -0.9, 0.7, 0.16, 0.8, GOLD_DARK, m="metal")], lx, 4.0, y)
    k.places(("birdcage", -5.4, 2.6), ("birdcage", 5.4, 2.6), ("birdcage", 5.2, 8.0), ("owl_statue", -5.0, 7.0), ("birdcage", -5.4, 16.6), ("sundial", 4.8, 15.4))
    # VII, the bull: a mechanical one, for practice
    k = bay_of(b, 7)
    dress_bay(k, 7, "CRETAN BULL", "#c8382c", "#f4d8b0", "ol_tessera")
    k.build([C(0.0, 0.0, 0.0, 11.0, 0.7, 11.0, "#1c62c0"), C(0.0, 0.7, 0.0, 9.6, 0.3, 9.6, "#4a94ea")], 0.0, 7.6)
    k.build([B(0.0, 0.0, 0.0, 5.0, 1.5, 0.2, "#ffc81e", dec=text("8 SECONDS = 1 OBOL", "#ffc81e", INK, 5.0, 1.5))], 0.0, 0.3, 7.6)
    k.places(("punch_bag", -5.6, 1.8), ("dumbbells", 5.4, 2.0), ("dumbbells", 5.4, 14.4), ("shield_stand", 5.0, 16.8, 0.0, 3), ("first_aid", -5.6, 15.0))
    # VIII, the mares that ate people
    k = bay_of(b, 8)
    dress_bay(k, 8, "MARES OF DIOMEDES", "#5a3a8a", "#d8c8e8", "ol_marble", through=True)
    for s in (-1, 1):
        k.build([B(0.0, 0.0, 0.0, 2.4, 2.0, 7.0, WOOD), B(0.0, 2.0, 0.0, 1.8, 0.1, 6.4, FLAME, dec="ea24_hay", wrap=True)], s * 5.4, 8.6)
        k.build([B(0.0, 0.0, 0.0, 0.3, 2.0, 4.6, PAPER, dec="", turn=0)], s * 6.7, 8.6, 5.4)
        k.build([B(0.0, 0.0, 0.0, 4.4, 1.8, 0.2, PAPER, dec=text("NO FINGERS", PAPER, RED, 4.4, 1.8))], s * 6.5, 8.6, 5.5, q=1 if s < 0 else 3)
    k.places(("hay_bale", -5.2, 2.6), ("first_aid", 5.4, 3.0), ("chariot_wheel", 5.6, 15.0, 0.0, 3), ("milk_churn", -5.6, 14.4), ("chariot_wheel", -5.4, 17.4, 0.0, 1))
    # IX, the belt
    k = bay_of(b, 9)
    dress_bay(k, 9, "HIPPOLYTA'S BELT", "#d9588c", ROSE_LIGHT, "ol_check")
    k.build([B(0.0, 6.0, 0.3, 10.0, 0.4, 0.4, WOOD_DARK), *[B(-4.4 + i * 1.75, 2.8 + (i % 2) * 0.4, 0.42, 0.5, 3.4 - (i % 2) * 0.4, 0.16, (RED, GOLD, AEGEAN, WINE, LEAF, TERRA)[i], ghost=True) for i in range(6)],
             *[B(-4.4 + i * 1.75, 2.7 + (i % 2) * 0.4, 0.5, 0.8, 0.8, 0.2, GOLD, m="metal", ghost=True) for i in range(6)]])
    k.build(fx.table(6.0, 3.0, top=ROSE_DARK, legs=GOLD_DARK), 0.0, 7.4)
    k.places(("dress_form", -5.2, 5.0), ("dress_form", 5.2, 4.4), ("quiver", 4.8, 9.4), ("hatbox", -1.4, 7.4, fx.TABLE_TOP), ("prop_crown", 1.4, 7.4, fx.TABLE_TOP), ("shield_stand", -5.0, 15.0, 0.0, 1), ("dress_form", 5.0, 16.4))
    # X, Geryon's cattle, and what he wore: three collars, six sleeves
    k = bay_of(b, 10)
    dress_bay(k, 10, "CATTLE OF GERYON", "#8a5a2a", "#e0c090", "ol_wood")
    k.build([B(0.0, 8.6, 0.5, 10.0, 0.3, 0.4, WOOD_DARK), R(0.0, 2.6, 0.7, 7.6, 5.6, 0.9, "#7c2b60", ghost=True), *[B(x, 8.0, 0.8, 1.6, 0.6, 1.0, GOLD, ghost=True) for x in (-2.4, 0.0, 2.4)],
             *[R(s * (4.4 + i * 0.2), 3.4 + i * 1.5, 0.6, 1.4, 1.2, 0.7, "#8f3a72", ghost=True) for s in (-1, 1) for i in range(3)], *[S(0.0, 3.2 + i * 1.2, 1.16, 0.4, 0.4, 0.2, GOLD, m="metal", ghost=True) for i in range(4)]])
    k.places(("milk_churn", -5.4, 2.4), ("milk_churn", -5.4, 4.6), ("milk_churn", 5.4, 3.0), ("milk_pail", 4.0, 5.0), ("butter_churn", 5.4, 9.0), ("cheese_wheel", -4.8, 9.8), ("cheese_wheel", -4.8, 9.8, 1.1), ("milk_churn", 5.4, 16.8))
    # XI, the tree at the end of the world
    k = bay_of(b, 11)
    dress_bay(k, 11, "GOLDEN APPLES", "#17707c", GRASS, "ol_hedge", side="#bfe8e0")
    k.build([C(0.0, 0.0, 0.0, 6.6, 1.0, 6.6, MARBLE_2), C(0.0, 1.0, 0.0, 5.6, 0.2, 5.6, GRASS_DARK), B(0.0, 1.2, 0.0, 1.3, 4.2, 1.2, WOOD), B(0.4, 5.0, 0.0, 0.8, 2.0, 0.8, WOOD),
             M("ol_crown", 0.0, 5.6, 0.0, 8.4, 5.4, 8.0, LEAF, ghost=True), M("ol_crown", 1.0, 7.4, 0.8, 6.0, 3.8, 6.0, "#6cc24a", ghost=True),
             *[S(x, y, z, 0.9, 0.9, 0.9, GOLD, m="metal", ghost=True) for x, y, z in ((-3.4, 7.0, 1.6), (3.6, 7.6, 1.0), (0.4, 6.0, 3.9), (-1.6, 8.8, 3.0), (2.2, 9.4, 2.6), (-2.6, 9.6, 1.4), (-0.6, 5.6, 3.6))]], 0.0, 6.4)
    k.places(("golden_apples", -5.2, 3.0), ("golden_apples", 5.0, 9.6), ("step_ladder", 4.6, 3.4, 0.0, 1), ("golden_apples", -5.0, 12.0), ("sphinx_cub", -5.0, 16.2, 0.0, 1), ("golden_apples", 5.2, 16.8))
    # XII, the dog: gone home, his things kept
    k = bay_of(b, 12)
    dress_bay(k, 12, "CERBERUS (ON LOAN)", "#4a3f86", "#c8bce8", "ol_check")
    k.build([B(0.0, 0.0, 0.0, 9.0, 0.6, 6.4, WOOD_DARK), R(0.0, 0.6, 0.0, 8.2, 0.7, 5.6, RED), *[B(s * 4.2, 0.6, 0.0, 0.6, 1.6, 6.4, WOOD) for s in (-1, 1)], B(0.0, 0.6, -2.9, 7.8, 2.2, 0.6, WOOD),
             M("bone", 1.6, 1.3, 0.6, 2.4, 0.9, 0.5, CREAM), B(0.0, 1.3, -2.56, 4.0, 1.2, 0.1, PAPER, dec=text("GOOD BOYS", PAPER, INK, 4.0, 1.2))], 0.0, 4.2)
    k.build([B(0.0, 6.8, 0.3, 8.0, 0.3, 0.4, WOOD_DARK), *[B(x, 3.6, 0.42, 0.3, 3.2, 0.16, c, ghost=True) for x, c in ((-2.6, RED), (0.0, AEGEAN), (2.6, GOLD))], *[M("ring", x, 3.0, 0.5, 1.5, 0.4, 0.5, c, ghost=True) for x, c in ((-2.6, RED), (0.0, AEGEAN), (2.6, GOLD))]])
    k.places(("dog_bowl", -3.4, 10.4), ("dog_bowl", 0.0, 10.4), ("dog_bowl", 3.4, 10.4), ("poppy_pot", 5.6, 16.4), ("obol_urn", -5.6, 15.4))


# ================================================================ units to let
def _units(b: ArenaArea) -> None:
    """Twelve lock-ups in the stoas, let to people you have heard of."""
    k = unit_of(b, 1)
    dress_unit(k, 1, "ICARUS & SON", "SLIGHTLY USED. ONE PREVIOUS FLIGHT", "#ff9a2a", "#8ac8f8", "#fff0d0", "ol_check")
    k.build(fx.table(5.0, 2.4, top=WOOD_LIGHT, legs=WOOD_DARK), 0.0, 1.9)
    k.build([C(0.0, 0.0, 0.0, 1.0, 2.2, 1.0, "#ffb43a"), C(0.0, 2.2, 0.0, 0.6, 0.5, 0.6, FOAM), B(0.0, 0.6, 0.5, 0.9, 1.0, 0.06, FOAM, dec=text("SUN 5000", FOAM, "#d8382c", 1.0, 1.0))], -1.6, 1.8, fx.TABLE_TOP)
    k.places(("wax_wings", -4.8, 1.6), ("wax_wings", 4.8, 1.6), ("candelabra", 1.4, 1.8, fx.TABLE_TOP), ("wax_wings", 4.8, 5.8, 0.0, 3), ("lantern", -5.4, 6.0))
    k = unit_of(b, 2)
    dress_unit(k, 2, "MIDAS", "PLEASE DO NOT SHAKE HANDS", GOLD, "#7c2b60", GOLD, "ol_tessera")
    k.build([R(0.0, 0.0, 0.0, 2.0, 1.2, 2.4, GOLD, m="metal"), R(0.0, 1.0, 0.8, 0.7, 1.4, 0.7, GOLD, m="metal"), B(0.0, 2.0, 1.3, 0.4, 0.3, 0.6, GOLD_DARK, m="metal"), B(0.0, -1.0, 0.0, 2.6, 1.0, 3.0, MARBLE_2)], 0.0, 2.2, 1.0)
    k.places(("throne", -4.8, 2.0), ("nectar_jug", 3.0, 1.6), ("obol_urn", 4.8, 1.8), ("goblet", 5.4, 4.6), ("nectar_jug", 5.4, 6.4), ("treasure_chest", -4.8, 6.0, 0.0, 1), ("golden_apples", 2.4, 5.4))
    k = unit_of(b, 3)
    dress_unit(k, 3, "ACHILLES", "LEFT ONES ONLY. HEEL WORN", RED, "#1c62c0", "#f4e6c8", "ol_marble")
    k.build([B(0.0, 0.0, 0.0, 6.0, 2.0, 2.4, MARBLE_2), B(0.0, 2.0, -0.5, 6.0, 1.4, 1.4, MARBLE)], 0.0, 1.5)
    k.places(("left_sandal", -1.6, 2.1, 2.0, 1), ("left_sandal", 1.6, 2.1, 2.0, 1), ("helmet_stand", -5.2, 1.8), ("shield_stand", 5.0, 1.6), ("left_sandal", 5.2, 5.6), ("trident", -5.4, 5.6))
    k = unit_of(b, 4)
    dress_unit(k, 4, "ORPHEUS", "DO NOT LOOK BACK", "#8a45b8", "#2c2454", "#c8bce8", "ol_check")
    k.places(("lyre", -5.0, 1.8), ("harp", -1.6, 1.4), ("lyre", 1.8, 1.8), ("harp", 5.0, 1.8, 0.0, 3), ("lyre", 5.2, 5.6, 0.0, 3), ("poppy_pot", -5.4, 6.0))
    k.build([B(0.0, 10.4, 0.0, 6.4, 1.4, 0.2, RED, dec=text("I SAID DON'T", RED, "#ffffff", 6.4, 1.4))], 0.0, 7.0, 0.0, q=2)
    k = unit_of(b, 5)
    dress_unit(k, 5, "PERSEUS", "BAG: DO NOT OPEN. NOT JOKING", "#4aa89a", "#f4d8b0", "#bfe0d8", "ol_check", through=True)
    k.build([R(0.0, 0.0, 0.0, 2.2, 2.4, 1.8, WOOD_DARK), R(0.0, 2.2, 0.0, 1.0, 0.6, 0.8, WOOD), B(0.0, 0.6, 0.92, 1.6, 1.0, 0.06, PAPER, dec=text("HEAD", PAPER, INK, 1.6, 1.0))], 5.4, 1.8)
    k.places(("sandal_box", -5.4, 1.8), ("helmet_stand", -5.4, 5.6), ("sandal_box", 5.4, 5.4))
    k = unit_of(b, 6)
    dress_unit(k, 6, "ODYSSEUS", "BACK SOON", AEGEAN, "#e0b070", "#d8c090", "ol_wood")
    k.build([B(0.0, 0.0, 0.0, 5.0, 0.6, 5.0, WOOD, dec="ol_wood", wrap=True), C(0.0, 0.6, 0.0, 0.4, 7.4, 0.4, WOOD_DARK), B(0.0, 3.0, 0.1, 4.2, 4.0, 0.16, CREAM, dec="ol_stripe_red", ghost=True)], 0.0, 3.4)
    k.places(("oars", -5.4, 1.4), ("rope_coil", -4.8, 4.4), ("suitcase", 4.6, 1.6), ("suitcase", 5.4, 4.0, 0.0, 3), ("oars", 5.6, 6.6), ("sleepy_sheep", -4.8, 6.8, 0.0, 1))
    k = unit_of(b, 7)
    dress_unit(k, 7, "JASON", "FLEECE: DRY CLEAN ONLY", "#d8a030", "#17707c", "#c8e0d0", "ol_check")
    k.places(("fleece", -4.6, 1.6), ("fleece", 0.0, 1.6), ("oars", 3.4, 1.4), ("fleece", 5.0, 5.2, 0.0, 3), ("treasure_chest", 5.2, 1.8), ("rope_coil", -5.0, 5.8))
    k = unit_of(b, 8)
    dress_unit(k, 8, "THESEUS", "SAME SHIP? DISCUSS", "#c8382c", "#fbf4e2", "#e0c090", "ol_wood", through=False)
    k.build([B(0.0, y, 0.0, 6.4, 0.5, 1.6, c, dec="ol_wood") for y, c in ((0.0, WOOD_LIGHT), (0.5, WOOD), (1.0, WOOD_LIGHT), (1.5, WOOD_DARK))], 0.0, 1.4)
    k.places(("thread_ball", -4.8, 1.8), ("thread_ball", 0.0, 1.4, 2.0), ("thread_ball", 5.2, 2.0), ("toolbox", 1.8, 1.4, 2.0), ("oars", 5.6, 5.6), ("helmet_stand", -5.4, 5.8))
    k = unit_of(b, 9)
    dress_unit(k, 9, "CYCLOPS OPTICIANS", "BETTER WITH ONE? OR WITH ONE?", "#2ab0a8", "#f4f8ff", "#bfe4ff", "ol_check")
    k.build([B(0.0, 3.0, 0.2, 4.6, 5.0, 0.3, STEEL), B(0.0, 3.2, 0.36, 4.2, 4.6, 0.06, "#ffffff", dec="ol_eyechart")])
    k.build([C(0.0, 0.0, 0.0, 1.4, 0.3, 1.4, IRON, m="metal"), C(0.0, 0.3, 0.0, 0.3, 4.0, 0.3, IRON, m="metal"), M("ring", 0.0, 4.2, 0.0, 2.8, 0.5, 2.8, GOLD, m="metal"), C(0.0, 4.3, 0.0, 2.2, 0.2, 2.2, "#cfeaff", m="glass", a=0.5, ghost=True)], 4.4, 2.0)
    k.places(("sleepy_sheep", -5.0, 2.0, 0.0, 1), ("sleepy_sheep", -5.0, 5.4, 0.0, 1), ("telescope", 4.8, 5.8, 0.0, 3), ("armchair", 0.6, 4.4, 0.0, 2), ("cheese_wheel", 6.0, 3.4))
    k = unit_of(b, 10)
    dress_unit(k, 10, "THE SPHINX", "ANSWER, OR BE LUNCH", "#e0b070", "#c86a2a", "#f0dca6", "ol_tessera")
    k.build([B(0.0, 0.0, 0.0, 4.4, 1.6, 2.4, STONE_DARK), B(0.0, 1.6, 0.0, 4.0, 0.2, 2.0, GOLD)], 0.0, 1.6)
    k.build([B(0.0, 3.4, 0.14, 10.0, 1.4, 0.1, "#c86a2a", dec=text("4 LEGS, 2 LEGS, 3 LEGS...", "#c86a2a", "#ffe8c0", 10.0, 1.4), ghost=True)])
    k.places(("sphinx_cub", -5.0, 2.2), ("sphinx_cub", 0.0, 1.6, 1.8), ("sphinx_cub", 5.0, 2.2), ("scroll_basket", -5.4, 6.2), ("sphinx_cub", 5.0, 6.0, 0.0, 3))
    k = unit_of(b, 11)
    dress_unit(k, 11, "THE GAMES", "SPEARS POINT DOWN PLEASE", LEAF, "#3f9c42", "#e8a890", "ol_check", through=True)
    k.build([B(-5.2, 0.0, 1.5, 2.8, 2.2, 2.4, MARBLE, dec=text("I", MARBLE, GOLD_DARK, 2.8, 2.2)), B(5.2, 0.0, 1.5, 2.8, 1.5, 2.4, MARBLE_2, dec=text("II", MARBLE_2, INK, 2.8, 1.5))])
    k.places(("discus_rack", -5.4, 5.4, 0.0, 1), ("laurel_pot", -5.2, 1.5, 2.2), ("discus_rack", 5.4, 5.4, 0.0, 3), ("trophy", 5.2, 1.5, 1.5))
    k = unit_of(b, 12)
    dress_unit(k, 12, "SISYPHUS", "GYM: LIFETIME MEMBERSHIP", "#8a8f98", "#4a434f", "#c8ccd2", "ol_marble")
    k.build([B(0.0, 0.0, 0.0, 2.6, 0.7, 3.4, STONE_DARK), B(1.9, 0.0, 0.0, 2.6, 1.6, 3.4, STONE), B(4.0, 0.0, 0.0, 1.6, 2.6, 3.4, STONE_DARK), S(1.5, 1.5, 0.0, 2.2, 2.2, 2.2, "#9a968c")], -1.6, 2.4)
    k.places(("dumbbells", -5.2, 2.0), ("dumbbells", 5.4, 1.8), ("meteorite", 5.0, 5.0), ("punch_bag", -5.6, 5.8), ("meteorite", -5.0, 4.0))


# ============================================================ the hoard, and up
def _hoard(b: ArenaArea) -> None:
    """The heap the Heap is called after: everything nobody has found a shelf
    for, piled in the nave right up to the gallery -- and it can be climbed."""
    coins = dict(dec="ol_tessera")
    steps = [((2.0, 9.0, -30.0, -24.0), 5.6, WOOD_LIGHT, "ol_crate_eye"), ((2.0, 9.0, -36.0, -30.0), 7.2, GOLD, "ol_coins"),
             ((2.0, 9.0, -42.0, -36.0), 8.8, MARBLE_BLUE, "ol_ashlar"), ((2.0, 9.0, -49.0, -42.0), 10.4, "#d8b070", "ol_crate_omega"),
             ((-4.0, 9.0, -56.0, -49.0), 12.0, GOLD, "ol_coins"), ((-9.0, -4.0, -56.0, -49.0), 13.4, TERRA, "ol_run"),
             ((-9.0, -2.0, -49.0, -43.0), 14.8, WOOD_LIGHT, "ol_crate_horse"), ((-9.0, -2.0, -43.0, -36.0), 16.2, GOLD, "ol_coins"),
             ((-9.0, -2.0, -36.0, -28.0), 17.4, "#d8b070", "ol_crate_bolt")]
    for (x0, x1, z0, z1), top, c, dec in steps:
        n = max(1, int(round((top - F1) / 4.6)))
        for i in range(n):
            wrap(b, x0, x1, F1 + (top - F1) * i / n, F1 + (top - F1) * (i + 1) / n, z0, z1, c, dec)
    bx(b, -14.0, -9.0, 16.6, 17.4, HOARD_GAP[0], HOARD_GAP[1], WOOD, decal="ol_wood")
    # the middle: too steep to climb, with the best of it on top
    wrap(b, -2.0, 2.0, F1, 11.0, -49.0, -28.0, GOLD, "ol_coins")
    wrap(b, -2.0, 2.0, 11.0, 18.6, -49.0, -33.0, GOLD, "ol_coins")
    statue(b, "ol_bust", 0.0, -40.0, 18.6, 7.4, GOLD, plinth=0.0, m="metal")
    shape(b, "ol_foot", 0.0, 11.0, -30.4, 2.6, 4.2, 4.6, MARBLE, solid=0.8)
    for x, y, z, w, h, kind, c, yaw in ((0.4, 18.6, -46.6, 2.6, 5.6, "ol_amphora", TERRA, 0.0), (-0.2, 18.6, -34.6, 2.2, 3.4, "ol_krater", GOLD_DARK, 0.0)):
        shape(b, kind, x, y, z, w, h, w, c, yaw=yaw, dec="ol_pot_red" if kind == "ol_amphora" else "", wrapped=True, solid=0.7)
    shape(b, "ol_wheel", 9.3, F1, -39.0, 5.0, 5.0, 0.7, GOLD, yaw=math.pi / 2.0, m="metal", solid=0.8)
    shape(b, "ol_shaft", -6.0, F1, -25.6, 2.6, 4.4, 2.6, MARBLE, solid=0.8)
    # drifts of coins round its foot, and a notice
    for x0, x1, z0, z1, h in ((-9.0, 2.0, -28.0, -25.0, 1.1), (-7.0, 1.0, -25.0, -23.2, 0.5), (-5.0, 5.0, -58.4, -56.0, 1.0), (9.0, 10.4, -54.0, -43.0, 0.8), (-10.4, -9.0, -55.0, -44.0, 0.9)):
        b.add("rbox", [(x0 + x1) / 2.0, F1 + h / 2.0, (z0 + z1) / 2.0], [x1 - x0, h, z1 - z0], GOLD, material="metal")
    k = Nook(b, -2.0, -22.0, F1, 0)
    k.build([B(0.0, 0.0, 0.0, 0.3, 4.4, 0.3, WOOD_DARK), B(0.0, 4.0, 0.2, 7.0, 2.6, 0.3, "#ffc81e", dec=text("SORTING IN PROGRESS SINCE 776 BC", "#ffc81e", INK, 7.0, 2.6))])
    for key, x, z, y, q in (("treasure_chest", 7.6, -25.4, 5.6, 0), ("prop_crown", 7.8, -31.0, 7.2, 0), ("nectar_jug", 8.0, -35.0, 7.2, 0), ("black_hydria", 7.8, -41.0, 8.8, 0), ("golden_apples", 7.6, -48.0, 10.4, 0),
                            ("toy_horse", 7.0, -54.0, 12.0, 3), ("runners_amphora", -7.8, -54.8, 13.4, 0), ("goblet", -7.8, -44.0, 14.8, 0), ("obol_urn", -3.4, -41.8, 16.2, 0), ("lyre", -7.6, -37.0, 16.2, 1), ("marble_foot", 7.0, -20.6, F1, 0),
                            ("mystery_crate", -7.4, -23.0, F1, 0), ("column_stump", 7.4, -59.6, F1, 0)):
        place(b, key, x, z, y, q)


def scroll_case(w: float = 9.0, h: float = 9.0) -> List[cat.Part]:
    """Pigeonholes back to back, crammed with scrolls."""
    n = max(1, int(round(w / 4.5)))
    parts = [B(0.0, 0.0, 0.0, w + 0.6, 0.6, 2.8, WOOD_DARK), B(0.0, 0.6, 0.0, w, h - 1.4, 2.0, WOOD), B(0.0, h - 0.8, 0.0, w + 0.6, 0.4, 2.8, WOOD_DARK)]
    for f, turn in ((1, 0), (-1, 2)):
        parts += [B(-w / 2.0 + (i + 0.5) * w / n, 0.8 + j * (h - 1.8) / 2.0, f * 1.05, w / n - 0.1, (h - 1.8) / 2.0 - 0.1, 0.1, WOOD, dec="ol_scrolls", turn=turn) for i in range(n) for j in range(2)]
    parts += [M("ol_acro", 0.0, h - 0.4, 0.0, 2.6, 1.6, 0.4, GOLD, m="metal", ghost=True)]
    return parts


def canopy_bed(quilt: str, drape: str, w: float = 7.0, d: float = 10.0) -> List[cat.Part]:
    parts = fx.bed(quilt, w, d, frame=GOLD_DARK)
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(C(sx * (w / 2.0 + 0.1), 0.0, sz * (d / 2.0 - 0.2), 0.5, 8.6, 0.5, GOLD, m="metal"))
    parts += [M("ol_puff1", 0.0, 8.4, 0.0, w + 2.6, 2.6, d, FOAM, m="glass", ghost=True), M("ol_curtain", 0.0, 2.4, -d / 2.0 + 0.1, w, 6.2, 2.0, drape, ghost=True)]
    return parts


def _athena(b: ArenaArea) -> None:
    """Athena's Reading Room: scrolls, owls, and a hush."""
    for x, z in ((-41.0, -7.0), (-19.0, -7.0), (-41.4, 16.0), (-28.6, 16.0)):
        stamp(b, scroll_case(8.6, 9.0), x, z, F2)
    stamp(b, scroll_case(5.0, 9.0), -16.0, 16.0, F2)
    for x, z in ((-40.0, 1.0), (-20.0, 0.6), (-35.0, 21.2)):
        stamp(b, fx.table(7.0, 3.0, top=WOOD, legs=WOOD_DARK), x, z, F2)
    board(b, "z+", -12.3, -42.0, F2 + 8.0, 7.6, 2.4, "SHHH. OWLS SLEEPING", AEGEAN_DARK, "#ffffff", frame=GOLD)
    board(b, "z+", -12.3, -20.0, F2 + 8.0, 7.6, 2.4, "ORACLE: BACK YESTERDAY", PAPER, INK, frame=GOLD)
    mosaic(b, -31.0, 8.0, F2, 7.0, "ol_mos_owl")
    for x, z in ((-46.0, 13.0), (-24.0, 13.0), (-36.0, -3.6)):
        lantern_on(b, x, C2, z, 3.4)
    olive(b, -44.6, 21.4, F2 + 1.0, 0.72, 3)
    planter(b, -47.6, -41.6, 18.6, 24.2, F2, 1.2, key="")
    for key, x, z, y, q in (("scroll_basket", -46.4, -10.4, F2, 0), ("scroll_basket", -35.4, -9.6, F2, 0), ("scroll_basket", -24.6, -9.8, F2, 0), ("scroll_basket", -47.0, 14.0, F2, 0), ("owl_statue", -47.0, -3.2, F2, 1),
                            ("owl_statue", -15.8, -3.4, F2, 3), ("owl_statue", -22.4, 20.4, F2, 2), ("poet_bust", -35.0, -5.4, F2, 0), ("poet_bust", -24.0, -5.4, F2, 0), ("poet_bust", -34.6, 13.0, F2, 2), ("globe", -26.6, 21.0, F2, 0),
                            ("inkwell", -41.6, 1.0, F2 + 3.0, 0), ("book_stack", -38.4, 1.2, F2 + 3.0, 0), ("hourglass", -21.6, 0.6, F2 + 3.0, 0), ("inkwell", -18.4, 0.4, F2 + 3.0, 0), ("crystal_ball", -35.0, 21.2, F2 + 3.0, 0),
                            ("dining_chair", -40.0, 3.8, F2, 2), ("dining_chair", -20.4, 3.4, F2, 2), ("telescope", -30.4, 21.6, F2, 0), ("star_globe", -13.0, 21.8, F2, 0)):
        place(b, key, x, z, y, q)


def _fates(b: ArenaArea) -> None:
    """The Fates' workroom: a thread for everybody, by size."""
    # the loom, as big as a house, somebody's story half woven on it
    lx, lz = -38.0, -63.0
    for s in (-1, 1):
        bx(b, lx + s * 8.4 - 0.7, lx + s * 8.4 + 0.7, F2, F2 + 11.6, lz - 0.9, lz + 0.9, WOOD_DARK)
        bx(b, lx + s * 8.4 - 1.0, lx + s * 8.4 + 1.0, F2, F2 + 0.6, lz - 2.6, lz + 2.6, WOOD)
    for y in (0.9, 10.4):
        bx(b, lx - 7.7, lx + 7.7, F2 + y, F2 + y + 0.9, lz - 0.6, lz + 0.6, WOOD)
    for i, dec in enumerate(("ol_mos_ship", "ol_mos_horse", "ol_mos_sun")):
        bx(b, lx - 7.2 + i * 4.8, lx - 2.4 + i * 4.8, F2 + 1.8, F2 + 6.6, lz - 0.1, lz + 0.1, PAPER, decal=dec)
    # racks of spools, by how long you have got
    for i, size in enumerate(("S", "M", "L", "XL")):
        z = -58.0 + i * 11.0 if i < 2 else -32.0 + (i - 2) * 11.0
        rack(b, "z", -46.8, z - 4.4, z + 4.4, F2, (0.5, 4.2), 2.8, post=ROSE_DARK, bay=8.0)
        k = Nook(b, -46.8, z, F2 + 5.6, 1)
        k.build([B(0.0, 0.0, 0.0, 8.4, 0.3, 1.0, ROSE_DARK), B(0.0, 0.3, 0.0, 5.0, 1.9, 0.4, GOLD, dec=text(size, GOLD, INK, 5.0, 1.9))])
        for j, dz in enumerate((-2.8, 0.0, 2.8)):
            place(b, "life_spool", -46.8, z + dz, F2 + (0.5 if (i + j) % 2 else 4.2), 1)
    stamp(b, fx.table(8.0, 3.6, top=ROSE_DARK, legs=WOOD_DARK), -24.0, -50.0, F2)
    # the scissors, on two pegs
    k = Nook(b, -22.0, -13.3, F2, 2)
    k.build([M("ring", 3.6, 5.6, 0.3, 2.4, 0.5, 0.6, GOLD, m="metal"), B(0.6, 6.4, 0.3, 5.6, 0.7, 0.3, STEEL, m="metal"), B(0.0, 7.4, 0.36, 6.6, 0.6, 0.24, "#c8d0da", m="metal"), M("ring", 3.8, 7.2, 0.34, 2.4, 0.5, 0.6, GOLD, m="metal"),
             B(0.0, 3.0, 0.2, 5.0, 1.8, 0.3, PAPER, dec=text("CUT HERE", PAPER, RED, 5.0, 1.8))])
    for x, z in ((-30.0, -56.0), (-30.0, -40.0), (-22.0, -24.0)):
        lantern_on(b, x, C2, z, 3.4, light="#ffd8f0")
    for key, x, z, y, q in (("thread_ball", -25.8, -50.0, F2 + 3.0, 0), ("life_spool", -22.4, -50.0, F2 + 3.0, 0), ("yarn_basket", -20.0, -46.0, F2, 0), ("yarn_basket", -29.4, -53.4, F2, 0), ("rocking_chair", -24.0, -45.6, F2, 2),
                            ("rocking_chair", -28.4, -47.0, F2, 1), ("rocking_chair", -19.0, -51.4, F2, 3), ("thread_ball", -18.0, -64.6, F2, 0), ("life_spool", -26.6, -65.4, F2, 0), ("life_spool", -23.4, -66.0, F2, 0), ("thread_ball", -20.6, -20.0, F2, 0),
                            ("scroll_basket", -17.4, -17.0, F2, 0), ("hourglass", -36.0, -16.4, F2, 0), ("dress_form", -40.0, -16.0, F2, 0), ("yarn_basket", -43.0, -17.0, F2, 0), ("poet_bust", -16.6, -57.4, F2, 1), ("runners_amphora", -17.0, -39.6, F2, 0)):
        place(b, key, x, z, y, q)


def _ares(b: ArenaArea) -> None:
    """Ares's Armoury: everything sharp, everything polished."""
    k = Nook(b, 31.0, 24.4, F2, 2)
    # shields up the south wall, and spears in their racks
    for i, dec in enumerate(("ol_mos_gorgon", "ol_mos_owl", "ol_mos_sun", "ol_mos_horse")):
        x = (-14.4, -4.4, 4.4, 14.4)[i]
        k.build([M("disc", x, 8.4, 0.4, 3.4, 3.4, 0.4, GOLD, m="metal", ghost=True), M("disc", x, 8.8, 0.56, 2.6, 2.6, 0.34, RED, dec=dec, ghost=True)])
    for z in (-8.6, 18.2):
        for i in range(7):
            x = 36.0 + i * 1.5
            bx(b, x - 0.12, x + 0.12, F2 + 0.6, F2 + 8.6, z - 0.12, z + 0.12, WOOD)
            b.cone([x, F2 + 9.2, z], [0.5, 1.4, 0.5], STEEL, material="metal")
        bx(b, 35.0, 46.0, F2, F2 + 0.6, z - 0.9, z + 0.9, WOOD_DARK)
        for y in (3.0, 6.0):
            bx(b, 35.0, 46.0, F2 + y, F2 + y + 0.4, z - 0.5, z - 0.12, WOOD_DARK)
    for sx, dx in ((35.0, 0.0), (46.0, 0.0)):
        for z in (-8.6, 18.2):
            bx(b, sx - 0.3, sx + 0.3, F2 + 0.6, F2 + 7.0, z - 0.6, z + 0.2, WOOD_DARK)
    # the drill floor: three posts in armour to hit
    mosaic(b, 24.0, 8.0, F2, 7.0, "ol_mos_gorgon", RED)
    for x, z in ((19.0, 1.6), (24.0, -0.4), (29.0, 1.6)):
        stamp(b, [C(0.0, 0.0, 0.0, 2.2, 0.4, 2.2, WOOD_DARK), C(0.0, 0.4, 0.0, 0.5, 5.0, 0.5, WOOD), R(0.0, 2.6, 0.0, 2.2, 2.0, 1.2, BRONZE, m="metal"), B(0.0, 3.8, 0.0, 4.2, 0.4, 0.4, WOOD),
                  R(0.0, 4.9, 0.0, 1.2, 1.2, 1.2, BRONZE, m="metal"), M("ol_crest", 0.0, 5.2, 0.0, 0.4, 1.5, 1.6, RED, ghost=True)], x, z, F2)
    for x in (18.0, 42.0):
        shape(b, "ol_curtain", x, F2 + 3.0, -11.5, 4.4, 9.4, 1.2, RED)
    board(b, "z+", -12.3, 38.4, F2 + 5.0, 3.6, 3.6, "NO RUNNING WITH SPEARS", RED, "#ffffff", frame=GOLD)
    for x, z in ((20.0, 14.0), (38.0, 6.0), (24.0, -6.0)):
        lantern_on(b, x, C2, z, 3.4, light="#ffb45a")
    for key, x, z, y, q in (("helmet_stand", 17.0, 20.6, F2, 2), ("helmet_stand", 20.0, 21.4, F2, 2), ("helmet_stand", 23.0, 20.6, F2, 2), ("helmet_stand", 26.0, 21.4, F2, 2), ("shield_stand", 46.4, 12.8, F2, 3), ("shield_stand", 46.4, -4.0, F2, 3),
                            ("shield_stand", 16.4, -9.8, F2, 0), ("helmet_stand", 33.0, 15.0, F2, 0), ("chariot_wheel", 21.0, -10.6, F2, 0), ("chariot_wheel", 38.0, -4.8, F2, 0), ("helmet_stand", 42.6, -4.6, F2, 0), ("anvil", 45.6, 21.6, F2, 0),
                            ("trident", 40.0, 21.8, F2, 0), ("punch_bag", 46.0, 1.4, F2, 0), ("brazier", 32.0, -2.0, F2, 0), ("treasure_chest", 32.0, 21.0, F2, 2)):
        place(b, key, x, z, y, q)


def _hypnos(b: ArenaArea) -> None:
    """Hypnos's Bedding Department: try one."""
    for x, z, quilt, drape, q in ((44.0, -58.0, "#4a3f86", VIOLET, 3), (44.0, -26.0, "#1c62c0", AEGEAN_LIGHT, 3), (24.0, -62.6, "#7c2b60", ROSE, 0)):
        stamp(b, canopy_bed(quilt, drape), x, z, F2, q)
    # Procrustes's: one size fits all
    stamp(b, fx.bed(RED, 5.0, 8.0, frame=IRON), 33.0, -29.0, F2)
    stamp(b, [B(0.0, 0.0, 0.0, 0.4, 5.0, 0.4, WOOD_DARK), B(0.0, 3.4, 0.24, 6.6, 2.4, 0.2, PAPER, dec=text("ONE SIZE FITS ALL", PAPER, RED, 6.6, 2.4))], 33.0, -34.4, F2)
    stamp(b, [M("ol_wheel", 0.0, 0.6, 0.0, 2.6, 2.6, 0.4, IRON, m="metal"), B(0.0, 0.0, 0.0, 1.4, 1.4, 1.0, WOOD_DARK)], 29.0, -29.0, F2, 1)
    # a fence for the sheep to jump, and clouds to land on
    for z in (-51.0, -47.0):
        bx(b, 24.6, 25.2, F2, F2 + 2.6, z - 0.3, z + 0.3, FOAM)
    for y in (0.8, 1.9):
        bx(b, 24.7, 25.1, F2 + y, F2 + y + 0.4, -50.7, -47.3, FOAM)
    tuft(b, 18.0, 23.0, -53.0, -45.0, F2 + 0.9, F2, "#e8e0ff")
    tuft(b, 27.0, 32.0, -53.0, -45.0, F2 + 0.7, F2, "#e8e0ff")
    tuft(b, 15.6, 21.0, -21.0, -14.6, F2 + 1.1, F2, "#e8e0ff")
    board(b, "z-", -13.3, 42.0, F2 + 8.2, 7.4, 2.4, "TRY BEFORE YOU DIE", NIGHT, "#ffe27a", frame=GOLD)
    board(b, "z-", -13.3, 20.0, F2 + 8.2, 6.4, 2.4, "NAPS: 100 YEARS MIN", NIGHT, "#ffe27a", frame=GOLD)
    for x, z, y in ((26.0, -56.0, 5.0), (36.0, -44.0, 3.4), (22.0, -36.0, 4.4), (40.0, -18.0, 3.6), (30.0, -20.0, 5.0)):
        b.cyl([x, C2 - y / 2.0, z], [0.1, y, 0.1], GOLD, collide=False)
        b.add("star" if int(x) % 4 else "crescent", [x, C2 - y - 0.8, z], [1.9, 1.9, 0.5], "#ffe27a", collide=False, material="neon")
    for key, x, z, y, q in (("sleepy_sheep", 19.4, -49.0, F2 + 0.9, 1), ("sleepy_sheep", 30.0, -50.4, F2 + 0.7, 1), ("sleepy_sheep", 29.8, -46.8, F2 + 0.7, 1), ("sleepy_sheep", 18.0, -17.4, F2 + 1.1, 0), ("poppy_pot", 47.0, -51.4, F2, 0),
                            ("poppy_pot", 47.0, -19.4, F2, 0), ("poppy_pot", 16.0, -57.6, F2, 0), ("poppy_pot", 34.8, -66.4, F2, 0), ("pouffe", 38.0, -53.0, F2, 0), ("pouffe", 26.0, -38.0, F2, 0), ("lava_lamp", 29.8, -66.6, F2, 0),
                            ("crystal_ball", 38.4, -62.6, F2, 0), ("sleepy_sheep", 36.4, -16.6, F2, 3), ("hourglass", 40.0, -35.0, F2, 0), ("teddy_bear", 38.0, -23.0, F2, 3), ("armchair", 24.0, -18.0, F2, 0), ("rubber_duck", 46.4, -45.6, F2, 3)):
        place(b, key, x, z, y, q)


def _galleries(b: ArenaArea) -> None:
    """The north gallery between the wings, and the corners by the slot."""
    statue(b, "ol_goddess", -9.6, -66.2, F2, 6.4)
    statue(b, "ol_hero", 9.6, -66.2, F2, 6.6)
    for x in (-6.0, 6.0):
        shape(b, "ol_garland", x * 1.45, F2 + 8.6, -68.2, 5.6, 1.8, 2.6, LEAF)
    # the slot's north face, over the nave: what the firm is called, and the hours
    board(b, "z-", -2.0, 0.0, F2 + 4.0, 7.0, 7.0, dec="ol_logo", frame=GOLD, depth=0.4)
    for x in (-6.8, 6.8):
        board(b, "z-", -2.0, x, F2 + 4.6, 4.4, 5.6, "OPEN ALWAYS SINCE CHAOS" if x < 0 else "TODAY IS ALL DAYS", AEGEAN_DARK, "#ffe27a", frame=GOLD, depth=0.4)
    for key, x, z, y, q in (("throne", 12.0, 21.6, F2, 2), ("poet_bust", -12.2, 6.0, F2, 3), ("brazier", 12.2, 6.0, F2, 0), ("sphinx_cub", -12.2, 16.0, F2, 3), ("runners_amphora", 0.0, -66.8, F2, 0)):
        place(b, key, x, z, y, q)


# ============================================================= the summit
def _temple(b: ArenaArea) -> None:
    """Zeus's Bolt Rack: a temple open to the storm, lightning on shelves."""
    plate(b, carve(rect(-26.0, 26.0, -66.0, -10.0), [OCULUS]), F3 + 1.0, 1.0, MARBLE)
    plate(b, carve(rect(-24.6, 24.6, -64.6, -11.4), [OCULUS]), F3 + 2.0, 1.0, MARBLE_2)
    y = F3 + 2.0
    bx(b, OCULUS[0], OCULUS[1], y - 0.7, y - 0.1, OCULUS[2], OCULUS[3], "#cfeaff", material="glass", alpha=0.34)
    for x0, x1, z0, z1 in ((-6.6, 6.6, -44.6, -44.0), (-6.6, 6.6, -32.0, -31.4), (-6.6, -6.0, -44.0, -32.0), (6.0, 6.6, -44.0, -32.0)):
        bx(b, x0, x1, y, y + 0.12, z0, z1, "#8ae8ff", material="neon", collide=False)
    pave(b, rect(-24.0, 24.0, -64.0, -12.0), [rect(-6.6, 6.6, -44.6, -31.4)], y, AEGEAN_LIGHT, "ol_check", 8.0)
    top = y + 14.0
    for x in (-21.0, -12.6, -4.2, 4.2, 12.6, 21.0):
        for z in (-14.0, -62.0):
            column(b, x, z, y, top, 3.0, ionic=True)
    for x in (-21.0, 21.0):
        for z in (-22.0, -30.0, -38.0, -46.0, -54.0):
            column(b, x, z, y, top, 3.0, ionic=True, yaw=math.pi / 2.0)
    # architrave, frieze and cornice, all the way round
    for z in (-14.0, -62.0):
        bx(b, -22.8, 22.8, top, top + 4.2, z - 1.6, z + 1.6, MARBLE)
        for x0, x1 in ((-23.8, 23.8),):
            bx(b, x0, x1, top + 4.2, top + 5.0, z - 2.6, z + 2.6, MARBLE)
    for x in (-21.2, 21.2):
        bx(b, x - 1.6, x + 1.6, top, top + 4.2, -60.4, -15.6, MARBLE)
        bx(b, x - 2.6, x + 2.6, top + 4.2, top + 5.0, -59.4, -16.6, MARBLE)
    for facing, at, lo, hi in (("z+", -12.4, -22.8, 22.8), ("z-", -63.6, -22.8, 22.8), ("x+", 22.8, -63.6, -12.4), ("x-", -22.8, -63.6, -12.4)):
        frieze(b, facing, at, lo, hi, top + 1.9, top + 4.0, "ol_trig")
        frieze(b, facing, at, lo, hi, top + 0.4, top + 1.5, "ol_key_gold", AEGEAN, depth=0.1)
    # a gable front and back; the middle is left open for deliveries
    g = top + 5.0
    slope = math.atan2(9.0, 24.4)
    length = math.hypot(9.0, 24.4) + 0.6
    for zc, face in ((-16.8, 1), (-59.2, -1)):
        b.add("ol_gable", [0.0, g + 4.5, zc], [48.8, 9.0, 8.0], MARBLE_2, collide=False)
        b.add("ol_gable", [0.0, g + 4.3, zc + face * 4.05], [39.6, 7.2, 0.3], AEGEAN, collide=False, r=[0.0, 0.0 if face > 0 else math.pi, 0.0])
        for s in (-1, 1):
            part = b.box([s * 12.2, g + 4.9, zc], [length, 0.9, 9.6], TERRA, r=[0.0, 0.0, -s * slope], collide=False, decal="ol_roof")
            part["dw"] = 1
            b.box([s * 12.2, g + 5.5, zc + face * 4.5], [length, 0.7, 0.9], GOLD, r=[0.0, 0.0, -s * slope], collide=False, material="metal")
            shape(b, "ol_acro", s * 23.6, g + 0.8, zc + face * 3.6, 4.0, 4.4, 1.0, GOLD, m="metal")
        shape(b, "ol_acro", 0.0, g + 9.4, zc + face * 3.6, 6.0, 6.4, 1.2, GOLD, m="metal")
        # the winged thunderbolt
        z = zc + face * 4.3
        b.add("bolt", [0.0, g + 4.2, z], [3.4, 6.4, 0.5], "#ffe14a", collide=False, material="neon")
        for s in (-1, 1):
            b.add("wing", [s * 6.4, g + 3.4, z], [10.0, 4.2, 0.5], GOLD, r=[0.0, 0.0 if s > 0 else math.pi, 0.0], collide=False, material="metal")
    # lightning, by size
    for s in (-1, 1):
        x = s * 13.0
        rack(b, "z", x, -56.0, -20.0, y, (0.8, 5.4), 3.2, post=AEGEAN_DARK, shelf=STEEL, bay=9.0)
        for i in range(4):
            z = -51.5 + i * 9.0
            board(b, "x-" if s > 0 else "x+", x - s * 1.7, z, y + 5.0, 2.6, 1.1, ("S", "M", "L", "XL")[i], INK, "#ffe14a", depth=0.14, solid=False)
            for j in range(3):
                size = 2.0 + i * 0.5
                zz = z - 2.8 + j * 2.8
                for lv, h in ((0.8, min(size, 3.6)), (5.4, size)):
                    if (i + j + int(lv)) % 4 == 0:
                        continue
                    b.add("bolt", [x, y + lv + h / 2.0, zz], [h * 0.42, h, 0.3], ("#ffe14a", "#8ae8ff", "#ff9af0")[(i + j) % 3], r=[0.0, math.pi / 2.0, 0.0], collide=False, material="neon")
    # the chair, at the back
    k = Nook(b, 0.0, -56.6, y, 0)
    k.build([B(0.0, 0.0, 0.0, 13.0, 0.8, 7.0, MARBLE), B(0.0, 0.8, -0.6, 10.0, 0.8, 5.2, MARBLE_BLUE), B(0.0, 1.6, -0.8, 5.4, 2.2, 4.0, GOLD, m="metal"), R(0.0, 3.8, -0.6, 4.6, 0.6, 3.6, WINE), B(0.0, 3.8, -2.6, 5.4, 6.4, 0.8, GOLD, m="metal"),
             R(0.0, 4.6, -2.1, 4.2, 4.8, 0.4, WINE), *[B(s * 2.4, 3.8, -0.8, 0.8, 2.0, 3.6, GOLD, m="metal") for s in (-1, 1)], M("ol_acro", 0.0, 10.2, -2.6, 4.0, 2.6, 0.7, FLAME, m="metal", ghost=True),
             B(0.0, 1.0, 2.04, 4.0, 1.2, 0.1, PAPER, dec=text("THE BOSS", PAPER, INK, 4.0, 1.2))])
    for z in (-24.0, -50.0):
        for s in (-1, 1):
            b.cyl([s * 7.6, y + 0.3, z], [2.6, 0.6, 2.6], GOLD, material="metal")
            b.cyl([s * 7.6, y + 3.4, z], [0.9, 5.6, 0.9], "#c8d0da", material="metal")
            for h in (1.6, 3.0, 4.4):
                b.add("ring", [s * 7.6, y + h, z], [2.0, 0.4, 2.0], "#8ae8ff", collide=False, material="neon")
            b.sphere([s * 7.6, y + 6.8, z], [1.6, 1.6, 1.6], "#ffe14a", collide=False, material="neon")
    for key, x, z, q in (("bolt_stand", -8.0, -16.8, 0), ("bolt_stand", 8.0, -16.8, 0), ("thunder_crate", 17.4, -52.0, 1), ("thunder_crate", 17.4, -34.0, 1), ("thunder_crate", -17.4, -42.0, 1), ("bolt_stand", -17.2, -24.0, 0), ("bolt_stand", 17.2, -42.6, 0),
                         ("bolt_stand", -8.8, -56.6, 0), ("thunder_crate", 8.8, -58.0, 0), ("bolt_stand", -17.2, -56.6, 0), ("thunder_crate", -9.0, -36.0, 1), ("nectar_jug", 4.4, -51.6, 0)):
        place(b, key, x, z, y, q)


def _summit(b: ArenaArea) -> None:
    """Round the temple: a garden for people who own the sky."""
    y = F3
    for s in (-1, 1):
        statue(b, "ol_hero" if s < 0 else "ol_goddess", s * 44.0, 20.0, y, 9.6, GOLD, plinth=2.6, m="metal")
        statue(b, "ol_goddess" if s < 0 else "ol_hero", s * 44.0, -64.0, y, 9.6, GOLD, yaw=math.pi, plinth=2.6, m="metal")
        for z0, z1, i in ((-54.0, -42.0, 0), (-24.0, -12.0, 1)):
            x0, x1 = sorted((s * 30.0, s * 37.0))
            planter(b, x0, x1, z0, z1, y, 1.8)
            olive(b, s * 33.4, (z0 + z1) / 2.0, y + 2.1, 0.9, i + (3 if s > 0 else 0))
        lamp(b, s * 14.0, 4.0, y, 9.0)
        lamp(b, s * 14.0, 20.0, y, 9.0)
        cypress(b, s * 20.0, 22.0, y, 14.0, 3.8)
    # Helios parks here
    mosaic(b, -38.0, 2.0, y, 13.0, "ol_mos_sun")
    k = Nook(b, -26.0, 12.0, y, 0)
    k.build([C(0.0, 0.0, 0.0, 0.5, 6.4, 0.5, GOLD_DARK, m="metal"), B(0.0, 5.6, 0.2, 7.0, 3.0, 0.3, "#ff9a2a", dec=text("HELIOS PARKING ONLY", "#ff9a2a", "#ffffff", 7.0, 3.0))])
    for x0, x1, z0, z1 in ((-46.0, -45.0, -6.0, 11.0), (-31.0, -30.0, -6.0, 11.0)):
        n = 4
        for i in range(n):
            bx(b, x0, x1, y + 0.02, y + 0.1, z0 + i * 4.4, z0 + i * 4.4 + 2.8, "#ffffff", collide=False)
    # deck chairs and parasols, for looking down on people
    for i, (x, z, c) in enumerate(((30.0, 4.0, "ol_stripe_blue"), (38.0, 4.0, "ol_stripe_red"), (46.0, 4.0, "ol_stripe_gold"))):
        b.cyl([x, y + 3.6, z - 3.0], [0.4, 7.2, 0.4], FOAM)
        part = b.cone([x, y + 8.2, z - 3.0], [7.0, 2.2, 7.0], MARBLE, collide=False, decal=c)
        part["dw"] = 1
        b.box([x, y + 0.9, z], [2.6, 0.4, 6.0], WOOD_LIGHT, decal="ol_wood")
        b.box([x, y + 0.35, z - 2.0], [2.2, 0.7, 0.5], WOOD_DARK)
        b.box([x, y + 0.35, z + 2.2], [2.2, 0.7, 0.5], WOOD_DARK)
        b.box([x, y + 2.0, z - 3.3], [2.6, 2.4, 0.5], WOOD_LIGHT)
        b.add("rbox", [x, y + 1.35, z + 0.3], [2.3, 0.5, 5.0], (AEGEAN, RED, GOLD)[i])
    for key, x, z, q in (("telescope", 48.0, 12.6, 1), ("telescope", -48.0, -30.0, 3), ("nectar_jug", 34.0, 4.6, 0), ("grapes_bowl", 42.0, 4.6, 0), ("sundial", 28.0, -4.0, 0), ("laurel_pot", -28.0, -3.0, 0), ("laurel_pot", 13.0, 12.0, 0), ("laurel_pot", -13.0, 12.0, 0),
                         ("sphinx_cub", -9.8 - 4.0, -5.0, 0), ("sphinx_cub", 13.8, -5.0, 0), ("throne", 40.0, -33.0, 3), ("column_stump", -40.0, -33.0, 0), ("brazier", 34.0, -32.0, 0), ("wax_wings", -46.6, -56.0, 1), ("cornucopia", 46.6, -54.0, 3), ("poet_bust", -30.0, -60.0, 0), ("runners_amphora", 30.0, -62.0, 0),
                         ("lyre", -34.0, -34.0, 0), ("chariot_wheel", -46.6, 14.0, 1)):
        place(b, key, x, z, y, q)


# ================================================================ the Agora
def stall(b: ArenaArea, x: float, z: float, y: float, q: int, awning: str, name: str, w: float = 10.0, back: str = AEGEAN) -> Nook:
    """A market stall: a counter, four posts and a striped awning with the
    name on its valance.  Returns its corner, to put things on."""
    k = Nook(b, x, z, y, q)
    d = 5.0
    for sx in (-1, 1):
        for lz in (0.2, d):
            k.build([B(sx * (w / 2.0 - 0.2), 0.0, lz, 0.5, 8.6 if lz > 1 else 9.8, 0.5, WOOD_DARK)])
    k.build([B(0.0, 0.0, d - 0.9, w - 1.0, 3.0, 1.8, back, dec="ol_key_gold"), B(0.0, 3.0, d - 0.9, w - 0.4, 0.3, 2.2, WOOD_LIGHT)])
    for i in range(3):
        k.build([B(0.0, 9.8 - i * 0.45, 0.4 + i * 2.1, w + 0.8, 0.36, 2.3, MARBLE, dec=awning, wrap=True)])
    k.build([B(0.0, 7.7, d + 0.82, w + 0.8, 1.5, 0.2, PAPER)])
    lettered(k, name, 8.45, d + 0.93, w - 0.4, 1.3)
    return k


def _agora(b: ArenaArea, rng: random.Random) -> None:
    grown = [rect(PIT[0] - 0.9, PIT[1] + 0.9, PIT[2] - 0.9, PIT[3]), rect(POOL[0] - 0.9, POOL[1] + 0.9, POOL[2] - 0.9, POOL[3] + 0.9)]
    way = rect(-9.0, 9.0, 50.4, 106.0)
    pave(b, rect(-60.0, 60.0, 49.6, 106.0), grown + [way], F1, MARBLE, "ol_marble", 12.0)
    for x0, x1 in ((-60.0, -46.0), (46.0, 60.0)):
        tiled(b, rect(x0, x1, 36.0, 49.6), F1, MARBLE, "ol_marble", 12.0)
    floor_of(b, way, F1, MARBLE, "ol_octagon", 8.0, border=TERRA, key="ol_key_white", wide=1.6)
    # nectar: a basin, a bowl, and somebody pouring
    b.cyl([0.0, F1 + 0.7, 78.0], [19.0, 1.4, 19.0], MARBLE)
    b.cyl([0.0, F1 + 1.5, 78.0], [19.6, 0.4, 19.6], GOLD, collide=False, material="metal")
    b.cyl([0.0, F1 + 1.74, 78.0], [17.4, 0.12, 17.4], "#ffc94a", collide=False, material="glass")
    b.cyl([0.0, F1 + 2.6, 78.0], [4.6, 3.2, 4.6], MARBLE_BLUE)
    shape(b, "ol_kylix", 0.0, F1 + 3.6, 78.0, 11.0, 4.6, 11.0, MARBLE, solid=0.4)
    b.cyl([0.0, F1 + 7.7, 78.0], [8.4, 0.12, 8.4], "#ffc94a", collide=False, material="glass")
    statue(b, "ol_goddess", 0.0, 78.0, F1 + 7.0, 7.4, GOLD, plinth=0.0, m="metal")
    _horse(b)
    _pit(b)
    _pool(b)
    # the Oracle's kiosk
    ox, oz = -40.0, 60.0
    b.cyl([ox, F1 + 0.4, oz], [14.0, 0.8, 14.0], MARBLE)
    b.cyl([ox, F1 + 1.0, oz], [12.0, 0.5, 12.0], MARBLE_BLUE)
    for i in range(6):
        a = (i + 0.5) * math.tau / 6.0
        column(b, ox + math.cos(a) * 4.9, oz + math.sin(a) * 4.9, F1 + 1.2, F1 + 10.4, 1.1)
    b.cyl([ox, F1 + 11.0, oz], [12.6, 1.2, 12.6], MARBLE)
    b.cone([ox, F1 + 14.0, oz], [13.0, 4.8, 13.0], TERRA, collide=False, decal="ol_roof")["dw"] = 1
    b.sphere([ox, F1 + 16.8, oz], [1.4, 1.4, 1.4], GOLD, collide=False, material="metal")
    k = Nook(b, ox, oz, F1 + 1.2, 0)
    k.build([B(0.0, 6.6, 5.3, 5.8, 2.0, 0.2, NIGHT, dec=text("ORACLE", NIGHT, "#ffe27a", 5.8, 2.0), ghost=True), B(0.0, 0.0, 6.6, 4.4, 1.3, 0.3, PAPER, dec=text("BACK YESTERDAY", PAPER, INK, 4.4, 1.3))])
    place(b, "brazier", ox, oz, F1 + 1.25)
    place(b, "crystal_ball", ox + 2.4, oz - 1.8, F1 + 1.25)
    # what you can buy
    k = stall(b, 57.0, 58.0, F1, 3, "ol_stripe_gold", "NECTAR", 11.0, TERRA)
    k.places(("nectar_jug", -3.6, 4.1, 3.3), ("nectar_jug", -1.6, 4.1, 3.3), ("goblet", 0.6, 4.1, 3.3), ("golden_apples", 3.0, 4.1, 3.3), ("sea_krater", -3.4, 1.4), ("sea_krater", 3.6, 1.4))
    k = stall(b, 57.0, 99.0, F1, 3, "ol_stripe_blue", "LOST PROPERTY", 12.0)
    k.places(("left_sandal", -4.0, 4.1, 3.3, 1), ("helmet_stand", 4.4, 1.4), ("umbrella_stand", -4.6, 1.4), ("prop_crown", -0.6, 4.1, 3.3), ("lyre", 2.4, 4.1, 3.3), ("suitcase", 0.0, 1.4))
    k.build([B(0.0, 10.4, 0.0, 5.0, 2.6, 0.3, PAPER, dec=text("1 HEAD (GORGON)", PAPER, INK, 5.0, 2.6))])
    # reception: take a number
    k = Nook(b, -24.0, 104.0, F1, 2)
    k.build([B(0.0, 0.0, 3.0, 12.0, 3.0, 2.6, AEGEAN, dec="ol_key_gold"), B(0.0, 3.0, 3.0, 12.6, 0.4, 3.0, MARBLE), B(-4.6, 3.4, 3.0, 2.6, 1.6, 0.6, GOLD, dec=text("RING", GOLD, INK, 2.6, 1.6)),
             *[B(sx * 5.4, 0.0, -0.6, 0.6, 13.0, 0.6, GOLD_DARK, m="metal") for sx in (-1, 1)], B(0.0, 13.0, -0.6, 12.0, 0.7, 0.9, GOLD_DARK, m="metal"), B(0.0, 13.7, -0.6, 9.0, 2.2, 0.4, PAPER)])
    lettered(k, "RECEPTION", 14.8, -0.38, 8.4, 1.8)
    k.places(("throne", 0.0, -0.5, 0.0, 0), ("quiver", 5.0, 3.0, 3.4), ("hourglass", 2.0, 3.0, 3.4), ("obol_urn", -5.0, 0.4))
    k.build([M("rbox", 0.0, 8.2, -0.5, 3.4, 1.4, 0.2, PAPER, dec=text("MANAGER", PAPER, RED, 3.4, 1.4), ghost=True)])
    for i in range(4):
        x, z = k.at(-5.0 + i * 3.2, 9.0)
        place(b, "stanchion", x, z, F1)
        if i < 3:
            bx(b, x - 3.0, x - 0.2, F1 + 2.5, F1 + 2.75, z - 0.12, z + 0.12, RED, collide=False)
    statue(b, "ol_goddess", -33.0, 97.6, F1, 5.8, MARBLE, yaw=2.2, plinth=0.0)
    k = Nook(b, -33.0, 99.6, F1, 2)
    k.build([B(0.0, 0.0, 0.0, 3.6, 1.6, 0.3, PAPER, dec=text("IN QUEUE SINCE 431 BC", PAPER, INK, 3.6, 1.6))])
    signpost(b, 20.6, 62.0, F1, (("ZEUS", 2, AEGEAN), ("PANDORA", 1, RED), ("FORGE", 2, "#574d64"), ("ARGO", 1, SEA_DARK), ("SHOES", 0, "#e07a1e")))
    signpost(b, -21.0, 62.0, F1, (("MUSES", 2, WINE), ("SALON", 3, ROSE_DARK), ("MAZE", 3, LEAF_DARK), ("HADES", 3, NIGHT), ("WINE", 2, GRAPE)))
    # trees, statues, flags
    for s in (-1, 1):
        planter(b, *sorted((s * 24.0, s * 38.0)), 51.4, 56.0, F1, 1.8, key="ol_key_blue")
        olive(b, s * 27.4, 53.6, F1 + 2.1, 0.8, 11 + s)
        cypress(b, s * 35.0, 53.7, F1 + 2.0, 13.0, 3.4)
        statue(b, "ol_hero" if s > 0 else "ol_goddess", s * 13.4, 62.0, F1, 8.0, plinth=3.0)
        lamp(b, s * 11.6, 90.0, F1, 10.0)
        lamp(b, s * 11.6, 70.0, F1, 10.0)
        cypress(b, s * 55.4, 44.0, F1, 15.0, 4.0)
    for key, x, z, q in (("sundial", 13.4, 97.0, 0), ("laurel_pot", 11.6, 52.6, 0), ("laurel_pot", -11.6, 52.6, 0), ("museum_bench", -14.0, 84.0, 1), ("museum_bench", 13.6, 74.0, 3), ("mystery_crate", 22.0, 100.4, 0), ("thunder_crate", 25.4, 100.8, 0), ("mystery_crate", 45.0, 68.0, 0),
                         ("runners_amphora", 11.4, 102.8, 0), ("runners_amphora", -11.4, 102.8, 0), ("column_stump", -52.0, 60.0, 0), ("poet_bust", -22.0, 67.0, 1), ("cornucopia", 47.0, 78.0, 3), ("wheelbarrow", 45.6, 88.0, 0), ("toy_horse", 28.0, 64.4, 0), ("laurel_pot", -57.0, 104.0, 0),
                         ("sea_krater", 56.6, 72.0, 0), ("chariot_wheel", 57.0, 84.0, 3), ("sphinx_cub", -20.0, 94.0, 1)):
        place(b, key, x, z, F1, q)


def signpost(b: ArenaArea, x: float, z: float, y: float, ways: Sequence[Tuple[str, int, str]]) -> None:
    """A post with an arrow for each of ``ways``: (word, the way it points in
    quarter turns from +z, colour), the first at the top."""
    b.cyl([x, y + 0.3, z], [2.6, 0.6, 2.6], MARBLE_2)
    top = y + 5.4 + 1.5 * len(ways)
    b.cyl([x, (y + top) / 2.0, z], [0.7, top - y, 0.7], GOLD_DARK, material="metal")
    b.sphere([x, top + 0.5, z], [1.3, 1.3, 1.3], GOLD, collide=False, material="metal")
    for i, (word, way, c) in enumerate(ways):
        at = top - 1.0 - 1.5 * i
        for side in (1, -1):                            # (so it reads from both sides of the post)
            k = Nook(b, x, z, at, way + side)
            s = -side
            k.build([B(s * 2.9, -0.62, 0.42, 5.4, 1.24, 0.2, c, ghost=True), B(s * 5.6, -0.34, 0.42, 0.5, 0.68, 0.2, c, ghost=True)])
            k.build(capitals(word, 0.86, 4.4, s * 2.9, 0.0, 0.52, "#ffffff", deep=0.08))


def _horse(b: ArenaArea) -> None:
    """The Trojan horse, handed in on Tuesday.  There is somebody in it."""
    x0, x1, z0, z1 = 31.0, 41.0, 70.0, 92.0
    f, c = 13.0, 22.0
    oak, plank = WOOD, dict(dec="ol_wood")
    wrap(b, x0 - 1.4, x1 + 1.4, F1, F1 + 1.4, z0 - 2.0, z1 + 2.0, WOOD_DARK, "ol_wood")
    for x in (x0 - 1.7, x1 + 1.7):
        for z in (z0 + 1.0, z1 - 1.0):
            b.add("ol_wheel", [x, F1 + 2.2, z], [4.4, 4.4, 0.9], RED, r=[0.0, math.pi / 2.0, 0.0], collide=False)
            unseen(b, x - 0.4, x + 0.4, F1, F1 + 4.2, z - 1.7, z + 1.7)
    for x in (x0 + 1.5, x1 - 1.5):
        for z in (z0 + 1.7, z1 - 1.7):
            wrap(b, x - 1.5, x + 1.5, F1 + 1.4, f - 0.8, z - 1.6, z + 1.6, oak, "ol_wood")
            bx(b, x - 1.7, x + 1.7, F1 + 4.4, F1 + 5.0, z - 1.8, z + 1.8, GOLD, material="metal")
    # the belly: a room with a door in its side
    wrap(b, x0, x1, f - 0.8, f, z0, z1, WOOD_DARK, "ol_wood")
    wrap(b, x0, x1, c, c + 0.8, z0, z1, oak, "ol_wood")
    wrap(b, x1 - 0.8, x1, f, c, z0, z1, oak, "ol_wood")
    wrap(b, x0, x0 + 0.8, f, c, z0, 78.0, oak, "ol_wood")
    wrap(b, x0, x0 + 0.8, f, c, 84.6, z1, oak, "ol_wood")
    wrap(b, x0, x0 + 0.8, f + 8.0, c, 78.0, 84.6, oak, "ol_wood")
    wrap(b, x0 + 0.8, x1 - 0.8, f, c, z0, z0 + 0.8, oak, "ol_wood")
    wrap(b, x0 + 0.8, x1 - 0.8, f, c, z1 - 0.8, z1, oak, "ol_wood")
    for z in (z0 + 4.0, z1 - 4.6):                 # gold bands round the outside
        for a, d, ya, yb in ((x0 - 0.25, x0, f - 1.0, c + 1.0), (x1, x1 + 0.25, f - 1.0, c + 1.0), (x0, x1, c + 0.8, c + 1.0), (x0, x1, f - 1.0, f - 0.8)):
            bx(b, a, d, ya, yb, z - 0.5, z + 0.5, GOLD, material="metal", collide=False)
    # neck, head, mane, tail
    for i, (za, zb, ya, yb, w) in enumerate(((z1 - 3.0, z1 + 3.0, c + 0.8, c + 5.0, 6.4), (z1 - 1.0, z1 + 4.4, c + 5.0, c + 9.0, 5.6), (z1 + 0.4, z1 + 10.0, c + 8.2, c + 13.2, 5.0))):
        wrap(b, 36.0 - w / 2.0, 36.0 + w / 2.0, ya, yb, za, zb, oak if i % 2 == 0 else WOOD_LIGHT, "ol_wood")
    bx(b, 33.8, 38.2, c + 8.6, c + 11.0, z1 + 10.0, z1 + 11.6, WOOD_DARK)
    for s in (-1, 1):
        b.add("disc", [36.0 + s * 2.6, c + 11.4, z1 + 5.6], [1.5, 1.5, 0.3], "#ffffff", r=[0.0, s * math.pi / 2.0, 0.0], collide=False)
        b.add("disc", [36.0 + s * 2.74, c + 11.4, z1 + 5.8], [0.8, 0.8, 0.3], INK, r=[0.0, s * math.pi / 2.0, 0.0], collide=False)
        bx(b, 36.0 + s * 1.7 - 0.6, 36.0 + s * 1.7 + 0.6, c + 13.2, c + 15.6, z1 + 1.6, z1 + 2.8, oak)
        bx(b, 36.0 + s * 2.62 - 0.12, 36.0 + s * 2.62 + 0.12, c + 9.0, c + 9.7, z1 + 0.8, z1 + 9.6, GOLD, material="metal", collide=False)
    for i in range(6):
        bx(b, 35.4, 36.6, c + 2.0 + i * 2.0, c + 4.4 + i * 2.0, z1 - 4.2 + i * 0.8, z1 - 2.4 + i * 0.8, RED)
    bx(b, 35.2, 36.8, f + 1.0, c - 0.6, z0 - 1.4, z0, RED)
    bx(b, 35.4, 36.6, f - 4.0, f + 1.0, z0 - 1.8, z0 - 0.6, RED)
    # the tag
    b.cyl([39.4, c + 3.4, z1 + 3.4], [0.14, 5.0, 0.14], CREAM, collide=False)
    board(b, "z+", z1 + 3.2, 40.6, c - 3.4, 4.6, 5.4, "LOST PROPERTY No.1184", PAPER, INK, depth=0.2, solid=False)
    # the stair somebody left against it
    flight(b, "x", 17.0, 31.0, 78.0, 84.6, F1, f, WOOD_LIGHT, fill=F1, rise=1.5)
    for z in (77.7, 84.9):
        for i in range(6):
            wrap(b, 17.0 + i * 2.333, 17.0 + (i + 1) * 2.333, F1, F1 + 1.5 * (i + 1) + 0.6, z - 0.3, z + 0.3, WOOD_DARK, "ol_wood")
    # who is in it
    for key, x, z, q in (("helmet_stand", 38.6, 73.0, 3), ("helmet_stand", 38.8, 76.4, 3), ("shield_stand", 33.4, 72.0, 0), ("helmet_stand", 38.8, 88.4, 3), ("lantern", 33.0, 88.8, 0), ("suitcase", 34.6, 90.0, 2), ("oars", 32.8, 86.4, 1)):
        place(b, key, x, z, f, q)
    board(b, "x-", x1 - 0.8, 82.0, f + 4.0, 5.0, 2.6, "SHHH! KNOCK 3 TIMES", RED, "#ffffff", depth=0.16)
    b.sphere([36.0, c - 1.0, 81.0], [1.1, 1.1, 1.1], LAMP, collide=False, material="neon")
    b.cyl([36.0, c - 0.3, 81.0], [0.2, 0.7, 0.2], INK, collide=False)


def _pit(b: ArenaArea) -> None:
    """Hades' own front door, in the Agora's west side."""
    x0, x1, z0, z1 = PIT
    flight(b, "z", z1, z0, x0, x1, F1, HADES, NIGHT_LIGHT, fill=HADES - 2.0, rise=1.5, lights=VIOLET)
    for a, c, za, zb in ((x0 - 0.8, x0, z0 - 0.8, z1), (x1, x1 + 0.8, z0 - 0.8, z1), (x0, x1, z0 - 0.8, z0)):
        bx(b, a, c, F1, F1 + 3.0, za, zb, NIGHT)
        bx(b, a - 0.15, c + 0.15, F1 + 3.0, F1 + 3.4, za - 0.15 if a != x0 else za, zb + 0.15 if a != x0 else zb, VIOLET if a == x0 else NIGHT_LIGHT)
    for x in (x0 - 0.9, x1 + 0.9):
        b.box([x, F1 + 5.6, z1 + 0.6], [1.8, 11.2, 1.8], NIGHT)
        skull(b, x, F1 + 9.0, z1 + 1.56, 0.0, 1.5)
        b.add("flame", [x, F1 + 12.4, z1 + 0.6], [1.6, 2.4, 1.0], SOUL, collide=False, material="neon")
        b.add("bowl", [x, F1 + 11.4, z1 + 0.6], [2.2, 0.8, 2.2], GOLD_DARK, collide=False, material="metal")
    k = Nook(b, (x0 + x1) / 2.0, z1 + 0.6, F1, 0)
    k.build([B(0.0, 8.6, 0.0, 8.2, 2.6, 1.0, NIGHT), B(0.0, 6.9, 0.0, 6.0, 1.5, 0.3, PAPER, dec=text("MIND YOUR SOUL", PAPER, INK, 6.0, 1.5))])
    lettered(k, "HADES", 9.9, 0.5, 7.4, 1.9, ink=SOUL)


def _pool(b: ArenaArea) -> None:
    """Narcissus's mirror: a sunk pool, and flowers of the same name."""
    x0, x1, z0, z1 = POOL
    bx(b, x0, x1, 0.0, 2.2, z0, z1, SEA_DARK)
    tiled(b, POOL, 2.2, SEA, "ol_pool", 9.0)
    bx(b, x0, x1, 3.5, 3.6, z0, z1, "#8adcf0", material="glass", alpha=0.62, collide=False)
    for a, c, za, zb in ((x0 - 0.9, x0, z0 - 0.9, z1 + 0.9), (x1, x1 + 0.9, z0 - 0.9, z1 + 0.9), (x0, x1, z0 - 0.9, z0), (x0, x1, z1, z1 + 0.9)):
        bx(b, a, c, F1, F1 + 0.5, za, zb, MARBLE_BLUE)
    for i, (x, z) in enumerate(((x0 + 2.0, z0 + 2.0), (x0 + 3.6, z0 + 3.0), (x1 - 2.0, z1 - 2.4), (x0 + 2.2, z1 - 2.0), (x1 - 3.8, z0 + 2.2))):
        b.cyl([x, 3.66, z], [2.2, 0.1, 2.2], LEAF, collide=False)
        b.add("petalcup", [x, 4.0, z], [1.1, 0.7, 1.1], ("#ffffff", ROSE, FLAME)[i % 3], collide=False)
    k = Nook(b, x0 - 2.0, 84.0, F1, 1)
    k.build([B(0.0, 0.0, 0.0, 0.3, 3.0, 0.3, WOOD_DARK), B(0.0, 2.6, 0.2, 4.8, 2.0, 0.2, PAPER, dec=text("DO NOT DISTURB HIM", PAPER, INK, 4.8, 2.0))], -5.0)
    for x, z in ((x1 + 2.2, 78.0), (x1 + 2.2, 90.0)):
        place(b, "flower_pot", x, z, F1)
    place(b, "shell_mirror", x1 + 2.6, 74.4, F1, 0)


# ========================================================== Aphrodite's Salon
S_F, S_C = 1.0, 15.0                    # its floor and ceiling; the sun deck is on its roof at 18
SALON_IN = rect(-150.0, -93.4, -32.4, 40.4)


def _salon(b: ArenaArea) -> None:
    """A pink parlour with a shell as big as a house at the back of it."""
    x0, x1, z0, z1 = rect(-151.6, -92.0, -34.0, 42.0)
    slab(b, rect(x0 - 3.0, x1, z0 - 3.0, z1 + 3.0), 0.5, 0.5, ROSE_LIGHT)
    slab(b, rect(x0, x1, z0, z1), S_F, 0.5, ROSE_LIGHT)
    # the front: an open porch held up by four who do not mind
    pierced(b, "z", x1 - 8.8, T, z0, z1, S_F, S_C, ROSE_LIGHT, doors=[(-2.0, 10.0, S_F + 5.0), (-26.0, -18.0, S_F + 6.0), (26.0, 34.0, S_F + 6.0)], windows=[(-13.0, -7.0, S_F + 3.4, S_F + 6.4), (15.0, 21.0, S_F + 3.4, S_F + 6.4)], ring=GOLD, glass="#ffd8e8")
    for z in (-30.0, -14.0, -4.0, 12.0, 22.0, 38.0):
        shape(b, "ol_caryatid", x1 - 1.8, S_F + 1.4, z, 5.6, 12.0, 3.6, MARBLE, yaw=math.pi / 2.0)
        b.box([x1 - 1.8, S_F + 0.7, z], [4.0, 1.4, 4.0], ROSE)
        unseen(b, x1 - 3.0, x1 - 0.6, S_F + 1.4, S_F + 13.0, z - 1.4, z + 1.4)
    bx(b, x1 - 3.6, x1, S_C - 0.6, S_C + 2.0, z0, z1, MARBLE)
    frieze(b, "x+", x1, z0, z1, S_C - 0.2, S_C + 1.8, "ol_palm", ROSE_DARK)
    pierced(b, "x", z0 + T / 2.0, T, x0, x1 - 9.6, S_F, S_C, ROSE_LIGHT, doors=[(-122.0, -114.0, S_F + 6.0)], windows=[(-142.0, -136.0, S_F + 3.4, S_F + 6.4), (-110.0, -104.0, S_F + 3.4, S_F + 6.4)], glass="#ffd8e8")
    pierced(b, "x", z1 - T / 2.0, T, x0, x1 - 9.6, S_F, S_C, ROSE_LIGHT, doors=[(-122.0, -114.0, S_F + 6.0)], windows=[(-142.0, -136.0, S_F + 3.4, S_F + 6.4), (-110.0, -104.0, S_F + 3.4, S_F + 6.4)], glass="#ffd8e8")
    # the back wall opens onto the shell: a niche forty wide
    bx(b, x0, x0 + T, S_F, S_C, z0 + T, -16.0, ROSE_LIGHT)
    bx(b, x0, x0 + T, S_F, S_C, 24.0, z1 - T, ROSE_LIGHT)
    for z in (-16.0, 24.0):
        column(b, x0 + 0.8, z, S_F, S_C, 3.2, shaft=ROSE_LIGHT)
    shape(b, "ol_scallop", -156.6, S_F - 2.0, 4.0, 62.0, 40.0, 15.0, ROSE, yaw=math.pi / 2.0)
    shape(b, "ol_scallop", -156.0, S_F - 1.0, 4.0, 50.0, 31.0, 12.0, ROSE_LIGHT, yaw=math.pi / 2.0)
    unseen(b, -166.0, -160.0, 0.0, 30.0, -26.0, 34.0)
    unseen(b, -160.0, x0, 0.0, 26.0, -26.0, -16.0)
    unseen(b, -160.0, x0, 0.0, 26.0, 24.0, 34.0)
    slab(b, rect(-160.0, x0, -16.0, 24.0), S_F, 1.0, ROSE_LIGHT)
    # the pearl, on foam
    for i, (dx, dz, w) in enumerate(((0.0, 0.0, 12.0), (3.0, 6.0, 8.0), (2.6, -6.4, 8.4))):
        puff(b, -153.0 + dx, 4.0 + dz, S_F, w, 4.0, w * 0.8, FOAM, 1 + i % 3, yaw=i * 1.1, solid=True)
    b.sphere([-153.0, S_F + 7.2, 4.0], [9.0, 9.0, 9.0], "#fff4f8", material="glass")
    # roof: the sun deck, with a well over the bath
    well = rect(-132.0, -116.0, -4.0, 12.0)
    plate(b, carve(rect(x0, x1, z0, z1), [well]), F2, 1.0, MARBLE_2)
    plate(b, carve(rect(x0 + 0.4, x1 - 3.6, z0 + 0.4, z1 - 0.4), [well]), F2 - 1.0, 2.0, ROSE_LIGHT)
    ceiling(b, rect(x0 + T, -116.4, -32.0, -4.4), S_C, ROSE_LIGHT, "ol_coffer_rose", 9.6)
    ceiling(b, rect(-115.8, x1 - 9.6, -32.0, 40.0), S_C, ROSE_LIGHT, "ol_coffer_rose", 9.6)
    ceiling(b, rect(x0 + T, -116.4, 12.4, 40.0), S_C, ROSE_LIGHT, "ol_coffer_rose", 9.6)
    ceiling(b, rect(x0 + T, -132.4, -4.0, 12.0), S_C, ROSE_LIGHT, "ol_coffer_rose", 9.6)
    ceiling(b, rect(x1 - 7.8, x1 - 3.8, z0 + 0.6, z1 - 0.6), S_C, ROSE_LIGHT, "ol_coffer_rose", 7.6)
    _salon_in(b, well)
    _sun_deck(b, rect(x0, x1, z0, z1), well)


def vanity(colour: str = ROSE) -> List[cat.Part]:
    """A dressing table with a round glass and bulbs about it."""
    parts = [B(0.0, 0.0, 0.0, 6.0, 2.7, 2.6, MARBLE, dec="ol_key_gold"), B(0.0, 2.7, 0.0, 6.4, 0.3, 3.0, colour), M("disc", 0.0, 3.0, -0.9, 5.4, 5.4, 0.5, GOLD, m="metal"), M("disc", 0.0, 3.4, -0.74, 4.6, 4.6, 0.5, "#dff2ff", m="glass")]
    for i in range(8):
        a = i / 8.0 * math.tau
        parts.append(S(math.cos(a) * 2.5, 5.5 + math.sin(a) * 2.5, -0.5, 0.44, 0.44, 0.44, LAMP, m="neon", ghost=True))
    return parts


def _salon_in(b: ArenaArea, well: Rect) -> None:
    y = S_F
    pave(b, rect(-150.0, -101.8, -32.4, 40.4), [well], y, ROSE, "ol_check", 8.0)
    pave(b, rect(-100.0, -92.0, -34.0, 42.0), [], y, ROSE_LIGHT, "ol_octagon", 8.0)
    # the bath under the well: rose petals, warm
    x0, x1, z0, z1 = well
    for a, c, za, zb in ((x0, x0 + 1.4, z0, z1), (x1 - 1.4, x1, z0, z1), (x0 + 1.4, x1 - 1.4, z0, z0 + 1.4), (x0 + 1.4, x1 - 1.4, z1 - 1.4, z1)):
        bx(b, a, c, y, y + 1.8, za, zb, MARBLE)
    tiled(b, rect(x0 + 1.4, x1 - 1.4, z0 + 1.4, z1 - 1.4), y, SEA, "ol_pool", 7.0)
    bx(b, x0 + 1.4, x1 - 1.4, y + 1.3, y + 1.4, z0 + 1.4, z1 - 1.4, "#ffc8dc", material="glass", alpha=0.6, collide=False)
    for x in (x0, x1):
        for z in (z0, z1):
            column(b, x + (0.7 if x == x0 else -0.7), z + (0.7 if z == z0 else -0.7), y + 1.8, S_C, 2.0, shaft=ROSE_LIGHT, ionic=True)
    # mirrors along the south side, a wardrobe up the north
    for i, x in enumerate((-146.0, -138.0, -130.0)):
        stamp(b, vanity((ROSE, ROSE_DARK, WINE)[i]), x, 38.4, y, 2)
        place(b, "pouffe", x, 34.4, y)
    for i, x in enumerate((-146.4, -139.6, -132.8)):
        stamp(b, fx.wardrobe(ROSE_DARK if i % 2 else ROSE, 6.0, 9.4, 3.0), x, -30.6, y)
    for z in (-16.0, 21.0):
        shape(b, "ol_curtain", -100.0, S_F + 1.6, z, 7.0, 11.0, 1.6, ROSE_DARK)
        bx(b, -104.0, -96.8, S_F + 12.4, S_F + 12.9, z - 0.2, z + 0.2, GOLD, material="metal")
    # the queue for the apple
    k = Nook(b, -108.0, 22.0, y, 1)
    k.build([B(0.0, 0.0, 0.0, 3.0, 3.2, 3.0, MARBLE_BLUE, dec="ol_marble", wrap=True), B(0.0, 3.2, 0.0, 3.4, 0.3, 3.4, GOLD, m="metal"), S(0.0, 3.6, 0.0, 1.7, 1.7, 1.7, FLAME, m="metal"), B(0.0, 1.0, 1.54, 2.8, 1.4, 0.1, PAPER, dec=text("TO THE FAIREST", PAPER, INK, 2.8, 1.4))])
    k.build([B(0.0, 7.6, -7.0, 9.0, 3.0, 0.3, ROSE_DARK, dec=text("QUEUE FOR JUDGEMENT", ROSE_DARK, "#ffffff", 9.0, 3.0)), B(-3.8, 0.0, -7.0, 0.4, 7.6, 0.4, GOLD_DARK), B(3.8, 0.0, -7.0, 0.4, 7.6, 0.4, GOLD_DARK)])
    # sofas like lips round a low table
    for x, z, q in ((-141.0, -16.0, 0), (-132.0, -21.0, 3)):
        stamp(b, fx.sofa(RED, 8.0, 3.4), x, z, y, q)
    stamp(b, [C(0.0, 0.0, 0.0, 1.6, 1.8, 1.6, GOLD, m="metal"), C(0.0, 1.8, 0.0, 4.4, 0.3, 4.4, "#ffe0ec", m="glass")], -140.0, -22.0, y)
    board(b, "x-", -102.6, -14.0 + 24.0 + 13.0, y + 11.0, 6.0, 1.9, "NO SWANS", PAPER, RED, frame=GOLD)
    for x, z in ((-143.0, 30.0), (-131.0, 30.0), (-143.0, -24.0), (-108.0, -22.0), (-108.0, 4.0), (-108.0, 32.0)):
        lantern_on(b, x, S_C, z, 2.2, light="#ffd0e4")
    for key, x, z, yy, q in (("shell_mirror", -146.6, 30.0, y, 1), ("shell_mirror", -124.0, 37.4, y, 2), ("makeup_case", -146.0, 38.2, y + 3.0, 2), ("rose_vase", -136.4, 38.0, y + 3.0, 0), ("makeup_case", -131.4, 38.2, y + 3.0, 2), ("dress_form", -127.4, -29.6, y, 0),
                             ("dress_form", -124.6, -26.4, y, 0), ("dress_form", -111.6, -29.6, y, 0), ("shell_mirror", -112.0, -24.6, y, 0), ("hatbox", -128.0, -24.6, y, 0), ("rose_vase", -140.0, -22.0, y + 2.1, 0), ("quiver", -148.0, -14.0, y, 1), ("quiver", -104.0, -4.4, y, 0),
                             ("quiver", -104.0, 12.6, y, 0), ("rose_vase", -112.4, 14.6, y, 0), ("shell_mirror", -112.4, -6.0, y, 1), ("triton_conch", -147.6, 18.0, y, 1), ("triton_conch", -147.8, -9.6, y, 1), ("coral", -134.6, 14.8, y, 0), ("coral", -134.6, -6.8, y, 0), ("bouquet", -106.6, 37.6, y, 0),
                             ("feather_fan", -110.0, 37.8, y, 2), ("rubber_duck", -119.4, 12.0 - 1.0, y + 1.8, 2), ("pouffe", -126.0, 20.0, y, 0), ("shell_mirror", -103.6, 38.2, y, 3), ("dress_form", -104.6, -30.0, y, 0)):
        place(b, key, x, z, yy, q)


def _sun_deck(b: ArenaArea, r: Rect, well: Rect) -> None:
    """The salon's roof, for lying about on."""
    x0, x1, z0, z1 = r
    y = F2
    pave(b, rect(x0 + 1.4, x1 - 1.2, z0 + 1.4, z1 - 1.2), [rect(well[0] - 1.0, well[1] + 1.0, well[2] - 1.0, well[3] + 1.0)], y, ROSE_LIGHT, "ol_tessera", 9.0)
    balustrade(b, "x", z0 + 0.7, x0 + 0.2, x1, y)
    balustrade(b, "x", z1 - 0.7, x0 + 14.2, x1, y)
    for lo, hi in ((z0 + 1.4, 0.0), (8.0, z1 - 1.4)):
        balustrade(b, "z", x1 - 0.7, lo, hi, y)
    for lo, hi in ((z0 + 1.4, -16.4), (24.4, z1 - 14.0)):
        balustrade(b, "z", x0 + 0.7, lo, hi, y)
    bx(b, x0, x0 + 1.2, y, y + 1.4, -16.4, 24.4, ROSE_DARK)
    for axis, at, lo, hi in (("x", well[2] - 0.6, well[0] - 0.4, well[1] + 0.4), ("x", well[3] + 0.6, well[0] - 0.4, well[1] + 0.4), ("z", well[0] - 0.6, well[2], well[3]), ("z", well[1] + 0.6, well[2], well[3])):
        balustrade(b, axis, at, lo, hi, y, first=axis == "x", last=axis == "x", colour=ROSE_LIGHT)
    # a stair down its south side to the cloud
    flight(b, "x", -126.0, -150.0, z1, z1 + 8.0, 0.0, F2, ROSE_LIGHT, fill=0.0, rise=1.5)
    slab(b, rect(-157.0, -150.0, z1 - 12.0, z1 + 8.0), F2, 1.0, ROSE_LIGHT)
    bx(b, -156.6, -152.6, 0.0, F2 - 1.0, z1 + 3.4, z1 + 7.4, ROSE_LIGHT)
    for i in range(12):
        bx(b, -126.0 - 2.0 * (i + 1), -126.0 - 2.0 * i, 0.0, 1.5 * (i + 1) + 2.6, z1 + 8.0, z1 + 8.8, ROSE)
    balustrade(b, "z", -156.6, z1 - 12.0, z1 + 7.4, y)
    balustrade(b, "x", z1 + 7.4, -157.0, -150.0, y, last=False)
    for i, (x, z, c) in enumerate(((-140.0, -22.0, "ol_stripe_rose"), (-128.0, -22.0, "ol_stripe_gold"), (-140.0, 30.0, "ol_stripe_rose"), (-108.0, 28.0, "ol_stripe_blue"))):
        b.cyl([x, y + 3.6, z - 3.0], [0.4, 7.2, 0.4], FOAM)
        b.cone([x, y + 8.2, z - 3.0], [7.4, 2.4, 7.4], MARBLE, collide=False, decal=c)["dw"] = 1
        b.box([x, y + 0.9, z], [2.6, 0.4, 6.0], ROSE_DARK)
        b.box([x, y + 0.35, z - 2.0], [2.2, 0.7, 0.5], GOLD_DARK)
        b.box([x, y + 0.35, z + 2.2], [2.2, 0.7, 0.5], GOLD_DARK)
        b.add("rbox", [x, y + 1.35, z + 0.3], [2.3, 0.5, 5.0], FOAM)
    planter(b, -108.0, -98.0, -28.0, -18.0, y, 1.6, wall=ROSE_LIGHT, key="ol_key_red")
    olive(b, -103.0, -23.0, y + 1.9, 0.9, 21, leaf="#f2a0c0", dark="#e87aa8")
    planter(b, -146.0, -140.0, 4.0 - 14.0, 4.0 - 6.0, y, 1.6, wall=ROSE_LIGHT, key="ol_key_red")
    for i in range(4):
        shape(b, "petalcup", -144.6 + (i % 2) * 3.2, y + 1.9, -8.6 + (i // 2) * 3.4, 2.4, 2.0, 2.4, (RED, ROSE_DARK)[i % 2])
    for key, x, z, q in (("shell_mirror", -134.0, -28.0, 0), ("laurel_pot", -96.0, -4.0, 0), ("laurel_pot", -96.0, 12.0, 0), ("triton_conch", -113.0, 26.6, 0), ("grapes_bowl", -136.0, 31.0, 0), ("nectar_jug", -124.6, -20.0, 0), ("pouffe", -120.0, -26.0, 0), ("rose_vase", -112.0, 31.6, 0),
                         ("coral", -148.0, -27.0, 0), ("quiver", -98.0, 34.0, 0), ("bouquet", -138.0, 14.0, 0), ("laurel_pot", -148.0, 26.0, 0)):
        place(b, key, x, z, y, q)


# ============================================================ gardens and bridges
def bridge(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, piers: Sequence[float], ball: str = GOLD) -> None:
    """A bridge along x at ``y``: a marble deck on arches, with a rail."""
    slab(b, rect(x0, x1, z0, z1), y, 1.0, MARBLE_2)
    tiled(b, rect(x0, x1, z0 + 0.8, z1 - 0.8), y, TERRA_LIGHT, "ol_tessera", 8.0)
    for z in (z0 + 0.4, z1 - 0.4):
        balustrade(b, "x", z, x0, x1, y, first=False, last=False, ball=ball)
        frieze(b, "z-" if z < (z0 + z1) / 2.0 else "z+", z0 if z < (z0 + z1) / 2.0 else z1, x0, x1, y - 0.95, y - 0.05, "ol_key_blue", MARBLE, depth=0.08)
    stops = [x0] + list(piers) + [x1]
    for x in piers:
        for z in (z0 + 1.6, z1 - 1.6):
            column(b, x, z, b.surface(x, z, 3.0), y - 1.0, 2.2)
    for a, c in zip(stops, stops[1:]):
        lo, hi = a + (1.2 if a in piers else 0.0), c - (1.2 if c in piers else 0.0)
        if hi - lo > 4.0:
            h = min(6.0, (hi - lo) * 0.42)
            b.add("ol_arch", [(lo + hi) / 2.0, y - 1.0 - h / 2.0, (z0 + z1) / 2.0], [hi - lo, h, z1 - z0 - 2.4], MARBLE, collide=False)


def _bridges(b: ArenaArea) -> None:
    bridge(b, -92.0, -60.0, 0.0, 8.0, F2, (-80.0, -70.0))
    bridge(b, -78.0, -60.0, -62.0, -54.0, F2, ())
    bridge(b, 60.0, 80.0, -72.0, -64.0, F2, ())
    bridge(b, 60.0, 84.0, -4.0, 4.0, F2, (76.6,))
    # and the one north to Dionysus's
    slab(b, rect(-6.0, 6.0, -100.0, -88.0), F2, 1.0, MARBLE_2)
    tiled(b, rect(-5.2, 5.2, -100.0, -88.0), F2, TERRA_LIGHT, "ol_tessera", 8.0)
    for x in (-5.6, 5.6):
        balustrade(b, "z", x, -100.0, -88.0, F2, first=False, last=False)
    b.add("ol_arch", [0.0, F2 - 3.4, -94.0], [12.0, 4.8, 9.6], MARBLE, r=[0.0, math.pi / 2.0, 0.0], collide=False)


def _west_garden(b: ArenaArea, rng: random.Random) -> None:
    """Olive terraces between the Heap and the salon."""
    for z0, z1, seed in ((-48.0, -24.0, 1), (18.0, 46.0, 2)):
        for i, (inset, top) in enumerate(((0.0, 1.4), (3.0, 2.8), (6.6, 4.2))):
            x0, x1 = -88.0 + inset * 0.7, -68.0 - inset * 0.7
            inner = rect(x0 + 2.1, x1 - 2.1, z0 + inset + 3.0, z1 - inset - 3.0) if i == 0 else (rect(x0 + 2.52, x1 - 2.52, z0 + inset + 3.6, z1 - inset - 3.6) if i == 1 else None)
            area = rect(x0, x1, z0 + inset, z1 - inset)
            plate(b, carve(area, [inner] if inner else []), top - 0.4, top - 0.4, STONE)
            plate(b, carve(rect(area[0] + 0.3, area[1] - 0.3, area[2] + 0.3, area[3] - 0.3), [inner] if inner else []), top, 0.4, GRASS if i % 2 == 0 else GRASS_DARK, studs=True, material="grass")
        mid = (z0 + z1) / 2.0
        olive(b, -80.0, mid - 3.6, 4.2, 1.0, seed)
        olive(b, -76.0, mid + 4.2, 4.2, 0.9, seed + 5)
        olive(b, -85.6, z0 + 2.4, 1.4, 0.8, seed + 7)
        for x, z, h in ((-70.4, z0 + 2.0, 12.0), (-70.4, z1 - 2.0, 13.0), (-86.4, z1 - 2.0, 12.0)):
            cypress(b, x, z, 1.4, h, 3.2)
    for i, (x, z, w) in enumerate(((-78.0, -16.0, 7.0), (-84.0, 12.6, 6.0), (-68.6, 10.4, 5.0), (-70.0, -18.0, 5.4), (-88.6, -20.0, 5.6))):
        tuft(b, x - w / 2.0, x + w / 2.0, z - w * 0.36, z + w * 0.36, 1.0 + 0.3 * (i % 3))
    for key, x, z, y, q in (("amphora", -82.6, -40.6, 2.8, 0), ("beehive", -72.4, -32.0, 2.8, 0), ("watering_can", -74.0, -42.0, 2.8, 1), ("wheelbarrow", -70.0, -38.0, 1.4, 0), ("apple_basket", -78.0, 28.0, 4.2, 0), ("column_stump", -73.0, 38.6, 2.8, 0), ("owl_statue", -83.6, 26.0, 2.8, 1),
                            ("sundial", -86.8, 34.0, 1.4, 0), ("runners_amphora", -70.0, 27.0, 1.4, 0), ("lyre", -78.0, -16.0, 1.0, 0), ("sphinx_cub", -84.0, 12.6, 1.3, 1), ("birdbath", -79.0, -7.4, 0.0, 0), ("laurel_pot", -66.8, -3.0, 0.0, 0), ("laurel_pot", -66.8, 11.6, 0.0, 0),
                            ("beehive", -86.0, -30.0, 1.4, 1)):
        place(b, key, x, z, y, q)


def _nectar(b: ArenaArea, rng: random.Random) -> None:
    """The stream down the east side: a jar tipped over on a crag, slabs
    across, flowers along it."""
    x0, x1, z0, z1 = STREAM
    for z in (-76.0, -52.0, -14.0, 14.0, 54.0, 84.0, 104.0):
        if abs(z + 68.0) > 5.0:
            bx(b, x0 - 0.6, x1 + 0.6, 0.0, 0.7, z - 4.0, z + 4.0, MARBLE_BLUE)
            tiled(b, rect(x0 - 0.4, x1 + 0.4, z - 3.8, z + 3.8), 0.7, MARBLE, "ol_marble", 9.0)
    for i in range(26):
        z = z0 + 8.0 + i * 9.1
        if any(abs(z - q) < 6.0 for q in (-76.0, -52.0, -14.0, 14.0, 54.0, 84.0, 104.0)):
            continue
        side = 1 if i % 2 else -1
        x = (x1 + 1.6) if side > 0 else (x0 - 1.0)
        c = (ROSE, FLAME, VIOLET, "#ffffff")[i % 4]
        for j in range(3):
            shape(b, "petalcup", x + (j - 1) * 0.5, 0.0, z + (j - 1) * 1.5, 1.2, 1.0 + 0.3 * j, 1.2, c)
    for i, z in enumerate((-100.0, -38.0, 34.0, 70.0, 94.0)):
        b.cyl([69.0 + (i % 2) * 1.6, -0.42, z], [2.6, 0.12, 2.6], LEAF, collide=False)
        shape(b, "petalcup", 69.0 + (i % 2) * 1.6, -0.36, z, 1.4, 1.0, 1.4, ("#ffffff", ROSE)[i % 2])
    # the jar it comes out of
    for x, z, w, h in ((69.0, -132.0, 16.0, 5.0), (62.0, -130.0, 8.0, 3.0), (77.0, -131.0, 7.0, 3.6), (69.0, -136.0, 13.0, 8.0)):
        b.add("rbox", [x, h / 2.0, z], [w, h, w * 0.7], STONE)
    b.add("ol_pithos", [69.4, 9.4, -132.0], [12.0, 15.0, 12.0], TERRA, r=[1.35, 0.0, 0.0], collide=False, decal="ol_pot_red")["dw"] = 1
    unseen(b, 64.0, 75.0, 5.0, 14.6, -138.0, -126.0)
    for i in range(4):
        bx(b, 66.8, 71.8, -0.6, 8.6 - i * 2.4, -124.6 + i * 0.6, -124.0 + i * 0.6, "#ffc94a" if i % 2 else "#ffd86a", material="glass", alpha=0.8, collide=False)
    for key, x, z, q in (("amphora", 78.0, -96.0, 0), ("nectar_jug", 64.8 - 0.4, -103.0, 0), ("black_hydria", 77.6, -30.0, 0), ("grapes_bowl", 77.4, 24.0, 0), ("laurel_pot", 77.6, 52.0, 0), ("runners_amphora", 77.6, 74.0, 0), ("column_stump", 77.0, 98.0, 0), ("cornucopia", 77.4, -10.0, 3), ("birdbath", 77.6, -56.0, 0)):
        place(b, key, x, z, 0.0, q)


# ===================================================== Poseidon's Wet Room
W_F = 0.6                               # its tiles
BARREL = (107.0, 10.0, 12.0, 10.6)      # the hollow of the wave: middle x and y, and its half sizes
CREST, WAVE_E, DECK = 116.0, 171.0, 25.0
WATER = ["#0b4488", "#0d529c", "#0f63b2", "#1478c6", "#1c90d4", "#2aa8dc", "#48c0e2", "#78d8ec", "#b4ecf6"]


def _swell(z: float) -> float:
    """How big the wave is, from end to end: biggest in the middle."""
    return 0.70 + 0.30 * math.cos(math.pi * z / 104.0)


def wave_top(x: float, z: float) -> float:
    """The top of the water at (x, z), over the wave's crest and back."""
    k = _swell(z)
    if x < CREST:
        return (24.4 - ((CREST - x) / 21.0) ** 2 * 6.0) * k
    return 2.0 + 22.4 * k * max(0.0, (WAVE_E + 1.0 - x) / (WAVE_E + 1.0 - CREST)) ** 1.2


def _wave(b: ArenaArea) -> None:
    """A wave held in the air: courses of water, dark at the foot and white
    at the crest, hollow where it curls.  It is as solid as it looks."""
    cx, cy, rx, ry = BARREL
    n = 11
    for i in range(n):
        z0, z1 = -44.0 + 88.0 * i / n, -44.0 + 88.0 * (i + 1) / n
        zm = (z0 + z1) / 2.0
        k = _swell(zm)
        lean = 1.4 * math.sin(zm * 0.13 + 1.0)
        c0, r0, r1 = cy * k, rx * (0.8 + 0.2 * k), ry * k
        for j in range(9):
            ya, yb = j * 2.9 * k, (j + 1) * 2.9 * k
            ym = (ya + yb) / 2.0
            d = (ym - c0) / r1
            # where the water starts at this height: the hollow's far side, or
            # (over the hollow, and out at the lip) the front of the curl
            start = cx + lean + r0 * math.sqrt(max(0.0, 1.0 - d * d)) if abs(d) < 1.0 else (95.6 + lean if d > 0 else cx)
            while d >= 1.0 and start < CREST and wave_top(start + 1.5, zm) < yb:
                start += 3.0
            end = start
            while end < WAVE_E - 0.1 and wave_top(end + 2.6, zm) >= yb - 0.01:
                end += 3.0
            if end - start > 1.0:
                bx(b, start, min(end, WAVE_E), ya if j else 0.0, yb, z0, z1, WATER[j], material="glass")
            # the lip, hanging over the hollow
            if 0.34 < d < 1.0:
                inner = cx + lean - r0 * math.sqrt(1.0 - d * d)
                tip = 94.4 + lean + (1.0 - d) * 1.6
                if inner - tip > 0.6:
                    bx(b, tip, inner, ya, yb, z0, z1, WATER[min(8, j + 1)], material="glass")
        # its back, a step at a time down to the floor, and foam along the top
        x = 95.6 + lean
        while x < WAVE_E - 0.5:
            x2 = min(x + 3.0, WAVE_E)
            top = wave_top((x + x2) / 2.0, zm)
            base = math.floor(top / (2.9 * k)) * 2.9 * k
            if top - base < 0.2:
                base -= 2.9 * k
            foam = CREST - 14.0 < x < CREST + 6.0
            bx(b, x, x2, max(0.0, base), top, z0, z1, FOAM if foam else (WATER[8] if int(x) % 2 else WATER[7]), material="glass")
            x = x2
    # foam along the lip, coming down in fingers
    for i in range(23):
        z = -42.6 + i * 3.87
        k = _swell(z)
        lean = 1.4 * math.sin(z * 0.13 + 1.0)
        reach = (0.0, 1.0, 0.4, 1.4, 0.7)[i % 5]
        for j, w in enumerate((3.4, 2.5, 1.7, 1.0)[:2 + (i * 2) % 3]):
            b.add("rbox", [94.6 + lean - j * 1.15 - reach * 0.5, 17.4 * k - j * (1.9 + reach * 0.5), z + (0.5 if j % 2 else -0.3)], [w, w * 1.05, w * 1.12], "#ffffff" if j % 2 == 0 else FOAM, material="glass", collide=False)
    for i in range(9):
        z = -40.0 + i * 10.0
        x = 108.0 + (i * 7) % 11
        b.add("rbox", [x, wave_top(x, z) + 0.3, z], [5.0, 1.6, 6.4], "#ffffff", material="glass")


def _wet_room(b: ArenaArea) -> None:
    x0, x1, z0, z1 = WAVE
    slab(b, rect(x0, 114.0, z0, z1), W_F, W_F, SEA_DARK)
    pave(b, rect(x0 + 1.6, 114.0, z0, z1), [], W_F, SEA, "ol_pool", 8.0)
    # the front: a gate of two tridents and a low wall of scales
    for a, c in ((z0, -30.0), (-18.0, -8.0), (8.0, 18.0), (30.0, z1)):
        wrap(b, x0, x0 + 1.6, 0.0, 6.4, a, c, SEA, "ol_scale")
        bx(b, x0 - 0.3, x0 + 1.9, 6.4, 7.0, a, c, SAND)
        for z in (a + 0.8, c - 0.8):
            shape(b, "ol_conch", x0 + 0.8, 7.0, z, 2.8, 2.0, 2.0, "#ffb48a", yaw=z)
    for z in (-8.0, 8.0):
        b.cyl([x0 + 0.8, 10.0, z], [1.3, 19.0, 1.3], SEA_DARK, material="metal")
        bx(b, x0 + 0.2, x0 + 1.4, 19.5, 20.7, z - 2.9, z + 2.9, GOLD, material="metal")
        for dz in (-2.4, 0.0, 2.4):
            bx(b, x0 + 0.3, x0 + 1.3, 20.7, 24.6, z + dz - 0.5, z + dz + 0.5, GOLD, material="metal")
            b.cone([x0 + 0.8, 25.8, z + dz], [1.9, 2.6, 1.9], GOLD, material="metal", collide=False)
    k = Nook(b, x0 + 0.8, 0.0, W_F, 3)
    k.build([B(0.0, 11.0, 0.0, 14.6, 3.0, 0.8, SEA_DARK)])
    lettered(k, "WET ROOM", 12.5, 0.42, 13.0, 2.4, ink="#f2fcff")
    # the ends of the hall
    for z, face in ((z0, 1), (z1, -1)):
        wrap(b, x0 + 1.6, 84.0, 0.0, 8.0, min(z, z + face * 1.6), max(z, z + face * 1.6), SEA, "ol_scale")
        bx(b, x0 + 1.6, 84.0, 8.0, 8.6, min(z, z + face * 1.6), max(z, z + face * 1.6), SAND)
    # showers, lockers, towels
    for i, z in enumerate((-38.0, -33.0)):
        b.cyl([85.0, 5.0, z], [0.5, 9.0, 0.5], STEEL, material="metal")
        bx(b, 85.0, 87.6, 9.2, 9.6, z - 0.2, z + 0.2, STEEL, material="metal")
        b.add("bell", [87.6, 8.9, z], [2.0, 0.8, 2.0], STEEL, collide=False, material="metal")
    k = Nook(b, 82.0, 25.0, W_F, 1)
    for i in range(4):
        k.build([B(-5.4 + i * 2.7, 0.0, 1.0, 2.6, 5.6, 1.8, (AEGEAN, GOLD, ROSE_DARK, LEAF)[i], dec="ol_shutter"), B(-5.4 + i * 2.7, 5.6, 1.0, 2.7, 0.3, 2.0, SAND)])
    # the plug
    b.cyl([90.0, W_F + 0.35, 0.0], [9.0, 0.7, 9.0], GOLD, material="metal")
    b.cyl([90.0, W_F + 0.85, 0.0], [6.6, 0.3, 6.6], INK)
    b.add("ring", [90.0, W_F + 1.6, 0.0], [2.4, 1.0, 2.4], GOLD, collide=False, material="metal")
    for i in range(9):
        b.add("ring", [90.0 + i * 0.9, W_F + 2.0 + i * 2.1, 0.0], [1.1, 0.5, 1.1], GOLD, r=[0.0, 0.0, 1.2 if i % 2 else 0.2], collide=False, material="metal")
        b.box([90.0 + i * 0.9, W_F + 2.4 + i * 2.1, 0.0], [0.2, 2.2, 0.2], GOLD_DARK, collide=False, material="metal")
    k = Nook(b, 85.6, 7.0, W_F, 3)
    k.build([B(0.0, 0.0, 0.0, 0.3, 3.0, 0.3, WOOD_DARK), B(0.0, 2.8, 0.2, 5.4, 2.4, 0.2, "#ffc81e", dec=text("DO NOT PULL THE PLUG", "#ffc81e", RED, 5.4, 2.4))])
    for key, x, z, q in (("wet_floor", 88.0, -14.0, 1), ("wet_floor", 92.6, 18.0, 1), ("triton_conch", 84.0, -24.0, 1), ("triton_conch", 86.0, 36.0, 1), ("trident", 84.4, 13.6, 1), ("trident", 84.4, -13.6, 1), ("coral", 84.0, 40.6, 0), ("coral", 90.6, 40.0, 0), ("sea_krater", 91.0, -22.0, 0),
                         ("sea_krater", 88.0, 32.0, 0), ("lifebuoy", 91.4, -40.0, 0), ("rubber_duck", 94.0, -8.0, 1), ("diving_helmet", 85.4, 31.8, 1), ("coral", 105.0, -36.0, 0), ("triton_conch", 104.0, 24.0, 3), ("sea_krater", 106.0, 6.0, 0), ("trident", 107.4, -14.0, 3), ("coral", 107.6, 36.0, 0),
                         ("rubber_duck", 101.0, -26.0, 1), ("washtub", 94.6, 38.0, 0), ("lifebuoy", 99.6, 41.4, 2)):
        place(b, key, x, z, W_F, q)


def _argo(b: ArenaArea) -> None:
    """The Argo, parked on the wave's back with her nose over the edge."""
    d = DECK
    # the hull in three courses, narrowing to the bow and the stern
    for x0, x1, w, y0, y1, c in ((103.0, 149.0, 5.4, d - 5.0, d - 2.6, WOOD_DARK), (100.6, 150.6, 6.6, d - 2.6, d - 0.8, WOOD), (99.0, 152.0, 7.4, d - 0.8, d, WOOD_LIGHT)):
        wrap(b, x0, x1, y0, y1, -w, w, c, "ol_wood")
    for s in (-1, 1):
        z = s * 7.0
        for a, c in _between(99.0, 152.0, [(127.0, 134.0)] if s > 0 else []):
            wrap(b, a, c, d, d + 2.6, z - 0.4, z + 0.4, WOOD, "ol_wood")
            bx(b, a, c, d + 2.6, d + 3.0, z - 0.6, z + 0.6, GOLD, material="metal")
        for i in range(9):
            x = 104.6 + i * 5.2
            if s > 0 and 125.0 < x < 136.0:
                continue
            b.add("disc", [x, d + 1.3, s * 7.6], [3.0, 3.0, 0.36], (RED, AEGEAN, GOLD)[i % 3], r=[0.0, 0.0 if s > 0 else math.pi, 0.0], collide=False)
            b.add("disc", [x, d + 1.3, s * 7.76], [1.3, 1.3, 0.36], GOLD, r=[0.0, 0.0 if s > 0 else math.pi, 0.0], collide=False)
            b.box([x + 2.4, d - 3.4, s * 10.6], [0.4, 0.4, 9.4], WOOD_LIGHT, r=[s * 0.42, 0.0, 0.0], collide=False)
    # bow: eyes, a ram, open for the gangplank; stern: a swan's neck of gold
    for s in (-1, 1):
        wrap(b, 98.2, 99.0, d, d + 2.6, s * 7.4 if s < 0 else 4.0, -4.0 if s < 0 else 7.4, WOOD, "ol_wood")
        b.add("disc", [100.4, d - 1.7, s * 6.76], [2.6, 2.0, 0.3], "#ffffff", r=[0.0, 0.0 if s > 0 else math.pi, 0.0], collide=False)
        b.add("disc", [100.2, d - 1.7, s * 6.9], [1.1, 1.1, 0.3], INK, r=[0.0, 0.0 if s > 0 else math.pi, 0.0], collide=False)
    b.cone([96.6, d - 3.8, 0.0], [3.4, 9.0, 3.4], GOLD, r=[0.0, 0.0, math.pi / 2.0], collide=False, material="metal")
    wrap(b, 151.2, 152.0, d, d + 2.6, -6.6, 6.6, WOOD, "ol_wood")
    b.add("ol_horn", [153.0, d + 5.4, 0.0], [7.0, 12.0, 2.4], GOLD, r=[0.0, math.pi, 0.0], collide=False, material="metal")
    # the mast, the yard, the shrouds (the sail is the script's)
    b.cyl([125.0, d + 13.0, 0.0], [1.5, 26.0, 1.5], WOOD_DARK)
    b.box([125.0, d + 22.0, 0.0], [0.9, 0.9, 24.0], WOOD)
    b.sphere([125.0, d + 26.6, 0.0], [1.8, 1.8, 1.8], GOLD, collide=False, material="metal")
    b.cyl([125.0, d + 24.0, 0.0], [4.0, 1.6, 4.0], WOOD, collide=False)
    # the cabin aft, its roof a deck of its own
    pierced(b, "z", 141.4, 0.8, -6.6, 6.6, d, d + 8.6, WOOD_LIGHT, doors=[(-3.0, 3.0, d + 5.0)], ring="")
    for s in (-1, 1):
        wrap(b, 141.8, 151.2, d, d + 8.6, s * 6.2 - 0.4, s * 6.2 + 0.4, WOOD_LIGHT, "ol_wood")
    wrap(b, 140.4, 151.2, d + 8.6, d + 9.2, -7.0, 7.0, AEGEAN, "ol_key_white")
    # the gangplank up from the bridge, and a stair down onto the water
    for i in range(6):
        x = 84.0 + 2.5 * i
        top = F2 + 7.0 * (i + 1) / 6.0
        wrap(b, x, x + 2.5, top - 1.3, top, -4.0, 4.0, WOOD_LIGHT, "ol_wood")
        for z in (-3.7, 3.7):
            bx(b, x + 0.9, x + 1.5, top, top + 3.0, z - 0.3, z + 0.3, WOOD_DARK)
            bx(b, x, x + 2.5, top + 2.6, top + 3.0, z - 0.2, z + 0.2, GOLD, material="metal")
    slab(b, rect(127.0, 134.0, 7.4, 13.0), d, 0.8, WOOD_LIGHT)
    flight(b, "x", 134.0, 158.0, 7.4, 13.0, d, 7.0, WOOD, fill=4.0, rise=1.6)
    k = Nook(b, 97.6, 9.0, d - 1.0, 3)
    k.build([B(0.0, 0.0, 0.0, 6.0, 2.6, 0.3, "#ffc81e", dec=text("PARKED. FINE: 1 ISLAND", "#ffc81e", INK, 6.0, 2.6)), B(3.4, 0.6, 0.0, 1.0, 0.4, 0.3, WOOD_DARK)])
    b.add("ol_wheel", [118.0, d + 1.9, 5.4], [3.4, 3.4, 0.6], GOLD, collide=False, material="metal")
    bx(b, 116.6, 119.4, d, d + 0.6, 4.6, 6.2, "#ffc81e")
    for key, x, z, q in (("wine_barrel", 104.0, -5.0, 0), ("rope_coil", 108.4, 4.8, 0), ("oars", 112.0, -5.6, 0), ("treasure_chest", 116.4, -5.2, 0), ("sea_krater", 121.0, 4.6, 0), ("fleece", 129.8, -5.0, 0), ("wine_barrel", 137.6, -5.0, 0), ("amphora", 138.4, 4.8, 0), ("trident", 143.6, -4.4, 1),
                         ("treasure_chest", 148.8, -3.6, 3), ("lantern", 149.6, 3.6, 0), ("toy_horse", 146.0, 4.4, 2), ("rope_coil", 133.4, 4.6, 0)):
        place(b, key, x, z, d, q)
    place(b, "helmet_stand", 146.0, 0.0, d + 9.2, 3)
    place(b, "telescope", 143.0, 3.8, d + 9.2, 3)
    # things washed up on its back
    for key, x, z in (("lifebuoy", 142.0, -30.0), ("coral", 154.0, -20.0), ("triton_conch", 160.0, 24.0), ("rubber_duck", 150.0, 34.0), ("sea_krater", 163.0, -34.0), ("treasure_chest", 164.0, 36.0)):
        n = 11
        i = min(n - 1, int((z + 44.0) / 88.0 * n))
        zm = -44.0 + 88.0 * (i + 0.5) / n
        lean = 1.4 * math.sin(zm * 0.13 + 1.0)
        a = 95.6 + lean + math.floor((x - 95.6 - lean) / 3.0) * 3.0
        place(b, key, a + 1.5, zm, wave_top(a + 1.5, zm))


# ========================================================= the Muses' stage
ORCH = (-128.0, -96.0)                  # the middle of the dancing floor


def _muses(b: ArenaArea) -> None:
    """An open theatre: rings of seats climbing east to a box at 18, the
    stage and its house on the west side."""
    ox, oz = ORCH
    cell = 4.0
    # the seats: every cell of a square grid as high as its ring, laid in runs
    rows: Dict[Tuple[float, int], List[Tuple[float, float]]] = {}
    for i in range(-2, 13):
        for j in range(-12, 12):
            x, z = ox + (i + 0.5) * cell, oz + (j + 0.5) * cell
            r = math.hypot(x - ox, z - oz)
            if r < 17.0 or r > 51.0 or x < ox - 6.0 or x + 2.0 > -78.0:
                continue
            ring = int((r - 17.0) // 4.3)
            # two gangways up through them, straight steps of a half
            rows.setdefault((x, ring), []).append((z - cell / 2.0, z + cell / 2.0))
    for (x, ring), runs in sorted(rows.items()):
        runs.sort()
        merged = [list(runs[0])]
        for a, c in runs[1:]:
            if abs(a - merged[-1][1]) < 1e-6:
                merged[-1][1] = c
            else:
                merged.append([a, c])
        top = 1.4 + ring * 1.6
        for a, c in merged:
            bx(b, x - 2.0, x + 2.0, 0.0, top, a, c, MARBLE if ring % 2 else MARBLE_2)
            if ring % 2 == 0:
                part = bx(b, x - 1.8, x + 1.8, top, top + 0.12, a + 0.2, c - 0.2, TERRA if (int(x) // 4) % 2 else AEGEAN, collide=False)
    # the dancing floor
    b.cyl([ox, 0.3, oz], [33.0, 0.6, 33.0], MARBLE)
    b.cyl([ox, 0.65, oz], [29.0, 0.1, 29.0], TERRA_LIGHT, collide=False)
    b.cyl([ox, 0.72, oz], [27.0, 0.06, 27.0], MARBLE, collide=False)
    wrap(b, ox - 7.0, ox + 7.0, 0.72, 0.86, oz - 7.0, oz + 7.0, MARBLE, "ol_mos_horse", collide=False)
    # the stage, three up, with a stair at each end and one in the middle
    s0, s1 = -156.0, -143.0
    wrap(b, s0, s1, 0.0, 3.6, oz - 27.0, oz + 27.0, WOOD, "ol_wood")
    for i in range(6):
        tiled(b, rect(s0, s1 - 0.4, oz - 27.0 + i * 9.0, oz - 18.0 + i * 9.0), 3.6, WOOD_LIGHT, "ol_wood", 13.0)
    frieze(b, "x+", s1, oz - 27.0, -100.0, 0.9, 3.1, "ol_run_blue", AEGEAN)
    frieze(b, "x+", s1, -92.0, oz + 27.0, 0.9, 3.1, "ol_run_blue", AEGEAN)
    flight(b, "x", -138.0, s1, -100.0, -92.0, 0.0, 3.6, MARBLE, fill=0.0, rise=1.2)
    for z0, z1 in ((oz - 27.0, oz - 20.0), (oz + 20.0, oz + 27.0)):
        flight(b, "z", (z0 - 6.0) if z0 < oz else (z1 + 6.0), z0 if z0 < oz else z1, -155.0, -146.0, 0.0, 3.6, MARBLE, fill=0.0, rise=1.2)
    # the house behind it: three doors, a storey of pillars, a roof you can get onto
    h0, h1 = -171.0, s0
    pierced(b, "z", h1 - 0.8, T, oz - 26.0, oz + 26.0, 3.6, 17.0, TERRA_LIGHT, doors=[(-100.0, -92.0, 9.6), (-117.0, -110.0, 9.6), (-82.0, -75.0, 9.6)], ring=GOLD)
    for z in (oz - 25.6, oz + 25.6):
        pierced(b, "x", z, 0.8, h0, h1 - T, 0.6, 17.0, TERRA_LIGHT, doors=[(-167.0, -160.0, 7.0)] if z > oz else [], ring=GOLD)
    bx(b, h0, h0 + 0.8, 0.6, 17.0, oz - 25.2, oz + 25.2, TERRA_LIGHT)
    wrap(b, h0 + 0.8, h1 - T, 0.0, 3.6, oz - 25.2, oz + 13.0, WOOD, "ol_wood")
    flight(b, "z", oz + 25.0, oz + 13.0, h0 + 0.8, h1 - T, 0.6, 3.6, WOOD_LIGHT, fill=0.0, rise=1.0)
    slab(b, rect(h0, h1 - T, oz + 13.0, oz + 26.0), 0.6, 0.6, MARBLE_2)
    for i in range(4):
        tiled(b, rect(h0 + 0.8, h1 - T, oz - 25.2 + i * 9.55, oz - 25.2 + (i + 1) * 9.55), 3.6, "#d8a86a", "ol_wood", 14.0)
    slab(b, rect(h0 - 1.0, h1 + 1.2, oz - 27.0, oz + 27.0), 18.0, 1.0, MARBLE)
    ceiling(b, rect(h0 + 0.8, h1 - T, oz - 25.0, oz + 25.0), 17.0, MARBLE, "ol_coffer_red", 12.6)
    frieze(b, "x+", h1 + 1.2, oz - 27.0, oz + 27.0, 17.05, 17.95, "ol_key_red", MARBLE, depth=0.08)
    for z in (-121.0, -105.0, -87.0, -71.0):
        column(b, h1 + 1.7, z, 3.6, 16.0, 2.2)
    bx(b, h1, h1 + 3.2, 16.0, 17.0, oz - 26.0, oz + 26.0, MARBLE)
    frieze(b, "x+", h1 + 3.2, oz - 26.0, oz + 26.0, 16.05, 16.95, "ol_palm", ROSE_DARK, depth=0.1)
    board(b, "x+", h1 + 3.2, oz, 18.4, 20.0, 5.4, dec="ol_masks", back=WINE, frame=GOLD, depth=0.6)
    for z in (-113.5, -78.5):
        shape(b, "ol_curtain", h1 + 0.5, 4.0, z, 7.6, 11.6, 1.6, RED, yaw=math.pi / 2.0)
    for s in (-1, 1):
        balustrade(b, "x", oz + s * 26.4, h0 - 0.6, h1 + 0.8, 18.0)
        a, c = sorted((oz + s * 10.4, oz + s * 25.8))
        balustrade(b, "z", h1 + 0.8, a, c, 18.0, first=s > 0, last=s < 0)
    balustrade(b, "z", h0 - 0.4, oz - 25.8, oz + 25.8, 18.0, first=False, last=False)
    # up to the roof from the north: a stair outside
    flight(b, "x", -142.0, -170.0, oz - 34.0, oz - 27.0, 0.0, 18.0, MARBLE_2, fill=0.0, rise=1.5)
    slab(b, rect(-176.0, -170.0, oz - 34.0, oz - 27.0), 18.0, 1.0, MARBLE_2)
    # the crane for gods who come down at the end
    b.cyl([-166.0, 25.0, -118.0], [1.4, 14.0, 1.4], WOOD_DARK)
    b.box([-157.0, 32.4, -118.0], [24.0, 1.0, 1.0], WOOD)
    b.box([-169.0, 32.4, -118.0], [3.0, 3.0, 3.0], STONE_DARK)
    k = Nook(b, -160.0, -112.0, 18.0, 1)
    k.build([B(0.0, 0.0, 0.0, 0.3, 3.4, 0.3, WOOD_DARK), B(0.0, 2.6, 0.2, 6.6, 2.4, 0.2, PAPER, dec=text("DEUS EX MACHINA HIRE", PAPER, INK, 6.6, 2.4))])
    # the box at the top, where the bridge from the terrace comes in
    slab(b, rect(-90.0, -78.0, -70.0, -46.0), 18.0, 1.0, MARBLE_2)
    tiled(b, rect(-89.4, -78.0, -69.4, -46.6), 18.0, "#c8506a", "ol_check", 6.0)
    for x, z in ((-88.6, -68.6), (-88.6, -58.0), (-88.6, -47.4), (-79.4, -68.6), (-79.4, -47.4)):
        column(b, x, z, b.surface(x, z, 14.0), 17.0, 1.8)
    for x, z in ((-88.8, -68.8), (-88.8, -47.2), (-79.2, -68.8), (-79.2, -47.2)):
        b.cyl([x, 22.6, z], [0.7, 9.2, 0.7], GOLD, material="metal")
    for i in range(3):
        inset = i * 1.6
        wrap(b, -90.0 + inset, -78.0 - inset, 27.2 + i * 0.9, 28.1 + i * 0.9, -70.0 + inset, -46.0 - inset, MARBLE, "ol_stripe_red")
    balustrade(b, "z", -89.4, -60.6, -46.4, 18.0)
    balustrade(b, "x", -69.4, -88.8, -78.2, 18.0)
    balustrade(b, "x", -46.6, -88.6, -78.2, 18.0, first=False)
    # ... and down from it to the seats
    flight(b, "x", -99.0, -90.0, -68.6, -61.0, 11.0, 18.0, MARBLE, fill=0.0, rise=1.4)
    for i in range(3):
        stamp(b, [B(0.0, 0.0, 0.0, 2.4, 1.6, 2.2, GOLD_DARK), R(0.0, 1.6, 0.0, 2.2, 0.4, 2.0, RED), B(0.0, 1.6, -0.9, 2.4, 3.2, 0.4, GOLD, m="metal")], -85.0, -59.0 + i * 4.4, 18.0, 3)
    # the orchestra, playing itself (the script has the bows), and the props table
    for key, x, z, y, q in (("lyre", -132.0, -105.0, 0.6, 1), ("harp", -126.0, -107.0, 0.6, 0), ("lyre", -120.0, -88.0, 0.6, 2), ("harp", -132.6, -86.0, 0.6, 1), ("mask_stand", -152.0, -118.0, 3.6, 1), ("mask_stand", -152.0, -74.0, 3.6, 1), ("mask_stand", -149.0, -104.6, 3.6, 1),
                            ("stage_lantern", -147.0, -122.0, 3.6, 1), ("stage_lantern", -147.0, -70.0, 3.6, 1), ("column_stump", -151.4, -88.0, 3.6, 0), ("throne", -151.0, -96.0, 3.6, 1), ("mask_stand", -167.0, -118.0, 3.6, 1), ("dress_form", -167.4, -112.0, 3.6, 1), ("dress_form", -167.4, -108.0, 3.6, 1),
                            ("prop_crown", -167.0, -101.0, 6.6, 1), ("top_hat", -167.0, -98.4, 6.6, 1), ("mask_stand", -160.0, -119.0, 3.6, 0), ("harp", -167.6, -88.6, 3.6, 1), ("shell_mirror", -160.0, -103.6, 3.6, 3), ("dress_form", -160.0, -88.0, 3.6, 3), ("runners_amphora", -168.0, -78.0, 0.6, 1),
                            ("makeup_case", -167.0, -95.4, 6.6, 1), ("stage_lantern", -160.4, -78.6, 0.6, 0), ("poet_bust", -163.0, -116.0, 18.0, 1), ("poet_bust", -163.0, -76.0, 18.0, 1), ("sphinx_cub", -161.0, -84.0, 18.0, 1), ("mask_stand", -82.0, -50.0, 18.0, 3), ("grapes_bowl", -84.0, -67.0, 18.0, 0),
                            ("goblet", -82.4, -66.6, 18.0, 0), ("lyre", -114.0, -120.0, b.surface(-114.0, -120.0, 14.0), 0), ("runners_amphora", -102.0, -118.0, b.surface(-102.0, -118.0, 14.0), 0), ("cornucopia", -98.0, -90.0, b.surface(-98.0, -90.0, 14.0), 3), ("pouffe", -106.0, -74.0, b.surface(-106.0, -74.0, 14.0), 0),
                            ("poet_bust", -118.0, -64.0, b.surface(-118.0, -64.0, 14.0), 2), ("scroll_basket", -90.0, -98.0, b.surface(-90.0, -98.0, 14.0), 0)):
        place(b, key, x, z, y, q)
    stamp(b, fx.table(9.0, 3.0, top=WOOD, legs=WOOD_DARK), -167.2, -98.0, 3.6, 1)
    for x, z in ((-163.0, -112.0), (-163.0, -92.0), (-163.0, -78.0)):
        lantern_on(b, x, 17.0, z, 3.0)
    board(b, "x-", h1 - T, -86.6, 11.4, 5.6, 2.6, "NO WHISTLING", RED, "#ffffff", frame=GOLD)
    board(b, "x+", h0 + 0.8, -104.0, 10.0, 8.0, 5.0, "NINE MUSES ONE BATHROOM", PAPER, INK, frame=GOLD)
    # olives behind the top row
    for x, z, s in ((-84.0, -136.0, 1.1), (-100.0, -142.0, 1.0), (-118.0, -145.0, 1.0)):
        planter(b, x - 3.4, x + 3.4, z - 3.0, z + 3.0, 0.0, 1.6)
        olive(b, x, z, 1.9, s, int(-x))


# ================================================ Hephaestus's Repair Shop
FG = 0.6                                # its floor
FORGE_IN = rect(90.0, 158.0, -132.0, -66.0)
CRATER = rect(112.0, 136.0, -110.0, -88.0)


def hex_rock(b: ArenaArea, x: float, z: float, y: float, h: float, w: float, c: str = BASALT) -> None:
    """A six-sided column of basalt."""
    shape(b, "hexprism", x, y, z, w, h, w * 0.9, c, yaw=(x * 7 + z) % 1.0, solid=0.74)


def _forge(b: ArenaArea, rng: random.Random) -> None:
    """A smithy in a crag of black stone with its top off."""
    from .rooms import openings
    x0, x1, z0, z1 = FORGE_IN
    X0, X1, Z0, Z1 = 81.6, 166.4, -140.4, -57.6
    top = 30.0
    # the crag's bones: four walls eight thick, the way in at the bottom, the
    # way in from the bridge at 18, and one more in the south side
    openings(b, "z", (X0 + x0) / 2.0, x0 - X0, Z0, Z1, 0.0, top, BASALT, [(-104.0, -94.0, -1.0, 11.6), (-72.0, -64.0, 18.0, 27.2)])
    openings(b, "z", (X1 + x1) / 2.0, X1 - x1, Z0, Z1, 0.0, top, BASALT_DARK, [])
    openings(b, "x", (Z0 + z0) / 2.0, z0 - Z0, x0, x1, 0.0, top, BASALT_DARK, [])
    openings(b, "x", (Z1 + z1) / 2.0, Z1 - z1, x0, x1, 0.0, top, BASALT, [(118.0, 128.0, -1.0, 11.6)])
    arch(b, "z", (X0 + x0) / 2.0, x0 - X0 + 0.2, -104.0, -94.0, 5.8, BASALT_LIGHT, ring=EMBER)
    arch(b, "x", (Z1 + z1) / 2.0, Z1 - z1 + 0.2, 118.0, 128.0, 5.8, BASALT_LIGHT, ring=EMBER)
    arch(b, "z", (X0 + x0) / 2.0, x0 - X0 + 0.2, -72.0, -64.0, 22.6, BASALT_LIGHT, ring=EMBER)
    slab(b, rect(80.0, x0, -72.0, -64.0), 18.0, 1.0, BASALT_LIGHT)
    slab(b, rect(X0 - 2.0, x0, -104.0, -94.0), FG, FG, BASALT_LIGHT)
    slab(b, rect(118.0, 128.0, z1, Z1 + 2.0), FG, FG, BASALT_LIGHT)
    # its roof, with the hole the chimney is, and the cone that stands on it:
    # columns of basalt, taller towards the rim
    plate(b, carve(rect(X0, X1, Z0, Z1), [CRATER]), top + 1.0, 1.0, BASALT_DARK)
    shades = (BASALT, BASALT_LIGHT, BASALT_DARK, BASALT)
    hot = []
    for i in range(12):
        for j in range(11):
            x, z = X0 + 3.6 + i * 7.06 + (j % 2) * 1.6, Z0 + 3.8 + j * 7.54
            d = max(abs(x - 124.0) - 12.0, abs(z + 99.0) - 11.0)
            if d < 3.0:
                continue
            h = max(1.6, 17.0 - 0.42 * d - (i * 5 + j * 3) % 4)
            x, z = min(X1 - 3.4, x), min(Z1 - 3.4, z)
            hex_rock(b, x, z, top + 0.9, h, 8.6, shades[(i * 3 + j) % 4])
            if d < 9.0 and (i + j) % 3 == 0:
                hot.append((x, z, top + 0.9 + h))
    for x, z, y in hot:
        b.add("hexprism", [x, y + 0.1, z], [7.4, 0.3, 6.7], EMBER, collide=False, material="neon", decal="ol_ember")
    # lava: over the rim, down the cone in steps, down the wall to a pool
    for (x0_, x1_, z0_, z1_, dx, dz) in ((106.0, 110.4, -84.0, -80.0, 0.0, 1.0), (109.0, 105.0, -116.0, -112.0, -1.0, 0.0)):
        for k_ in range(6):
            fall = 47.0 - k_ * 2.9
            if dz:
                bx(b, x0_, x1_, fall - 3.6, fall, z0_ - 2.0 + k_ * 4.3, z0_ + 3.6 + k_ * 4.3, EMBER, material="neon", collide=False, decal="ol_ember")["dw"] = 1
            else:
                bx(b, x1_ - 1.6 - k_ * 4.0, x1_ + 4.0 - k_ * 4.0, fall - 3.6, fall, z0_, z1_, EMBER, material="neon", collide=False, decal="ol_ember")["dw"] = 1
    for y0_, y1_ in ((0.9, 11.0), (11.0, 21.6), (21.6, 32.6)):
        bx(b, 106.0, 110.4, y0_, y1_, Z1 + 5.2, Z1 + 5.9, EMBER, material="neon", collide=False, decal="ol_ember")["dw"] = 1
        bx(b, X0 - 5.9, X0 - 5.2, y0_, y1_, -116.0, -112.0, EMBER, material="neon", collide=False, decal="ol_ember")["dw"] = 1
    bx(b, 104.6, 111.8, 0.0, 33.0, Z1, Z1 + 5.2, BASALT_DARK)
    bx(b, X0 - 5.2, X0, 0.0, 33.0, -117.4, -110.6, BASALT_DARK)
    for x, z in ((108.2, Z1 + 7.0), (X0 - 7.0, -114.0)):
        b.cyl([x, 0.5, z], [10.0, 1.0, 10.0] if z > -100 else [9.0, 1.0, 9.0], BASALT_DARK)
        b.cyl([x, 0.98, z], [8.4, 0.16, 8.4] if z > -100 else [7.4, 0.16, 7.4], EMBER, collide=False, material="neon", decal="ol_ember")
    # the outside: columns of it, tall and short, the way it cooled
    for side, lo, hi in (("x-", Z0, Z1), ("x+", Z0, Z1), ("z-", X0, X1), ("z+", X0, X1)):
        n = int((hi - lo) // 5.8)
        for i in range(n + 1):
            u = lo + (hi - lo) * i / n
            for row in range(2):
                h = rng.uniform(22.0, 34.0) if row == 0 else rng.uniform(3.0, 17.0)
                off = 1.2 if row == 0 else 4.6
                uu = u + (2.6 if row else 0.0)
                x, z = {"x-": (X0 - off, uu), "x+": (X1 + off, uu), "z-": (uu, Z0 - off), "z+": (uu, Z1 + off)}[side]
                if side == "x-" and (-107.6 < z < -90.4 or (-75.6 < z < -60.4 and (row == 0 or h > 14.0))):
                    if row == 0 and -75.6 < z < -60.4:
                        hex_rock(b, x, z, 0.0, 16.4, 6.2, BASALT)
                    continue
                if side == "z+" and (114.4 < x < 131.6 or (row and 101.0 < x < 115.0)):
                    continue
                if side == "x-" and row and -121.0 < z < -107.0:
                    continue
                if x < 77.4 or x > 172.0:
                    continue
                hex_rock(b, x, z, 0.0, h, rng.uniform(5.8, 7.2), rng.choice([BASALT, BASALT, BASALT_DARK, BASALT_LIGHT]))
    k = Nook(b, X0 - 1.6, -99.0, FG, 3)
    k.build([B(0.0, 12.2, 0.0, 17.0, 3.4, 0.8, "#2a2430")])
    lettered(k, "HEPHAESTUS", 13.9, 0.42, 16.0, 2.4, ink="#ffb43a")
    k.build([B(0.0, 10.0, 0.5, 9.0, 2.0, 0.4, "#ffc81e", dec=text("REPAIRS WHILE YOU WAIT", "#ffc81e", INK, 9.0, 2.0))])
    _forge_floor(b)
    _forge_gantry(b)
    _talos(b)


def _forge_floor(b: ArenaArea) -> None:
    x0, x1, z0, z1 = FORGE_IN
    lava = rect(143.0, 149.0, -132.0, -66.0)
    for r in carve(FORGE_IN, [lava]):
        slab(b, r, FG, FG, BASALT_LIGHT)
        tiled(b, r, FG, BASALT_LIGHT, "ol_basalt", 11.0)
    # the river of fire along the east side, and the plates across it
    slab(b, lava, 0.05, 0.05, "#a83a10")
    for i in range(6):
        wrap(b, lava[0], lava[1], 0.05, 0.3, z0 + 11.0 * i, z0 + 11.0 * (i + 1), EMBER, "ol_ember", material="neon", collide=False)
    for z in (-126.0, -99.0, -72.0):
        bx(b, 142.4, 149.6, FG, FG + 0.5, z - 5.0, z + 5.0, IRON, material="metal")
        for x in (142.7, 149.3):
            strip(b, x - 0.2, x + 0.2, FG + 0.5, FG + 0.62, z - 4.8, z + 4.8, "#ffc81e")
    # the walls: soot to the height of a hand, a band of running fire, ribs
    for facing, at, lo, hi in (("z+", z0, x0, x1), ("z-", z1, x0, x1), ("x+", x0, z0, z1), ("x-", x1, z0, z1)):
        gaps = {"z-": [(117.0, 129.0)], "x+": [(-105.0, -93.0)], "x-": [(-108.6, -89.4)]}.get(facing, [])
        for a, d in _between(lo, hi, gaps):
            frieze(b, facing, at, a, d, FG + 7.0, FG + 9.6, "ol_key_gold", "#a83a2a", depth=0.12)
            frieze(b, facing, at, a, d, FG + 0.1, FG + 2.0, "ol_ember", "#7a2a18", depth=0.1)
        for a, d in _between(lo, hi, {"x+": [(-73.0, -63.0)]}.get(facing, [])):
            frieze(b, facing, at, a, d, 20.9, 23.5, "ol_run", TERRA, depth=0.12)
    ceiling(b, rect(x0, 111.8, z0, z1), 30.0, "#c8a8a0", "ol_coffer_red", 9.0)
    ceiling(b, rect(136.2, x1, z0, z1), 30.0, "#c8a8a0", "ol_coffer_red", 9.0)
    ceiling(b, rect(111.8, 136.2, z0, -110.2), 30.0, "#c8a8a0", "ol_coffer_red", 9.0)
    ceiling(b, rect(111.8, 136.2, -87.8, z1), 30.0, "#c8a8a0", "ol_coffer_red", 9.0)
    for a, d, e, f in ((111.4, 136.6, -110.4, -110.0), (111.4, 136.6, -88.0, -87.6), (111.4, 111.9, -110.0, -88.0), (136.1, 136.6, -110.0, -88.0)):
        bx(b, a, d, 29.4, 31.2, e, f, EMBER, material="neon", collide=False)
    # the furnace: a mouth in the east wall
    k = Nook(b, x1, -99.0, FG, 3)
    k.build([B(-7.6, 0.0, 1.4, 4.0, 13.0, 2.8, BASALT_DARK), B(7.6, 0.0, 1.4, 4.0, 13.0, 2.8, BASALT_DARK), B(0.0, 10.0, 1.4, 11.2, 3.0, 2.8, BASALT_DARK), B(0.0, 13.0, 1.6, 20.0, 1.2, 3.6, IRON, m="metal"),
             B(0.0, 0.0, 0.5, 11.2, 1.6, 1.0, BASALT_DARK), B(0.0, 1.6, 0.3, 11.2, 8.4, 0.6, "#ff5a14", dec="ol_ember", m="neon", ghost=True), *[M("flame", -3.8 + i * 1.9, 1.6, 0.9, 2.6, 4.4 + (i * 5) % 4, 0.7, (EMBER, FLAME)[i % 2], m="neon", ghost=True) for i in range(5)]])
    for s in (-1, 1):
        k.build([M("ol_seated", s * 7.6, 14.2, 1.6, 3.4, 5.4, 3.8, BRONZE, m="metal", ghost=True)])
    # the counter by the door, and the shelf of things people never came back for
    k = Nook(b, 96.0, -84.0, FG, 0)
    k.build([B(0.0, 0.0, 6.0, 11.0, 3.2, 2.2, WOOD_DARK, dec="ol_key_gold"), B(0.0, 3.2, 6.0, 11.6, 0.4, 2.8, IRON, m="metal")])
    k.build([B(0.0, 9.0, 0.2, 10.0, 2.4, 0.3, PAPER, dec=text("NO CREDIT (HERMES)", PAPER, INK, 10.0, 2.4))], 0.0, 0.0)
    rack(b, "x", -84.0, 90.6, 101.4, FG, (0.6, 4.6), 3.0, post=IRON, shelf=WOOD, bay=5.4, back=True)
    for key, x, z, y, q in (("shield_stand", 93.0, -83.0, 0.6, 0), ("helmet_stand", 96.2, -83.2, 0.6, 0), ("chariot_wheel", 99.4, -83.0, 0.6, 0), ("nectar_jug", 92.4, -83.0, 4.6, 0), ("helmet_stand", 95.6, -83.2, 4.6, 0), ("discus_rack", 99.0, -83.2, 4.6, 0)):
        place(b, key, x, z, FG + y, q)
    # benches, anvils, the quench, coal
    for x, z, q in ((104.0, -124.0, 0), (130.0, -76.0, 0), (106.0, -73.0, 1)):
        stamp(b, [B(0.0, 2.6, 0.0, 9.0, 0.6, 3.4, WOOD), *[B(sx * 3.9, 0.0, 0.0, 0.8, 2.6, 3.0, WOOD_DARK) for sx in (-1, 1)], B(-3.0, 3.2, -0.6, 1.4, 0.8, 1.2, IRON, m="metal"), B(1.0, 3.2, 0.2, 2.6, 0.2, 0.3, STEEL, m="metal"), B(2.6, 3.2, -0.4, 0.3, 0.2, 2.0, WOOD_LIGHT)], x, z, FG, q)
    bx(b, 92.0, 100.0, FG, FG + 2.2, -114.0, -108.0, STONE_DARK)
    bx(b, 92.8, 99.2, FG + 2.2, FG + 2.3, -113.2, -108.8, SEA, material="glass", collide=False)
    for x, z, w, h in ((153.6, -124.0, 7.0, 3.0), (154.0, -118.0, 6.0, 1.9), (152.4, -128.4, 5.0, 4.2)):
        b.add("rbox", [x, FG + h / 2.0, z], [w, h, w * 0.86], "#241f2a")
    for x, z, c in ((92.4, -88.0, EMBER), (92.4, -110.0 + 4.6, EMBER), (140.6, -90.0, EMBER), (140.6, -108.0, EMBER), (112.0, -129.6, EMBER), (134.0, -129.6, EMBER)):
        b.cyl([x, FG + 3.6, z], [0.6, 7.2, 0.6], IRON, material="metal")
        b.add("bowl", [x, FG + 7.5, z], [2.6, 1.0, 2.6], IRON, collide=False, material="metal")
        b.add("flame", [x, FG + 9.0, z], [1.8, 2.8, 1.2], c, collide=False, material="neon")
    for key, x, z, q in (("anvil", 106.0, -109.6, 0), ("anvil", 134.0, -82.0, 1), ("anvil", 110.6, -84.0, 0), ("anvil", 137.0, -112.0, 1), ("toolbox", 99.0, -119.0, 0), ("brazier", 104.6, -90.4, 0), ("trident", 138.6, -70.0, 0), ("helmet_stand", 126.0, -70.0, 0), ("shield_stand", 134.6, -124.0, 0),
                         ("shield_stand", 139.6, -116.6, 0), ("chariot_wheel", 92.4, -121.0, 1), ("chariot_wheel", 92.4, -126.0, 1), ("log_basket", 153.6, -78.0, 0), ("wheelbarrow", 152.0, -110.0, 0), ("fuel_can", 153.4, -87.0, 0), ("nectar_jug", 129.0, -76.0, 0), ("thunder_crate", 113.4, -70.6, 0), ("mystery_crate", 109.6, -132.0 + 4.0, 0),
                         ("fire_extinguisher", 91.6, -91.6, 1)):
        y = FG + (3.2 if key == "nectar_jug" else 0.0)
        place(b, key, x, z, y, q)


def _forge_gantry(b: ArenaArea) -> None:
    """Iron walkways at 18: in from the bridge, round three sides and out
    to the giant's shoulder; a stair down the north wall."""
    y = 18.0
    decks = [rect(90.0, 158.0, -74.0, -66.0), rect(150.0, 158.0, -124.0, -74.0), rect(126.0, 158.0, -132.0, -124.0), rect(120.0, 128.0, -90.0, -74.0)]
    for r in decks:
        slab(b, r, y, 0.7, IRON, material="metal")
        tiled(b, r, y, "#6a6f7c", "rivets", 6.0)
    for axis, at, lo, hi in (("x", -74.2, 90.0, 119.6), ("x", -74.2, 128.4, 150.0), ("z", 149.8, -124.0, -74.4), ("x", -123.8, 126.4, 149.8), ("z", 125.8, -132.0 + 8.4, -124.0), ("z", 119.8, -90.0, -74.4), ("z", 128.2, -90.0, -74.4), ("x", -90.2, 120.0, 128.0)):
        if axis == "x":
            for h in (1.4, 2.8):
                bx(b, lo, hi, y + h, y + h + 0.3, at - 0.15, at + 0.15, "#ffc81e", material="metal")
            n = max(1, int((hi - lo) // 5))
            for i in range(n + 1):
                bx(b, lo + (hi - lo) * i / n - 0.15, lo + (hi - lo) * i / n + 0.15, y, y + 3.1, at - 0.2, at + 0.2, IRON, material="metal")
            unseen(b, lo, hi, y, y + 3.0, at - 0.14, at + 0.14)
        else:
            for h in (1.4, 2.8):
                bx(b, at - 0.15, at + 0.15, y + h, y + h + 0.3, lo, hi, "#ffc81e", material="metal")
            n = max(1, int((hi - lo) // 5))
            for i in range(n + 1):
                bx(b, at - 0.2, at + 0.2, y, y + 3.1, lo + (hi - lo) * i / n - 0.15, lo + (hi - lo) * i / n + 0.15, IRON, material="metal")
            unseen(b, at - 0.14, at + 0.14, y, y + 3.0, lo, hi)
    for x, z in ((104.0, -73.4), (119.0, -73.4), (129.0, -73.4), (142.0, -73.4), (150.6, -90.0), (150.6, -108.0), (150.6, -123.4), (138.0, -124.6)):
        b.box([x, (FG + y - 0.7) / 2.0, z], [0.9, y - 0.7 - FG, 0.9], IRON, material="metal")
    flight(b, "x", 98.0, 126.0, -131.6, -124.6, FG, y, IRON, fill=FG, rise=1.5, material="metal")
    for i in range(12):
        lo = 98.0 + 28.0 * i / 12.0
        bx(b, lo, lo + 28.0 / 12.0, FG + 17.4 * (i + 1) / 12.0 + 2.6, FG + 17.4 * (i + 1) / 12.0 + 2.9, -124.75, -124.45, "#ffc81e", material="metal", collide=False)
        bx(b, lo + 1.0, lo + 1.3, FG + 17.4 * (i + 1) / 12.0, FG + 17.4 * (i + 1) / 12.0 + 2.6, -124.75, -124.45, IRON, material="metal", collide=False)
    for key, x, z, q in (("anvil", 96.0, -68.6, 0), ("helmet_stand", 110.0, -68.0, 0), ("shield_stand", 146.0, -68.0, 0), ("toolbox", 155.6, -84.0, 0), ("helmet_stand", 155.8, -104.0, 3), ("chariot_wheel", 156.0, -119.0, 3), ("trident", 140.0, -130.0, 0), ("fuel_can", 130.0, -130.2, 0), ("lantern", 126.6, -88.6, 0)):
        place(b, key, x, z, y, q)


def _talos(b: ArenaArea) -> None:
    """Half a bronze giant: one leg on, the other on trestles, an arm on a
    chain, and a lid up in the chest."""
    y, pale = FG, "#f2b968"
    k = Nook(b, 124.0, -99.0, y, 3)          # he looks west, at the door
    k.build([B(0.0, 0.0, 0.0, 14.0, 0.8, 11.0, IRON, m="metal"), *[B(sx * 6.8, 0.8, sz * 5.2, 0.5, 0.16, 0.5, "#ffc81e", ghost=True) for sx in (-1, 1) for sz in (-1, 1)]])
    # the leg that is on, and the stand under where the other goes
    k.build([R(-3.0, 0.8, 0.6, 4.2, 1.8, 6.4, BRONZE, m="metal"), *[B(-4.4 + i * 0.95, 0.9, 3.7, 0.7, 1.2, 0.5, pale, m="metal", ghost=True) for i in range(4)], R(-3.0, 2.4, -0.2, 3.4, 5.6, 3.6, BRONZE, m="metal"), R(-3.0, 2.8, 1.5, 2.2, 4.6, 0.6, pale, m="metal", ghost=True),
             S(-3.0, 7.2, 0.0, 3.6, 2.4, 3.6, GOLD, m="metal"), M("star", -3.0, 7.3, 1.5, 2.0, 2.0, 0.5, pale, m="metal", ghost=True), R(-3.0, 8.8, -0.2, 3.8, 5.2, 4.0, BRONZE, m="metal"),
             B(3.0, 0.8, 0.0, 2.0, 13.0, 2.0, IRON, m="metal"), B(3.0, 4.6, 0.0, 3.0, 0.6, 3.0, "#ffc81e"), B(3.0, 9.0, 0.0, 3.0, 0.6, 3.0, "#ffc81e")])
    # a kilt of plates, a belt, a chest with the lid off
    k.build([R(0.0, 13.8, 0.0, 10.4, 3.0, 6.0, GOLD_DARK, m="metal"), *[R(-4.0 + i * 2.0, 12.0, 2.6, 1.7, 3.4, 1.0, (BRONZE, pale)[i % 2], m="metal") for i in range(5)], *[M("doubloon", -4.0 + i * 2.0, 12.3, 3.1, 1.0, 1.0, 0.3, GOLD, m="metal", ghost=True) for i in range(5)],
             B(0.0, 15.2, 3.0, 10.6, 1.1, 0.3, RED, dec="ol_key_gold", ghost=True), R(0.0, 16.6, 0.0, 11.6, 8.2, 6.8, BRONZE, m="metal"), *[R(s * 4.1, 20.6, 3.3, 2.9, 3.0, 0.9, pale, m="metal", ghost=True) for s in (-1, 1)],
             B(0.0, 17.2, 3.45, 4.8, 6.4, 0.3, INK, ghost=True), B(0.0, 17.5, 3.5, 4.2, 5.8, 0.3, EMBER, dec="ol_ember", m="neon", ghost=True), M("ol_wheel", 0.9, 18.0, 3.8, 2.6, 2.6, 0.4, GOLD, m="metal", ghost=True), M("cog", -0.9, 20.3, 3.8, 2.2, 2.2, 0.4, STEEL, m="metal", ghost=True),
             B(-2.7, 17.2, 4.6, 0.3, 6.4, 2.2, GOLD, m="metal", ghost=True)])
    # the head, and one eye alight
    k.build([C(0.0, 24.8, 0.0, 3.0, 1.0, 3.0, IRON, m="metal"), R(0.0, 25.6, 0.2, 5.2, 5.0, 5.0, BRONZE, m="metal"), B(0.0, 27.8, 2.72, 4.2, 1.1, 0.2, INK, ghost=True), B(0.0, 25.8, 2.74, 0.8, 2.6, 0.5, pale, m="metal", ghost=True), *[R(s * 1.9, 25.5, 2.5, 1.2, 2.2, 0.7, pale, m="metal", ghost=True) for s in (-1, 1)],
             B(-1.0, 27.96, 2.84, 1.1, 0.8, 0.2, FLAME, m="neon", ghost=True), M("ol_crest", 0.0, 28.6, -0.2, 1.2, 4.6, 6.0, RED, ghost=True)])
    # one arm hangs; the other is on the hoist (the script swings it)
    k.build([S(-7.0, 21.6, 0.0, 4.4, 4.2, 4.4, GOLD, m="metal"), R(-7.4, 14.8, 0.6, 3.2, 7.4, 3.4, BRONZE, m="metal"), R(-7.4, 15.2, 2.1, 2.2, 3.4, 0.7, pale, m="metal", ghost=True), R(-7.4, 12.4, 1.4, 3.4, 2.8, 4.4, BRONZE, m="metal"), S(6.8, 21.8, 0.0, 3.6, 3.6, 3.6, IRON, m="metal")])
    # the other leg, on trestles along the north side
    stamp(b, [B(-6.0, 0.0, 0.0, 1.0, 2.2, 4.0, WOOD), B(5.0, 0.0, 0.0, 1.0, 2.2, 4.0, WOOD), R(3.4, 2.2, 0.0, 6.4, 3.6, 3.6, BRONZE, m="metal"), S(-0.6, 2.2, 0.0, 3.4, 3.4, 3.4, GOLD, m="metal"), R(-5.0, 2.2, 0.0, 6.0, 3.2, 3.2, BRONZE, m="metal"), R(-8.4, 2.2, 0.0, 2.0, 5.4, 3.8, BRONZE, m="metal"),
              B(2.0, 2.9, 1.84, 4.6, 2.2, 0.1, PAPER, dec=text("THIS SIDE UP", PAPER, INK, 4.6, 2.2), ghost=True)], 109.4, -116.0, y, 0)
    k.build([B(0.0, 0.0, 0.0, 0.3, 3.4, 0.3, WOOD_DARK), B(0.0, 3.0, 0.2, 6.4, 2.6, 0.2, PAPER, dec=text("TALOS. DUE BACK: 280 BC", PAPER, INK, 6.4, 2.6))], 8.6, 7.0)


# ============================================================ Pandora's Aisle
AF, AC = 0.6, 23.0                      # its floor and ceiling
AISLE_IN = rect(81.6, 164.4, 61.6, 140.4)
RACKS = [93.0, 105.0, 117.0, 129.0, 141.0]      # where the racks stand (x)
RACK_Z = [(68.0, 95.0), (109.0, 134.0)]         # ... in two runs, a cross aisle between
CRATE = (123.0, 102.0)                  # the one that should not have been opened


def _aisle(b: ArenaArea, rng: random.Random) -> None:
    """The high-bay warehouse: jars on racks, signs on jars."""
    x0, x1, z0, z1 = AISLE
    wall, band = "#ffd3a2", "#ffc81e"
    pierced(b, "z", x0 + T / 2.0, T, z0, z1, 0.0, AC, wall, doors=[(96.0, 108.0, AF + 5.0)], windows=[(68.0, 76.0, 12.0, 15.0), (82.0, 90.0, 12.0, 15.0), (114.0, 122.0, 12.0, 15.0), (128.0, 136.0, 12.0, 15.0)], ring=band, glass="#d8f0ff")
    pierced(b, "z", x1 - T / 2.0, T, z0, z1, 0.0, AC, wall, windows=[(70.0, 78.0, 13.6, 16.0), (90.0, 98.0, 13.6, 16.0), (110.0, 118.0, 13.6, 16.0)], ring=band, glass="#d8f0ff")
    pierced(b, "x", z0 + T / 2.0, T, x0 + T, x1 - T, 0.0, AC, wall, doors=[(107.0, 115.0, AF + 6.4)], windows=[(88.0, 96.0, 12.0, 15.0), (126.0, 134.0, 12.0, 15.0), (142.0, 150.0, 12.0, 15.0)], ring=band, glass="#d8f0ff")
    pierced(b, "x", z1 - T / 2.0, T, x0 + T, x1 - T, 0.0, AC, wall, doors=[(95.0, 103.0, AF + 6.4)], windows=[(110.0, 118.0, 12.0, 15.0), (126.0, 134.0, 12.0, 15.0), (142.0, 150.0, 12.0, 15.0)], ring=band, glass="#d8f0ff")
    for facing, at, lo, hi in (("x-", x0, z0, z1), ("z-", z0, x0, x1), ("z+", z1, x0, x1), ("x+", x1, z0, z1)):
        frieze(b, facing, at, lo, hi, AC - 2.4, AC - 0.2, "ol_key_hazard", band)
        frieze(b, facing, at, lo, 96.0 if facing == "x-" else (107.0 if facing == "z-" else (95.0 if facing == "z+" else hi)), 0.2, 1.8, "ol_key_hazard", band, depth=0.1)
    slab(b, AISLE, AF, AF, "#d8c8a0")
    # the roof: seven gables in a row like the teeth of a saw, every other one glass
    teeth = [(x0 + (x1 - x0) * i / 7.0, x0 + (x1 - x0) * (i + 1) / 7.0) for i in range(7)]
    lights = [rect(a + 1.4, d - 1.4, z0 + 6.0, z1 - 6.0) for a, d in teeth[1::2]]
    plate(b, carve(rect(x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), lights), AC + 1.0, 1.0, TERRA)
    for i, (a, d) in enumerate(teeth):
        for j in range(4):
            za, zb = z0 + (z1 - z0) * j / 4.0, z0 + (z1 - z0) * (j + 1) / 4.0
            if i % 2:
                b.add("ol_gable", [(a + d) / 2.0, AC + 3.5, (za + zb) / 2.0], [d - a - 0.3, 5.0, zb - za - 0.5], "#bfe8ff", collide=False, material="glass", alpha=0.5)
                b.add("ol_gable", [(a + d) / 2.0, AC + 3.56, za], [d - a - 0.1, 5.1, 0.6], "#ffffff", collide=False)
            else:
                b.add("ol_gable", [(a + d) / 2.0, AC + 3.5, (za + zb) / 2.0], [d - a, 5.0, zb - za + 0.02 * (j % 2)], "#ff8a5a", collide=False, decal="ol_roof")["dw"] = 1
        if i % 2:
            b.add("ol_gable", [(a + d) / 2.0, AC + 3.56, z1], [d - a - 0.1, 5.1, 0.6], "#ffffff", collide=False)
        unseen(b, a + 2.4, d - 2.4, AC + 1.0, AC + 4.0, z0 + 0.5, z1 - 0.5)
    for r in carve(rect(x0 + T, x1 - T, z0 + T, z1 - T), [rect(r[0], r[1], r[2], r[3]) for r in lights]):
        ceiling(b, r, AC, "#ffe6c0", "ol_coffer_red", 9.0)
    # Cretan columns along the front and the south side: red, fat at the top
    for facing, at, spots in (("x-", x0, (61.6, 79.0, 93.0, 111.0, 125.0, 140.4)), ("z+", z1, (81.6, 91.8, 106.4, 122.0, 138.0, 153.0, 164.4))):
        for u in spots:
            x, z = (at - 1.5, u) if facing == "x-" else (u, at + 1.5)
            b.box([x, 0.7, z], [3.0, 1.4, 3.0], MARBLE_2)
            b.add("ol_shaft", [x, 9.6, z], [2.3, 16.4, 2.3], "#e0402c", r=[math.pi, 0.0, 0.0], collide=False)
            b.cyl([x, 18.3, z], [3.0, 1.0, 3.0], INK, collide=False)
            b.cyl([x, 19.1, z], [3.5, 0.6, 3.5], GOLD, collide=False, material="metal")
            b.box([x, 19.9, z], [3.4, 1.0, 3.4], MARBLE_2, collide=False)
            unseen(b, x - 1.0, x + 1.0, 1.4, 20.4, z - 1.0, z + 1.0)
            shape(b, "ol_pithos", x, 20.4, z, 2.6, 3.2, 2.6, AEGEAN, dec="ol_pot_sea", wrapped=True)
    for u, dec in ((86.0, "ol_mos_octopus"), (118.0, "ol_mos_ship")):
        board(b, "x-", x0, u, 4.6, 6.4, 6.4, dec=dec, frame=band)
    for u, dec in ((99.0 + 15.0, "ol_mos_octopus"), (130.0, "ol_mos_gorgon"), (146.0, "ol_mos_ship")):
        board(b, "z+", z1, u, 3.4, 6.4, 6.4, dec=dec, frame=band)
    k = Nook(b, x0, 102.0, AF, 3)
    k.build([B(0.0, 15.0, 0.4, 26.0, 4.6, 0.8, AEGEAN_DARK)])
    lettered(k, "PANDORA'S AISLE", 17.3, 0.82, 24.0, 2.8, ink="#ffe27a")
    # its floor: marble with hazard lines, and a gorgon where the aisles cross
    cross = rect(CRATE[0] - 10.0, CRATE[0] + 10.0, 96.4, 107.6)
    pave(b, AISLE_IN, [cross], AF, "#f0dca8", "ol_marble", 11.0)
    floor_of(b, cross, AF, "#e8d8a0", "ol_check", 6.0, border=band, key="ol_key_hazard", wide=1.4)
    _racks(b, rng)
    _the_crate(b)
    _aisle_gantry(b)


def _racks(b: ArenaArea, rng: random.Random) -> None:
    kinds = ["pandora_jar", "runners_amphora", "pandora_jar", "black_hydria", "pandora_jar", "sea_krater", "obol_urn"]
    still = [("ol_pithos", 2.4, 3.2, TERRA, "ol_pot_red"), ("ol_amphora", 1.9, 3.6, "#2a1e20", "ol_pot_black"), ("ol_pithos", 2.4, 3.0, "#2c7a5a", "ol_scale"), ("ol_hydria", 2.2, 3.2, PAPER, "ol_pot_white"), ("ol_pithos", 2.6, 3.4, NIGHT_LIGHT, "ol_key_gold")]
    for i, x in enumerate(RACKS):
        for j, (za, zb) in enumerate(RACK_Z):
            rack(b, "z", x, za, zb, AF, (0.5, 6.0, 11.5), 3.6, post=(AEGEAN, RED)[i % 2], shelf=WOOD_LIGHT, bay=9.0)
            n = 6
            for lv, h in enumerate((0.5, 6.0, 11.5)):
                for s in range(n):
                    z = za + 2.4 + (zb - za - 4.8) * s / (n - 1)
                    pick = (i * 7 + j * 3 + lv * 5 + s * 11) % 13
                    if lv == 0 and pick % 3 != 1:
                        place(b, kinds[(i + s + j) % len(kinds)], x, z, AF + h, (i + s) % 4)
                    elif lv == 1 and pick % 4 == 0:
                        place(b, kinds[(i * 2 + s + j) % len(kinds)], x, z, AF + h, s % 4)
                    elif pick % 5:
                        kind, w, hh, c, dec = still[pick % len(still)]
                        shape(b, kind, x, AF + h, z, w, hh, w, c, yaw=s * 1.3, dec=dec, wrapped=True, solid=0.7)
            # what is on this rack, on its end
            for face, z in (("z+", zb - 0.0), ("z-", za)):
                words = ("DO NOT", "NOT THIS", "NOPE", "NO!", "DON'T")[(i + j) % 5]
                board(b, face, z, x, AF + 7.2, 3.4, 2.2, words, "#ffc81e", INK, depth=0.24, solid=False)
    # numbers hung over the aisles
    for i in range(4):
        x = (RACKS[i] + RACKS[i + 1]) / 2.0
        for z in (92.0, 112.0):
            b.cyl([x - 1.4, AC - 2.0, z], [0.14, 4.0, 0.14], IRON, collide=False)
            b.cyl([x + 1.4, AC - 2.0, z], [0.14, 4.0, 0.14], IRON, collide=False)
            b.box([x, AC - 5.4, z], [4.4, 3.0, 0.4], AEGEAN, collide=False)
            for q in (0, 2):
                Nook(b, x, z, AC - 5.4, q).build(capitals(ROMAN[i + 1], 2.0, 3.4, 0.0, 0.0, 0.2, "#ffffff", deep=0.1))
    for x in (99.0, 111.0, 135.0):
        for z in (78.0, 124.0):
            strip(b, x - 0.6, x + 0.6, AC - 0.5, AC - 0.1, z - 9.0, z + 9.0, LAMP)


def _the_crate(b: ArenaArea) -> None:
    """Shipped from Hades, signed for by nobody, and open."""
    cx, cz = CRATE
    y = AF
    mosaic(b, cx, cz, y, 8.6, "ol_mos_gorgon", "#ffc81e")
    k = Nook(b, cx, cz, y + 0.16, 3)
    k.build([B(0.0, 0.0, -2.6, 6.4, 5.6, 0.5, WOOD, dec="ol_crate_eye", wrap=True), B(-3.0, 0.0, 0.0, 0.5, 5.6, 4.8, WOOD_LIGHT, dec="ol_crate_eye", wrap=True), B(3.0, 0.0, 0.0, 0.5, 5.6, 4.8, WOOD_LIGHT, dec="ol_crate_eye", wrap=True),
             B(0.0, 0.0, 0.0, 5.6, 0.4, 5.0, WOOD_DARK), B(0.0, 0.4, 0.0, 5.4, 0.2, 4.8, GAZE, m="neon", ghost=True), *[B(sx * 3.05, 0.0, sz * 2.7, 0.7, 6.0, 0.7, WOOD_DARK) for sx in (-1, 1) for sz in (-1, 1)],
             B(0.0, 0.0, 6.4, 6.4, 0.4, 5.6, WOOD, dec="ol_crate_eye", wrap=True), B(-1.8, 0.4, 6.0, 2.6, 0.1, 1.9, "#ffc81e", dec="ol_nope", wrap=True, ghost=True)])
    for s in (-1, 1):
        k.build([B(0.0, 0.0, 0.0, 0.3, 4.4, 0.3, WOOD_DARK), B(0.0, 3.6, 0.2, 5.0, 2.4, 0.2, "#ffc81e", dec=text("I TOLD YOU" if s > 0 else "WHO OPENED THIS?", "#ffc81e", RED, 5.0, 2.4))], s * 7.0, 1.0)
    for dx, dz in ((-6.4, -3.6), (-6.4, 3.6), (6.4, 3.6), (6.4, -3.6)):
        place(b, "traffic_cone", cx + dx, cz + dz, y)


def _aisle_gantry(b: ArenaArea) -> None:
    """An office on legs down the east side, and a catwalk out over the
    cross aisle; Hope is in the safe."""
    y = 11.6
    x0, x1 = 149.0, 164.4
    slab(b, rect(x0, x1, 72.0, 132.0), y, 0.8, WOOD)
    tiled(b, rect(x0, x1, 72.0, 132.0), y, WOOD_LIGHT, "ol_wood", 10.0)
    slab(b, rect(86.0, x0, 99.0, 105.0), y, 0.7, WOOD)
    tiled(b, rect(86.0, x0, 99.2, 104.8), y, WOOD_LIGHT, "ol_wood", 9.0)
    for z in (99.2, 104.8):
        balustrade(b, "x", z, 86.2, x0, y, ball="#ffc81e", last=False)
    balustrade(b, "z", 86.4, 99.8, 104.2, y, first=False, last=False)
    for lo, hi in ((80.4, 98.8), (105.2, 131.6)):
        balustrade(b, "z", x0 + 0.4, lo, hi, y, ball="#ffc81e")
    balustrade(b, "x", 131.6, x0 + 1.0, x1, y, first=False)
    for z in (73.0, 88.0, 112.0, 131.0):
        b.box([x0 + 0.8, (AF + y - 0.8) / 2.0, z], [1.0, y - 0.8 - AF, 1.0], IRON, material="metal")
    for x in (87.0, 111.0, 135.0):
        for z in (99.0, 105.0):
            b.cyl([x, (y - 0.7 + AC) / 2.0, z], [0.3, AC - y + 0.7, 0.3], IRON, material="metal", collide=False)
    for i in range(7):
        wrap(b, 86.0 + i * 9.0, 86.0 + (i + 1) * 9.0, y - 0.78, y - 0.7, 99.0, 105.0, WOOD_LIGHT, "ol_wood", collide=False)
    # the stair, against the north wall
    flight(b, "x", 128.0, x0, 62.4, 70.0, AF, y, WOOD_LIGHT, fill=AF, rise=1.4)
    slab(b, rect(x0, x1, 61.6, 72.0), y, 0.8, WOOD)
    tiled(b, rect(x0, x1, 61.6, 72.0), y, WOOD_LIGHT, "ol_wood", 10.0)
    balustrade(b, "z", x0 + 0.4, 70.2, 80.4, y, ball="#ffc81e", last=False)
    # the office itself: glass walls, a desk, a safe with the last jar in it
    for z in (108.0, 126.0):
        pierced(b, "x", z, 0.8, 153.0, x1, y, y + 10.0, "#f8ecc8", doors=[(156.0, 162.0, y + 5.4)], ring="")
    bx(b, 153.0, 153.8, y, y + 3.0, 108.4, 125.6, "#f8ecc8")
    bx(b, 153.2, 153.6, y + 3.0, y + 8.0, 108.4, 125.6, "#cfeaff", material="glass", alpha=0.4)
    bx(b, 153.0, 153.8, y + 8.0, y + 10.0, 108.4, 125.6, "#f8ecc8")
    slab(b, rect(152.4, x1, 107.4, 126.6), y + 10.6, 0.6, AEGEAN)
    k = Nook(b, 164.4, 117.0, y, 3)
    k.build([B(0.0, 0.0, 1.6, 4.6, 5.6, 3.0, IRON, m="metal"), M("disc", 0.6, 1.4, 3.1, 2.8, 2.8, 0.4, STEEL, m="metal"), M("ol_wheel", 0.6, 2.0, 3.4, 1.6, 1.6, 0.4, GOLD, m="metal"), B(0.0, 5.6, 1.6, 5.0, 0.4, 3.2, STEEL, m="metal"),
             B(0.0, 6.6, 0.2, 5.4, 2.0, 0.2, PAPER, dec=text("HOPE: LAST ONE", PAPER, INK, 5.4, 2.0))])
    stamp(b, fx.table(3.4, 7.0, top=WOOD_DARK, legs=IRON), 157.0, 114.0, y)
    for key, x, z, yy, q in (("pandora_jar", 157.0, 112.4, y + 3.0, 0), ("inkwell", 157.0, 114.8, y + 3.0, 0), ("scroll_basket", 162.6, 110.4, y, 0), ("armchair", 160.4, 114.0, y, 3), ("typewriter", 157.0, 116.4, y + 3.0, 1), ("mystery_crate", 162.0, 124.0, y, 0), ("pandora_jar", 152.0, 84.0, y, 0),
                             ("mystery_crate", 161.6, 78.0, y, 0), ("thunder_crate", 162.0, 82.0, y, 1), ("pandora_jar", 162.4, 92.0, y, 0), ("mystery_crate", 151.4, 94.6, y, 0), ("box_pallet", 161.4, 98.0, y, 0), ("obol_urn", 152.0, 129.6, y, 0), ("scroll_basket", 162.8, 129.4, y, 0), ("toolbox", 162.6, 68.0, y, 1),
                             ("pandora_jar", 90.0, 102.0, y, 0), ("mystery_crate", 112.0, 103.2, y, 0), ("lantern", 138.0, 100.6, y, 0),
                             # down on the floor
                             ("mystery_crate", 156.0, 78.0, AF, 0), ("mystery_crate", 156.0, 80.5, AF, 0), ("thunder_crate", 160.4, 90.0, AF, 1), ("box_pallet", 157.0, 102.0, AF, 0), ("box_pallet", 160.6, 102.0, AF, 0), ("wheelbarrow", 152.0, 96.0, AF, 0), ("pandora_jar", 154.0, 122.0, AF, 0),
                             ("mystery_crate", 160.6, 128.0, AF, 0), ("wet_floor", 111.0, 102.6, AF, 1), ("step_ladder", 99.0, 88.0, AF, 0), ("step_ladder", 135.0, 118.0, AF, 0), ("pandora_jar", 84.0, 92.6, AF, 1), ("pandora_jar", 84.0, 111.4, AF, 1), ("black_hydria", 84.4, 66.0, AF, 0), ("thunder_crate", 86.0, 136.6, AF, 0),
                             ("mystery_crate", 122.0, 137.6, AF, 0), ("runners_amphora", 118.0, 137.8, AF, 0), ("sea_krater", 146.0, 137.0, AF, 0), ("traffic_cone", 104.6, 65.0, AF, 0), ("traffic_cone", 117.6, 65.0, AF, 0)):
        place(b, key, x, z, yy, q)
    # Argus, who watches: a post with more eyes than anybody needs
    for x, z in ((87.6, 88.0), (146.0, 106.6)):
        b.cyl([x, AF + 4.0, z], [1.6, 8.0, 1.6], NIGHT, decal="ol_argus")["dw"] = 1
        b.sphere([x, AF + 9.4, z], [3.6, 3.6, 3.6], NIGHT, collide=False, decal="ol_argus")["dw"] = 1
    k = Nook(b, 87.6, 90.4, AF, 0)
    k.build([B(0.0, 0.0, 0.0, 4.4, 2.2, 0.3, PAPER, dec=text("ARGUS IS WATCHING", PAPER, INK, 4.4, 2.2))])
    # the lift truck: an ox, more or less
    k = Nook(b, 110.8, 116.0, AF, 0)
    k.build([B(0.0, 0.7, -1.0, 3.4, 2.4, 5.0, RED), *[M("disc", sx * 1.8, 0.0, z, 1.8, 1.8, 0.5, INK, turn=1) for sx in (-1, 1) for z in (-2.6, 0.8)], B(0.0, 3.1, -2.8, 3.0, 1.4, 1.0, RED), B(0.0, 3.1, -1.2, 2.2, 0.6, 1.8, INK), *[B(sx * 1.4, 3.1, z, 0.3, 4.6, 0.3, IRON) for sx in (-1, 1) for z in (-2.9, 0.9)],
             B(0.0, 7.7, -1.0, 3.6, 0.3, 4.6, "#ffc81e"), *[B(sx * 1.1, 0.4, 1.9, 0.4, 9.0, 0.4, STEEL, m="metal") for sx in (-1, 1)], *[B(sx * 1.0, 0.3, 4.0, 0.6, 0.3, 4.2, STEEL, m="metal") for sx in (-1, 1)], B(0.0, 4.0, 2.4, 2.0, 1.6, 0.8, WOOD_LIGHT), M("ol_horn", -1.6, 5.0, 2.4, 1.6, 1.6, 0.6, CREAM, turn=2, ghost=True),
             M("ol_horn", 1.6, 5.0, 2.4, 1.6, 1.6, 0.6, CREAM, ghost=True)])
    place(b, "mystery_crate", 110.8, 120.2, AF + 0.6)


# ========================================================= the Labyrinth Annex
MX, MZ, MC = -164.0, 58.0, 12.0         # its corner, and the size of a cell
MW, MH = 2.0, 10.4                      # its walls
# seven cells by seven: "|" and "-" are walls ("h" and "=" the same, of hedge);
# nothing in it is a dead end, and the den is the square of nine on the right
MAZE_MAP = """
+-+=+ +=+-+-+-+
|     |       |
+ +-+ + + +-+ +
| |     h     |
+ + +-+ +-+=+=+
|   |   |     |
+-+ + +-+ + + +
|   |   h     |
+ +=+=+ + + + +
|   |   h     |
+ + + +=+=+-+-+
| |   |       |
+ + + + + +=+ +
|   |   |      
+-+=+-+ +-+=+-+
""".strip("\n").split("\n")
RAISED = {(1, 1), (5, 0), (0, 6), (2, 5), (6, 1)}   # the cells a step up


def _in_den(col: int, row: int) -> bool:
    return 8 <= col <= 14 and 4 <= row <= 10


def _maze(b: ArenaArea, rng: random.Random) -> None:
    """Hedges and stone, a red thread, and somebody's armchair."""
    plate(b, carve(rect(MX, MX + 7 * MC, MZ, MZ + 7 * MC), [DEN_STAIR]), 0.3, 0.3, "#f0d8a0")
    # the paths: gravel by the look of them, some a step up
    for i in range(7):
        for j in range(7):
            x, z = MX + i * MC, MZ + j * MC
            r = rect(x + 1.0, x + MC - 1.0, z + 1.0, z + MC - 1.0)
            if (i, j) in RAISED:
                bx(b, r[0], r[1], 0.3, 1.5, r[2], r[3], STONE)
                covering(b, r, 1.5, STONE, "ol_marble")
            elif not (4 <= i <= 6 and 2 <= j <= 4):
                covering(b, r, 0.3, (TERRA_LIGHT, "#8ccc62")[(i + j) % 2], "ol_tessera" if (i + j) % 2 == 0 else "ol_hedge")
    for row, line in enumerate(MAZE_MAP):
        for col, ch in enumerate(line.ljust(15)):
            x, z = MX + col * MC / 2.0, MZ + row * MC / 2.0
            if ch == " " or (_in_den(col, row) and (ch != "+" or (8 < col < 14 and 4 < row < 10))):
                continue                                # (the den has walls of its own)
            if ch == "+":
                x0, x1, z0, z1 = x - 1.2, x + 1.2, z - 1.2, z + 1.2
                if _in_den(col, row):                   # against the den: only what shows outside it
                    x0, x1 = (x0, x - 0.84) if col == 8 else ((x + 0.84, x1) if col == 14 else (x0, x1))
                    z0, z1 = (z0, z - 0.84) if row == 4 and 8 < col < 14 else ((z + 0.84, z1) if row == 10 and 8 < col < 14 else (z0, z1))
                    bx(b, x0, x1, 0.0, MH + 0.7, z0, z1, STONE_DARK)
                    continue
                bx(b, x0, x1, 0.0, MH + 0.7, z0, z1, STONE_DARK)
                if (col + row) % 4 == 0:
                    b.sphere([x, MH + 1.6, z], [1.9, 1.9, 1.9], GOLD, collide=False, material="metal")
                else:
                    shape(b, "ol_acro", x, MH + 0.7, z, 2.2, 2.4, 0.6, "#ffffff")
                continue
            along = row % 2 == 0
            a = (x - MC / 2.0 + 1.2, x + MC / 2.0 - 1.2) if along else (x - MW / 2.0, x + MW / 2.0)
            c = (z - MW / 2.0, z + MW / 2.0) if along else (z - MC / 2.0 + 1.2, z + MC / 2.0 - 1.2)
            if ch in "=h":
                wrap(b, a[0], a[1], 0.0, MH - 0.8, c[0], c[1], LEAF, "ol_hedge")
                e, f = (0.0, 0.25) if along else (0.25, 0.0)
                bx(b, a[0] + e, a[1] - e, MH - 0.8, MH, c[0] + f, c[1] - f, "#6cc24a")
            else:
                wrap(b, a[0], a[1], 0.0, MH, c[0], c[1], STONE, "ol_ashlar")
                bx(b, a[0], a[1], MH, MH + 0.5, c[0] - 0.2, c[1] + 0.2, TERRA)
    _maze_ways(b)
    _den(b)


def _cell(i: int, j: int) -> Tuple[float, float]:
    return MX + (i + 0.5) * MC, MZ + (j + 0.5) * MC


def _maze_ways(b: ArenaArea) -> None:
    """The gates, the thread, a walk along the wall top, and what is round
    each corner."""
    x, z = MX + 2.5 * MC, MZ
    k = Nook(b, x, z, 0.0, 2)
    for s in (-1, 1):
        k.build([B(s * 6.4, 0.0, 0.0, 2.8, 13.0, 3.4, STONE, dec="ol_ashlar", wrap=True), M("ol_horn", s * 6.4, 13.0, 0.0, 4.4, 5.0, 1.6, CREAM, turn=0 if s > 0 else 2, ghost=True)])
    k.build([B(0.0, 10.6, 0.0, 10.0, 2.8, 2.6, STONE_DARK)])
    lettered(k, "LABYRINTH", 12.0, 1.32, 9.4, 1.9, ink="#ffe8b0")
    k.build([B(-9.4, 0.0, 1.0, 0.3, 3.4, 0.3, WOOD_DARK), B(-9.4, 2.8, 1.2, 5.0, 3.0, 0.2, PAPER, dec=text("ANNEX. NOT TO SCALE", PAPER, INK, 5.0, 3.0))])
    # a thread: from the gate to the den's door, and on to the east gate
    ways = [[(2, -0.2), (2, 1), (3, 1), (3, 2), (2, 2), (2, 3), (3.4, 3)], [(6.6, 6), (6, 6), (6, 5), (4, 5), (4, 4.62)]]
    for way in ways:
        pts = [(MX + (i + 0.5) * MC, MZ + (j + 0.5) * MC) for i, j in way]
        for (ax, az), (cx, cz) in zip(pts, pts[1:]):
            lo_x, hi_x, lo_z, hi_z = min(ax, cx) - 0.12, max(ax, cx) + 0.12, min(az, cz) - 0.12, max(az, cz) + 0.12
            y = 0.36
            bx(b, lo_x, hi_x, y, y + 0.05, lo_z, hi_z, RED, collide=False)
    # what is round each corner
    for i, j, key, dx, dz, q in ((0, 0, "marble_foot", -2.6, -2.0, 0), (1, 0, "thread_ball", 2.4, -2.6, 0), (4, 0, "poet_bust", 3.0, 0.0, 3), (5, 0, "sphinx_cub", 0.0, -2.4, 0), (6, 0, "thread_ball", 2.6, 2.2, 0), (6, 0, "column_stump", 2.4, -2.8, 0), (1, 1, "laurel_pot", 2.8, 2.6, 0), (4, 1, "helmet_stand", -2.6, 2.4, 1),
                                 (5, 1, "laurel_pot", 2.8, -2.8, 0), (6, 1, "marble_foot", 2.4, 1.6, 3), (0, 2, "column_stump", -2.8, 0.0, 0), (1, 2, "thread_ball", 2.6, -2.6, 0), (2, 2, "laurel_pot", -2.8, 2.6, 0), (3, 2, "left_sandal", 2.4, -2.4, 0), (0, 3, "sphinx_cub", -2.6, 2.0, 1), (1, 3, "poet_bust", 2.4, 2.8, 0),
                                 (2, 3, "helmet_stand", 2.4, 2.4, 0), (0, 4, "laurel_pot", -2.8, -2.8, 0), (1, 4, "column_stump", 2.8, -2.6, 0), (2, 4, "thread_ball", -2.8, 2.4, 0), (3, 4, "wheelbarrow", 2.6, 0.0, 0), (0, 5, "marble_foot", -2.6, 2.6, 1), (1, 5, "watering_can", 2.6, 2.6, 0), (2, 5, "laurel_pot", 2.6, -2.8, 0),
                                 (3, 5, "sphinx_cub", 0.0, 2.6, 0), (4, 5, "thread_ball", 2.8, -2.6, 0), (5, 5, "poet_bust", -2.6, -2.8, 0), (1, 6, "column_stump", -2.8, 2.8, 0), (2, 6, "thread_ball", 2.6, -2.8, 0), (3, 6, "laurel_pot", -2.8, 2.8, 0), (4, 6, "helmet_stand", 2.8, 2.6, 0), (5, 6, "laurel_pot", -2.6, -2.8, 0), (0, 6, "left_sandal", 0.0, 0.0, 1)):
        x, z = _cell(i, j)
        place(b, key, x + dx, z + dz, 1.5 if (i, j) in RAISED else 0.3, q)
    # Ariadne's walk: down from the salon's stair, along over the west corridor
    slab(b, rect(-157.0, -150.0, 50.0, 57.0), F2, 1.0, MARBLE_2)
    y = 14.0
    flight(b, "z", 57.0, 63.0, -157.0, -150.0, F2, y, MARBLE_2, fill=y - 1.6, rise=1.4)
    slab(b, rect(-164.0, -150.0, 63.0, 70.0), y, 1.0, MARBLE_2)
    slab(b, rect(-164.0, -157.0, 70.0, 128.0), y, 1.0, MARBLE_2)
    tiled(b, rect(-164.0, -157.0, 70.0, 128.0), y, TERRA_LIGHT, "ol_tessera", 7.0)
    tiled(b, rect(-164.0, -150.0, 63.0, 70.0), y, TERRA_LIGHT, "ol_tessera", 7.0)
    balustrade(b, "z", -157.0, 70.4, 127.6, y)
    balustrade(b, "z", -163.6, 63.0, 127.6, y)
    balustrade(b, "x", 69.6, -156.4, -150.4, y, first=False)
    balustrade(b, "z", -150.4, 63.4, 69.0, y, last=False)
    balustrade(b, "x", 63.4, -163.0, -157.6, y, first=False)
    for x, z in ((-156.6, 50.8), (-150.4, 50.8), (-163.4, 82.0), (-157.4, 82.0), (-163.4, 106.0), (-157.4, 106.0)):
        b.box([x, (y if z > 60 else F2) / 2.0 - 0.5, z], [1.2, (y if z > 60 else F2) - 1.0, 1.2], MARBLE)
    # its far end: a turn, and a stair down beside the south hedge
    slab(b, rect(-164.0, -157.0, 128.0, 142.0), y, 1.0, MARBLE_2)
    slab(b, rect(-164.0, -157.0, 142.0, 149.6), y, 1.0, MARBLE_2)
    flight(b, "x", -157.0, -135.0, 143.4, 149.6, y, 0.0, MARBLE_2, fill=0.0, rise=1.6)
    balustrade(b, "z", -163.6, 127.6, 149.2, y, first=False)
    balustrade(b, "x", 149.2, -163.0, -157.0, y, first=False, last=False)
    balustrade(b, "z", -157.0, 127.6, 142.6, y, first=False)
    for x, z in ((-163.4, 141.6), (-157.6, 142.6), (-163.4, 149.0)):
        b.box([x, y / 2.0 - 0.5, z], [1.2, y - 1.0, 1.2], MARBLE)
    for key, x, z, q in (("telescope", -158.6, 100.0, 1), ("laurel_pot", -162.0, 66.0, 0), ("thread_ball", -158.6, 124.0, 0), ("sundial", -162.0, 146.0, 0)):
        place(b, key, x, z, y, q)


def _den(b: ArenaArea) -> None:
    """The Minotaur at home: a rug, a lamp, the paper; and the cellar stair."""
    x0, x1, z0, z1 = -116.0, -80.0, 82.0, 118.0
    y, c = 0.6, 13.0
    for r in carve(rect(x0 + 1.0, x1 - 1.0, z0 + 1.0, z1 - 1.0), [rect(DEN_STAIR[0], x1 - 1.0, DEN_STAIR[2], DEN_STAIR[3])]):
        bx(b, r[0], r[1], 0.3, y, r[2], r[3], WOOD)
        tiled(b, r, y, WOOD_LIGHT, "ol_wood", 9.0)
    # walls inside the maze's own, warm and papered
    from .rooms import openings
    openings(b, "z", x0, 1.8, z0 - 0.9, z1 + 0.9, 0.0, c, "#c8643a", [(96.0, 104.0, -1.0, 9.6)])
    openings(b, "z", x1, 1.8, z0 - 0.9, z1 + 0.9, 0.0, c, "#c8643a", [(84.0, 92.0, -1.0, 9.6)])
    openings(b, "x", z0, 1.8, x0 + 0.9, x1 - 0.9, 0.0, c, "#c8643a", [(-102.0, -94.0, -1.0, 9.6)])
    openings(b, "x", z1, 1.8, x0 + 0.9, x1 - 0.9, 0.0, c, "#c8643a", [(-114.0, -106.0, -1.0, 9.6)])
    slab(b, rect(x0 - 1.6, x1 + 1.6, z0 - 1.6, z1 + 1.6), c + 0.9, 0.9, STONE_DARK)
    for i in range(4):
        slab(b, rect(x0 + 2.0 + i * 4.0, x1 - 2.0 - i * 4.0, z0 + 2.0 + i * 4.0, z1 - 2.0 - i * 4.0), c + 0.9 + 1.3 * (i + 1), 1.3, TERRA)
    ceiling(b, rect(x0 + 0.9, x1 - 0.9, z0 + 0.9, z1 - 0.9), c, "#f0d0a0", "ol_wood", 9.0)
    for i in range(4):
        bx(b, x0 + 0.9, x1 - 0.9, c - 1.0, c - 0.08, z0 + 5.0 + i * 8.6, z0 + 6.2 + i * 8.6, WOOD_DARK)
    for s in (-1, 1):
        shape(b, "ol_horn", (x0 + x1) / 2.0 + s * 7.0, c + 5.0, 100.0, 12.0, 12.0, 4.0, CREAM, yaw=0.0 if s > 0 else math.pi)
    # the fire, and the chair by it
    stamp(b, fx.fireplace(9.0, 8.0, 2.6), x0 + 2.3, 89.0, y, 1)
    stamp(b, fx.rug(13.0, 9.0, RED, "ol_mos_maze"), -105.6, 90.0, y)
    k = Nook(b, -106.4, 86.4, y, 1)
    k.build([R(0.0, 0.0, 0.0, 5.6, 2.2, 4.8, "#7a3a24"), R(0.0, 2.2, 0.3, 4.0, 0.8, 4.0, "#8f4a30"), R(0.0, 2.2, -2.0, 5.6, 5.6, 1.2, "#7a3a24"), *[R(s * 2.4, 2.2, 0.1, 1.0, 1.8, 4.6, "#7a3a24") for s in (-1, 1)], *[C(s * 2.2, 7.6, -2.0, 0.8, 0.8, 0.8, GOLD) for s in (-1, 1)]])
    board(b, "x+", x0 + 0.9, 107.4 + 4.0, y + 5.0, 5.4, 3.0, "HOME SWEET MAZE", PAPER, RED, frame=GOLD)
    board(b, "z+", z0 + 0.9, -106.4, y + 4.6, 5.0, 5.0, dec="ol_mos_maze", frame=GOLD)
    board(b, "z+", z0 + 0.9, -112.2, y + 5.4, 3.4, 3.4, dec="ol_mos_sun", frame=WOOD_DARK)
    board(b, "z-", z1 - 0.9, -90.0, y + 5.0, 9.0, 3.4, "BOARD GAMES: NO ESCAPE ROOMS", PAPER, INK, frame=WOOD_DARK)
    stamp(b, fx.table(5.0, 3.6, top=WOOD_DARK, legs=WOOD_DARK), -96.0, 88.0, y)
    # the way down
    xa, xb, za, zb = DEN_STAIR
    flight(b, "x", xa, xb, za, zb, y, HADES, NIGHT_LIGHT, fill=HADES - 2.0, rise=1.6, lights=VIOLET)
    bx(b, xb, x1 - 1.0, 0.0, y, za, zb, NIGHT)
    for zz in (za - 0.5, zb + 0.5):
        bx(b, xa + 0.6, x1 - 1.0, y, y + 3.0, zz - 0.3, zz + 0.3, WOOD_DARK)
        bx(b, xa + 0.6, x1 - 1.0, y + 3.0, y + 3.3, zz - 0.45, zz + 0.45, GOLD)
    k = Nook(b, xa - 0.6, za - 2.4, y, 3)
    k.build([B(0.0, 0.0, 0.0, 0.3, 3.4, 0.3, WOOD_DARK), B(0.0, 2.8, 0.2, 4.6, 2.2, 0.2, NIGHT, dec=text("CELLAR. NOT MINE", NIGHT, SOUL, 4.6, 2.2))])
    for x, z in ((-108.0, 92.0), (-90.0, 90.0), (-108.0, 110.0)):
        lantern_on(b, x, c, z, 2.4, light="#ffb45a")
    for key, x, z, yy, q in (("floor_lamp", -110.6, 83.8, y, 0), ("teapot", -95.0, 88.0, y + 3.0, 0), ("thread_ball", -97.4, 88.4, y + 3.0, 0), ("pouffe", -101.8, 86.6, y, 0), ("log_basket", -113.4, 95.0, y, 0), ("board_games", -98.0, 115.6, y, 0),
                             ("thread_ball", -101.0, 115.4, y, 0), ("radio", -113.6, 84.0, y, 1), ("rocking_chair", -96.0, 92.4, y, 2), ("helmet_stand", -83.0, 111.6, y, 3), ("left_sandal", -83.4, 115.4, y, 0), ("shield_stand", -86.4, 115.6, y, 2), ("thread_ball", -93.6, 115.6, y, 0), ("throne", -84.0, 91.0 + 15.6, y, 3), ("yarn_basket", -109.0, 82.0 + 9.4, y, 0)):
        place(b, key, x, z, yy, q)


# =============================================== Hermes' shoes, and goods in
SHOP = rect(-50.0, 11.2, 106.0, 146.0)
PEN = rect(11.2, 50.0, 106.0, 146.0)
PEN_DOORS = [("x", 107.0, 26.0, 34.0), ("z", 49.2, 122.0, 130.0)]    # north to the Agora, east to the cloud


def _hermes(b: ArenaArea, rng: random.Random) -> None:
    """A shoe shop on two levels, and the loading bay the seekers wait in."""
    x0, x1, z0, z1 = HERMES
    top = 18.0
    sky, trim_c = "#ff9a3a", AEGEAN
    # the two of them under one roof
    pierced(b, "x", z0 + 1.0, 2.0, x0, x1, 0.0, top, MARBLE, doors=[(-6.0, 6.0, F1 + 5.0), (26.0, 34.0, F1 + 5.4)], windows=[(-44.0, -36.0, F1 + 3.0, F1 + 6.0), (-30.0, -22.0, F1 + 3.0, F1 + 6.0), (-18.0, -10.0, F1 + 3.0, F1 + 6.0)], ring=GOLD, glass="#d8f0ff")
    pierced(b, "x", z1 - T / 2.0, T, x0, x1, 0.0, top, MARBLE, doors=[(-30.0, -22.0, 1.0 + 6.4)], windows=[(-46.0, -38.0, 5.0, 8.0), (-14.0, -6.0, 5.0, 8.0), (18.0, 24.0, F1 + 4.0, F1 + 7.0), (36.0, 42.0, F1 + 4.0, F1 + 7.0)], ring=GOLD, glass="#d8f0ff")
    pierced(b, "z", x0 + T / 2.0, T, z0 + 2.0, z1 - T, 0.0, top, MARBLE, doors=[(128.0, 136.0, 1.0 + 6.4)], windows=[(111.0, 117.0, F1 + 3.0, F1 + 6.0)], ring=GOLD, glass="#d8f0ff")
    pierced(b, "z", x1 - T / 2.0, T, z0 + 2.0, z1 - T, 0.0, top, MARBLE, doors=[(122.0, 130.0, F1 + 5.4)], ring=GOLD)
    bx(b, 11.2, 12.8, 0.0, top, z0 + 2.0, z1 - T, MARBLE_2)
    slab(b, rect(x0 - 1.2, x1 + 1.2, z0 + 0.0, z1 + 1.2), top + 1.0, 1.0, MARBLE_2)
    for facing, at, lo, hi in (("z+", z1 + 1.2, x0 - 1.2, x1 + 1.2), ("x-", x0 - 1.2, z0, z1 + 1.2), ("x+", x1 + 1.2, z0, z1 + 1.2)):
        frieze(b, facing, at, lo, hi, top + 0.04, top + 0.96, "ol_key_blue", MARBLE, depth=0.08)
    frieze(b, "z-", z0, x0, x1, top - 2.4, top - 0.2, "ol_run_blue", AEGEAN)
    for x in range(-48, 50, 12):
        b.box([float(x), top + 2.0, z0 + 0.8], [1.2, 2.0, 1.2], MARBLE)
        shape(b, "ol_acro", float(x), top + 3.0, z0 + 0.8, 2.4, 2.4, 0.6, GOLD, m="metal")
    # its name, over the street
    k = Nook(b, -22.0, z0 + 0.4, top + 1.0, 2)
    k.build([B(0.0, 0.0, 0.0, 28.0, 5.0, 0.8, trim_c), *[B(s * 12.6, 0.0, -1.0, 0.8, 4.4, 1.6, GOLD_DARK) for s in (-1, 1)]])
    lettered(k, "HERMES' SHOES", 2.6, 0.42, 26.0, 3.2, ink="#ffffff")
    k = Nook(b, 30.0, z0 + 0.4, top + 1.0, 2)
    k.build([B(0.0, 0.0, 0.0, 20.0, 4.0, 0.8, "#ffc81e"), *[B(s * 8.6, 0.0, -1.0, 0.8, 3.4, 1.6, GOLD_DARK) for s in (-1, 1)]])
    lettered(k, "GOODS IN", 2.1, 0.42, 17.0, 2.8, ink=INK)
    # ---- the shop: in at 4, down to 1
    slab(b, rect(x0 + T, 11.2, z0 + 2.0, 118.0), F1, F1, MARBLE_2)
    flight(b, "z", 122.6, 118.0, x0 + T, 11.2, 1.0, F1, MARBLE, fill=0.0, rise=1.0)
    slab(b, rect(x0 + T, 11.2, 122.6, z1 - T), 1.0, 1.0, MARBLE_2)
    slab(b, rect(x0 - 3.0, x0 + T, 128.0, 136.0), 1.0, 1.0, MARBLE_2)
    slab(b, rect(-30.0, -22.0, z1 - T, z1 + 3.0), 1.0, 1.0, MARBLE_2)
    slab(b, rect(-6.0, 6.0, z0, z0 + 2.0), F1, F1, MARBLE_2)
    pave(b, rect(x0 + T, 11.2, z0 + 2.0, 118.0), [], F1, "#ffd8a8", "ol_check", 8.0)
    pave(b, rect(x0 + T, 11.2, 122.6, z1 - T), [], 1.0, AEGEAN_LIGHT, "ol_check", 8.0)
    ceiling(b, rect(x0 + T, 11.2, z0 + 2.0, z1 - T), top, "#8accf8", "ol_cloud", 15.0)
    for x in (-33.5, -18.6, -3.7):
        bx(b, x - 0.6, x + 0.6, top - 1.0, top - 0.08, z0 + 2.0, z1 - T, GOLD)
    for lo, hi in ((-48.4, -34.0), (-18.0, -8.0)):
        balustrade(b, "x", 117.4, lo, hi, F1)
    # walls of boxes
    for x in (-42.0, -14.0):
        k = Nook(b, x, z1 - T, 1.0, 2)
        k.build([B(0.0, 0.0, 1.0, 11.0, 12.0, 0.3, WOOD_DARK), *[B(0.0, h, 1.4, 11.0, 0.3, 2.4, WOOD_LIGHT) for h in (0.4, 3.2, 6.0, 8.8, 11.6)]])
        for h in (6.3, 9.1):
            for i in range(4):
                k.build([B(-3.9 + i * 2.6, h, 1.4, 2.0, 1.1, 1.8, (AEGEAN_LIGHT, GOLD, ROSE, "#9ae0a8")[(i + int(h)) % 4]), B(-3.9 + i * 2.6, h + 1.1, 1.4, 2.1, 0.3, 1.9, (AEGEAN, GOLD_DARK, ROSE_DARK, LEAF)[(i + int(h)) % 4])])
        for h in (0.7, 3.5):
            for i in range(3):
                if (i + int(h)) % 2 == 0:
                    k.place("sandal_box", -3.4 + i * 3.4, 1.7, h)
    for z in (110.0, 141.0):
        k = Nook(b, 11.2, z, F1 if z < 118 else 1.0, 3)
        k.build([B(0.0, 0.0, 0.9, 5.6, 9.0, 0.3, WOOD_DARK), *[B(0.0, h, 1.3, 5.6, 0.3, 2.2, WOOD_LIGHT) for h in (0.4, 3.2, 6.0)]])
        k.places(("sandal_box", -1.4, 1.5, 0.7), ("sandal_box", 1.4, 1.5, 3.5), ("left_sandal", -1.4, 1.6, 3.5, 0))
    # islands: one sandal, much enlarged; benches; the foot rule; mirrors
    for x, z, y in ((-34.0, 131.0, 1.0), (-8.0, 131.0, 1.0)):
        b.cyl([x, y + 0.5, z], [9.0, 1.0, 9.0], MARBLE)
        b.cyl([x, y + 1.6, z], [6.0, 1.2, 6.0], trim_c)
        b.cyl([x, y + 2.3, z], [6.4, 0.2, 6.4], GOLD, material="metal")
        place(b, "sandal_box", x - 1.4, z, y + 2.4, 1)
        place(b, "sandal_box", x + 1.4, z, y + 2.4, 3)
    for x in (-24.0, -18.0):
        stamp(b, fx.bench(6.0, wood=RED, iron=GOLD_DARK), x, 126.6, 1.0, 0)
    for x in (-26.0, -16.0):
        k = Nook(b, x, 138.0, 1.0, 2)
        k.build([B(0.0, 0.0, 0.0, 3.4, 0.4, 1.8, GOLD_DARK), B(0.0, 0.4, 0.0, 3.0, 6.0, 0.4, GOLD, m="metal"), B(0.0, 0.8, 0.22, 2.4, 5.2, 0.1, "#dff2ff", m="glass"), B(0.0, 0.8, -0.22, 2.4, 5.2, 0.1, "#dff2ff", m="glass")])
    k = Nook(b, -42.0, 109.0, F1, 0)
    k.build([B(0.0, 0.0, 2.2, 9.0, 3.2, 2.4, trim_c, dec="ol_key_gold"), B(0.0, 3.2, 2.2, 9.6, 0.3, 2.8, MARBLE)])
    k.places(("cash_register", 2.4, 2.2, 3.5), ("sandal_box", -2.4, 2.2, 3.5))
    board(b, "z-", z1 - T, -3.0, 1.0 + 9.0, 8.0, 3.4, "50% OFF: ONE WING", RED, "#ffffff", frame=GOLD)
    board(b, "x+", x0 + T, 124.0, 1.0 + 7.6, 6.0, 3.4, "NO RETURNS (ICARUS)", PAPER, RED, frame=GOLD)
    board(b, "x+", x0 + T, 140.4, 1.0 + 5.0, 6.0, 5.0, dec="ol_mos_horse", frame=GOLD)
    mosaic(b, 0.0, 112.6, F1, 6.4, "ol_mos_compass")
    # the belt that brings boxes through the wall, high along it
    slab(b, rect(5.6, 8.8, 122.8, 137.6), 1.0 + 3.4, 0.6, IRON)
    bx(b, 5.8, 8.6, 1.0 + 3.4, 1.0 + 3.5, 122.8, 137.6, INK)
    for z in (124.0, 130.0, 136.4):
        bx(b, 5.9, 6.5, 1.0, 1.0 + 2.8, z - 0.3, z + 0.3, IRON, material="metal")
        bx(b, 7.9, 8.5, 1.0, 1.0 + 2.8, z - 0.3, z + 0.3, IRON, material="metal")
    for key, x, z, y, q in (("laurel_pot", -47.0, 108.6, F1, 0), ("wax_wings", -33.0, 115.4, F1, 0), ("museum_bench", -26.0, 111.0, F1, 0), ("poet_bust", -8.4, 116.0, F1, 2), ("shell_mirror", -47.0, 121.8 - 5.0, F1, 1), ("left_sandal", -21.0, 126.6, 1.0 + 1.9, 1), ("sandal_box", -30.6, 142.4, 1.0, 0),
                            ("sandal_box", -21.4, 142.4, 1.0, 0), ("wax_wings", 2.4, 141.6, 1.0, 2), ("wax_wings", -47.0, 142.6, 1.0, 1), ("mystery_crate", 2.0, 136.4, 1.0, 0), ("pouffe", -33.6, 124.6, 1.0, 0), ("pouffe", -9.4, 125.0, 1.0, 0), ("left_sandal", -44.0, 125.0, 1.0, 0), ("quiver", -31.4, 126.0 + 10.6, 1.0, 0)):
        place(b, key, x, z, y, q)
    hi = F1 + 5.0
    sash = [(-44.0, -36.0, F1 + 3.0, F1 + 6.0), (-30.0, -22.0, F1 + 3.0, F1 + 6.0), (-18.0, -10.0, F1 + 3.0, F1 + 6.0)]
    paint(b, [("z+", z0 + 2.0, x0 + T, 11.2, [(-6.0, 6.0, F1, hi)] + sash)], F1, top, "#ffcf98", "#f0822a", AEGEAN, "ol_run_blue")
    paint(b, [("z-", z1 - T, x0 + T, 11.2, [(-30.0, -22.0, 1.0, 7.4), (-46.0, -38.0, 5.0, 8.0), (-14.0, -6.0, 5.0, 8.0)]), ("x+", x0 + T, z0 + 2.0, z1 - T, [(128.0, 136.0, 1.0, 7.4), (111.0, 117.0, F1 + 3.0, F1 + 6.0)]), ("x-", 11.2, z0 + 2.0, z1 - T, [])],
          1.0, top, "#ffcf98", "#f0822a", AEGEAN, "ol_run_blue")
    for x, z in ((-38.0, 114.0), (-14.0, 114.0), (-38.0, 134.0), (-22.0, 134.0), (-2.0, 134.0)):
        lantern_on(b, x, top, z, 3.6, light="#fff0c8")
    _pen(b)
    _hermes_outside(b)


def _hermes_outside(b: ArenaArea) -> None:
    """Pilasters, shutters and awnings; a tiled roof over the shop, a landing
    pad over the goods."""
    x0, x1, z0, z1 = HERMES
    top = 18.0
    for x in (-48.4, -33.0, -20.0, -8.6, 8.6, 15.0, 22.4, 37.6, 48.4):
        bx(b, x - 1.1, x + 1.1, 0.0, top - 2.6, z0 - 0.5, z0, MARBLE)
        bx(b, x - 1.4, x + 1.4, top - 3.4, top - 2.5, z0 - 0.8, z0, GOLD, material="metal", collide=False)
        bx(b, x - 1.4, x + 1.4, F1, F1 + 1.2, z0 - 0.8, z0, AEGEAN)
    for a, c in ((-44.0, -36.0), (-30.0, -22.0), (-18.0, -10.0)):
        for i in range(3):
            wrap(b, a - 0.8, c + 0.8, F1 + 9.9 - i * 0.5, F1 + 10.3 - i * 0.5, z0 - 1.5 - i * 1.5, z0 - i * 1.5, MARBLE, "ol_stripe_blue", collide=False)
    for a, c in ((-46.0, -38.0), (-14.0, -6.0)):
        shutters(b, "z+", z1, a, c, 5.0, 8.0, "#ff9a3a")
    for a, c in ((18.0, 24.0), (36.0, 42.0)):
        shutters(b, "z+", z1, a, c, F1 + 4.0, F1 + 7.0, AEGEAN)
    for z in (108.0, 119.6, 126.4, 137.6, 145.0):
        bx(b, x0 - 0.5, x0, 0.0, top - 0.1, z - 0.9, z + 0.9, MARBLE)
        bx(b, x0 - 0.8, x0, top - 1.0, top - 0.1, z - 1.2, z + 1.2, GOLD, material="metal", collide=False)
    for z in (108.0, 120.0, 132.0, 145.0):
        bx(b, x1, x1 + 0.5, 0.0, top - 0.1, z - 0.9, z + 0.9, MARBLE)
        bx(b, x1, x1 + 0.8, top - 1.0, top - 0.1, z - 1.2, z + 1.2, GOLD, material="metal", collide=False)
    board(b, "x-", x0, 141.4, 5.6, 5.4, 5.4, dec="ol_mos_compass", frame=GOLD)
    board(b, "z+", z1, -34.0, 6.0, 5.4, 5.4, dec="ol_mos_horse", frame=GOLD)
    # the shop's roof
    mid, wide = (z0 + 0.4 + z1 + 1.0) / 2.0, z1 - z0 + 2.4
    for i in range(4):
        a, c = -51.4 + 15.7 * i, -51.4 + 15.7 * (i + 1)
        b.add("ol_gable", [(a + c) / 2.0, top + 5.7, mid], [wide, 9.4, c - a], "#ff8a5a", r=[0.0, math.pi / 2.0, 0.0], collide=False, decal="ol_roof")["dw"] = 1
    b.cyl([-20.0, top + 10.4, mid], [1.2, 63.4, 1.2], TERRA_DARK, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    for x, yaw in ((-51.5, -math.pi / 2.0), (11.5, math.pi / 2.0)):
        b.add("ol_gable", [x, top + 5.3, mid], [wide * 0.8, 7.4, 0.3], AEGEAN, r=[0.0, yaw, 0.0], collide=False)
        for s in (-1, 1):
            b.add("wing", [x + (-0.3 if x < 0 else 0.3), top + 3.8, mid + s * 5.6], [9.0, 4.0, 0.4], GOLD, r=[0.0, yaw + (0.0 if s > 0 else math.pi), 0.0], collide=False, material="metal")
        shape(b, "ol_acro", x, top + 10.0, mid, 4.4, 4.6, 0.9, GOLD, yaw=math.pi / 2.0, m="metal")
    unseen(b, -50.0, 11.0, top + 1.0, top + 6.0, mid - 9.0, mid + 9.0)
    # the pad: an H, for Hermes
    b.cyl([31.0, top + 1.15, 127.0], [31.0, 0.3, 31.0], AEGEAN)
    b.cyl([31.0, top + 1.32, 127.0], [28.0, 0.08, 28.0], "#ffffff", collide=False)
    b.cyl([31.0, top + 1.38, 127.0], [25.6, 0.08, 25.6], AEGEAN, collide=False)
    b.add("ol_g_H", [31.0, top + 1.45, 127.0], [9.0, 13.0, 0.12], "#ffffff", r=[-math.pi / 2.0, 0.0, 0.0], collide=False)
    for i in range(10):
        a = i * math.tau / 10.0
        b.cyl([31.0 + math.cos(a) * 16.6, top + 1.5, 127.0 + math.sin(a) * 16.6], [1.0, 1.0, 1.0], IRON)
        b.sphere([31.0 + math.cos(a) * 16.6, top + 2.2, 127.0 + math.sin(a) * 16.6], [0.9, 0.9, 0.9], (RED, FLAME)[i % 2], collide=False, material="neon")
    for x, z, w, dec in ((16.0, 143.0, 4.0, "ol_crate_horse"), (20.4, 143.6, 3.4, "ol_crate_omega"), (16.4, 109.6, 3.6, "ol_crate_bolt")):
        wrap(b, x - w / 2.0, x + w / 2.0, top + 1.0, top + 1.0 + w, z - w / 2.0, z + w / 2.0, WOOD_LIGHT, dec)
    # the hoist over the yard door
    bx(b, 45.6, 46.8, top + 1.0, top + 10.0, 125.4, 126.6, WOOD_DARK)
    bx(b, 44.0, 60.0, top + 9.0, top + 10.0, 125.5, 126.5, WOOD)
    b.cyl([58.6, top + 2.4, 126.0], [0.2, 13.4, 0.2], CREAM, collide=False)
    wrap(b, 56.8, 60.4, top - 7.9, top - 4.3, 124.2, 127.8, WOOD_LIGHT, "ol_crate_eye")


def _pen(b: ArenaArea) -> None:
    """Goods in: where the seekers are kept until everything is on a shelf."""
    x0, x1, z0, z1 = 12.8, 48.4, 108.0, 144.4
    slab(b, rect(x0, x1, z0, z1), F1, F1, MARBLE_2)
    slab(b, rect(26.0, 34.0, 106.0, 108.0), F1, F1, MARBLE_2)
    slab(b, rect(48.4, 50.0, 122.0, 130.0), F1, F1, MARBLE_2)
    pave(b, rect(x0, x1, z0, z1), [], F1, "#ffc890", "ol_wood", 9.0)
    ceiling(b, rect(x0, x1, z0, z1), 18.0, WOOD_LIGHT, "ol_wood", 11.0)
    for z in (115.0, 126.0, 137.0):
        bx(b, x0, x1, 17.0, 17.92, z - 0.5, z + 0.5, WOOD_DARK)
    hi = F1 + 5.4
    paint(b, [("z+", z0, x0, x1, [(26.0, 34.0, F1, hi)]), ("z-", z1, x0, x1, [(18.0, 24.0, F1 + 4.0, F1 + 7.0), (36.0, 42.0, F1 + 4.0, F1 + 7.0)]), ("x-", x1, z0, z1, [(122.0, 130.0, F1, hi)]), ("x+", x0, z0, z1, [])],
          F1, 18.0, "#9ad0f0", "#1c62a8", "#ffc81e", "ol_key_hazard", rail="#ffc81e")
    flight(b, "x", 56.0, 50.0, 121.0, 131.0, 0.0, F1, MARBLE, fill=0.0, rise=1.0)
    # how it is kept shut
    pen_door(b, "x", 107.0, 26.0, 34.0, F1, F1 + 10.2, 0.8, "#1c72d2", decal="ol_shutter")
    pen_door(b, "z", 49.2, 122.0, 130.0, F1, F1 + 10.2, 0.8, "#1c72d2", key="pen2", decal="ol_shutter")
    # racks round the wall, pallets on them
    for lo, hi in ((108.6, 120.6), (131.4, 143.6)):
        rack(b, "z", 46.4, lo, hi, F1, (0.4, 5.4), 3.2, post="#ff7a1e", shelf=WOOD_LIGHT, bay=6.0)
    rack(b, "x", 142.4, 14.0, 34.0, F1, (0.4, 5.4), 3.2, post="#ff7a1e", shelf=WOOD_LIGHT, bay=7.0)
    for x, z, y, w, h, d, dec in ((46.4, 111.4, 0.4, 2.6, 2.6, 3.6, "ol_crate_omega"), (46.4, 117.4, 5.4, 2.6, 2.2, 3.4, "ol_crate_horse"), (46.4, 134.4, 5.4, 2.6, 2.6, 3.6, "ol_crate_bolt"), (46.4, 140.4, 0.4, 2.6, 3.0, 3.2, "ol_crate_eye"), (17.6, 142.4, 5.4, 3.4, 2.4, 2.6, "ol_crate_omega"), (24.4, 142.4, 0.4, 3.4, 3.0, 2.6, "ol_crate_horse"), (30.8, 142.4, 5.4, 3.0, 2.0, 2.6, "ol_crate_eye")):
        wrap(b, x - w / 2.0, x + w / 2.0, F1 + y, F1 + y + h, z - d / 2.0, z + d / 2.0, WOOD_LIGHT, dec)
    board(b, "x+", 12.8, 126.0, F1 + 6.0, 9.0, 4.6, "COUNT TO 100 NO PEEKING", AEGEAN_DARK, "#ffe27a", frame=GOLD)
    board(b, "x+", 12.8, 115.0, F1 + 6.0, 5.0, 5.0, dec="ol_map", frame=WOOD_DARK)
    board(b, "x+", 12.8, 137.0, F1 + 6.0, 5.0, 5.0, dec="ol_manual", frame=WOOD_DARK)
    board(b, "z-", 144.4, 41.0, F1 + 6.0, 6.0, 3.0, "HEAD OFFICE: UP", PAPER, INK, frame=WOOD_DARK)
    mosaic(b, 30.0, 126.0, F1, 9.0, "ol_logo")
    for x, z in ((21.0, 116.0), (39.0, 116.0), (21.0, 136.0), (39.0, 136.0)):
        lantern_on(b, x, 18.0, z, 3.4)
    for key, x, z, y, q in (("mystery_crate", 15.6, 110.6, 0.0, 0), ("thunder_crate", 15.6, 133.0, 0.0, 1), ("box_pallet", 38.4, 141.4, 0.0, 0), ("mystery_crate", 42.4, 131.4, 0.0, 0), ("traffic_cone", 41.6, 120.0, 0.0, 0), ("wheelbarrow", 16.0, 120.4, 0.0, 0), ("mystery_crate", 18.4, 110.4, 0.0, 0)):
        place(b, key, x, z, F1 + y, q)


# =================================================== Dionysus's Terrace
def _dionysus(b: ArenaArea, rng: random.Random) -> None:
    """A vineyard on a roof, with a long table; the wine is underneath."""
    x0, x1, z0, z1 = TERRACE
    y, c = F2, 16.0
    # the undercroft: arches all round, barrels in the dark
    slab(b, rect(x0, x1, z0, z1), 0.4, 0.4, "#c8a878")
    pave(b, rect(x0 + 1.6, x1 - 1.6, z0 + 1.6, z1 - 1.6), [], 0.4, "#c89a68", "ol_ashlar", 11.0)
    pierced(b, "x", z1 - T / 2.0, T, x0, x1, 0.0, c, STONE, doors=[(-50.0, -42.0, 6.4), (-30.0, -22.0, 6.4), (-5.0, 5.0, 6.0), (22.0, 30.0, 6.4), (42.0, 50.0, 6.4)], ring=WINE, dec="ol_ashlar")
    pierced(b, "x", z0 + T / 2.0, T, x0, x1, 0.0, c, STONE, windows=[(-40.0, -34.0, 6.0, 8.6), (-8.0, -2.0, 6.0, 8.6), (24.0, 30.0, 6.0, 8.6)], ring=WINE, dec="ol_ashlar")
    pierced(b, "z", x0 + T / 2.0, T, z0 + T, z1 - T, 0.0, c, STONE, doors=[(-122.0, -114.0, 6.4)], ring=WINE, dec="ol_ashlar")
    pierced(b, "z", x1 - T / 2.0, T, z0 + T, z1 - T, 0.0, c, STONE, doors=[(-122.0, -114.0, 6.4)], ring=WINE, dec="ol_ashlar")
    slab(b, TERRACE, y, 2.0, STONE)
    ceiling(b, rect(x0 + T, x1 - T, z0 + T, z1 - T), c, "#c8a070", "ol_wood", 13.0)
    frieze(b, "z+", z1, x0, x1, c + 0.1, y - 0.1, "ol_ivy", "#f4ead2")
    for facing, at in (("x-", x0), ("x+", x1)):
        frieze(b, facing, at, z0, z1, c + 0.1, y - 0.1, "ol_ivy", "#f4ead2")
    # vaults: two rows of squat pillars with arches between
    for x in (-36.0, -18.0, 0.0, 18.0, 36.0):
        for z in (-134.0, -112.0):
            wrap(b, x - 1.5, x + 1.5, 0.4, 11.6, z - 1.5, z + 1.5, TERRA_LIGHT, "ol_ashlar")
            for facing, at, u in (("z+", z + 1.5, x), ("x+", x + 1.5, z)):
                frieze(b, facing, at, u - 1.5, u + 1.5, 8.6, 10.4, "ol_ivy", "#f4ead2", depth=0.08)
            b.box([x, 0.4 + 0.5, z], [3.8, 1.0, 3.8], STONE)
            b.box([x, 11.4, z], [3.8, 0.8, 3.8], STONE)
        b.add("ol_arch", [x, 13.9, -123.0], [19.0, 4.2, 2.4], STONE_DARK, r=[0.0, math.pi / 2.0, 0.0], collide=False)
    paint(b, [("z+", z0 + T, x0 + T, x1 - T, [(-40.0, -34.0, 6.0, 8.6), (-8.0, -2.0, 6.0, 8.6), (24.0, 30.0, 6.0, 8.6)]), ("x+", x0 + T, z0 + T, z1 - T, [(-122.0, -114.0, 0.4, 6.4)]), ("x-", x1 - T, z0 + T, z1 - T, [(-122.0, -114.0, 0.4, 6.4)])],
          0.4, c, "#f0c890", WINE, "#f4ead2", "ol_ivy")
    # the great tuns, on their sides along the north wall
    for i, x in enumerate((-46.0, -27.0, -9.0, 9.0, 27.0, 46.0)):
        b.cyl([x, 6.6, -139.0], [10.4, 9.0, 10.4], WOOD, r=[math.pi / 2.0, 0.0, 0.0], collide=False, decal="ol_wood")["dw"] = 1
        for dz in (-3.6, 0.0, 3.6):
            b.cyl([x, 6.6, -139.0 + dz], [10.8, 0.6, 10.8], IRON, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
        bx(b, x - 4.0, x + 4.0, 0.4, 2.4, -143.0, -135.0, WOOD_DARK)
        unseen(b, x - 4.6, x + 4.6, 2.4, 10.8, -143.4, -134.6)
        b.box([x, 3.2, -134.2], [0.5, 0.5, 1.0], GOLD, collide=False, material="metal")
        board(b, "z+", -134.5, x, 5.6, 3.6, 1.8, ("RED", "RED", "PURPLE", "NECTAR", "RED", "HANGOVER")[i], PAPER, WINE, depth=0.16, solid=False)
    rack(b, "x", -104.0, -20.0, -7.0, 0.4, (0.5, 4.6), 2.8, post=WOOD_DARK, bay=6.5)
    rack(b, "x", -104.0, 7.0, 20.0, 0.4, (0.5, 4.6), 2.8, post=WOOD_DARK, bay=6.5)
    for x in (-44.0, 0.0, 44.0):
        lantern_on(b, x, c, -118.0, 3.4, light="#ffb45a")
    for x in (-26.0, 26.0):
        lantern_on(b, x, c, -124.0, 3.4, light="#ffb45a")
    for key, x, z, yy, q in (("wine_barrel", -50.0, -128.0, 0.4, 0), ("wine_barrel", -47.0, -130.4, 0.4, 0), ("wine_barrel", 50.0, -128.0, 0.4, 0), ("wine_barrel", 47.4, -130.6, 0.4, 0), ("wine_crate", -40.0, -104.0, 0.4, 0), ("wine_crate", -37.0, -104.4, 0.4, 0), ("amphora", -17.0, -104.0, 0.9, 0), ("runners_amphora", -13.4, -104.0, 0.9, 0),
                             ("amphora", -10.0, -104.0, 0.9, 0), ("black_hydria", 10.0, -104.0, 0.9, 0), ("runners_amphora", 13.6, -104.0, 0.9, 0), ("amphora", 17.0, -104.0, 0.9, 0), ("sea_krater", 36.0, -104.4, 0.4, 0), ("wine_bottle", 11.6, -104.0, 5.0, 0), ("wine_bottle", 15.0, -104.0, 5.0, 0), ("grapes_bowl", -14.0, -104.0, 5.0, 0),
                             ("wine_barrel", 18.0, -118.0, 0.4, 0), ("wine_barrel", -18.0, -126.6, 0.4, 0), ("log_basket", 52.4, -104.6, 0.4, 0), ("runners_amphora", -52.0, -106.0, 0.4, 0), ("cheese_wheel", -34.0, -116.0, 3.4, 0), ("goblet", -32.0, -115.4, 3.4, 0), ("wine_crate", 40.0, -131.0, 0.4, 0)):
        place(b, key, x, z, yy, q)
    stamp(b, fx.table(8.0, 3.6, top=WOOD, legs=WOOD_DARK), -33.0, -116.0, 0.4)
    _vineyard(b, rng)
    # the stair of vines down its west side, and one east
    for s in (-1, 1):
        lo, hi = sorted((s * 77.0, s * 56.0))
        flight(b, "x", s * 77.0, s * 56.0, -128.0, -118.0, 0.0, y, STONE, fill=0.0, rise=1.5) if s < 0 else flight(b, "x", 64.0, 56.0, -114.0, -106.0, 11.0, y, STONE, fill=9.0, rise=1.4)
        if s < 0:
            for i in range(5):
                top = 3.6 * (i + 1) - 0.9
                a, d = sorted((s * (77.0 - 4.2 * i), s * (77.0 - 4.2 * (i + 1))))
                for za, zb in ((-144.0, -128.0), (-118.0, -102.0)):
                    bx(b, a, d, 0.0, top, za, zb, STONE_DARK)
                    bx(b, a + 0.4, d - 0.4, top, top + 0.3, za + 0.4, zb - 0.4, GRASS, studs=True, material="grass")
                    for j in range(2):
                        zz = za + 4.0 + j * 8.0
                        part = b.add("rbox", [(a + d) / 2.0, top + 1.6, zz], [2.2, 2.8, 6.4], OLIVE, collide=False, decal="ol_vine")
                        part["dw"] = 1
                        bx(b, (a + d) / 2.0 - 0.15, (a + d) / 2.0 + 0.15, top, top + 3.2, zz - 3.4, zz - 3.1, WOOD_DARK)
        else:
            # east: down to a landing over the stream, and round to the cloud
            slab(b, rect(64.0, 78.0, -114.0, -106.0), 11.0, 1.0, STONE)
            flight(b, "z", -92.0, -106.0, 70.6, 78.0, 0.0, 11.0, STONE, fill=0.0, rise=1.4)
            for x, z in ((65.0, -113.2), (77.2, -113.2), (65.0, -106.8)):
                b.box([x, 5.0, z], [1.2, 10.0, 1.2], STONE_DARK)
            balustrade(b, "x", -113.6, 64.0, 78.0, 11.0, colour=STONE)
            balustrade(b, "z", 77.6, -113.2, -106.4, 11.0, colour=STONE, first=False)
            balustrade(b, "x", -106.4, 64.0, 70.4, 11.0, colour=STONE)


def _vineyard(b: ArenaArea, rng: random.Random) -> None:
    x0, x1, z0, z1 = TERRACE
    y = F2
    pave(b, rect(x0 + 1.4, x1 - 1.4, z0 + 1.4, z1 - 0.8), [], y, TERRA_LIGHT, "ol_tessera", 10.0)
    for lo, hi in ((x0, -6.4), (6.4, x1)):
        balustrade(b, "x", z1 - 0.6, lo, hi, y, colour=STONE)
    balustrade(b, "x", z0 + 0.7, x0, x1, y, colour=STONE)
    for lo, hi in ((z0 + 1.2, -128.4), (-117.6, z1 - 1.2)):
        balustrade(b, "z", x0 + 0.7, lo, hi, y, colour=STONE)
    for lo, hi in ((z0 + 1.2, -114.4), (-105.6, z1 - 1.2)):
        balustrade(b, "z", x1 - 0.7, lo, hi, y, colour=STONE)
    # beds of vines at both ends, three deep and stepped
    for s in (-1, 1):
        for i in range(3):
            za = -143.0 + i * 5.0
            a, d = sorted((s * 52.0, s * 27.0))
            h = 3.6 - i * 1.2
            bx(b, a, d, y, y + h, za, za + 5.0, STONE_DARK)
            bx(b, a + 0.3, d - 0.3, y + h, y + h + 0.3, za + 0.3, za + 4.7, GRASS_DARK, studs=True, material="grass")
            for j in range(4):
                xx = a + 3.4 + j * 6.1
                part = b.add("rbox", [xx, y + h + 1.7, za + 2.5], [5.0, 2.8, 1.9], OLIVE, collide=False, decal="ol_vine")
                part["dw"] = 1
                bx(b, xx - 2.7, xx - 2.4, y + h, y + h + 3.4, za + 2.3, za + 2.7, WOOD_DARK)
    # the pergola and the long table under it
    for x in (-18.0, -6.0, 6.0, 18.0):
        for z in (-140.0, -126.0):
            column(b, x, z, y, y + 10.0, 1.5, trim=WINE)
    for z in (-140.0, -126.0):
        bx(b, -20.0, 20.0, y + 10.0, y + 10.8, z - 0.5, z + 0.5, WOOD)
    for i in range(9):
        bx(b, -19.0 + i * 4.75 - 0.3, -19.0 + i * 4.75 + 0.3, y + 10.8, y + 11.4, -142.0, -124.0, WOOD_LIGHT)
    for i in range(12):
        x, z = -15.6 + (i % 4) * 10.4, -139.0 + (i // 4) * 6.0
        part = b.add("rbox", [x + rng.uniform(-0.8, 0.8), y + 11.9 + 0.11 * i, z + rng.uniform(-0.5, 0.5)], [rng.uniform(10.4, 12.4), rng.uniform(1.4, 2.6), rng.uniform(6.6, 8.2)], (OLIVE, LEAF, OLIVE_DARK)[i % 3], collide=False, decal="ol_vine")
        part["dw"] = 1
    for i in range(14):
        x, z = -18.0 + (i * 7.7) % 36.0, -139.0 + (i * 5.3) % 13.0
        shape(b, "teardrop", x, y + 9.4, z, 1.0, 1.9, 1.0, (GRAPE, "#6a2a96")[i % 2])
        b.cyl([x, y + 11.3, z], [0.12, 0.4, 0.12], LEAF_DARK, collide=False)
    stamp(b, fx.table(30.0, 4.0, top=WOOD, legs=WOOD_DARK), 0.0, -133.0, y)
    covering(b, rect(-14.0, 14.0, -134.4, -131.6), y + 3.0, WINE, "ol_key_gold")
    for x in (-10.0, 0.0, 10.0):
        for z, q in ((-137.6, 0), (-128.4, 2)):
            stamp(b, [B(0.0, 0.0, 0.0, 7.0, 1.4, 2.6, GOLD_DARK), R(0.0, 1.4, 0.0, 6.8, 0.6, 2.4, WINE), R(-2.8, 2.0, 0.0, 1.2, 1.4, 2.4, WINE), B(-3.4, 1.4, 0.0, 0.4, 2.4, 2.6, GOLD_DARK)], x, z, y, q)
    # the vat, and a fountain of the finished thing
    b.cyl([-38.0, y + 1.6, -112.0], [13.0, 3.2, 13.0], WOOD, decal="ol_wood")["dw"] = 1
    b.cyl([-38.0, y + 2.9, -112.0], [13.4, 0.5, 13.4], IRON, collide=False, material="metal")
    b.cyl([-38.0, y + 3.24, -112.0], [11.6, 0.1, 11.6], "#7a1a5a", collide=False)
    b.cyl([36.0, y + 0.8, -112.0], [13.0, 1.6, 13.0], MARBLE)
    b.cyl([36.0, y + 1.66, -112.0], [11.4, 0.12, 11.4], "#a02a6a", collide=False, material="glass")
    b.cyl([36.0, y + 2.6, -112.0], [2.4, 3.0, 2.4], MARBLE_BLUE)
    shape(b, "ol_krater", 36.0, y + 4.0, -112.0, 5.4, 5.0, 5.4, "#2a1e20", dec="ol_pot_black", wrapped=True, solid=0.7)
    k = Nook(b, 21.6, -107.0, y, 0)
    k.build([B(0.0, 0.0, 0.0, 0.3, 4.0, 0.3, WOOD_DARK), B(0.0, 3.2, 0.2, 6.0, 3.0, 0.2, WINE, dec=text("HAPPY HOUR: FOREVER", WINE, "#ffe27a", 6.0, 3.0))])
    statue(b, "ol_hero", -18.0, -108.0, y, 7.4, plinth=2.4)
    statue(b, "ol_goddess", 18.0 - 6.0, -108.0, y, 7.4, plinth=2.4)
    for x in (-24.0, 24.0):
        lamp(b, x, -120.0, y, 9.0, light="#ffb45a")
    for key, x, z, yy, q in (("grapes_bowl", -11.0, -133.0, y + 3.0, 0), ("goblet", -7.0, -132.4, y + 3.0, 0), ("ham_leg", -3.0, -133.0, y + 3.0, 0), ("grapes_bowl", 2.0, -133.0, y + 3.0, 0), ("wine_bottle", 5.6, -133.4, y + 3.0, 0), ("goblet", 8.4, -132.6, y + 3.0, 0), ("grapes_bowl", 12.0, -133.0, y + 3.0, 0), ("wine_barrel", -50.0, -104.6, y, 0),
                             ("wine_barrel", -47.0, -103.6, y, 0), ("runners_amphora", 50.0, -103.6, y, 0), ("sea_krater", 27.0, -104.4, y, 0), ("cornucopia", -24.4, -112.0, y, 1), ("apple_basket", -29.0, -104.6, y, 0), ("runners_amphora", 46.6, -121.6, y, 0), ("lyre", -20.4, -131.0, y, 1), ("grapes_bowl", -47.8, -122.4, y, 0), ("wine_barrel", 43.0, -123.0, y, 0),
                             ("log_basket", -32.0, -122.0, y, 0), ("black_hydria", 30.4, -122.0, y, 0), ("harp", 21.4, -136.0, y, 3), ("brazier", 0.0, -106.6, y, 0)):
        place(b, key, x, z, yy, q)


# ============================================================ Hades' Cellar
def _cellar(b: ArenaArea, rng: random.Random) -> None:
    """Fourteen high, violet, and quieter than you would like."""
    y, c, f = HADES, HADES_C, HADES - 2.0
    # floors
    for r in carve(VAULT, [STYX]) + [WEST_WAY, NORTH_WAY] + CELLAR[3:]:
        slab(b, r, y, 2.0, NIGHT_DARK)
        tiled(b, r, y, NIGHT_LIGHT, "ol_marble", 11.0)
    # walls, two thick; where two rooms meet they meet at a doorway
    walls = [(-62.0, -58.0, -8.0, 44.0), (-62.0, -58.0, 54.0, 62.0), (-62.0, -58.0, 62.0, 102.0), (-50.0, -48.0, 64.0, 102.0), (-58.0, -50.0, 100.0, 102.0), (-50.0, 58.0, 62.0, 64.0), (56.0, 58.0, -90.0, 62.0),
             (-58.0, 44.0, -8.0, -6.0), (42.0, 44.0, -78.0, -8.0), (4.0, 42.0, -78.0, -76.0), (2.0, 4.0, -88.4, -76.0), (4.0, 56.0, -90.0, -88.0), (4.0, 44.0, -88.0, -86.4),
             (-78.0, -76.0, 38.0, 95.0), (-78.0, -76.0, 105.0, 108.0), (-76.0, -62.0, 38.0, 40.0), (-76.0, -60.0, 106.0, 108.0), (-62.0, -60.0, 102.0, 106.0), (-104.0, -78.0, 93.0, 95.0), (-104.0, -78.0, 105.0, 107.0), (-106.0, -104.0, 93.0, 107.0)]
    for x0, x1, z0, z1 in walls:
        bx(b, x0, x1, f, c, z0, z1, NIGHT)
    for r in (VAULT, WEST_WAY, NORTH_WAY):
        ceiling(b, r, c, "#5a4cc0", "ol_stars", 11.0)
    # the sides of the three ways down, where they come through the cloud
    for x0, x1, z0, z1, top in ((PIT[0], PIT[0] + 0.05, PIT[2], PIT[3], F1), (PIT[1] - 0.05, PIT[1], PIT[2], PIT[3], F1), (PIT[0], PIT[1], PIT[2], PIT[2] + 0.05, F1),
                                (DEN_STAIR[0], DEN_STAIR[1], DEN_STAIR[2], DEN_STAIR[2] + 0.05, 0.3), (DEN_STAIR[0], DEN_STAIR[1], DEN_STAIR[3] - 0.05, DEN_STAIR[3], 0.3), (DEN_STAIR[1] - 0.05, DEN_STAIR[1], DEN_STAIR[2], DEN_STAIR[3], 0.3),
                                (HALL_DOWN[0], HALL_DOWN[1], HALL_DOWN[2], HALL_DOWN[2] + 0.05, F1), (HALL_DOWN[0], HALL_DOWN[1], HALL_DOWN[3] - 0.05, HALL_DOWN[3], F1), (HALL_DOWN[1] - 0.05, HALL_DOWN[1], HALL_DOWN[2], HALL_DOWN[3], F1)):
        bx(b, x0, x1, c, top, z0, z1, NIGHT, collide=False)
    # a line of light along the foot and the head of the long ones
    for facing, at, lo, hi in (("z-", 62.0, -50.0, 56.0), ("z+", -6.0, -58.0, 44.0), ("x-", 56.0, -88.0, 62.0), ("x+", -58.0, -6.0, 44.0), ("x-", -62.0, 54.0, 106.0), ("x+", -76.0, 40.0, 95.0), ("x+", 44.0, -78.0, -6.0)):
        frieze(b, facing, at, lo, hi, y + 0.4, y + 2.0, "ol_key_white", "#6a4ac8", depth=0.1)
        ox, oz = OUT[facing]
        if facing[0] == "z":
            strip(b, lo + 0.4, hi - 0.4, c - 0.9, c - 0.5, at if oz > 0 else at - 0.3, at + 0.3 if oz > 0 else at, VIOLET)
        else:
            strip(b, at if ox > 0 else at - 0.3, at + 0.3 if ox > 0 else at, c - 0.9, c - 0.5, lo + 0.4, hi - 0.4, VIOLET)
    # the Styx
    x0, x1, z0, z1 = STYX
    slab(b, STYX, y - 1.9, 2.0, "#123a44")
    for i in range(5):
        za, zb = z0 + (z1 - z0) * i / 5.0, z0 + (z1 - z0) * (i + 1) / 5.0
        wrap(b, x0, x1, y - 0.96, y - 0.86, za, zb, "#1fb8a0", "ol_cloud", material="neon", alpha=0.62, collide=False)
    for x in (x0 - 0.3, x1 + 0.3):
        strip(b, x - 0.2, x + 0.2, y, y + 0.1, z0 + 0.2, z1 - 0.2, SOUL)
    bx(b, x0 - 1.6, x1 + 1.6, y, y + 0.7, 21.0, 35.0, NIGHT_LIGHT)
    bx(b, x0, x1, y - 1.0, y + 1.3, 22.0, 34.0, STONE_DARK)
    tiled(b, rect(x0, x1, 22.4, 33.6), y + 1.3, "#c8b8f0", "ol_marble", 9.0)
    for z in (22.4, 33.6):
        for i in range(6):
            b.add("bone", [x0 + 1.4 + i * 3.04, y + 2.9, z], [0.9, 3.2, 0.5], CREAM, collide=False)
        bx(b, x0, x1, y + 4.3, y + 4.7, z - 0.25, z + 0.25, CREAM)
        unseen(b, x0, x1, y + 1.3, y + 4.4, z - 0.2, z + 0.2)
    # pillars, arches between them
    for x in (-46.0, -34.0, 8.0, 24.0, 40.0):
        for z in (6.0, 28.0, 50.0):
            b.box([x, (y + c) / 2.0, z], [2.6, c - y, 2.6], NIGHT_LIGHT)
            b.box([x, y + 0.6, z], [3.6, 1.2, 3.6], NIGHT)
            b.box([x, y + 1.3, z], [3.2, 0.2, 3.2], VIOLET, material="neon", collide=False)
            b.box([x, c - 0.5, z], [3.6, 1.0, 3.6], NIGHT)
            s = -1.0 if x > 0 else 1.0                  # (they all look at the river)
            skull(b, x + s * 1.34, y + 7.4, z, s * math.pi / 2.0, 1.5)
    for a, d in ((-46.0, -34.0), (8.0, 24.0), (24.0, 40.0)):
        for z in (6.0, 28.0, 50.0):
            b.add("ol_arch", [(a + d) / 2.0, c - 2.6, z], [d - a - 2.6, 5.2, 1.8], NIGHT, collide=False)
    for x in (-46.0, -34.0, 8.0, 24.0, 40.0):
        for z in (17.0, 39.0):
            b.add("ol_arch", [x, c - 2.8, z], [19.4, 5.6, 1.6], NIGHT, r=[0.0, math.pi / 2.0, 0.0], collide=False)
    _arrivals(b)
    _archive(b)
    _persephone(b, rng)
    _ways_down(b)


def soul_lamp(b: ArenaArea, x: float, z: float, y: float, c: str = SOUL, h: float = 6.0) -> None:
    b.cyl([x, y + 0.2, z], [1.8, 0.4, 1.8], IRON)
    b.cyl([x, y + h / 2.0, z], [0.5, h, 0.5], IRON, material="metal")
    b.add("gem", [x, y + h + 1.1, z], [1.6, 2.2, 1.6], c, collide=False, material="neon")


def _arrivals(b: ArenaArea) -> None:
    """The waiting room for eternity, west of the river."""
    y = HADES
    for i in range(3):
        for j in range(2):
            stamp(b, fx.bench(8.0, wood="#6a4ac8", iron=IRON), -51.0 + j * 0.0 + (12.0 if j else 0.0), 14.0 + i * 8.0 + (0.0 if j else 0.0), y, 0 if j == 0 else 0)
    k = Nook(b, -40.0, -6.0, y, 0)
    k.build([B(0.0, 0.0, 3.0, 14.0, 3.4, 2.4, NIGHT_LIGHT, dec="ol_key_white"), B(0.0, 3.4, 3.0, 14.6, 0.4, 2.8, CREAM), B(0.0, 8.4, 0.4, 15.0, 3.0, 0.5, NIGHT)])
    lettered(k, "ARRIVALS", 9.9, 0.68, 13.6, 2.2, ink=SOUL)
    k.build([B(9.4, 6.0, 0.3, 4.2, 4.0, 0.4, INK), B(-9.6, 5.4, 0.2, 4.6, 3.6, 0.3, PAPER, dec=text("NO REFUNDS NO RETURNS", PAPER, INK, 4.6, 3.6))])
    k.places(("inkwell", -3.0, 3.0, 3.8), ("fire_bell", 2.6, 3.0, 3.8), ("yorick_skull", 5.4, 3.0, 3.8), ("obol_urn", -8.6, 3.0), ("obol_urn", 8.6, 3.0))
    # Cerberus's corner, his gate and his dinner
    bx(b, -57.0, -46.0, y, y + 0.3, 34.0, 43.6, "#6a4224")
    for i, z in enumerate((36.0, 38.8, 41.6)):
        place(b, "dog_bowl", -45.0, z, y, 1)
    b.add("bone", [-48.0, y + 0.6, 42.8], [3.0, 1.0, 0.6], CREAM, collide=False, r=[0.0, 0.4, 0.0])
    k = Nook(b, -46.0, 32.6, y, 1)
    k.build([B(0.0, 0.0, 0.0, 0.3, 4.0, 0.3, WOOD_DARK), B(0.0, 3.2, 0.2, 5.4, 2.6, 0.2, "#ffc81e", dec=text("BEWARE OF THE DOGS", "#ffc81e", RED, 5.4, 2.6))])
    # the ferry
    for z in (52.0, 55.0, 58.0):
        bx(b, -25.4, -20.0, y + 0.0, y + 0.4, z - 1.2, z + 1.2, WOOD_DARK)
    k = Nook(b, -27.0, 49.4, y, 0)
    k.build([B(0.0, 0.0, 0.0, 0.3, 4.4, 0.3, WOOD_DARK), B(0.0, 3.4, 0.2, 6.4, 3.0, 0.2, PAPER, dec=text("FERRY 1 OBOL. NO CARDS", PAPER, INK, 6.4, 3.0))])
    place(b, "obol_urn", -29.6, 57.6, y)
    for x, z in ((-28.6, 42.0), (-28.0, 10.0), (-55.6, 26.0), (-40.0, 58.6), (-55.6, 10.0)):
        soul_lamp(b, x, z, y)
    for key, x, z, q in (("poppy_pot", -56.0, 4.0, 0), ("poppy_pot", -27.0, -3.6, 0), ("lava_lamp", -45.0, 22.0, 0), ("suitcase", -48.0, 17.0, 0), ("suitcase", -36.0, 25.4, 0), ("lantern", -34.0, 56.0, 0), ("sleepy_sheep", -44.0, 58.6, 2), ("yorick_skull", -30.4, 20.0, 1), ("mummy_case", -52.6, 60.4, 2),
                         ("column_stump", -41.0, 34.0, 0), ("urn", -28.0, 36.6, 0)):
        place(b, key, x, z, y, q)


def _archive(b: ArenaArea) -> None:
    """Everybody, filed; and the two chairs at the end of the room."""
    y = HADES
    for i, z in enumerate((56.6, 45.0)):
        rack(b, "x", z, 2.0, 38.0, y, (0.5, 4.6, 8.7), 2.6, post=NIGHT_LIGHT, shelf="#5a4a9a", bay=9.0)
        for lv, h in enumerate((0.5, 4.6, 8.7)):
            for s in range(9):
                x = 4.6 + s * 3.85
                pick = (s * 5 + lv * 3 + i * 7) % 11
                if lv < 2 and pick in (1, 4, 8):
                    place(b, ("obol_urn", "black_hydria", "canopic_jar")[(s + lv) % 3], x, z, y + h)
                elif pick != 2:
                    colour = (SOUL, VIOLET, "#8ae8ff", "#ff9af0")[(s + lv) % 4]
                    b.add("ol_amphora", [x, y + h + 1.5, z], [1.7, 3.0, 1.7], colour, collide=False, material="neon")
                    unseen(b, x - 0.6, x + 0.6, y + h, y + h + 2.8, z - 0.6, z + 0.6)
        board(b, "x-", 2.0, z, y + 5.4, 2.2, 2.2, ("A-L", "M-W")[i], INK, SOUL, solid=False)
    # the thrones
    k = Nook(b, 56.0, 34.0, y, 3)
    k.build([B(0.0, 0.0, 3.4, 18.0, 1.0, 6.8, NIGHT_LIGHT), B(0.0, 1.0, 2.6, 15.0, 1.0, 5.2, "#6a4ac8")])
    for s, tall, c in ((-1, 9.0, INK), (1, 7.6, WINE)):
        k.build([B(s * 3.6, 2.0, 2.4, 4.4, 2.0, 3.4, c), R(s * 3.6, 4.0, 2.6, 3.8, 0.5, 3.0, "#8a45b8" if s < 0 else RED), B(s * 3.6, 4.0, 0.9, 4.4, tall - 2.0, 0.6, c), *[B(s * 3.6 + e * 1.9, 4.0, 2.4, 0.6, 1.6, 3.2, c) for e in (-1, 1)],
                 *[K(s * 3.6 + e * 1.6, 2.0 + tall, 0.9, 0.9, 1.8, 0.7, GOLD if s > 0 else CREAM) for e in (-1, 0, 1)]])
    k.build([M("skullface", -3.6, 8.4, 1.3, 2.4, 2.6, 0.5, CREAM, ghost=True), M("flower", 3.6, 7.0, 1.3, 2.4, 2.4, 0.4, ROSE, ghost=True), M("ol_curtain", 0.0, 1.0, 0.5, 17.0, 12.6, 1.0, "#4a1a5a", ghost=True)])
    for x, z in ((46.0, 40.0), (46.0, 27.4), (20.0, 39.0), (6.0, 39.0), (33.0, 39.0)):
        soul_lamp(b, x, z, y, VIOLET)
    k = Nook(b, 50.0, 60.6, y, 2)
    k.build([B(0.0, 0.0, 0.0, 3.4, 3.4, 2.0, INK), B(0.0, 3.4, 0.0, 3.6, 0.3, 2.2, RED), M("flame", 0.0, 3.4, 0.0, 1.6, 2.4, 1.0, SOUL, m="neon", ghost=True), B(0.0, 1.0, 1.04, 3.0, 1.6, 0.1, PAPER, dec=text("SUGGESTIONS", PAPER, INK, 3.0, 1.6))])
    for key, x, z, q in (("throne", 44.0, 59.4, 2), ("treasure_chest", 53.6, 51.0, 3), ("treasure_chest", 53.4, 46.6, 3), ("obol_urn", 43.0, 52.0, 0), ("candelabra", 50.6, 42.8, 0), ("candelabra", 50.6, 25.0, 0), ("mummy_case", 1.0, 59.8, 1), ("harp", 14.6, 33.0, 0), ("lyre", 30.0, 33.0, 0), ("yorick_skull", 17.0, 23.6, 0),
                         ("brazier", 1.6, 40.6, 0), ("poet_bust", 32.0, 24.4, 0), ("crystal_ball", 1.0, 18.6, 0), ("urn", 38.6, 20.6, 0)):
        place(b, key, x, z, y, q)


def _persephone(b: ArenaArea, rng: random.Random) -> None:
    """Her half of the year: a garden with a patch of borrowed daylight."""
    y = HADES
    for x0, x1, z0, z1, h in ((12.0, 21.0, -4.6, 2.6, 1.6), (27.0, 37.0, -4.6, 2.6, 1.6), (44.0 - 3.4, 44.0 - 0.6, 10.0, 21.0, 1.2), (12.0, 21.0, 10.4, 18.0, 1.2)):
        planter(b, x0, x1, z0, z1, y, h, wall=NIGHT_LIGHT, key="ol_key_gold", soil="#2f7a4a")
        n = 7
        for i in range(n):
            x, z = rng.uniform(x0 + 1.2, x1 - 1.2), rng.uniform(z0 + 1.2, z1 - 1.2)
            c = (SOUL, VIOLET, ROSE, FLAME)[i % 4]
            b.cyl([x, y + h + 0.9, z], [0.2, 1.4, 0.2], "#2f9a6a", collide=False)
            b.add("petalcup", [x, y + h + 1.9, z], [1.3, 1.0, 1.3], c, collide=False, material="neon")
    for x, z in ((16.4, -1.0), (32.0, -1.0), (16.4, 14.2)):
        h = y + (1.9 if z < 5 else 1.5)
        b.box([x, h + 1.8, z], [1.1, 3.6, 1.1], WOOD_DARK)
        shape(b, "ol_crown", x, h + 3.2, z, 6.6, 4.2, 6.2, "#2f7a4a", yaw=x)
        for i in range(5):
            a = i * 1.3
            b.sphere([x + math.cos(a) * 2.6, h + 3.6 + (i % 3) * 0.9, z + math.sin(a) * 2.4], [0.9, 0.9, 0.9], RED, collide=False)
    # the skylight that is not one
    bx(b, 23.0, 29.0, HADES_C - 0.3, HADES_C, 6.0 + 4.0, 16.0 + 2.0, "#fff2b8", material="neon", collide=False)
    b.box([26.0, HADES_C - 0.2, 14.0], [6.8, 0.5, 8.8], GOLD, collide=False)
    mosaic(b, 26.0, 14.0, y, 7.0, "ol_mos_sun")
    k = Nook(b, 24.0, 5.6, y, 0)
    k.build([B(0.0, 0.0, 0.0, 0.3, 3.8, 0.3, WOOD_DARK), B(0.0, 3.0, 0.2, 5.6, 2.8, 0.2, PAPER, dec=text("DO NOT EAT THE FRUIT", PAPER, RED, 5.6, 2.8))])
    for key, x, z, q in (("poppy_pot", 24.4, -3.6, 0), ("poppy_pot", 39.0, 5.0, 0), ("watering_can", 23.0, 1.6, 0), ("apple_basket", 25.0, -1.0, 0), ("birdbath", 34.0, 11.0, 0), ("shell_mirror", 10.0, 6.0, 0), ("flower_pot", 22.4, 20.4, 0), ("flower_pot", 30.0, 20.0, 0), ("cornucopia", 36.4, 17.0, 0)):
        place(b, key, x, z, y, q)


def _ways_down(b: ArenaArea) -> None:
    """The passages: from the pit, from the den, from the back stairs."""
    y, c = HADES, HADES_C
    arch(b, "z", -60.0, 4.2, 44.0, 54.0, y + 5.6, NIGHT_LIGHT, ring=VIOLET)
    bx(b, -62.0, -58.0, y + 11.4, c, 44.0, 54.0, NIGHT)
    arch(b, "z", -77.0, 2.2, 95.0, 105.0, y + 5.6, NIGHT_LIGHT, ring=VIOLET)
    bx(b, -78.0, -76.0, y + 11.4, c, 95.0, 105.0, NIGHT)
    arch(b, "x", 63.0, 2.2, -58.0, -50.0, y + 6.4, NIGHT_LIGHT, ring=VIOLET)
    bx(b, -58.0, -50.0, y + 11.04, c, 62.0, 64.0, NIGHT)
    arch(b, "x", -7.0, 2.2, 44.0, 56.0, y + 5.0, NIGHT_LIGHT, ring=VIOLET)
    bx(b, 44.0, 56.0, y + 11.96, c, -8.0, -6.0, NIGHT)
    # the west way: skulls in niches, a thread somebody let out
    for i, z in enumerate((46.0, 60.0, 74.0, 88.0)):
        for facing, at in (("x+", -76.0), ("x-", -62.0)):
            if at > -70 and z < 56.0:
                continue
            board(b, facing, at, z, y + 4.4, 4.0, 4.6, "", NIGHT_DARK, NIGHT_DARK, frame="#6a4ac8", depth=0.2, solid=False)
            skull(b, at + (0.3 if facing == "x+" else -0.3), y + 6.6, z, FACING[facing], 2.0)
        lantern_on(b, -69.0, c, z + 7.0, 1.8, light=SOUL, metal=IRON)
    bx(b, -69.1, -68.9, y + 0.05, y + 0.1, 49.0, 100.0, RED, collide=False)
    bx(b, -80.0, -69.1, y + 0.05, y + 0.1, 99.9, 100.1, RED, collide=False)
    # the north way: the back of the shop; a sign for the stairs
    for i, z in enumerate((-78.0, -62.0, -46.0, -30.0, -16.0)):
        lantern_on(b, 50.0, c, z, 1.8, light=VIOLET, metal=IRON)
    for z in (-70.0, -52.0, -34.0):
        b.box([44.6, (y + c) / 2.0, z], [1.2, c - y, 2.4], NIGHT_LIGHT)
        b.box([55.4, (y + c) / 2.0, z], [1.2, c - y, 2.4], NIGHT_LIGHT)
        b.add("ol_arch", [50.0, c - 2.0, z], [9.6, 4.0, 2.0], NIGHT_LIGHT, collide=False)
    board(b, "z+", -88.0, 50.0, y + 5.0, 8.0, 3.4, "UP: NOT FOR THE DEAD", PAPER, INK, frame=VIOLET)
    flight(b, "x", HALL_DOWN[0], HALL_DOWN[1], HALL_DOWN[2], HALL_DOWN[3], F1, y, NIGHT_LIGHT, fill=y - 2.0, rise=1.5, lights=VIOLET)
    for i in range(4):
        z = -82.2
        b.sphere([10.0 + i * 7.0, F1 - 2.0 - i * 4.8 + 6.0, HALL_DOWN[2] + 0.4], [0.9, 0.9, 0.9], VIOLET, collide=False, material="neon")
    for key, x, z, q in (("mystery_crate", 46.4, -80.6, 0), ("wine_barrel", 54.0, -64.0, 0), ("wine_crate", 46.2, -58.0, 1), ("obol_urn", 53.8, -44.0, 0), ("mystery_crate", 46.4, -40.0, 0), ("lantern", 53.6, -24.0, 0), ("mummy_case", 46.0, -22.0, 1), ("thread_ball", -65.0, 58.0, 0), ("yorick_skull", -74.0, 66.0, 1), ("marble_foot", -73.4, 80.0, 1),
                         ("lantern", -64.0, 82.0, 0), ("column_stump", -64.4, 95.0, 0), ("urn", -74.0, 53.0, 0), ("poppy_pot", -64.0, 104.0, 0)):
        place(b, key, x, z, y, q)


# ================================================== the open cloud between places
def _open_cloud(b: ArenaArea, rng: random.Random) -> None:
    """Everything that is just cloud: its swells, the paths over it, and what
    lives there.  Laid last, round everything that stands on it."""
    solid = [rect(-64.2, 64.2, -92.2, 110.2), HERMES, STREAM, rect(-154.6, -92.0, -37.0, 45.0), rect(-166.0, -151.6, -26.0, 34.0), rect(80.0, 172.0, -44.0, 44.0), rect(80.0, 168.0, -142.0, -56.0), AISLE,
             rect(MX, MX + 84.0, MZ, MZ + 84.0), TERRACE, rect(-88.0, -68.0, -48.0, -24.0), rect(-88.0, -68.0, 18.0, 46.0), rect(-145.0, -111.0, -113.0, -79.0), rect(-172.0, -138.0, -124.0, -68.0), rect(50.0, 56.2, 121.0, 131.0),
             rect(-126.0, -66.0, 47.0, 57.4), rect(80.0, 172.0, 45.0, 59.0), rect(-79.0, -53.0, 112.0, 148.6), rect(-172.0, -96.0, -47.0, -38.0), DEN_STAIR]
    pave(b, rect(-HX, HX, -HZ, HZ), solid, 0.0, CLOUD, "ol_cloud", 24.0)
    _paddock(b, rng)
    _beach(b, rng)
    _poppies(b, rng)
    _yard(b, rng)
    _avenue(b, rng)
    _vents(b, rng)
    # swells of it here and there, soft steps to stand on, and lumps against walls
    for x, z, w, d, h in ((-168.0, 48.0, 9.0, 8.0, 1.3), (-170.6, 12.0, 8.0, 14.0, 1.8), (-171.0, -14.0, 7.0, 10.0, 1.1), (171.6, 92.0, 7.0, 16.0, 1.4), (171.0, 126.0, 8.0, 12.0, 1.9), (56.0, 144.0, 9.0, 8.0, 1.5), (74.0, 143.0, 9.0, 9.0, 1.0),
                          (-70.0, -96.0, 10.0, 6.0, 1.2), (-60.0, -140.0 + 42.0, 7.0, 5.0, 0.9), (172.0, -52.0, 7.0, 6.0, 1.4), (173.0, -100.0, 5.0, 22.0, 1.2), (-94.0, -147.0, 12.0, 5.0, 1.3), (62.0, -96.0, 5.0, 5.0, 1.0)):
        tuft(b, x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0, h)
        tuft(b, x - w * 0.3, x + w * 0.26, z - d * 0.28, z + d * 0.3, h + 1.3, y=h - 0.2)
    for x, z, w, yaw in ((-172.0, 74.0, 15.0, 1.6), (-172.4, 118.0, 14.0, 1.5), (172.6, 72.0, 14.0, 1.6), (172.4, 108.0, 13.0, 1.5), (172.8, 12.0, 6.0, 1.6), (20.0, 148.6, 16.0, 0.0), (-10.0, 148.8, 14.0, 0.0), (60.0, -148.6, 14.0, 0.0), (-64.0, -148.6, 14.0, 0.1)):
        puff(b, x, z, 0.0, w, 5.0, 7.0, CLOUD_HI, 1 + int(abs(x)) % 3, yaw=yaw)


def _paddock(b: ArenaArea, rng: random.Random) -> None:
    """The foals: winged, and not yet to be trusted with height."""
    x0, x1, z0, z1 = -126.0, -66.0, 47.0, 57.4
    slab(b, rect(x0, x1, z0, z1), 0.8, 0.8, STONE)
    slab(b, rect(x0 + 0.4, x1 - 0.4, z0 + 0.4, z1 - 0.4), 1.2, 0.4, GRASS, studs=True, material="grass")
    for z in (z0 + 0.5, z1 - 0.5):
        lo, hi = x0 + 0.4, x1 - 0.4
        for a, d in _between(lo, hi, [(-100.0, -92.0)] if z < 50 else [(-136.0 + 30.0, -98.0)]):
            for h in (1.0, 2.2):
                bx(b, a, d, 1.2 + h, 1.2 + h + 0.4, z - 0.15, z + 0.15, FOAM)
            n = max(1, int((d - a) // 6))
            for i in range(n + 1):
                u = a + (d - a) * i / n
                bx(b, u - 0.3, u + 0.3, 1.2, 4.4, z - 0.3, z + 0.3, FOAM)
    k = Nook(b, -104.0, z0 + 0.4, 1.2, 2)
    k.build([B(0.0, 0.0, 0.0, 0.4, 5.0, 0.4, WOOD_DARK), B(0.0, 4.0, 0.2, 6.4, 3.0, 0.3, PAPER, dec=text("LEARNERS. STAND CLEAR", PAPER, RED, 6.4, 3.0))])
    stamp(b, [B(0.0, 0.0, 0.0, 6.0, 1.8, 2.0, WOOD), B(0.0, 1.8, 0.0, 5.4, 0.1, 1.4, "#8adcf0", m="glass", ghost=True)], -82.0, 54.6, 1.2)
    tuft(b, -78.0, -71.0, 49.0, 53.4, 2.9, y=1.2)
    tuft(b, -76.6, -72.4, 49.8, 52.6, 4.4, y=2.7)
    for key, x, z, q in (("hay_bale", -122.0, 50.4, 0), ("hay_bale", -118.4, 50.0, 1), ("hay_bale", -120.0, 54.4, 0), ("milk_pail", -86.4, 52.4, 0), ("chariot_wheel", -69.4, 55.0, 3), ("wax_wings", -90.0, 49.4, 0), ("sandal_box", -112.6, 54.8, 0)):
        place(b, key, x, z, 1.2, q)


def _beach(b: ArenaArea, rng: random.Random) -> None:
    """A strip of sand the wave brought with it."""
    x0, x1, z0, z1 = 80.0, 172.0, 45.0, 59.0
    for i, (inset, top) in enumerate(((0.0, 0.7), (2.2, 1.4), (4.6, 2.1))):
        r = rect(x0 + inset * 2.0, x1 - inset * 2.0, z0 + inset, z1 - inset)
        inner = rect(x0 + (inset + 2.3) * 2.0, x1 - (inset + 2.3) * 2.0, z0 + inset + 2.3, z1 - inset - 2.3)
        nxt = [(2.2, 1.4), (4.6, 2.1)][i][0] if i < 2 else None
        hole = rect(x0 + nxt * 2.0, x1 - nxt * 2.0, z0 + nxt, z1 - nxt) if nxt else None
        plate(b, carve(r, [hole] if hole else []), top, top, (SAND, "#f6e6b8", SAND)[i], studs=True)
    for i, (x, c) in enumerate(((98.0, "ol_stripe_blue"), (124.0, "ol_stripe_rose"), (150.0, "ol_stripe_gold"))):
        b.cyl([x, 2.1 + 3.6, 52.0], [0.4, 7.2, 0.4], FOAM)
        b.cone([x, 2.1 + 8.2, 52.0], [8.0, 2.4, 8.0], MARBLE, collide=False, decal=c)["dw"] = 1
        bx(b, x + 2.4, x + 5.4, 2.1, 2.2, 49.8, 54.2, (RED, AEGEAN, ROSE)[i], collide=False)
    # a castle, naturally with columns
    for dx in (-2.4, 0.0, 2.4):
        b.cyl([138.0 + dx, 2.1 + 1.2, 52.0], [1.3, 2.4, 1.3], "#e0c480")
    bx(b, 134.4, 141.6, 2.1 + 2.4, 2.1 + 3.0, 50.8, 53.2, "#e0c480")
    b.add("ol_gable", [138.0, 2.1 + 3.8, 52.0], [7.2, 1.6, 2.4], "#e0c480", collide=False)
    for key, x, z, y, q in (("triton_conch", 90.0, 51.0, 2.1 - 0.7, 0), ("coral", 108.0, 53.0, 2.1, 0), ("beach_ball", 114.6, 51.4, 2.1, 0), ("triton_conch", 131.0, 50.8, 2.1, 1), ("sea_krater", 145.0, 53.4, 2.1, 0), ("lifebuoy", 158.0, 52.0, 2.1, 0), ("rubber_duck", 103.0, 51.0, 2.1, 0), ("coral", 163.0, 47.4, 0.7, 0), ("amphora", 86.0, 47.0, 0.7, 0), ("treasure_chest", 118.6, 55.8, 1.4, 0)):
        place(b, key, x, z, y, q)


def _poppies(b: ArenaArea, rng: random.Random) -> None:
    """The south-west corner is Hypnos's as well: poppies, and a hush."""
    x0, x1, z0, z1 = -79.0, -53.0, 112.0, 148.6
    for i, (g, top) in enumerate(((0.0, 1.2), (3.0, 2.4), (6.4, 3.6))):
        r = rect(x0 + g, x1 - g, z0 + g, z1 - g)
        nxt = (3.0, 6.4)[i] if i < 2 else None
        hole = [rect(x0 + nxt, x1 - nxt, z0 + nxt, z1 - nxt)] if nxt else []
        plate(b, carve(r, hole), top, top, GRASS if i % 2 == 0 else GRASS_DARK, studs=True, material="grass")
    for i in range(46):
        x, z = rng.uniform(x0 + 1.4, x1 - 1.4), rng.uniform(z0 + 1.4, z1 - 1.4)
        g = min(x - x0, x1 - x, z - z0, z1 - z)
        if any(abs(g - e) < 0.8 for e in (3.0, 6.4)):
            continue
        y = 1.2 if g < 3.0 else (2.4 if g < 6.4 else 3.6)
        shape(b, "petalcup", x, y, z, 1.5, 1.1, 1.5, (RED, "#e84a3a", "#f07aa8")[i % 3], yaw=i)
    olive(b, -66.0, 130.0, 3.6, 1.1, 41)
    stamp(b, fx.bench(6.0, wood=WOOD_LIGHT, iron=GOLD_DARK), -66.0, 122.4, 3.6)
    for key, x, z, y, q in (("poppy_pot", -61.6, 137.0, 3.6, 0), ("sleepy_sheep", -70.0, 124.6, 3.6, 1), ("sleepy_sheep", -62.0, 126.0, 3.6, 3), ("poppy_pot", -74.0, 118.0, 2.4, 0), ("beehive", -57.4, 144.0, 1.2, 0), ("watering_can", -76.6, 140.0, 1.2, 0), ("hourglass", -69.0, 138.6, 3.6, 0)):
        place(b, key, x, z, y, q)


def _yard(b: ArenaArea, rng: random.Random) -> None:
    """The loading yard east of Goods In: a chariot on blocks, crates to sign for."""
    slab(b, rect(56.2, 79.0, 119.0, 139.0), 0.4, 0.4, MARBLE_BLUE)
    tiled(b, rect(56.2, 79.0, 119.0, 139.0), 0.4, "#c8d4e4", "ol_marble", 10.0)
    for z in (121.0, 137.0):
        frieze(b, "z+", z + 0.0, 58.0, 78.0, 0.42, 0.5, "ol_key_hazard", "#ffc81e", depth=1.6)
    k = Nook(b, 68.0, 129.0, 0.4, 3)
    k.build([B(0.0, 1.6, 0.0, 5.0, 0.6, 5.6, GOLD, m="metal"), B(0.0, 2.2, 2.6, 5.0, 3.0, 0.5, RED, dec="ol_run"), *[B(s * 2.4, 2.2, 0.6, 0.4, 2.2, 4.0, RED) for s in (-1, 1)], B(0.0, 1.5, 6.0, 0.4, 0.4, 7.0, WOOD_DARK), B(0.0, 1.5, 9.4, 4.4, 0.4, 0.4, WOOD_DARK),
             *[M("ol_wheel", s * 2.9, 0.0, -0.4, 3.6, 3.6, 0.5, GOLD, m="metal", turn=1) for s in (-1, 1)], B(0.0, 0.0, 6.8, 1.0, 1.4, 1.0, WOOD_DARK), B(0.0, 0.0, -1.6, 2.0, 1.6, 1.2, WOOD_DARK)])
    k.build([B(0.0, 0.0, 0.0, 0.3, 3.6, 0.3, WOOD_DARK), B(0.0, 3.0, 0.2, 5.6, 2.6, 0.2, PAPER, dec=text("NO TOUTING FOR FARES", PAPER, INK, 5.6, 2.6))], 7.4, -4.0)
    for key, x, z, q in (("mystery_crate", 58.6, 135.6, 0), ("mystery_crate", 61.4, 135.8, 0), ("thunder_crate", 59.6, 121.6, 0), ("box_pallet", 76.4, 122.0, 0), ("chariot_wheel", 76.4, 135.4, 3), ("chariot_wheel", 73.0, 136.4, 0), ("traffic_cone", 57.6, 118.0, 0)):
        place(b, key, x, z, 0.4 if key != "traffic_cone" else 0.0, q)
    lamp(b, 78.0, 129.0, 0.4, 10.0)


def _avenue(b: ArenaArea, rng: random.Random) -> None:
    """Between the salon and the theatre: a walk between cypresses."""
    x0, x1, z0, z1 = -172.0, -96.0, -47.0, -38.0
    slab(b, rect(x0, x1, z0, z1), 0.5, 0.5, MARBLE_2)
    floor_of(b, rect(x0, x1, z0, z1), 0.5, TERRA_LIGHT, "ol_tessera", 9.0, border=AEGEAN, key="ol_key_white", wide=1.2)
    for i in range(6):
        x = -166.0 + i * 13.0
        for z in (z0 + 0.0, z1 - 0.0):
            planter(b, x - 1.8, x + 1.8, z - 1.6, z + 1.6, 0.0, 1.8, key="")
            cypress(b, x, z, 2.1, 12.0 + (i % 2) * 2.0, 2.8)
    for key, x, z, q in (("museum_bench", -146.6, -45.6, 0), ("museum_bench", -120.6, -39.6, 2), ("poet_bust", -133.6, -45.8, 0), ("poet_bust", -107.6, -45.8, 0), ("runners_amphora", -159.6, -39.4, 0), ("black_hydria", -133.6, -39.2, 0), ("laurel_pot", -98.0, -42.0, 0)):
        place(b, key, x, z, 0.5, q)


def _vents(b: ArenaArea, rng: random.Random) -> None:
    """Between the wave and the forge: hot springs, where water met fire."""
    for x, z, w in ((92.0, -50.0, 8.0), (110.0, -51.0, 6.6), (134.0, -50.0, 9.0), (156.0, -51.0, 7.0)):
        b.cyl([x, 0.6, z], [w + 2.4, 1.2, w + 2.4], "#e8b070")
        b.cyl([x, 0.9, z], [w + 0.8, 1.0, w + 0.8], "#f0d060")
        b.cyl([x, 1.45, z], [w - 0.4, 0.12, w - 0.4], "#2ad0c8", collide=False, material="glass")
    for key, x, z, q in (("wet_floor", 101.0, -50.0, 0), ("washtub", 122.0, -50.4, 0), ("sea_krater", 145.0, -50.6, 0), ("rubber_duck", 118.0, -47.0, 0), ("amphora", 166.0, -49.4, 0)):
        place(b, key, x, z, 0.0, q)


# ============================================================ what moves
def _rigs(b: ArenaArea) -> None:
    """Everything the script draws (olympus.js says what each of them is)."""
    # out beyond the cloud, and over the roof
    rig(b, "olympus_atlas", 0.0, -34.0, -324.0)
    rig(b, "olympus_sisyphus", -316.0, 40.0, 84.0, a_p=b.at(-316.0, -7.9, 166.0), c_p=b.at(-316.0, 90.1, 12.0))
    rig(b, "olympus_icarus", 0.0, 0.0, 0.0)
    rig(b, "olympus_chariot", 0.0, 0.0, 0.0)
    rig(b, "olympus_storm", 0.0, 56.0, -38.0, h=27.0, arc_path=[(-7.6, 40.8, -24.0), (7.6, 40.8, -24.0), (-7.6, 40.8, -50.0), (7.6, 40.8, -50.0)])
    rig(b, "olympus_drift", 0.0, 0.0, 0.0, n=9)
    rig(b, "pp_birds", 0.0, 46.0, 60.0, bird="dove", n=7, r=40.0)
    rig(b, "pp_birds", 134.0, 50.0, 4.0, bird="gull", n=4, r=24.0)
    # the Agora
    rig(b, "olympus_fountain", 0.0, 12.1, 78.0, r0=5.3, r1=7.8, drop=6.3)
    rig(b, "olympus_stowaway", 36.0, 22.8, 77.0)
    rig(b, "olympus_sword", -24.0, 17.0, 104.6)
    rig(b, "olympus_narcissus", -24.4, F1, 84.0, yaw=-math.pi / 2.0)
    for x in (-56.0, 56.0):
        b.cyl([x, F1 + 10.0, 103.0], [0.8, 20.0, 0.8], GOLD_DARK, material="metal")
        b.cyl([x, F1 + 0.5, 103.0], [2.6, 1.0, 2.6], MARBLE_2)
        b.sphere([x, F1 + 20.4, 103.0], [1.5, 1.5, 1.5], GOLD, material="metal", collide=False)
        rig(b, "pp_flag", x, F1 + 19.4, 103.0, yaw=0.9, w=9.0, h=5.0, colours=[AEGEAN, "#ffffff", AEGEAN, "#ffffff", AEGEAN, GOLD])
    # the Heap
    rig(b, "olympus_strings", 0.0, 0.0, 0.0, at_path=[(-37.8, 7.0, -8.1), (-37.4, 8.0, -4.7), (-37.8, 7.0, -1.3), (-37.8, 8.0, 1.9), (-132.0, 3.6, -105.0), (-126.0, 5.0, -107.0), (-120.0, 3.6, -88.0), (-132.6, 5.0, -86.0),
                                                      (14.6, -12.6, 33.0), (30.0, -14.0, 33.0), (-20.4, 21.0, -131.0), (21.4, 22.4, -136.0), (-78.0, 4.0, -16.0)])
    rig(b, "olympus_loom", -38.0, F2, -63.0)
    rig(b, "olympus_sheep", 24.9, F2, -49.0)
    rig(b, "olympus_zzz", 0.0, 0.0, 0.0, at_path=[(46.0, F2 + 4.0, -58.0), (46.0, F2 + 4.0, -26.0), (24.0, F2 + 4.0, -65.0), (33.0, F2 + 3.4, -31.0), (-70.0, 6.6, 124.6), (-62.0, 6.6, 126.0)])
    rig(b, "olympus_owls", 0.0, 0.0, 0.0, at_path=[(-44.0, F2 + 8.6, -7.0), (-38.4, F2 + 8.6, -7.0), (-22.0, F2 + 8.6, -7.0), (-16.2, F2 + 8.6, -7.0), (-44.6, F2 + 8.6, 16.0), (-25.6, F2 + 8.6, 16.0)])
    # the theatre
    rig(b, "olympus_crane", -145.6, 31.9, -118.0, yaw=math.pi / 2.0, drop=20.4)
    rig(b, "olympus_players", -146.6, 3.66, -96.0, yaw=math.pi / 2.0)
    # Hermes'
    rig(b, "olympus_belt", 7.2, 4.5, 130.2, long=14.6)
    rig(b, "olympus_sandals", -20.0, 12.4, 130.0, n=4, w=22.0, d=9.0)
    rig(b, "olympus_caduceus", -44.0, 24.0, 113.0)
    # the cellar
    rig(b, "olympus_serving", -30.6, -9.0, -5.42, q_path=[(-24.6, HADES, 20.0), (-26.0, HADES, 13.0), (-29.6, HADES, 7.0), (-35.0, HADES, 3.4), (-40.0, HADES, 1.0)])
    rig(b, "olympus_charon", -13.0, -17.86, 48.0, way_path=[(-13.0, -17.86, 41.0), (-13.0, -17.86, 55.4)])
    rig(b, "olympus_cerberus", -53.6, HADES + 0.3, 38.8, yaw=math.pi / 2.0)
    # the den
    rig(b, "olympus_minotaur", -106.2, 0.6, 86.4, yaw=math.pi / 2.0, seat=2.55)
    # the forge
    rig(b, "olympus_forge", 124.0, FG, -99.0, anvil_p=b.at(110.6, FG, -86.9), anvil=0.0, bellows_p=b.at(154.0, FG, -112.6), bellows=0.0, fire_p=b.at(157.2, FG + 1.0, -99.0), fire=-math.pi / 2.0,
        lava_rect=[143.0, 149.0, -121.0, -77.0], gap=5.8, hoist_p=b.at(109.4, 29.8, -94.0), quench_p=b.at(96.0, FG + 2.3, -111.0), cog_path=[(157.4, 11.0, -84.0), (157.4, 14.0, -79.6)], cogs=-math.pi / 2.0)
    # the wave and what is on it
    rig(b, "olympus_sail", 124.6, DECK + 21.6, 0.0, yaw=-math.pi / 2.0, w=22.0, h=15.0)
    rig(b, "olympus_sea", 107.0, W_F, 0.0, leap_path=[(110.0, 21.0, -30.0), (112.0, 21.0, 30.0), (122.0, 18.0, -31.0), (124.0, 18.0, 31.0)], lip_rect=[94.6, 94.6, -42.0, 42.0], lip=16.0)
    # Pandora's crate, the gardens, the vat, the springs
    rig(b, "olympus_pandora", CRATE[0], AF + 0.16, CRATE[1])
    rig(b, "olympus_peacock", -90.0, 0.0, 8.0, way_path=[(-90.0, 0.0, -20.0), (-90.0, 0.0, -8.0), (-90.0, 0.0, 15.0), (-90.0, 0.0, 34.0)])
    rig(b, "olympus_foals", -96.0, 1.2, 52.2, in_rect=[-125.0, -67.0, 48.2, 56.2], n=3)
    rig(b, "olympus_press", -38.0, F2 + 3.3, -112.0)
    rig(b, "olympus_fountain", 36.0, F2 + 9.0, -112.0, r0=2.6, r1=5.0, drop=7.2, arcs=6, colour="#c0387e")
    rig(b, "olympus_springs", 0.0, 0.0, 0.0, at_path=[(92.0, 1.5, -50.0), (110.0, 1.5, -51.0), (134.0, 1.5, -50.0), (156.0, 1.5, -51.0)])
    # the air, by where you are
    rig(b, "olympus_air", 0.0, 0.0, 0.0, kind_else="petals",
        zones=[[-110.0, 60.0, -20.0, -2.0, -92.0, 110.0, "souls"], [90.0, 158.0, 0.0, 34.0, -132.0, -66.0, "embers"], [14.0, 49.0, F2, F3, -69.0, -13.0, "stars"], [-27.0, 27.0, F3, 70.0, -67.0, -9.0, "rain"],
               [80.0, 125.0, 0.0, 20.0, -44.0, 44.0, "spray"], [-60.0, 60.0, F1, 17.0, -88.0, 36.0, "motes"], [-49.0, 49.0, F2, F3, -69.0, 25.0, "motes"], [81.0, 165.0, 0.0, 24.0, 61.0, 141.0, "motes"],
               [-116.0, -80.0, 0.0, 13.0, 82.0, 118.0, "motes"], [-50.0, 50.0, 0.0, 18.0, 107.0, 146.0, "motes"], [-56.0, 56.0, 0.0, 16.0, -146.0, -100.0, "motes"], [-171.0, -156.0, 0.0, 17.0, -122.0, -70.0, "motes"], [-152.0, -100.0, 0.0, 15.0, -34.0, 42.0, "motes"]])


# =========================================================== Medusa, and who from
# where she steps out of: the crate in the aisle everybody knows about, and
# three more that came in the same delivery (x, floor, z, quarter)
GORGON_CRATES = [(CRATE[0], AF + 0.16, CRATE[1], 3), (56.6, F1, 78.0, 3), (-169.0, 0.56, -42.5, 1), (-52.6, HADES, -2.8, 0)]
# the mirror shields: Perseus's own, the one he tried on at Aphrodite's, and
# one on the slate at the forge
SHIELDS = [(-46.6, F1, 11.9, 3), (-112.0, S_F, -12.0, 1), (96.0, FG, -76.6, 0)]


def _gorgon_crates(b: ArenaArea) -> None:
    for x, y, z, q in GORGON_CRATES[1:]:
        k = Nook(b, x, z, y, q)
        k.build([B(0.0, 0.0, -2.0, 6.0, 7.6, 0.4, WOOD, dec="ol_crate_eye", wrap=True), *[B(s * 2.8, 0.0, 0.0, 0.4, 7.6, 3.6, WOOD_LIGHT, dec="ol_crate_eye", wrap=True) for s in (-1, 1)], B(0.0, 7.6, -0.1, 6.4, 0.5, 4.6, WOOD_DARK),
                 B(0.0, 0.0, 0.0, 5.2, 0.3, 3.6, WOOD_DARK), *[B(sx * 2.9, 0.0, sz * 2.0, 0.6, 7.6, 0.6, WOOD_DARK) for sx in (-1, 1) for sz in (-1, 1)], B(0.0, 1.0, -1.76, 4.6, 6.0, 0.1, GAZE, m="neon", ghost=True),
                 B(0.0, 8.1, 1.2, 5.0, 1.8, 0.3, "#ffc81e", dec="ol_nope", ghost=True)])


def _shield_stands(b: ArenaArea) -> None:
    for x, y, z, q in SHIELDS:
        k = Nook(b, x, z, y, q)
        k.build([C(0.0, 0.0, 0.0, 3.0, 0.5, 3.0, MARBLE), C(0.0, 0.5, 0.0, 2.2, 1.1, 2.2, AEGEAN), C(0.0, 1.6, 0.0, 2.5, 0.2, 2.5, GOLD, m="metal"), B(0.0, 1.8, -0.5, 0.4, 2.8, 0.3, GOLD_DARK, m="metal")])


# ==================================================== where people start and hide
def _marks(b: ArenaArea) -> None:
    spots = Spots(b)

    def start(team: str, level: float, x: float, z: float, yaw: float = math.pi) -> None:
        at = spots.find(level, x, z)
        if at:
            b.team_spawn(team, at[0], at[1] + 0.6, at[2], yaw=yaw)
    for level, x, z, yaw in ((F1, -20.0, 74.0, 0.0), (F1, 6.0, 58.0, math.pi), (F1, 0.0, 10.0, math.pi), (F1, 20.0, -74.0, 0.0), (F1, -50.0, -28.0, 0.0), (F1, 50.0, -46.0, math.pi), (F2, -30.0, 2.0, 0.0), (F2, 36.0, -42.0, 1.6), (F3, 38.0, -4.0, math.pi),
                             (S_F, -112.0, -18.0, 1.6), (0.72, -128.0, -96.0, 1.6), (FG, 110.0, -80.0, 0.0), (W_F, 96.0, -20.0, 1.6), (AF, 99.0, 90.0, 0.0), (0.3, -134.0, 88.0, 0.0), (F2, 0.0, -112.0, 0.0)):
        start("props", level, x, z, yaw)
    for x in (18.0, 26.0, 34.0, 42.0):
        for z in (115.0, 126.0, 135.0):
            if (x, z) != (18.0, 135.0):
                start("hunters", F1, x, z, math.pi)
    b.mark("pen", 30.0, F1 + 0.6, 126.0, r=16.0)
    _rooms(b)
    _stops(b, spots)
    _hides(b, spots)
    if spots.dropped:
        b.extra["dropped_spots"] = [list(d) for d in spots.dropped]


def _rooms(b: ArenaArea) -> None:
    """Every place the rules, the bots and the chat know by name."""
    room(b, "the Trojan horse", rect(31.0, 41.0, 70.0, 92.0), 12.5, 20.0, (36.0, 13.0, 81.0))
    room(b, "the Hall of Labours", rect(-14.0, 14.0, -66.4, 34.4), F1, 14.0, (0.0, F1, 8.0))
    room(b, "the west bays", rect(-34.4, -14.0, -66.4, 34.4), F1, 14.0, (-24.0, F1, -16.0))
    room(b, "the east bays", rect(14.0, 34.4, -66.4, 34.4), F1, 14.0, (24.0, F1, -16.0))
    room(b, "the back corridor", rect(-34.4, 34.4, -86.4, -68.0), F1, 14.0, (-10.0, F1, -74.0))
    room(b, "the west stoa", rect(-60.0, -36.0, -88.0, 36.0), F1, 14.0, (-51.0, F1, -16.0))
    room(b, "the east stoa", rect(36.0, 60.0, -88.0, 36.0), F1, 14.0, (51.0, F1, -16.0))
    room(b, "Athena's reading room", rect(-48.4, -10.8, -12.3, 24.4), F2, 27.0, (-31.0, F2, 8.0))
    room(b, "the Fates' workroom", rect(-48.4, -14.0, -68.4, -13.3), F2, 27.0, (-32.0, F2, -36.0))
    room(b, "Ares's armoury", rect(10.8, 48.4, -12.3, 24.4), F2, 27.0, (30.0, F2, 8.0))
    room(b, "the bedding department", rect(14.0, 48.4, -68.4, -13.3), F2, 27.0, (36.0, F2, -40.0))
    room(b, "the north gallery", rect(-14.0, 14.0, -68.4, -60.0), F2, 27.0, (0.0, F2, -63.0))
    room(b, "Zeus's bolt rack", rect(-26.0, 26.0, -66.0, -10.0), F3 + 0.8, 52.0, (0.0, F3 + 2.0, -26.0))
    room(b, "the summit", rect(-51.0, 51.0, -77.4, 27.0), F3 - 2.0, 48.0, (36.0, F3, -4.0))
    room(b, "the porch", PORCH, F2 - 2.0, 30.0, (0.0, F2, 42.0))
    room(b, "the terrace walk", HEAP, F2 - 1.0, 30.0, (55.0, F2, -20.0))
    room(b, "the Agora", AGORA, F1 - 1.0, 12.0, (0.0, F1, 62.0))
    room(b, "the sun deck", rect(-157.0, -92.0, -34.0, 50.0), F2 - 1.0, 28.0, (-116.0, F2, -18.0))
    room(b, "Aphrodite's salon", rect(-160.0, -92.0, -34.0, 42.0), S_F - 0.6, 12.0, (-112.0, S_F, 0.0))
    room(b, "the Argo", rect(98.0, 152.0, -7.0, 13.0), DECK - 1.0, 40.0, (122.0, DECK, 0.0))
    room(b, "the Wet Room", rect(80.0, 122.0, -44.0, 44.0), 0.0, 16.0, (97.0, W_F, 0.0))
    room(b, "the wave's back", rect(94.0, 172.0, -44.0, 44.0), 1.0, 30.0, (146.0, 12.0, -24.0))
    room(b, "the Muses' box", rect(-90.0, -78.0, -70.0, -46.0), F2 - 1.0, 28.0, (-84.0, F2, -54.0))
    room(b, "backstage", rect(-171.0, -156.0, -122.0, -70.0), 0.5, 15.0, (-163.0, 3.6, -96.0))
    room(b, "the Muses' stage", rect(-176.0, -138.0, -130.0, -62.0), 0.5, 26.0, (-149.0, 3.6, -96.0))
    room(b, "the theatre seats", MUSES, 0.0, 20.0, (-128.0, 0.72, -96.0))
    room(b, "the forge's gantry", FORGE_IN, 17.0, 28.0, (124.0, 18.0, -70.0))
    room(b, "the forge", FORGE_IN, 0.0, 14.0, (110.0, FG, -90.0))
    room(b, "Pandora's office", rect(86.0, 164.4, 61.6, 132.0), 11.0, 21.0, (158.0, 11.6, 102.0))
    room(b, "Pandora's Aisle", AISLE_IN, 0.0, 10.0, (111.0, AF, 102.0))
    room(b, "the Minotaur's den", rect(-115.0, -81.0, 83.0, 117.0), 0.0, 12.0, (-98.0, 0.6, 90.0))
    room(b, "the Labyrinth", MAZE, 0.0, 9.0, (-134.0, 0.3, 88.0))
    room(b, "Ariadne's walk", rect(-164.0, -135.0, 50.0, 150.0), 1.0, 26.0, (-160.0, 14.0, 110.0))
    room(b, "goods in", rect(12.8, 48.4, 108.0, 144.4), F1, 16.0, (30.0, F1, 126.0))
    room(b, "Hermes' shoes", rect(-48.4, 11.2, 108.0, 144.4), 0.6, 16.0, (-16.0, 1.0, 130.0))
    room(b, "Dionysus's terrace", TERRACE, F2 - 1.0, 30.0, (0.0, F2, -116.0))
    room(b, "the wine cellar", TERRACE, 0.0, 14.0, (0.0, 0.4, -118.0))
    room(b, "Persephone's garden", rect(4.0, 44.0, -6.0, 21.0), HADES, -4.0, (24.0, HADES, 20.0))
    room(b, "the throne of Hades", rect(-4.0, 56.0, 21.0, 62.0), HADES, -4.0, (34.0, HADES, 30.0))
    room(b, "the waiting room for eternity", rect(-58.0, -22.0, -6.0, 62.0), HADES, -4.0, (-32.0, HADES, 26.0))
    room(b, "the thread tunnel", rect(-82.0, -58.0, 40.0, 106.0), HADES, -4.0, (-69.0, HADES, 80.0))
    room(b, "the back tunnel", rect(34.0, 56.0, -88.0, -6.0), HADES, -4.0, (50.0, HADES, -50.0))
    room(b, "the avenue", rect(-172.0, -92.0, -48.0, -37.0), 0.0, 10.0, (-128.0, 0.5, -42.5))
    room(b, "the foals' paddock", rect(-126.0, -66.0, 46.0, 58.0), 0.0, 12.0, (-96.0, 1.2, 52.0))
    room(b, "the olive terraces", rect(-92.0, -62.0, -50.0, 46.0), 0.0, 14.0, (-78.0, 0.0, 12.0))
    room(b, "the poppies", rect(-80.0, -52.0, 110.0, 150.0), 0.0, 12.0, (-66.0, 3.6, 134.0))
    room(b, "the beach", rect(78.0, 174.0, 44.0, 60.0), 0.0, 12.0, (110.0, 2.1, 52.0))
    room(b, "the hot springs", rect(78.0, 174.0, -56.0, -44.0), 0.0, 12.0, (101.0, 0.0, -47.0))
    room(b, "the nectar stream", rect(62.0, 80.0, -130.0, 118.0), 0.0, 12.0, (76.6, 0.0, 14.0))
    room(b, "the loading yard", rect(50.0, 80.0, 118.0, 150.0), 0.0, 12.0, (64.0, 0.4, 126.0))


def _stops(b: ArenaArea, spots: Spots) -> None:
    for level, x, z, name in ((F1, 18.0, 66.0, "the Agora"), (F1, -18.0, 88.0, "the reception desk"), (13.0, 36.0, 81.0, "the Trojan horse"), (F1, 0.0, 14.0, "the Hall of Labours"), (F1, -24.0, -30.0, "the west bays"), (F1, 24.0, -2.0, "the east bays"),
                              (F1, 24.0, -74.0, "the back corridor"), (F1, -51.0, -20.0, "the west stoa"), (F1, 51.0, -20.0, "the east stoa"), (F2, -30.0, 4.0, "Athena's reading room"), (F2, -32.0, -34.0, "the Fates' workroom"), (F2, 32.0, 10.0, "Ares's armoury"),
                              (F2, 34.0, -42.0, "the bedding department"), (F2, 55.0, -40.0, "the terrace walk"), (F3 + 2.0, 0.0, -28.0, "Zeus's bolt rack"), (F3, 40.0, -4.0, "the summit"), (S_F, -110.0, -14.0, "Aphrodite's salon"), (S_F, -140.0, 26.0, "the salon's mirrors"), (F2, -118.0, -20.0, "the sun deck"),
                              (W_F, 97.0, 6.0, "the Wet Room"), (DECK, 122.0, 0.0, "the Argo"), (3.6, -149.0, -96.0, "the Muses' stage"), (3.6, -163.0, -106.0, "backstage"), (0.72, -122.0, -94.0, "the theatre seats"), (F2, -84.0, -54.0, "the Muses' box"), (FG, 110.0, -86.0, "the forge"),
                              (18.0, 124.0, -70.0, "the forge's gantry"), (AF, 111.0, 84.0, "Pandora's Aisle"), (AF, 135.0, 120.0, "the far racks"), (11.6, 158.0, 100.0, "Pandora's office"), (0.3, -134.0, 76.0, "the Labyrinth"), (0.3, -146.0, 124.0, "the far side of the Labyrinth"), (0.6, -98.0, 88.0, "the Minotaur's den"),
                              (1.0, -16.0, 131.0, "Hermes' shoes"), (F2, 0.0, -116.0, "Dionysus's terrace"), (0.4, 0.0, -118.0, "the wine cellar"), (HADES, -34.0, 20.0, "the waiting room for eternity"), (HADES, 30.0, 39.0, "the throne of Hades"), (HADES, 24.0, 20.0, "Persephone's garden"), (HADES, 50.0, -52.0, "the back tunnel"),
                              (1.2, -94.0, 52.0, "the foals' paddock"), (2.1, 110.0, 53.0, "the beach"), (0.4, 64.0, 126.0, "the loading yard"), (0.5, -128.0, -42.0, "the avenue")):
        spots.mark("search", level, x, z, name=name)
        b.landmark(x, z, name)


def _hides(b: ArenaArea, spots: Spots) -> None:
    """Where the bots go to be a thing: beside things, all over."""
    seats = lambda x, z: b.surface(x, z, 14.0)
    for level, x, z in ((F1, -17.4, 64.0), (F1, 18.0, 97.0), (F1, 26.0, 98.0), (F1, -50.0, 62.6), (F1, 52.6, 73.0), (F1, 47.0, 84.0), (F1, -18.0, 91.0), (F1, 50.0, 64.0), (F1, 50.0, 100.0), (F1, 8.6, 99.0),
                        (13.0, 36.0, 75.6), (F1, 9.6, -18.0), (F1, -9.6, -19.4), (F1, 8.0, -62.6), (F1, -24.0, 27.0), (F1, -24.0, 12.0), (F1, 24.0, -3.0), (F1, 24.0, -29.0), (F1, -24.0, -44.0), (F1, 24.0, -58.0), (F1, -24.0, -58.0), (F1, 24.0, 27.0),
                        (F1, -14.0, -74.0), (F1, 28.0, -73.0), (F1, 50.0, -58.0), (F1, -50.0, -58.0), (F1, 50.0, -30.0), (F1, -50.0, -40.0), (F1, -50.0, 2.0), (F1, 50.0, 4.0), (F1, 50.0, 26.0), (F1, -50.0, 26.0),
                        (F2, -30.0, -1.0), (F2, -44.0, 9.0), (F2, -20.0, 10.0), (F2, -29.0, -47.0), (F2, -42.0, -26.0), (F2, -22.0, -20.0), (F2, -27.0, -61.0), (F2, 21.0, 17.0), (F2, 41.0, 13.0), (F2, 22.0, -8.6), (F2, 20.0, -42.0), (F2, 36.0, -36.0), (F2, 38.0, -50.0), (F2, 32.0, -63.0), (F2, 22.0, -26.0),
                        (F3, 38.0, -32.0), (F3, -38.0, -32.0), (F3, 42.0, 8.0), (F3 + 2.0, 8.4, -42.0), (F3 + 2.0, -8.4, -31.0),
                        (S_F, -140.0, 31.0), (S_F, -126.0, -25.0), (S_F, -110.0, -20.0), (S_F, -108.0, 33.0), (S_F, -144.0, -12.0), (S_F, -128.0, 20.0), (F2, -132.0, -24.0), (F2, -116.0, 28.0), (F2, -98.0, 8.0),
                        (3.6, -149.0, -114.0), (3.6, -149.0, -79.0), (3.6, -163.6, -108.0), (3.6, -163.6, -91.0), (0.72, -122.0, -102.0), (0.72, -130.0, -89.0), (seats(-106.0, -74.0), -103.0, -76.0), (seats(-102.0, -118.0), -102.0, -114.0), (F2, -84.0, -57.0),
                        (FG, 105.0, -82.0), (FG, 106.0, -124.6 + 6.0), (FG, 136.0, -79.0), (FG, 153.6, -82.0), (FG, 136.0, -116.0), (18.0, 106.0, -69.6), (18.0, 143.0, -70.0), (18.0, 154.0, -100.0), (18.0, 142.0, -127.6),
                        (W_F, 89.0, -27.0), (W_F, 88.0, 20.0), (W_F, 103.0, 28.0), (W_F, 102.0, -12.0), (DECK, 109.0, 0.0), (DECK, 132.0, 0.0), (DECK, 146.0, 0.6),
                        (AF, 99.0, 72.0), (AF, 111.0, 90.0), (AF, 123.0, 76.0), (AF, 135.0, 90.0), (AF, 99.0, 120.0), (AF, 117.0, 137.0 - 0.6), (AF, 135.0, 126.0), (AF, 146.6, 76.0), (AF, 156.0, 92.0), (AF, 157.0, 126.0), (11.6, 157.0, 82.0), (11.6, 158.0, 121.0), (11.6, 156.0, 103.0),
                        (0.3, -158.0, 66.0), (0.3, -110.0, 66.0), (0.3, -86.0, 66.0), (0.3, -146.0, 88.0), (0.3, -122.0, 88.0), (0.3, -158.0, 100.0), (0.3, -134.0, 100.0), (0.3, -146.0, 112.0), (0.3, -122.0, 124.0), (0.3, -98.0, 124.0), (0.3, -134.0, 136.0), (0.3, -98.0, 136.0),
                        (0.6, -100.0, 90.0), (0.6, -86.0, 110.4), (14.0, -160.4, 96.0), (F1, -38.0, 114.4), (F1, -20.0, 113.0), (1.0, -36.0, 139.0), (1.0, -16.0, 124.8 + 1.0), (1.0, 1.4, 139.0), (1.0, -2.0, 126.0),
                        (F2, -46.0, -106.0), (F2, 45.0, -106.0), (F2, -25.0, -108.0), (F2, 24.6, -126.0), (F2, -22.0, -127.0), (F2, 44.0, -120.0), (0.4, -45.0, -126.0), (0.4, 44.0, -125.0), (0.4, -13.0, -108.0), (0.4, 13.0, -108.0), (0.4, 36.0, -109.0), (0.4, -38.0, -108.4),
                        (HADES, -46.0, 18.4), (HADES, -30.0, 34.0), (HADES, -52.0, 6.0), (HADES, -32.0, 55.0), (HADES, -48.0, 57.0), (HADES, 12.0, 37.0), (HADES, 32.0, 37.0), (HADES, 46.0, 50.0), (HADES, 16.0, 51.0), (HADES, 24.0, 2.4), (HADES, 36.0, 12.0), (HADES, 50.0, -24.0), (HADES, 50.0, -42.0), (HADES, 50.0, -66.0), (HADES, -69.0, 62.0), (HADES, -69.0, 84.0),
                        (1.2, -118.0, 53.0), (1.2, -88.0, 50.0), (2.1, 104.0, 53.4), (2.1, 134.0, 54.6), (3.6, -66.0, 134.0), (0.4, 62.0, 132.0), (0.0, 104.0, -48.0), (0.0, 77.0, -92.0), (0.0, 77.0, 78.0), (0.5, -130.0, -42.6), (0.0, -79.0, -11.0)):
        spots.mark("hide", level, x, z)


def _cameras(b: ArenaArea) -> None:
    b.camera(30.0, 34.0, 118.0, 0.0, 17.0, 20.0)
    b.camera(-64.0, 46.0, 70.0, -130.0, 2.0, -40.0)
    b.camera(64.0, 44.0, 52.0, 130.0, 12.0, -20.0)
    b.camera(0.0, 12.0, 31.0, 0.0, 9.0, -40.0)
    b.camera(-52.0, -9.0, 8.0, 20.0, -12.0, 36.0)
    b.camera(150.0, 26.0, -72.0, 112.0, 10.0, -104.0)


def build(b: ArenaArea) -> None:
    rng = random.Random(776)
    _deck(b)
    _podium(b)
    _bank(b, rng)
    _beyond(b, rng)
    _heap(b)
    _floors(b)
    _labours(b)
    _units(b)
    _hoard(b)
    _athena(b)
    _fates(b)
    _ares(b)
    _hypnos(b)
    _galleries(b)
    _temple(b)
    _summit(b)
    _agora(b, rng)
    _salon(b)
    _wave(b)
    _wet_room(b)
    _argo(b)
    _muses(b)
    _forge(b, rng)
    _aisle(b, rng)
    _maze(b, rng)
    _hermes(b, rng)
    _dionysus(b, rng)
    _cellar(b, rng)
    _west_garden(b, rng)
    _nectar(b, rng)
    _bridges(b)
    _open_cloud(b, rng)
    _gorgon_crates(b)
    _shield_stands(b)
    _marks(b)
    _cameras(b)
    _rigs(b)
    b.extra.update({"accent": GOLD, "twist": "gaze", "pen_key": "pen", "round_seconds": 265.0,
                    "gaze": {"crates": [b.at(x, y, z) + [q] for x, y, z, q in GORGON_CRATES],
                             "shields": [b.at(x, y, z) + [q] for x, y, z, q in SHIELDS]}})
    cat.finish(b, "column_stump")
