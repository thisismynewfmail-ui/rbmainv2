"""What Jetway Terminal is full of: the things a hider can be there (the
kinds it brings to the catalogue), and its fixed furniture.

The kinds are the luggage you always wanted to be, and everything else an
airport leaves standing about.  The security sweep only cares about one
thing: whether a disguise is ``metal`` (see app/game/worlds/area_rules/
prop_panic/airport.py), so every one says so, and every room of the place
has some of each.

Furniture is drawn like the shared pieces in furniture.py: standing on the
floor at the origin, front to +z, for ``catalogue.stamp``.
"""
from __future__ import annotations

from typing import List

from ..kit import sign_decal
from . import catalogue as cat
from .catalogue import B, C, K, M, R, S, Part

WHITE, SHADE, CREAM = "#f6f3ef", "#dcd6e2", "#f8e8cc"
ORANGE, ORANGE_DARK, TURQ, TURQ_DARK = "#f2722a", "#c8501a", "#1eb4ae", "#12827e"
VIOLET, VIOLET_DARK, YELLOW, PINK = "#6a44a8", "#3a2668", "#ffc83a", "#ff7ab0"
WALNUT, WALNUT_DARK, TAN = "#7a4a2c", "#56331e", "#c89a62"
CHROME, STEEL, DARK, BLACK = "#cfd4dc", "#8c94a2", "#2c2e3a", "#1c1e26"
RED, GOLD, LAMP, GREEN = "#e0342a", "#e0b040", "#fff0c8", "#3a9a4a"
RUBBER = "#24262e"

thing = cat.thing

cat.extend("airport", {
    # ------------------------------------------------------------ luggage
    "case": thing("Orange suitcase", (2.2, 2.8, 1.0), 45, [
        B(-0.7, 0.0, 0.0, 0.36, 0.2, 0.8, BLACK), B(0.7, 0.0, 0.0, 0.36, 0.2, 0.8, BLACK),
        R(0.0, 0.2, 0.0, 2.2, 2.1, 0.88, ORANGE),
        B(-0.62, 0.18, 0.0, 0.24, 2.14, 0.94, WALNUT), B(0.62, 0.18, 0.0, 0.24, 2.14, 0.94, WALNUT),
        B(-0.62, 1.3, 0.47, 0.36, 0.3, 0.05, GOLD), B(0.62, 1.3, 0.47, 0.36, 0.3, 0.05, GOLD),
        B(-0.4, 2.3, 0.0, 0.14, 0.3, 0.2, BLACK), B(0.4, 2.3, 0.0, 0.14, 0.3, 0.2, BLACK),
        B(0.0, 2.6, 0.0, 0.94, 0.18, 0.26, BLACK),
        B(0.0, 0.7, 0.45, 0.8, 0.8, 0.04, WHITE, dec="airport_sticker"),
    ], tags=["luggage"]),
    "trunk": thing("Well-travelled trunk", (3.0, 2.0, 1.8), 75, [
        B(0.0, 0.0, 0.0, 2.9, 1.5, 1.7, WALNUT, dec="airport_case"),
        B(0.0, 1.5, 0.0, 2.9, 0.42, 1.7, "#8a5834"),
        B(-0.95, 0.0, 0.0, 0.26, 1.96, 1.78, TAN), B(0.95, 0.0, 0.0, 0.26, 1.96, 1.78, TAN),
        B(0.0, 1.18, 0.86, 0.5, 0.56, 0.08, GOLD),
        B(-1.32, 0.0, 0.0, 0.34, 0.34, 1.8, GOLD), B(1.32, 0.0, 0.0, 0.34, 0.34, 1.8, GOLD),
        B(-0.4, 0.4, 0.86, 0.66, 0.66, 0.04, WHITE, dec="airport_sticker"),
    ], speed=0.92, tags=["luggage"]),
    "cabin": thing("Wheelie case", (1.6, 3.5, 1.2), 45, [
        C(-0.55, 0.0, 0.3, 0.36, 0.36, 0.36, RUBBER), C(0.55, 0.0, 0.3, 0.36, 0.36, 0.36, RUBBER),
        R(0.0, 0.24, 0.0, 1.6, 2.2, 1.04, TURQ),
        B(-0.4, 0.3, 0.0, 0.12, 2.06, 1.1, TURQ_DARK), B(0.0, 0.3, 0.0, 0.12, 2.06, 1.1, TURQ_DARK),
        B(0.4, 0.3, 0.0, 0.12, 2.06, 1.1, TURQ_DARK),
        B(-0.45, 2.4, -0.2, 0.1, 0.96, 0.1, CHROME), B(0.45, 2.4, -0.2, 0.1, 0.96, 0.1, CHROME),
        B(0.0, 3.32, -0.2, 1.04, 0.18, 0.24, BLACK),
        B(0.62, 1.6, 0.54, 0.26, 0.5, 0.05, YELLOW),
    ], speed=1.05, tags=["luggage"]),
    "vanity": thing("Vanity case", (1.6, 1.6, 1.2), 25, [
        R(0.0, 0.0, 0.0, 1.6, 0.8, 1.16, PINK), R(0.0, 0.78, 0.0, 1.6, 0.4, 1.16, "#ffa0c8"),
        B(0.0, 0.74, 0.0, 1.62 - 0.04, 0.08, 1.2, WHITE), B(0.0, 0.7, 0.57, 0.3, 0.26, 0.06, GOLD),
        B(-0.34, 1.16, 0.0, 0.1, 0.24, 0.16, WHITE), B(0.34, 1.16, 0.0, 0.1, 0.24, 0.16, WHITE),
        B(0.0, 1.4, 0.0, 0.78, 0.16, 0.2, WHITE),
    ], speed=1.12, tags=["luggage", "small"]),
    "duffel": thing("Duffel bag", (2.9, 1.7, 1.5), 45, [
        R(0.0, 0.0, 0.0, 2.8, 1.36, 1.44, "#3a5ab0"),
        B(-1.36, 0.2, 0.0, 0.12, 0.96, 1.1, "#2a3f86"), B(1.36, 0.2, 0.0, 0.12, 0.96, 1.1, "#2a3f86"),
        B(-0.6, 0.0, 0.0, 0.2, 1.4, 1.5, WHITE), B(0.6, 0.0, 0.0, 0.2, 1.4, 1.5, WHITE),
        B(0.0, 1.32, 0.0, 2.0, 0.06, 0.1, GOLD), B(0.0, 1.52, 0.0, 1.4, 0.16, 0.24, WHITE),
    ], speed=1.05, tags=["luggage", "small"]),
    "golf_bag": thing("Golf bag", (1.6, 4.8, 1.6), 60, [
        C(0.0, 0.0, 0.0, 1.3, 0.3, 1.3, BLACK), C(0.0, 0.3, 0.0, 1.2, 2.9, 1.2, "#2a7a4a"),
        C(0.0, 1.5, 0.0, 1.26, 0.24, 1.26, WHITE), C(0.0, 3.1, 0.0, 1.36, 0.3, 1.36, BLACK),
        B(0.0, 0.6, 0.62, 0.8, 1.2, 0.3, "#1e5a36"),
        B(-0.3, 3.3, 0.1, 0.1, 1.1, 0.1, CHROME, m="metal"), B(0.25, 3.3, 0.25, 0.1, 0.9, 0.1, CHROME, m="metal"),
        B(0.3, 3.3, -0.3, 0.1, 1.2, 0.1, CHROME, m="metal"), B(-0.2, 3.3, -0.3, 0.1, 0.8, 0.1, CHROME, m="metal"),
        B(-0.36, 4.3, 0.1, 0.44, 0.34, 0.24, CHROME, m="metal"), B(0.31, 4.1, 0.25, 0.44, 0.34, 0.24, CHROME, m="metal"),
        R(0.36, 4.3, -0.3, 0.6, 0.48, 0.44, RED), R(-0.26, 3.94, -0.36, 0.56, 0.44, 0.4, YELLOW),
    ], tags=["luggage", "tall", "metal"]),
    "cello": thing("Cello case", (2.3, 5.8, 1.3), 80, [
        R(0.0, 0.1, 0.0, 2.3, 2.3, 1.24, BLACK), R(0.0, 2.0, 0.0, 1.6, 1.1, 1.14, BLACK),
        R(0.0, 2.7, 0.0, 1.96, 1.2, 1.2, BLACK), R(0.0, 3.7, 0.0, 0.8, 2.0, 0.86, BLACK),
        B(-0.4, 0.0, 0.0, 0.3, 0.16, 0.7, STEEL), B(0.4, 0.0, 0.0, 0.3, 0.16, 0.7, STEEL),
        B(0.0, 1.7, 0.6, 0.24, 1.0, 0.1, STEEL), B(0.98, 2.6, 0.0, 0.1, 0.3, 0.8, GOLD),
        B(-0.4, 0.8, 0.61, 0.9, 0.9, 0.05, WHITE, dec="airport_sticker"),
        B(0.3, 3.0, 0.59, 0.7, 0.4, 0.05, YELLOW, dec=sign_decal("FRAGILE", YELLOW, BLACK, 1.75)),
    ], speed=0.92, tags=["luggage", "tall"]),
    "surfboard": thing("Surfboard", (1.7, 6.3, 0.8), 70, [
        R(0.0, 0.0, 0.0, 1.2, 1.4, 0.5, YELLOW), R(0.0, 0.9, 0.0, 1.66, 3.8, 0.56, YELLOW),
        R(0.0, 4.2, 0.0, 1.3, 1.5, 0.5, YELLOW), R(0.0, 5.4, 0.0, 0.7, 0.9, 0.4, YELLOW),
        B(0.0, 0.5, 0.27, 0.2, 5.4, 0.04, WHITE), B(0.0, 2.0, 0.28, 1.6, 0.5, 0.04, ORANGE),
        B(0.0, 2.7, 0.28, 1.6, 0.3, 0.04, TURQ), B(0.0, 0.5, -0.32, 0.12, 0.8, 0.14, BLACK),
    ], speed=0.95, tags=["luggage", "tall"]),
    "cat_carrier": thing("Cat carrier", (2.0, 1.9, 1.6), 40, [
        R(0.0, 0.0, 0.0, 2.0, 0.8, 1.5, "#b8a8d8"), R(0.0, 0.76, 0.0, 1.9, 0.8, 1.42, "#e0d8f0"),
        B(0.0, 0.2, 0.72, 1.3, 1.1, 0.1, BLACK),
        B(-0.45, 0.2, 0.77, 0.08, 1.1, 0.06, CHROME), B(-0.15, 0.2, 0.77, 0.08, 1.1, 0.06, CHROME),
        B(0.15, 0.2, 0.77, 0.08, 1.1, 0.06, CHROME), B(0.45, 0.2, 0.77, 0.08, 1.1, 0.06, CHROME),
        B(-0.3, 0.7, 0.75, 0.18, 0.12, 0.08, "#c8ff5a", m="neon"), B(0.3, 0.7, 0.75, 0.18, 0.12, 0.08, "#c8ff5a", m="neon"),
        B(0.0, 1.7, 0.0, 0.9, 0.16, 0.3, VIOLET), B(-0.36, 1.5, 0.0, 0.12, 0.24, 0.24, VIOLET),
        B(0.36, 1.5, 0.0, 0.12, 0.24, 0.24, VIOLET),
    ], tags=["luggage", "small"]),
    "flight_case": thing("Flight case", (2.9, 2.7, 1.9), 80, [
        C(-1.1, 0.0, 0.6, 0.4, 0.36, 0.4, RUBBER), C(1.1, 0.0, 0.6, 0.4, 0.36, 0.4, RUBBER),
        C(-1.1, 0.0, -0.6, 0.4, 0.36, 0.4, RUBBER), C(1.1, 0.0, -0.6, 0.4, 0.36, 0.4, RUBBER),
        B(0.0, 0.36, 0.0, 2.8, 2.26, 1.8, "#3a3c48", m="metal"),
        B(0.0, 0.34, 0.0, 2.9, 0.16, 1.9, CHROME, m="metal"), B(0.0, 2.54, 0.0, 2.9, 0.16, 1.9, CHROME, m="metal"),
        B(0.0, 1.66, 0.0, 2.86, 0.12, 1.86, CHROME, m="metal"),
        B(-1.38, 0.4, 0.0, 0.14, 2.2, 1.88, CHROME, m="metal"), B(1.38, 0.4, 0.0, 0.14, 2.2, 1.88, CHROME, m="metal"),
        B(0.0, 1.0, 0.92, 1.5, 0.5, 0.04, WHITE, dec=sign_decal("TUBA. MIND IT", WHITE, BLACK, 3.0)),
        B(-0.7, 1.9, 0.92, 0.36, 0.4, 0.05, GOLD, m="metal"), B(0.7, 1.9, 0.92, 0.36, 0.4, 0.05, GOLD, m="metal"),
    ], speed=0.95, tags=["luggage", "metal"]),
    "emu_crate": thing("Crate marked EMU", (3.2, 4.8, 2.8), 100, [
        B(0.0, 0.0, 0.0, 3.0, 0.3, 2.7, WALNUT), B(0.0, 0.3, 0.0, 2.8, 4.2, 2.5, "#3a2a1c"),
        B(-1.15, 0.3, 0.0, 0.8, 4.2, 2.62, TAN, dec="planks"), B(1.15, 0.3, 0.0, 0.8, 4.2, 2.62, TAN, dec="planks"),
        B(0.0, 0.3, 0.0, 1.5, 2.6, 2.62, TAN, dec="planks"),
        B(0.0, 4.5, 0.0, 3.1, 0.3, 2.76, WALNUT),
        B(-1.45, 0.2, 0.0, 0.26, 4.4, 2.8, WALNUT), B(1.45, 0.2, 0.0, 0.26, 4.4, 2.8, WALNUT),
        B(0.0, 1.2, 1.32, 1.9, 1.0, 0.05, "#e8d8a8", dec=sign_decal("LIVE EMU (EMPTY)", "#e8d8a8", BLACK, 1.9)),
        B(-0.24, 3.6, 1.22, 0.2, 0.2, 0.08, "#ffe07a", m="neon"), B(0.24, 3.6, 1.22, 0.2, 0.2, 0.08, "#ffe07a", m="neon"),
    ], speed=0.86, tags=["luggage", "tall"]),
    "mail_sack": thing("Air mail sack", (1.9, 2.6, 1.7), 50, [
        R(0.0, 0.0, 0.0, 1.9, 1.7, 1.66, "#d8d0b8"), R(0.0, 1.3, 0.0, 1.5, 0.7, 1.3, "#d8d0b8"),
        C(0.0, 1.9, 0.0, 0.8, 0.26, 0.8, "#8a7a5a"), R(0.0, 2.1, 0.0, 1.1, 0.5, 1.0, "#d8d0b8"),
        B(0.0, 0.5, 0.82, 1.2, 0.8, 0.05, WHITE, dec="airport_airmail"),
    ], tags=["luggage"]),
    "tray": thing("Security tray", (2.6, 1.1, 1.8), 25, [
        B(0.0, 0.0, 0.0, 2.6, 0.12, 1.8, STEEL), B(-1.24, 0.1, 0.0, 0.12, 0.34, 1.8, STEEL),
        B(1.24, 0.1, 0.0, 0.12, 0.34, 1.8, STEEL), B(0.0, 0.1, 0.84, 2.4, 0.34, 0.12, STEEL),
        B(0.0, 0.1, -0.84, 2.4, 0.34, 0.12, STEEL),
        R(-0.7, 0.12, 0.2, 0.44, 0.34, 1.0, WALNUT), R(-0.2, 0.12, 0.1, 0.44, 0.34, 1.0, WALNUT),
        R(-0.7, 0.4, -0.1, 0.4, 0.6, 0.4, WALNUT), R(-0.2, 0.4, -0.2, 0.4, 0.6, 0.4, WALNUT),
        R(0.6, 0.12, -0.3, 0.9, 0.4, 0.6, TURQ), B(0.6, 0.12, 0.4, 0.8, 0.16, 0.24, RED),
    ], speed=1.1, tags=["small", "table"]),
    # ---------------------------------------------------- the terminal's own
    "bag_trolley": thing("Luggage trolley", (2.4, 3.7, 3.4), 80, [
        B(0.0, 0.5, 0.1, 2.2, 0.16, 2.9, CHROME, m="metal"), B(-1.05, 0.5, 0.0, 0.14, 0.4, 3.1, CHROME, m="metal"),
        B(1.05, 0.5, 0.0, 0.14, 0.4, 3.1, CHROME, m="metal"),
        C(-0.8, 0.0, 1.3, 0.3, 0.52, 0.5, RUBBER), C(0.8, 0.0, 1.3, 0.3, 0.52, 0.5, RUBBER),
        C(-0.8, 0.0, -1.2, 0.3, 0.52, 0.5, RUBBER), C(0.8, 0.0, -1.2, 0.3, 0.52, 0.5, RUBBER),
        B(-1.0, 0.6, -1.4, 0.14, 2.7, 0.14, CHROME, m="metal"), B(1.0, 0.6, -1.4, 0.14, 2.7, 0.14, CHROME, m="metal"),
        B(0.0, 1.4, -1.4, 1.9, 0.12, 0.12, CHROME, m="metal"), B(0.0, 2.1, -1.4, 1.9, 0.12, 0.12, CHROME, m="metal"),
        B(0.0, 3.2, -1.44, 2.3, 0.3, 0.3, ORANGE), B(0.0, 2.4, -1.4, 1.7, 0.7, 0.1, TURQ, dec="airport_wings"),
    ], tags=["metal"]),
    "belt_post": thing("Queue barrier", (3.4, 3.5, 1.0), 45, [
        C(-1.2, 0.0, 0.0, 1.0, 0.2, 1.0, STEEL, m="metal"), C(1.2, 0.0, 0.0, 1.0, 0.2, 1.0, STEEL, m="metal"),
        C(-1.2, 0.2, 0.0, 0.32, 3.0, 0.32, CHROME, m="metal"), C(1.2, 0.2, 0.0, 0.32, 3.0, 0.32, CHROME, m="metal"),
        C(-1.2, 3.1, 0.0, 0.5, 0.4, 0.5, STEEL, m="metal"), C(1.2, 3.1, 0.0, 0.5, 0.4, 0.5, STEEL, m="metal"),
        B(0.0, 2.7, 0.0, 2.2, 0.36, 0.08, ORANGE),
    ], tags=["metal"]),
    "vending": thing("Drinks machine", (3.0, 6.2, 2.3), 110, [
        B(0.0, 0.0, -0.05, 3.0, 6.2, 2.1, RED, m="metal"), B(0.0, 5.1, 1.0, 2.7, 0.8, 0.12, WHITE,
                                                            dec=sign_decal("FIZZ", WHITE, RED, 3.4)),
        B(-0.4, 1.9, 1.0, 1.9, 3.0, 0.1, "#20283c"),
        B(-0.4, 4.1, 1.06, 1.7, 0.6, 0.06, ORANGE), B(-0.4, 3.4, 1.06, 1.7, 0.6, 0.06, TURQ),
        B(-0.4, 2.7, 1.06, 1.7, 0.6, 0.06, YELLOW), B(-0.4, 2.0, 1.06, 1.7, 0.6, 0.06, PINK),
        B(1.0, 2.8, 1.02, 0.5, 1.4, 0.08, CHROME, m="metal"), B(1.0, 3.6, 1.07, 0.3, 0.3, 0.05, "#7aff9a", m="neon"),
        B(-0.4, 0.6, 1.02, 1.9, 0.8, 0.08, BLACK),
    ], speed=0.82, tags=["tall", "metal"]),
    "locker": thing("Left-luggage locker", (2.2, 6.0, 2.0), 105, [
        B(0.0, 0.0, -0.05, 2.2, 6.0, 1.9, TURQ, m="metal"),
        B(0.0, 0.2, 0.92, 1.9, 1.7, 0.06, "#2ac8c0", m="metal"), B(0.0, 2.1, 0.92, 1.9, 1.7, 0.06, "#2ac8c0", m="metal"),
        B(0.0, 4.0, 0.92, 1.9, 1.7, 0.06, "#2ac8c0", m="metal"),
        B(0.66, 0.9, 0.96, 0.3, 0.44, 0.06, GOLD, m="metal"), B(0.66, 2.8, 0.96, 0.3, 0.44, 0.06, GOLD, m="metal"),
        B(0.66, 4.7, 0.96, 0.3, 0.44, 0.06, GOLD, m="metal"),
        B(-0.5, 5.2, 0.96, 0.5, 0.34, 0.04, WHITE), B(-0.5, 3.3, 0.96, 0.5, 0.34, 0.04, WHITE),
        B(-0.5, 1.4, 0.96, 0.5, 0.34, 0.04, WHITE),
    ], speed=0.82, tags=["tall", "metal"]),
    "scales": thing("Baggage scales", (2.4, 4.6, 2.6), 80, [
        B(0.0, 0.0, 0.2, 2.4, 0.5, 2.1, STEEL, m="metal"), B(0.0, 0.5, 0.2, 2.0, 0.08, 1.7, RUBBER),
        B(0.0, 0.0, -1.05, 0.8, 3.0, 0.5, STEEL, m="metal"),
        C(0.0, 2.8, -1.0, 1.7, 1.8, 0.5, CHROME, m="metal"),
        B(0.0, 3.05, -0.72, 1.3, 1.3, 0.06, WHITE, dec="airport_dial"),
    ], speed=0.9, tags=["metal"]),
    "payphone": thing("Payphone", (1.8, 5.4, 1.5), 65, [
        B(0.0, 0.0, 0.0, 1.2, 0.2, 1.2, STEEL, m="metal"), B(0.0, 0.2, -0.3, 0.5, 3.0, 0.4, STEEL, m="metal"),
        B(0.0, 3.0, -0.4, 1.8, 2.4, 0.6, ORANGE), B(-0.82, 3.0, 0.2, 0.14, 2.4, 1.0, ORANGE),
        B(0.82, 3.0, 0.2, 0.14, 2.4, 1.0, ORANGE), B(0.0, 5.22, 0.1, 1.8, 0.18, 1.2, ORANGE),
        B(0.0, 3.4, -0.06, 1.1, 1.5, 0.12, BLACK, m="metal"), B(0.12, 3.6, 0.02, 0.6, 0.6, 0.06, CHROME, m="metal"),
        B(-0.4, 3.6, 0.06, 0.2, 1.1, 0.2, RED), B(0.0, 2.9, 0.2, 1.4, 0.12, 0.8, CHROME, m="metal"),
    ], speed=0.92, tags=["tall", "metal"]),
    "viewer": thing("Coin telescope", (1.8, 5.4, 2.4), 60, [
        C(0.0, 0.0, 0.0, 1.5, 0.3, 1.5, STEEL, m="metal"), C(0.0, 0.3, 0.0, 0.5, 3.2, 0.5, TURQ, m="metal"),
        B(0.0, 3.3, 0.0, 0.9, 0.5, 0.9, TURQ, m="metal"), R(0.0, 3.8, 0.1, 1.5, 1.1, 1.6, CHROME, m="metal"),
        B(-0.36, 4.1, 0.95, 0.5, 0.5, 0.3, BLACK), B(0.36, 4.1, 0.95, 0.5, 0.5, 0.3, BLACK),
        B(-0.3, 4.2, -0.85, 0.34, 0.34, 0.3, BLACK), B(0.3, 4.2, -0.85, 0.34, 0.34, 0.3, BLACK),
        B(0.0, 4.9, 0.1, 0.6, 0.26, 0.6, ORANGE), B(0.0, 2.3, 0.3, 0.6, 0.7, 0.2, GOLD, m="metal"),
    ], tags=["tall", "metal"]),
    "wheelie_bin": thing("Steel bin", (2.0, 4.0, 2.2), 75, [
        C(-0.7, 0.0, -0.8, 0.36, 0.6, 0.6, RUBBER), C(0.7, 0.0, -0.8, 0.36, 0.6, 0.6, RUBBER),
        B(0.0, 0.2, 0.0, 1.7, 3.0, 1.7, STEEL, m="metal"), B(0.0, 3.1, 0.0, 1.9, 0.3, 1.9, "#a8b0be", m="metal"),
        R(0.0, 3.4, 0.0, 1.9, 0.56, 1.9, "#a8b0be", m="metal"), B(0.0, 3.0, -1.0, 1.5, 0.2, 0.2, BLACK),
        B(0.0, 1.2, 0.87, 1.1, 1.0, 0.05, YELLOW, dec=sign_decal("TICKETS OVER 90 DAYS", YELLOW, BLACK, 1.1)),
    ], tags=["metal"]),
    "podium": thing("Gate desk", (2.7, 4.1, 1.8), 85, [
        B(0.0, 0.0, 0.0, 2.6, 0.2, 1.7, BLACK), B(0.0, 0.2, 0.0, 2.4, 2.9, 1.4, ORANGE),
        B(0.0, 0.9, 0.72, 1.7, 1.4, 0.05, WHITE, dec="airport_wings"), B(0.0, 3.1, 0.0, 2.7, 0.2, 1.8, WALNUT),
        B(-0.7, 3.3, 0.2, 0.9, 0.5, 0.6, STEEL), B(0.8, 3.3, -0.3, 0.1, 0.7, 0.1, CHROME),
        B(0.8, 3.94, -0.2, 0.24, 0.16, 0.36, BLACK),
    ], speed=0.9, tags=["desk"]),
    "seat": thing("Lounge chair", (2.3, 3.7, 2.4), 60, [
        C(0.0, 0.0, 0.0, 1.6, 0.16, 1.6, CHROME), C(0.0, 0.16, 0.0, 0.3, 1.1, 0.3, CHROME),
        R(0.0, 1.2, 0.1, 2.2, 0.5, 2.1, ORANGE), R(0.0, 1.5, -0.95, 2.1, 2.2, 0.5, ORANGE),
        R(-1.0, 1.5, 0.1, 0.3, 0.7, 1.7, ORANGE), R(1.0, 1.5, 0.1, 0.3, 0.7, 1.7, ORANGE),
        R(0.0, 1.66, 0.2, 1.6, 0.2, 1.6, "#ff9a5a"),
    ], tags=["sit"]),
    "palm": thing("Potted palm", (2.8, 6.3, 2.8), 60, [
        B(0.0, 0.0, 0.0, 1.5, 1.4, 1.5, WHITE), B(0.0, 1.0, 0.0, 1.6, 0.24, 1.6, ORANGE),
        B(0.0, 1.4, 0.0, 1.3, 0.08, 1.3, WALNUT_DARK), B(0.0, 1.4, 0.0, 0.4, 3.4, 0.4, WALNUT),
        B(0.0, 2.4, 0.0, 0.5, 0.2, 0.5, WALNUT_DARK), B(0.0, 3.4, 0.0, 0.5, 0.2, 0.5, WALNUT_DARK),
        R(0.0, 4.7, 0.0, 1.5, 1.2, 1.5, GREEN), B(0.0, 5.7, 0.0, 0.6, 0.6, 0.6, "#4ab05a"),
        B(-0.95, 4.9, 0.0, 0.9, 0.26, 0.7, GREEN), B(0.95, 4.9, 0.0, 0.9, 0.26, 0.7, GREEN),
        B(0.0, 5.2, -0.95, 0.7, 0.26, 0.9, "#4ab05a"), B(0.0, 5.2, 0.95, 0.7, 0.26, 0.9, "#4ab05a"),
        B(-1.24, 4.3, 0.0, 0.3, 0.7, 0.6, GREEN), B(1.24, 4.3, 0.0, 0.3, 0.7, 0.6, GREEN),
        B(0.0, 4.6, -1.24, 0.6, 0.7, 0.3, "#4ab05a"), B(0.0, 4.6, 1.24, 0.6, 0.7, 0.3, "#4ab05a"),
    ], speed=0.95, tags=["plant", "tall"]),
    "brolly": thing("Wet umbrella", (2.8, 2.5, 2.8), 30, [
        K(0.0, 1.1, 0.0, 2.8, 1.2, 2.8, VIOLET), C(0.0, 1.0, 0.0, 2.7, 0.14, 2.7, "#8a60d0"),
        C(0.0, 0.0, 0.0, 0.12, 2.4, 0.12, CHROME), B(0.0, 0.0, 0.2, 0.2, 0.2, 0.5, WALNUT),
    ], speed=1.12, tags=["small"]),
    # ------------------------------------------------------- the shops, the bars
    "chocolate": thing("Duty-free chocolate", (2.4, 5.2, 2.0), 70, [
        B(0.0, 0.0, 0.0, 2.4, 0.5, 2.0, WALNUT_DARK),
        M("wedge", 0.0, 0.5, 0.48, 2.3, 1.6, 0.94, YELLOW), M("wedge", 0.0, 0.5, -0.48, 2.3, 1.6, 0.94, YELLOW, turn=2),
        M("wedge", 0.0, 2.1, 0.42, 2.1, 1.5, 0.82, RED), M("wedge", 0.0, 2.1, -0.42, 2.1, 1.5, 0.82, RED, turn=2),
        M("wedge", 0.0, 3.6, 0.36, 1.9, 1.4, 0.7, VIOLET), M("wedge", 0.0, 3.6, -0.36, 1.9, 1.4, 0.7, VIOLET, turn=2),
        B(0.0, 0.1, 1.0 - 0.02, 1.9, 0.34, 0.04, YELLOW, dec=sign_decal("THE ALPS (LARGE)", YELLOW, WALNUT_DARK, 5.6)),
    ], speed=0.95, tags=["tall", "shop"]),
    "perfume": thing("Giant perfume bottle", (1.8, 3.6, 1.2), 45, [
        R(0.0, 0.0, 0.0, 1.8, 2.2, 1.1, "#ff9ac8"), B(0.0, 0.5, 0.5, 1.2, 1.0, 0.12, WHITE,
                                                     dec=sign_decal("EAU DE RUNWAY", WHITE, VIOLET_DARK, 1.2)),
        C(0.0, 2.2, 0.0, 0.7, 0.3, 0.7, GOLD), R(0.0, 2.5, 0.0, 0.9, 1.0, 0.9, "#ffd0e4"),
        B(0.0, 3.4, 0.0, 0.4, 0.2, 0.4, GOLD),
    ], tags=["shop"]),
    "shades": thing("Sunglasses rack", (1.9, 5.4, 1.9), 55, [
        C(0.0, 0.0, 0.0, 1.6, 0.2, 1.6, BLACK), C(0.0, 0.2, 0.0, 0.24, 4.9, 0.24, CHROME),
        B(0.0, 1.0, 0.0, 1.5, 3.4, 0.2, WHITE), B(0.0, 1.0, 0.0, 0.2, 3.4, 1.5, WHITE),
        B(0.0, 3.8, 0.16, 1.2, 0.3, 0.16, BLACK), B(0.0, 3.0, 0.16, 1.2, 0.3, 0.16, ORANGE),
        B(0.0, 2.2, 0.16, 1.2, 0.3, 0.16, TURQ), B(0.0, 1.4, 0.16, 1.2, 0.3, 0.16, PINK),
        B(0.0, 3.8, -0.16, 1.2, 0.3, 0.16, RED), B(0.0, 2.6, -0.16, 1.2, 0.3, 0.16, YELLOW),
        B(0.0, 4.6, 0.0, 1.8, 0.7, 0.24, VIOLET, dec=sign_decal("SHADES", VIOLET, WHITE, 2.6)),
    ], tags=["tall", "shop"]),
    "pilot_bear": thing("Pilot bear", (1.9, 3.0, 1.6), 50, [
        R(-0.45, 0.0, 0.3, 0.7, 0.6, 1.0, "#a86a34"), R(0.45, 0.0, 0.3, 0.7, 0.6, 1.0, "#a86a34"),
        R(0.0, 0.3, -0.1, 1.4, 1.3, 1.1, "#24305a"), B(0.0, 0.5, 0.46, 0.3, 1.0, 0.05, WHITE),
        B(0.0, 0.7, 0.49, 0.14, 0.7, 0.04, ORANGE), R(-0.8, 0.6, 0.0, 0.3, 0.9, 0.5, "#24305a"),
        R(0.8, 0.6, 0.0, 0.3, 0.9, 0.5, "#24305a"), R(0.0, 1.4, 0.0, 1.3, 1.1, 1.1, "#a86a34"),
        B(-0.62, 2.1, 0.0, 0.4, 0.4, 0.3, "#8a5228"), B(0.62, 2.1, 0.0, 0.4, 0.4, 0.3, "#8a5228"),
        B(0.0, 1.55, 0.58, 0.6, 0.4, 0.14, "#d8a870"), B(0.0, 1.8, 0.66, 0.2, 0.14, 0.08, BLACK),
        B(-0.3, 2.04, 0.54, 0.14, 0.16, 0.06, BLACK), B(0.3, 2.04, 0.54, 0.14, 0.16, 0.06, BLACK),
        B(0.0, 2.46, 0.0, 1.2, 0.36, 1.1, "#24305a"), B(0.0, 2.42, 0.56, 1.0, 0.1, 0.4, BLACK),
        B(0.0, 2.56, 0.56, 0.3, 0.24, 0.06, GOLD),
    ], tags=["shop"]),
    "doughnuts": thing("Doughnut stand", (2.2, 3.0, 2.2), 40, [
        C(0.0, 0.0, 0.0, 1.2, 0.2, 1.2, WHITE), C(0.0, 0.2, 0.0, 0.2, 2.6, 0.2, CHROME),
        C(0.0, 0.7, 0.0, 2.2, 0.12, 2.2, WHITE), C(0.0, 1.7, 0.0, 1.6, 0.12, 1.6, WHITE),
        M("torus", -0.55, 0.8, 0.3, 0.8, 0.34, 0.8, PINK), M("torus", 0.55, 0.8, 0.3, 0.8, 0.34, 0.8, WALNUT),
        M("torus", 0.0, 0.8, -0.6, 0.8, 0.34, 0.8, YELLOW), M("torus", -0.36, 1.8, 0.0, 0.7, 0.3, 0.7, TURQ),
        M("torus", 0.36, 1.8, 0.0, 0.7, 0.3, 0.7, PINK), S(0.0, 2.6, 0.0, 0.4, 0.4, 0.4, GOLD),
    ], speed=1.1, tags=["food"]),
    "noodles": thing("Bowl of noodles", (1.7, 1.7, 1.7), 25, [
        C(0.0, 0.0, 0.0, 0.9, 0.2, 0.9, RED), C(0.0, 0.2, 0.0, 1.4, 0.3, 1.4, RED), C(0.0, 0.5, 0.0, 1.7, 0.4, 1.7, RED),
        C(0.0, 0.78, 0.0, 1.5, 0.16, 1.5, "#f0c878"), R(-0.3, 0.86, 0.2, 0.6, 0.2, 0.5, WHITE),
        B(-0.3, 1.02, 0.2, 0.24, 0.05, 0.24, ORANGE), B(0.3, 0.86, -0.2, 0.5, 0.12, 0.5, GREEN),
        B(0.42, 0.7, 0.1, 0.07, 1.0, 0.07, WALNUT), B(0.56, 0.7, 0.16, 0.07, 1.0, 0.07, WALNUT),
    ], speed=1.12, tags=["small", "food", "table"]),
    # ------------------------------------------------------------ the crew's
    "meal_cart": thing("Meal cart", (1.8, 4.2, 2.8), 85, [
        C(-0.6, 0.0, 1.0, 0.3, 0.4, 0.4, RUBBER), C(0.6, 0.0, 1.0, 0.3, 0.4, 0.4, RUBBER),
        C(-0.6, 0.0, -1.0, 0.3, 0.4, 0.4, RUBBER), C(0.6, 0.0, -1.0, 0.3, 0.4, 0.4, RUBBER),
        B(0.0, 0.4, 0.0, 1.6, 2.8, 2.6, CHROME, m="metal"), B(0.0, 3.2, 0.0, 1.8, 0.16, 2.8, STEEL, m="metal"),
        B(0.0, 0.7, 1.3, 1.3, 2.2, 0.06, "#e8ecf2", m="metal"), B(0.0, 2.6, 1.34, 0.9, 0.16, 0.08, RED),
        C(-0.4, 3.36, 0.5, 0.56, 0.8, 0.56, STEEL, m="metal"), C(0.4, 3.36, 0.5, 0.56, 0.7, 0.56, "#3a3c48", m="metal"),
        B(0.0, 3.36, -0.6, 1.3, 0.3, 1.0, WHITE), B(-0.3, 3.66, -0.6, 0.36, 0.3, 0.5, ORANGE),
    ], tags=["metal"]),
    "life_vests": thing("Box of life vests", (2.2, 1.9, 1.7), 45, [
        B(0.0, 0.0, 0.0, 2.2, 1.2, 1.7, "#2a5a9a"), B(0.0, 1.2, 0.0, 2.0, 0.06, 1.5, "#1c3c68"),
        R(-0.5, 1.0, 0.1, 0.9, 0.7, 1.2, YELLOW), R(0.4, 1.0, -0.1, 0.9, 0.86, 1.1, YELLOW),
        B(0.4, 1.3, 0.47, 0.6, 0.2, 0.05, WHITE), B(0.0, 0.3, 0.84, 1.6, 0.6, 0.04, WHITE,
                                                   dec=sign_decal("LIFE VESTS", WHITE, "#2a5a9a", 2.7)),
    ], tags=["small"]),
    "neck_pillow": thing("Neck pillow", (1.7, 0.7, 1.6), 20, [
        R(0.0, 0.0, -0.5, 1.6, 0.66, 0.6, VIOLET), R(-0.52, 0.0, 0.2, 0.6, 0.62, 1.2, VIOLET),
        R(0.52, 0.0, 0.2, 0.6, 0.62, 1.2, VIOLET), B(0.0, 0.2, -0.78, 0.5, 0.3, 0.04, WHITE),
    ], speed=1.15, tags=["small", "table"]),
    "hats": thing("Captains' hat stand", (1.9, 5.8, 1.9), 55, [
        C(0.0, 0.0, 0.0, 1.5, 0.2, 1.5, WALNUT), C(0.0, 0.2, 0.0, 0.24, 5.0, 0.24, WALNUT),
        B(0.0, 3.4, 0.0, 1.5, 0.14, 0.14, WALNUT), B(0.0, 4.4, 0.0, 0.14, 0.14, 1.5, WALNUT),
        C(-0.6, 3.5, 0.0, 0.7, 0.4, 0.7, "#24305a"), B(-0.6, 3.5, 0.32, 0.5, 0.08, 0.3, BLACK),
        C(0.6, 3.5, 0.0, 0.7, 0.4, 0.7, WHITE), B(0.6, 3.5, 0.32, 0.5, 0.08, 0.3, BLACK),
        C(0.0, 4.5, 0.55, 0.7, 0.4, 0.7, "#24305a"), C(0.0, 4.5, -0.55, 0.7, 0.4, 0.7, ORANGE),
        C(0.0, 5.2, 0.0, 0.8, 0.5, 0.8, "#24305a"), B(0.0, 5.2, 0.4, 0.6, 0.08, 0.36, BLACK),
        B(0.0, 5.36, 0.39, 0.24, 0.2, 0.06, GOLD),
    ], tags=["tall"]),
    "model_plane": thing("Model airliner", (2.8, 2.6, 2.8), 45, [
        C(0.0, 0.0, 0.0, 1.2, 0.2, 1.2, WALNUT), C(0.0, 0.2, 0.0, 0.16, 1.1, 0.16, CHROME, m="metal"),
        R(0.0, 1.2, 0.0, 0.56, 0.56, 2.8, WHITE, m="metal"), B(0.0, 1.44, 0.0, 0.58, 0.1, 2.3, ORANGE),
        B(0.0, 1.3, 0.1, 2.8, 0.1, 0.7, CHROME, m="metal"), B(0.0, 1.5, -1.15, 1.2, 0.08, 0.36, CHROME, m="metal"),
        B(0.0, 1.7, -1.15, 0.1, 0.9, 0.44, ORANGE), B(-0.8, 1.05, 0.4, 0.26, 0.26, 0.6, STEEL, m="metal"),
        B(0.8, 1.05, 0.4, 0.26, 0.26, 0.6, STEEL, m="metal"), B(0.0, 1.6, 1.1, 0.4, 0.14, 0.26, BLACK),
    ], tags=["metal", "table"]),
    # ------------------------------------------------------------- the apron's
    "wand": thing("Marshaller's wand", (0.9, 2.8, 0.9), 25, [
        C(0.0, 0.0, 0.0, 0.8, 0.14, 0.8, BLACK, m="metal"), C(0.0, 0.14, 0.0, 0.34, 0.9, 0.34, STEEL, m="metal"),
        C(0.0, 1.04, 0.0, 0.5, 0.14, 0.5, CHROME, m="metal"), C(0.0, 1.18, 0.0, 0.42, 1.5, 0.42, "#ff6a2a", m="neon"),
        C(0.0, 2.66, 0.0, 0.46, 0.12, 0.46, CHROME, m="metal"),
    ], speed=1.12, tags=["small", "metal"]),
    "chock": thing("Wheel chock", (2.6, 1.3, 1.6), 50, [
        M("wedge", 0.0, 0.0, 0.4, 2.0, 1.2, 0.8, YELLOW), M("wedge", 0.0, 0.0, -0.4, 2.0, 1.2, 0.8, YELLOW, turn=2),
        B(-0.95, 0.0, 0.0, 0.2, 1.0, 1.5, BLACK), B(0.95, 0.0, 0.0, 0.2, 1.0, 1.5, BLACK),
        C(1.16, 0.2, 0.0, 0.28, 0.2, 0.9, RED),
    ], tags=["small"]),
})

# how many kinds the place brings (the data module's DISGUISES)
COUNT = len(cat.BROUGHT["airport"])


# ================================================================ furniture
def tandem(n: int, colours: List[str], w: float = 2.3) -> List[Part]:
    """A row of moulded seats on one steel beam, the way a lounge has them."""
    span = n * w
    parts = [B(0.0, 1.0, -0.2, span, 0.3, 0.4, STEEL, m="metal")]
    for x in (-span / 2.0 + 0.7, span / 2.0 - 0.7):
        parts += [B(x, 0.0, -0.2, 0.3, 1.0, 0.3, STEEL, m="metal"), B(x, 0.0, -0.1, 0.5, 0.16, 2.0, STEEL, m="metal")]
    for i in range(n):
        x = -span / 2.0 + (i + 0.5) * w
        c = colours[i % len(colours)]
        parts += [R(x, 1.3, 0.15, w - 0.16, 0.44, 2.0, c), R(x, 1.6, -0.88, w - 0.2, 2.0, 0.42, c)]
        if i:
            parts.append(B(x - w / 2.0, 1.6, 0.1, 0.12, 0.6, 1.4, CHROME, m="metal"))
    return parts


def check_in(w: float, name: str, colour: str) -> List[Part]:
    """One check-in desk: the counter, the screen's hood over it, a belt and
    its scales beside it."""
    return [
        B(0.0, 0.0, 0.0, w, 3.1, 1.8, WHITE), B(0.0, 3.1, 0.05, w + 0.2, 0.26, 2.2, WALNUT),
        B(0.0, 0.5, 0.92, w - 0.5, 2.1, 0.06, colour, dec="airport_wings"),
        B(0.0, 0.0, 0.2, w + 0.06, 0.3, 1.9, BLACK),
        B(-w / 2.0 + 0.3, 3.36, -0.7, 0.24, 6.0, 0.24, CHROME, m="metal"),
        B(w / 2.0 - 0.3, 3.36, -0.7, 0.24, 6.0, 0.24, CHROME, m="metal"),
        B(0.0, 8.2, -0.7, w, 1.7, 0.5, colour, dec=sign_decal(name, colour, "#ffffff", w / 1.7)),
        B(-0.8, 3.36, -0.3, 1.1, 0.8, 0.8, "#4a4c5a"), B(-0.8, 3.5, 0.11, 0.8, 0.5, 0.04, "#8affc8", m="neon"),
        B(0.9, 3.36, 0.0, 0.8, 0.14, 1.0, CREAM),
    ]


def shelf(w: float, colour: str, goods: List[str], h: float = 7.4, both: bool = True) -> List[Part]:
    """A duty-free gondola: three lit shelves of boxes on each side, a sign
    along the top."""
    parts = [B(0.0, 0.0, 0.0, w, 0.7, 3.0, BLACK), B(0.0, 0.7, 0.0, w, h - 0.7, 0.5, WHITE),
             B(0.0, h, 0.0, w + 0.2, 0.9, 1.2, colour), B(-w / 2.0 + 0.1, 0.7, 0.0, 0.2, h - 0.7, 2.6, CHROME),
             B(w / 2.0 - 0.1, 0.7, 0.0, 0.2, h - 0.7, 2.6, CHROME)]
    n = max(2, int(w // 1.7))
    for side in ((1, -1) if both else (1,)):
        for k in range(3):
            y = 0.7 + k * 2.2
            if k:
                parts.append(B(0.0, y - 0.2, side * 0.85, w - 0.4, 0.2, 1.2, "#f8f4ec"))
            for i in range(n):
                x = -w / 2.0 + 0.3 + (i + 0.5) * (w - 0.6) / n
                c = goods[(i * 3 + k * 5 + (1 if side > 0 else 2)) % len(goods)]
                bh = 0.9 + ((i * 7 + k * 3) % 4) * 0.2
                parts.append(B(x, y, side * 0.8, (w - 0.6) / n - 0.26, bh, 0.8, c))
    return parts


def arch() -> List[Part]:
    """A walk-through metal detector: two panels and a lintel with its lamps
    (the lamps are a rig's: airport_arches)."""
    return [B(-3.5, 0.0, 0.0, 0.9, 9.0, 2.4, SHADE), B(3.5, 0.0, 0.0, 0.9, 9.0, 2.4, SHADE),
            B(0.0, 8.6, 0.0, 6.1, 1.3, 2.4, SHADE), B(-3.5, 0.0, 0.0, 1.0, 0.5, 2.6, BLACK),
            B(3.5, 0.0, 0.0, 1.0, 0.5, 2.6, BLACK), B(-3.5, 1.4, 1.22, 0.5, 5.6, 0.06, TURQ),
            B(3.5, 1.4, 1.22, 0.5, 5.6, 0.06, TURQ), B(-3.5, 1.4, -1.22, 0.5, 5.6, 0.06, TURQ),
            B(3.5, 1.4, -1.22, 0.5, 5.6, 0.06, TURQ)]


def scanner(length: float) -> List[Part]:
    """An X-ray machine on its belt: rollers, the lead-curtained box, the
    operator's screen (what is on it is a rig's: airport_scanner)."""
    parts = [B(0.0, 0.0, 0.0, 3.0, 2.4, length, STEEL, m="metal"), B(0.0, 2.4, 0.0, 2.6, 0.3, length, RUBBER),
             B(0.0, 2.4, 0.0, 3.4, 4.0, 6.0, WHITE), B(0.0, 6.4, 0.0, 3.0, 0.5, 5.4, ORANGE),
             B(0.0, 2.7, 3.02, 2.3, 2.4, 0.08, BLACK), B(0.0, 2.7, -3.02, 2.3, 2.4, 0.08, BLACK),
             B(1.72, 4.0, 0.0, 0.08, 1.2, 1.6, YELLOW, dec="airport_trefoil", turn=1)]
    for k in range(-1, 2):
        parts.append(B(k * 0.75, 2.75, 3.08, 0.6, 2.2, 0.06, LEAD))
        parts.append(B(k * 0.75, 2.75, -3.08, 0.6, 2.2, 0.06, LEAD))
    return parts


LEAD = "#5a6070"


def lockers(n: int, colour: str = TURQ, h: float = 8.4) -> List[Part]:
    """A bank of left-luggage lockers against the wall behind it: three
    doors high, a key in most of them."""
    w = 2.3
    span = n * w
    door = "#2ac8c0" if colour == TURQ else "#ff9a5a"
    parts = [B(0.0, 0.0, -0.05, span, h, 2.3, colour, m="metal"), B(0.0, 0.0, 0.04, span, 0.4, 2.36, BLACK),
             B(0.0, h, 0.0, span, 0.3, 2.6, WHITE)]
    dh = (h - 0.6) / 3.0
    for i in range(n):
        for k in range(3):
            x, y = -span / 2.0 + (i + 0.5) * w, 0.5 + k * dh
            parts.append(B(x, y, 1.12, w - 0.24, dh - 0.24, 0.08, door, m="metal"))
            if (i * 5 + k * 3) % 4:
                parts.append(B(x + 0.62, y + dh * 0.42, 1.17, 0.26, 0.4, 0.08, GOLD, m="metal"))
    return parts


def plane_seats(n: int, colour: str, w: float = 2.6) -> List[Part]:
    """A row of cabin seats side by side."""
    parts: List[Part] = []
    span = n * w
    for i in range(n):
        x = -span / 2.0 + (i + 0.5) * w
        parts += [B(x, 0.0, 0.0, w - 0.5, 1.1, 1.6, "#4a4c5a"), R(x, 1.1, 0.1, w - 0.3, 0.6, 2.2, colour),
                  R(x, 1.4, -0.95, w - 0.3, 3.5, 0.6, colour), B(x, 4.2, -0.95, w - 0.9, 0.7, 0.64, WHITE)]
    for i in range(n + 1):
        parts.append(B(-span / 2.0 + i * w, 1.1, 0.0, 0.28, 1.3, 1.9, "#4a4c5a"))
    return parts


def swivel(colour: str) -> List[Part]:
    """A first-class armchair on a pedestal."""
    return [C(0.0, 0.0, 0.0, 2.2, 0.2, 2.2, CHROME, m="metal"), C(0.0, 0.2, 0.0, 0.6, 0.9, 0.6, CHROME, m="metal"),
            R(0.0, 1.1, 0.0, 3.0, 0.7, 2.8, colour), R(0.0, 1.5, -1.2, 2.9, 3.0, 0.6, colour),
            R(-1.35, 1.5, 0.0, 0.5, 1.0, 2.4, colour), R(1.35, 1.5, 0.0, 0.5, 1.0, 2.4, colour),
            B(0.0, 3.4, -0.88, 1.6, 0.8, 0.12, WHITE)]


def galley(w: float, h: float = 8.8, d: float = 2.6) -> List[Part]:
    """An aeroplane's kitchen: ovens, hatches with red latches, a worktop."""
    parts = [B(0.0, 0.0, -0.2, w, 3.4, d - 0.4, CHROME, m="metal"), B(0.0, 3.4, 0.0, w, 0.2, d, STEEL, m="metal"),
             B(0.0, 5.4, -0.4, w, h - 5.4, d - 0.8, CHROME, m="metal"), B(0.0, 3.6, -d / 2.0 + 0.1, w, 1.8, 0.2, SHADE)]
    n = max(1, int(w // 2.4))
    for i in range(n):
        x = -w / 2.0 + (i + 0.5) * w / n
        parts += [B(x, 0.3, d / 2.0 - 0.36, w / n - 0.3, 2.8, 0.1, "#e8ecf2", m="metal"),
                  B(x, 2.6, d / 2.0 - 0.28, 0.7, 0.2, 0.1, RED),
                  B(x, 5.7, d / 2.0 - 0.76, w / n - 0.3, h - 6.2, 0.1, "#e8ecf2", m="metal"),
                  B(x, 6.0, d / 2.0 - 0.68, 0.7, 0.2, 0.1, RED)]
    return parts


def container(colour: str, w: float = 7.0, h: float = 6.4, d: float = 6.0, name: str = "") -> List[Part]:
    """An air cargo container: a clipped-cornered tin box with a canvas door."""
    parts = [B(0.0, 0.0, 0.0, w, 0.4, d, STEEL, m="metal"), B(0.0, 0.4, 0.0, w - 0.2, h - 0.7, d - 0.2, colour, m="metal"),
             B(0.0, h - 0.3, 0.0, w, 0.3, d, CHROME, m="metal")]
    for x in (-w / 2.0 + 0.2, w / 2.0 - 0.2):
        for z in (-d / 2.0 + 0.2, d / 2.0 - 0.2):
            parts.append(B(x, 0.4, z, 0.44, h - 0.7, 0.44, CHROME, m="metal"))
    parts.append(B(0.0, 0.9, d / 2.0 - 0.08, w - 1.4, h - 1.8, 0.08, "#4a4c5a"))
    if name:
        # (one size of label for every size of container: a label is a cell of the decal atlas)
        parts.append(B(0.0, h * 0.4, d / 2.0 - 0.02, 4.8, 1.4, 0.06, WHITE, dec=sign_decal(name, WHITE, "#20242e", 3.4)))
    return parts


def dolly(length: float = 7.0) -> List[Part]:
    """A flat baggage cart, its rails and wheels."""
    parts = [B(0.0, 1.1, 0.0, 4.4, 0.3, length, "#5a5e6c", m="metal"), B(0.0, 1.4, -length / 2.0 + 0.2, 4.4, 1.8, 0.2, YELLOW),
             B(0.0, 1.4, length / 2.0 - 0.2, 4.4, 1.8, 0.2, YELLOW), B(0.0, 0.8, length / 2.0 + 0.7, 0.3, 0.3, 1.4, BLACK)]
    for x in (-1.7, 1.7):
        for z in (-length / 2.0 + 1.1, length / 2.0 - 1.1):
            parts.append(B(x, 0.0, z, 0.6, 1.1, 1.1, RUBBER))
    return parts


def tug(colour: str = YELLOW) -> List[Part]:
    """A baggage tractor: squat, a seat, a wheel, a beacon."""
    parts = [B(0.0, 0.7, 0.0, 4.4, 1.7, 7.4, colour), B(0.0, 2.4, 1.6, 4.0, 1.2, 3.6, colour),
             B(0.0, 2.4, -2.2, 3.6, 0.6, 2.0, BLACK), B(0.0, 3.0, -3.0, 3.6, 1.8, 0.5, BLACK),
             B(0.0, 3.6, -0.1, 0.2, 0.9, 0.2, CHROME), B(0.0, 4.4, -0.2, 1.3, 0.16, 1.0, BLACK),
             B(-1.2, 1.4, 3.72, 0.8, 0.6, 0.06, LAMP, m="neon"), B(1.2, 1.4, 3.72, 0.8, 0.6, 0.06, LAMP, m="neon"),
             B(0.0, 0.7, 0.0, 4.6, 0.4, 7.6, BLACK)]
    for x in (-1.9, 1.9):
        for z in (-2.3, 2.3):
            parts.append(B(x, 0.0, z, 0.9, 1.7, 1.7, RUBBER))
    return parts


def round_table(top: str = WHITE, d: float = 3.6, h: float = 3.0) -> List[Part]:
    """A tulip table."""
    return [C(0.0, 0.0, 0.0, d * 0.5, 0.2, d * 0.5, WHITE), C(0.0, 0.2, 0.0, 0.4, h - 0.4, 0.4, WHITE),
            C(0.0, h - 0.2, 0.0, d, 0.2, d, top)]


def tulip_chair(colour: str) -> List[Part]:
    return [C(0.0, 0.0, 0.0, 1.3, 0.16, 1.3, WHITE), C(0.0, 0.16, 0.0, 0.3, 1.2, 0.3, WHITE),
            R(0.0, 1.3, 0.0, 1.9, 0.5, 1.9, colour), R(0.0, 1.6, -0.8, 1.8, 1.9, 0.4, colour)]


def planter(w: float, d: float, colour: str = WHITE, leaf: str = GREEN) -> List[Part]:
    """A long box of greenery with an orange lip."""
    parts = [B(0.0, 0.0, 0.0, w, 1.7, d, colour), B(0.0, 1.7, 0.0, w + 0.2, 0.3, d + 0.2, ORANGE)]
    n = max(1, int(w // 1.9))
    for i in range(n):
        x = -w / 2.0 + (i + 0.5) * w / n
        h = 1.2 + ((i * 7) % 5) * 0.35
        parts.append(R(x, 1.9, 0.0, w / n + 0.1, h, d - 0.5, leaf if i % 2 else "#4ab05a"))
    return parts


def booth(colour: str = ORANGE) -> List[Part]:
    """A telephone booth: an egg of a hood you can stand in."""
    return [B(0.0, 0.0, -1.7, 4.6, 9.0, 0.4, colour), B(-2.1, 0.0, 0.0, 0.4, 9.0, 3.4, colour),
            B(2.1, 0.0, 0.0, 0.4, 9.0, 3.4, colour), B(0.0, 9.0, 0.0, 4.8, 0.6, 4.0, colour),
            B(0.0, 3.4, -1.4, 1.3, 2.2, 0.4, BLACK), B(-0.44, 3.8, -1.12, 0.24, 1.3, 0.24, CHROME),
            B(0.2, 4.4, -1.18, 0.7, 0.7, 0.06, CHROME), B(0.0, 2.9, -1.1, 2.6, 0.2, 1.0, WHITE),
            B(0.0, 8.2, 1.86, 4.0, 0.7, 0.12, WHITE, dec=sign_decal("TELEPHONE", WHITE, ORANGE_DARK, 5.7))]


def tv_chair(colour: str) -> List[Part]:
    """The lounge's coin-in-the-slot television chairs."""
    return [B(0.0, 0.0, -0.2, 2.4, 1.3, 2.2, BLACK), R(0.0, 1.3, -0.1, 2.5, 0.6, 2.3, colour),
            R(0.0, 1.6, -1.2, 2.5, 2.8, 0.5, colour), B(-1.3, 1.3, 0.0, 0.3, 1.2, 2.2, BLACK),
            B(1.3, 1.3, 0.0, 0.3, 1.2, 2.2, BLACK), B(1.3, 2.5, 1.1, 0.24, 1.4, 0.24, CHROME),
            B(0.7, 3.4, 1.3, 1.6, 1.4, 1.0, BLACK), B(0.7, 3.6, 0.78, 1.2, 1.0, 0.06, "#8ad8ff", m="neon")]


def ac_unit(w: float = 8.0, d: float = 5.0, h: float = 5.0) -> List[Part]:
    """A roof-top air handler: louvres, a pipe, feet (its fans are a rig's)."""
    parts = [B(-w / 2.0 + 0.6, 0.0, 0.0, 0.8, 0.5, d, DARK), B(w / 2.0 - 0.6, 0.0, 0.0, 0.8, 0.5, d, DARK),
             B(0.0, 0.5, 0.0, w, h - 0.5, d, "#c8ccd6", m="metal"), B(0.0, h, 0.0, w + 0.2, 0.2, d + 0.2, STEEL, m="metal")]
    for k in range(5):
        parts.append(B(0.0, 1.0 + k * 0.7, d / 2.0 - 0.02, w - 1.2, 0.36, 0.14, STEEL, m="metal"))
    return parts
