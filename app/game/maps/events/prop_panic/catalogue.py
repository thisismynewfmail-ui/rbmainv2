"""Prop Panic's props: every thing a hider can turn into, in one place.

Each kind is drawn once, here, in its own local frame -- standing on the
floor at the origin, front to +z -- and that one drawing is used three ways:

* the areas furnish themselves with it (:func:`place`), so the teapot on
  Grandma's sideboard is these parts;
* the client draws a hider wearing it from the same parts (they travel to
  it in the area's ``extra["props"]``), so a disguise is the real thing and
  not a lookalike;
* the rules take its ``size`` as the hider's hull -- what a hunter's shot
  has to hit, and what the hider's own movement collides with.

A kind's parts all fit inside its ``size`` box, and every part is solid and
axis aligned (quarter turns only), so a placed prop collides exactly as it
looks and a disguised one never pokes through a wall it is pressed against.
Details that sit on a face stand a few hundredths proud of it, so no two
faces of one prop ever share a plane.

``hp`` is how much a hider in it can take: small things go down fast, big
things soak a magazine.  ``speed`` is how a hider in it moves (a footstool
scuttles, a suit of armour clanks).

A place that brings files of its own keeps the things that belong to it in
its own module and adds them here as it is imported (:func:`extend`).
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence

from ..kit import sign_decal

Part = Dict[str, Any]

# ---------------------------------------------------------------- palette
WOOD = "#7a5335"
WOOD_LIGHT = "#a07a52"
WOOD_DARK = "#543923"
WOOD_RED = "#7a3a24"
IRON = "#3a3e44"
BRASS = "#c89a3a"
GOLD = "#d8b040"
SILVER = "#b8bcc2"
WHITE = "#f2f0ea"
CREAM = "#efe3c8"
BLACK = "#22242a"
ROSE = "#b0606e"
SAGE = "#7f9a72"
PLUM = "#6e4a6a"
MUSTARD = "#d0a040"
TERRACOTTA = "#c0663a"
LEAF = "#4a8a3a"
LEAF_DARK = "#356a2c"
SOIL = "#4a3424"
STONE = "#a89a88"
MARBLE = "#e8e4dc"
BRONZE = "#a8743a"
SAND = "#c8a878"
LAPIS = "#2a4a9a"
RED = "#d8402a"
BLUE = "#2f6ad0"
YELLOW = "#f2c230"
GREEN = "#3aa04a"
PURPLE = "#8a4ad0"
ORANGE = "#f08a2a"
PINK = "#f07aa8"
TEAL = "#2ab0a0"


# ------------------------------------------------------------ the drawing
def _part(t: str, x: float, y0: float, z: float, w: float, h: float, d: float,
          c: str, **o: Any) -> Part:
    """A part standing on ``y0`` (its bottom), centred on (x, z)."""
    part: Part = {"t": t, "p": [round(x, 3), round(y0 + h / 2.0, 3), round(z, 3)],
                  "s": [round(w, 3), round(h, 3), round(d, 3)], "c": c}
    if o.get("m"):
        part["m"] = o["m"]
    if o.get("dec"):
        part["dec"] = o["dec"]
    if o.get("turn"):
        part["turn"] = int(o["turn"]) % 4      # a quarter turn of its own
    if o.get("wrap"):
        part["dw"] = 1                         # the decal all the way round
    if o.get("ghost"):
        part["ghost"] = 1                      # no collision (light, glass, paint)
    if o.get("a") is not None and o["a"] < 1.0:
        part["a"] = float(o["a"])
    return part


def B(x, y0, z, w, h, d, c, **o):     # a box
    return _part("box", x, y0, z, w, h, d, c, **o)


def R(x, y0, z, w, h, d, c, **o):     # a rounded box: cushions, plush
    return _part("rbox", x, y0, z, w, h, d, c, **o)


def C(x, y0, z, w, h, d, c, **o):     # an upright cylinder
    return _part("cyl", x, y0, z, w, h, d, c, **o)


def S(x, y0, z, w, h, d, c, **o):     # a sphere (its box)
    return _part("sph", x, y0, z, w, h, d, c, **o)


def K(x, y0, z, w, h, d, c, **o):     # a cone, point up
    return _part("cone", x, y0, z, w, h, d, c, **o)


def M(mesh, x, y0, z, w, h, d, c, **o):   # one of the engine's own meshes
    return _part(mesh, x, y0, z, w, h, d, c, **o)


def _kind(name: str, size: Sequence[float], hp: int, parts: List[Part],
          speed: float = 1.0, tags: Sequence[str] = ()) -> Dict[str, Any]:
    return {"name": name, "size": [float(v) for v in size], "hp": int(hp),
            "speed": float(speed), "parts": parts, "tags": list(tags)}


KINDS: Dict[str, Dict[str, Any]] = {}


def kind(key: str, *args, **kw) -> None:
    KINDS[key] = _kind(*args, **kw)


# ================================================================ cottage
kind("armchair", "Armchair", (2.8, 3.4, 2.6), 100, [
    C(-1.0, 0.0, -0.9, 0.3, 0.32, 0.3, WOOD_DARK), C(1.0, 0.0, -0.9, 0.3, 0.32, 0.3, WOOD_DARK),
    C(-1.0, 0.0, 0.9, 0.3, 0.32, 0.3, WOOD_DARK), C(1.0, 0.0, 0.9, 0.3, 0.32, 0.3, WOOD_DARK),
    B(0.0, 0.32, 0.1, 2.0, 0.88, 2.2, ROSE, dec="rosebuds"),
    R(0.0, 1.2, 0.25, 1.9, 0.5, 1.9, CREAM),
    B(-1.2, 0.32, 0.05, 0.4, 1.9, 2.3, ROSE, dec="rosebuds"),
    B(1.2, 0.32, 0.05, 0.4, 1.9, 2.3, ROSE, dec="rosebuds"),
    R(0.0, 1.2, -0.95, 2.0, 2.2, 0.5, ROSE),
], speed=0.88, tags=["sit"])

kind("dining_chair", "Dining chair", (1.9, 4.0, 1.9), 60, [
    B(-0.75, 0.0, 0.75, 0.24, 1.7, 0.24, WOOD), B(0.75, 0.0, 0.75, 0.24, 1.7, 0.24, WOOD),
    B(-0.75, 0.0, -0.75, 0.24, 1.7, 0.24, WOOD), B(0.75, 0.0, -0.75, 0.24, 1.7, 0.24, WOOD),
    B(0.0, 1.7, 0.0, 1.8, 0.24, 1.8, WOOD_LIGHT),
    R(0.0, 1.94, 0.1, 1.5, 0.22, 1.4, ROSE),
    B(-0.75, 1.94, -0.78, 0.24, 2.06, 0.24, WOOD), B(0.75, 1.94, -0.78, 0.24, 2.06, 0.24, WOOD),
    B(0.0, 3.3, -0.78, 1.8, 0.5, 0.2, WOOD_LIGHT),
    B(0.0, 2.6, -0.78, 1.26, 0.3, 0.16, WOOD),
], tags=["sit"])

kind("rocking_chair", "Rocking chair", (2.0, 3.6, 2.6), 80, [
    B(-0.85, 0.0, 0.0, 0.25, 0.25, 2.5, WOOD_DARK), B(0.85, 0.0, 0.0, 0.25, 0.25, 2.5, WOOD_DARK),
    B(-0.8, 0.25, 0.6, 0.2, 1.05, 0.2, WOOD), B(0.8, 0.25, 0.6, 0.2, 1.05, 0.2, WOOD),
    B(-0.8, 0.25, -0.6, 0.2, 1.05, 0.2, WOOD), B(0.8, 0.25, -0.6, 0.2, 1.05, 0.2, WOOD),
    B(0.0, 1.3, 0.0, 1.8, 0.2, 1.6, WOOD_LIGHT),
    R(0.0, 1.5, 0.05, 1.5, 0.3, 1.3, SAGE),
    B(-0.8, 1.5, -0.7, 0.18, 2.0, 0.18, WOOD), B(0.8, 1.5, -0.7, 0.18, 2.0, 0.18, WOOD),
    B(0.0, 2.1, -0.7, 1.42, 0.15, 0.12, WOOD_LIGHT), B(0.0, 2.7, -0.7, 1.42, 0.15, 0.12, WOOD_LIGHT),
    B(0.0, 3.3, -0.7, 1.84, 0.3, 0.32, WOOD),
], tags=["sit"])

kind("grandfather_clock", "Grandfather clock", (1.8, 6.4, 1.2), 90, [
    B(0.0, 0.0, 0.0, 1.8, 0.5, 1.2, WOOD_DARK),
    B(0.0, 0.5, 0.0, 1.4, 3.6, 0.9, WOOD_RED),
    B(0.0, 1.2, 0.47, 0.8, 2.4, 0.04, "#2a1a10"),
    C(0.0, 1.5, 0.52, 0.5, 0.5, 0.06, BRASS),
    B(0.0, 1.9, 0.53, 0.08, 1.4, 0.04, BRASS),
    B(0.0, 4.1, 0.0, 1.7, 1.7, 1.1, WOOD_RED),
    B(0.0, 4.25, 0.56, 1.3, 1.3, 0.04, CREAM, dec="clockface"),
    B(0.0, 5.8, 0.0, 1.8, 0.3, 1.2, WOOD_DARK),
    B(0.0, 6.1, 0.0, 1.2, 0.3, 0.8, WOOD_DARK),
], speed=0.85, tags=["tall"])

kind("floor_lamp", "Floor lamp", (1.6, 5.2, 1.6), 50, [
    C(0.0, 0.0, 0.0, 1.2, 0.2, 1.2, BRASS),
    C(0.0, 0.2, 0.0, 0.2, 3.6, 0.2, BRASS),
    K(0.0, 3.8, 0.0, 1.6, 1.4, 1.6, CREAM),
    C(0.0, 3.62, 0.0, 0.5, 0.18, 0.5, "#ffe2a8", m="neon"),
], tags=["tall"])

kind("potted_plant", "Potted plant", (1.8, 3.0, 1.8), 50, [
    C(0.0, 0.0, 0.0, 1.3, 1.1, 1.3, TERRACOTTA),
    C(0.0, 1.1, 0.0, 1.4, 0.2, 1.4, "#a8542e"),
    C(0.0, 1.2, 0.0, 1.1, 0.06, 1.1, SOIL),
    S(0.0, 1.25, 0.0, 1.8, 1.75, 1.8, LEAF),
], tags=["plant"])

kind("teapot", "Teapot", (1.6, 1.4, 1.1), 40, [
    S(0.0, 0.0, 0.0, 1.1, 1.0, 1.1, "#f2f0ea"),
    B(0.0, 0.0, 0.0, 0.7, 0.1, 0.7, "#d0c8b8"),
    C(0.0, 0.95, 0.0, 0.42, 0.2, 0.42, ROSE),
    S(0.0, 1.12, 0.0, 0.22, 0.22, 0.22, ROSE),
    B(0.62, 0.35, 0.0, 0.36, 0.18, 0.2, "#f2f0ea"),
    B(-0.62, 0.3, 0.0, 0.14, 0.5, 0.18, "#f2f0ea"),
], speed=1.12, tags=["small", "table"])

kind("cookie_jar", "Cookie jar", (1.1, 1.4, 1.1), 30, [
    C(0.0, 0.0, 0.0, 1.0, 1.0, 1.0, "#c8b0e0"),
    C(0.0, 1.0, 0.0, 1.06, 0.18, 1.06, PLUM),
    S(0.0, 1.18, 0.0, 0.3, 0.22, 0.3, PLUM),
    B(0.0, 0.35, 0.47, 0.5, 0.3, 0.06, CREAM, dec=sign_decal("COOKIES", CREAM, PLUM, 1.7)),
], speed=1.12, tags=["small", "table"])

kind("yarn_basket", "Basket of yarn", (1.8, 1.6, 1.8), 40, [
    C(0.0, 0.0, 0.0, 1.7, 0.9, 1.7, "#b08a5a"),
    S(-0.35, 0.6, -0.2, 0.8, 0.8, 0.8, ROSE),
    S(0.35, 0.62, 0.15, 0.75, 0.75, 0.75, "#7aa0c8"),
    S(0.0, 0.75, -0.45, 0.62, 0.62, 0.62, MUSTARD),
    C(0.35, 1.1, 0.4, 0.06, 0.5, 0.06, "#c8c8c8"),
], speed=1.06, tags=["small"])

kind("footstool", "Footstool", (1.9, 1.3, 1.5), 50, [
    C(-0.7, 0.0, -0.5, 0.22, 0.4, 0.22, WOOD_DARK), C(0.7, 0.0, -0.5, 0.22, 0.4, 0.22, WOOD_DARK),
    C(-0.7, 0.0, 0.5, 0.22, 0.4, 0.22, WOOD_DARK), C(0.7, 0.0, 0.5, 0.22, 0.4, 0.22, WOOD_DARK),
    B(0.0, 0.4, 0.0, 1.8, 0.4, 1.4, WOOD),
    R(0.0, 0.8, 0.0, 1.7, 0.5, 1.3, PLUM),
], speed=1.1, tags=["small"])

kind("side_table", "Side table", (2.0, 2.6, 2.0), 70, [
    B(-0.8, 0.0, -0.8, 0.22, 2.0, 0.22, WOOD_DARK), B(0.8, 0.0, -0.8, 0.22, 2.0, 0.22, WOOD_DARK),
    B(-0.8, 0.0, 0.8, 0.22, 2.0, 0.22, WOOD_DARK), B(0.8, 0.0, 0.8, 0.22, 2.0, 0.22, WOOD_DARK),
    B(0.0, 0.6, 0.0, 1.38, 0.12, 1.38, WOOD),
    B(0.0, 2.0, 0.0, 2.0, 0.2, 2.0, WOOD),
    B(0.0, 2.2, 0.0, 1.5, 0.04, 1.5, "#f4ece0", dec="lace"),
    C(0.35, 2.24, 0.2, 0.4, 0.36, 0.4, "#5a8ac0"),
], tags=["table"])

kind("book_stack", "Stack of books", (1.5, 1.5, 1.1), 30, [
    B(0.0, 0.0, 0.0, 1.4, 0.36, 1.0, "#7a2a2a"),
    B(0.04, 0.36, 0.02, 1.3, 0.34, 0.94, "#2a4a6a"),
    B(-0.05, 0.7, -0.02, 1.2, 0.3, 0.9, "#2a6a3a"),
    B(0.06, 1.0, 0.03, 1.1, 0.28, 0.84, MUSTARD),
    B(0.0, 1.28, 0.0, 1.0, 0.2, 0.8, PLUM),
], speed=1.12, tags=["small", "table"])

kind("radio", "Old radio", (1.7, 1.6, 1.1), 40, [
    R(0.0, 0.0, 0.0, 1.6, 1.4, 0.9, WOOD_RED),
    B(-0.3, 0.3, 0.47, 0.8, 0.8, 0.04, "#c8b090", dec="canvas"),
    C(0.5, 0.75, 0.48, 0.32, 0.32, 0.06, BRASS),
    C(0.5, 0.3, 0.48, 0.22, 0.22, 0.06, BRASS),
    B(0.0, 1.4, 0.0, 0.5, 0.12, 0.3, WOOD_DARK),
], speed=1.1, tags=["small", "table"])

kind("birdcage", "Birdcage", (1.5, 3.0, 1.5), 50, [
    C(0.0, 0.0, 0.0, 1.4, 0.2, 1.4, BRASS),
    C(0.0, 0.2, 0.0, 1.3, 1.8, 1.3, GOLD, m="metal"),
    S(0.0, 1.6, 0.0, 1.32, 1.0, 1.32, GOLD, m="metal"),
    C(0.0, 2.5, 0.0, 0.1, 0.3, 0.1, BRASS),
    S(0.0, 2.75, 0.0, 0.3, 0.25, 0.3, BRASS),
    S(0.0, 0.85, 0.66, 0.36, 0.36, 0.08, YELLOW),
], tags=["tall"])

kind("umbrella_stand", "Umbrella stand", (1.1, 3.0, 1.1), 40, [
    C(0.0, 0.0, 0.0, 1.0, 1.8, 1.0, "#4a6a5a"),
    C(0.0, 1.8, 0.0, 1.06, 0.1, 1.06, BRASS),
    C(-0.2, 1.9, 0.1, 0.16, 0.9, 0.16, BLACK),
    C(0.22, 1.9, -0.12, 0.16, 0.7, 0.16, "#8a2a3a"),
    B(-0.2, 2.8, 0.1, 0.4, 0.14, 0.14, WOOD_DARK),
], speed=1.05, tags=["tall"])

kind("laundry_basket", "Laundry basket", (2.2, 1.8, 1.5), 50, [
    B(0.0, 0.0, 0.0, 2.1, 1.2, 1.4, "#c8a870", dec="wicker"),
    R(-0.4, 1.0, 0.0, 1.1, 0.6, 1.1, "#a8c8e0"),
    R(0.45, 1.05, -0.05, 0.9, 0.7, 0.9, "#f0d0d8"),
], tags=["small"])

kind("garden_gnome", "Garden gnome", (1.2, 2.2, 1.2), 40, [
    C(0.0, 0.0, 0.0, 1.0, 0.2, 1.0, "#8a8a80"),
    C(0.0, 0.2, 0.0, 0.8, 0.7, 0.8, BLUE),
    S(0.0, 0.8, 0.0, 0.8, 0.5, 0.7, RED),
    S(0.0, 1.0, 0.18, 0.5, 0.48, 0.42, "#f2c8a0"),
    S(0.0, 0.85, 0.22, 0.44, 0.42, 0.3, WHITE),
    K(0.0, 1.38, 0.0, 0.66, 0.8, 0.66, RED),
], speed=1.1, tags=["small", "garden"])

kind("watering_can", "Watering can", (1.8, 1.3, 0.9), 30, [
    C(0.0, 0.0, 0.0, 0.9, 0.9, 0.8, "#4a8a6a", m="metal"),
    B(0.68, 0.35, 0.0, 0.44, 0.16, 0.16, "#4a8a6a", m="metal"),
    C(0.82, 0.5, 0.0, 0.16, 0.28, 0.16, "#3a7a5a", m="metal"),
    B(-0.2, 0.9, 0.0, 0.14, 0.38, 0.14, "#3a7a5a", m="metal"),
    B(0.0, 1.16, 0.0, 0.58, 0.14, 0.12, "#3a7a5a", m="metal"),
], speed=1.12, tags=["small", "garden"])

kind("flower_pot", "Flower pot", (1.4, 1.6, 1.4), 30, [
    C(0.0, 0.0, 0.0, 1.0, 0.8, 1.0, TERRACOTTA),
    C(0.0, 0.8, 0.0, 1.1, 0.16, 1.1, "#a8542e"),
    S(-0.2, 0.85, 0.1, 0.62, 0.55, 0.62, "#e85a8a"),
    S(0.24, 0.9, -0.12, 0.55, 0.6, 0.55, YELLOW),
    S(0.0, 1.0, -0.2, 0.5, 0.55, 0.5, "#c86ad8"),
], speed=1.12, tags=["small", "garden", "plant"])

kind("wheelbarrow", "Wheelbarrow", (1.9, 1.9, 3.6), 80, [
    S(0.0, 0.0, 1.35, 0.22, 0.9, 0.9, BLACK),
    B(0.0, 0.32, 1.35, 0.3, 0.26, 0.3, IRON),
    B(-0.5, 0.0, -0.9, 0.16, 0.7, 0.16, IRON), B(0.5, 0.0, -0.9, 0.16, 0.7, 0.16, IRON),
    B(0.0, 0.7, 0.0, 1.8, 0.9, 2.2, "#3a7ac0", m="metal"),
    B(0.0, 1.6, 0.0, 1.5, 0.08, 1.9, SOIL),
    B(-0.6, 0.85, -1.45, 0.14, 0.14, 0.7, WOOD), B(0.6, 0.85, -1.45, 0.14, 0.14, 0.7, WOOD),
], speed=0.95, tags=["garden"])

kind("birdbath", "Birdbath", (1.9, 2.6, 1.9), 70, [
    C(0.0, 0.0, 0.0, 1.2, 0.3, 1.2, STONE),
    C(0.0, 0.3, 0.0, 0.5, 1.5, 0.5, STONE),
    C(0.0, 1.8, 0.0, 1.9, 0.5, 1.9, STONE),
    C(0.0, 2.3, 0.0, 1.5, 0.06, 1.5, "#7ab8d8"),
    S(0.4, 2.3, 0.2, 0.3, 0.3, 0.4, "#8a6a4a"),
], tags=["garden"])

kind("toaster", "Toaster", (1.5, 1.2, 1.0), 30, [
    R(0.0, 0.0, 0.0, 1.4, 1.0, 0.9, SILVER),
    B(-0.3, 1.0, 0.0, 0.25, 0.04, 0.6, BLACK), B(0.3, 1.0, 0.0, 0.25, 0.04, 0.6, BLACK),
    B(-0.3, 0.92, 0.0, 0.2, 0.22, 0.5, "#d8a868"),
    B(0.71, 0.5, 0.0, 0.06, 0.16, 0.3, BLACK),
], speed=1.12, tags=["small", "table"])

kind("pedal_bin", "Pedal bin", (1.3, 2.2, 1.3), 50, [
    C(0.0, 0.0, 0.0, 1.2, 1.9, 1.2, "#c8ccd0", m="metal"),
    C(0.0, 1.9, 0.0, 1.24, 0.2, 1.24, "#a8acb0", m="metal"),
    B(0.0, 0.0, 0.58, 0.5, 0.12, 0.12, BLACK),
], tags=["small"])

kind("television", "Old television", (2.6, 3.4, 2.2), 80, [
    B(-1.1, 0.0, -0.9, 0.2, 1.2, 0.2, WOOD_DARK), B(1.1, 0.0, -0.9, 0.2, 1.2, 0.2, WOOD_DARK),
    B(-1.1, 0.0, 0.9, 0.2, 1.2, 0.2, WOOD_DARK), B(1.1, 0.0, 0.9, 0.2, 1.2, 0.2, WOOD_DARK),
    B(0.0, 1.2, 0.0, 2.6, 0.2, 2.2, WOOD),
    B(0.0, 1.4, -0.1, 2.4, 1.8, 1.8, WOOD_RED),
    B(-0.25, 1.65, 0.81, 1.6, 1.3, 0.04, "#2a3a3a", m="glass"),
    C(0.8, 2.4, 0.82, 0.28, 0.28, 0.06, BRASS), C(0.8, 1.85, 0.82, 0.28, 0.28, 0.06, BRASS),
    C(-0.4, 3.2, -0.2, 0.1, 0.2, 0.1, SILVER), C(0.4, 3.2, -0.2, 0.1, 0.2, 0.1, SILVER),
], speed=0.88, tags=["table"])

kind("hatbox", "Hatbox", (1.6, 1.3, 1.6), 30, [
    C(0.0, 0.0, 0.0, 1.5, 1.0, 1.5, "#f0c0c8"),
    C(0.0, 1.0, 0.0, 1.58, 0.24, 1.58, "#e090a0"),
    B(0.0, 1.24, 0.0, 0.7, 0.06, 0.16, "#c03a5a"),
], speed=1.12, tags=["small"])


# ================================================================== toys
kind("teddy_bear", "Teddy bear", (2.4, 3.0, 1.9), 70, [
    R(-0.5, 0.0, 0.45, 0.7, 0.6, 0.9, "#a87a4a"), R(0.5, 0.0, 0.45, 0.7, 0.6, 0.9, "#a87a4a"),
    S(0.0, 0.0, -0.15, 1.7, 1.7, 1.4, "#a87a4a"),
    S(0.0, 0.5, 0.5, 0.9, 0.9, 0.3, "#d8b088"),
    S(-0.95, 0.75, 0.05, 0.5, 0.9, 0.5, "#a87a4a"), S(0.95, 0.75, 0.05, 0.5, 0.9, 0.5, "#a87a4a"),
    S(0.0, 1.55, 0.0, 1.2, 1.15, 1.1, "#a87a4a"),
    S(0.0, 1.8, 0.48, 0.5, 0.4, 0.3, "#d8b088"),
    S(0.0, 1.95, 0.65, 0.16, 0.12, 0.1, BLACK),
    S(-0.5, 2.5, 0.0, 0.42, 0.42, 0.3, "#a87a4a"), S(0.5, 2.5, 0.0, 0.42, 0.42, 0.3, "#a87a4a"),
    B(0.0, 1.38, 0.32, 0.8, 0.18, 0.5, RED),
], speed=0.95, tags=["plush"])

kind("toy_block", "Toy block", (1.8, 1.8, 1.8), 50, [
    B(0.0, 0.0, 0.0, 1.8, 1.8, 1.8, RED, dec=sign_decal("A", RED, WHITE)),
], speed=1.05, tags=["block"])

kind("toy_block_b", "Toy block", (1.8, 1.8, 1.8), 50, [
    B(0.0, 0.0, 0.0, 1.8, 1.8, 1.8, BLUE, dec=sign_decal("B", BLUE, YELLOW)),
], speed=1.05, tags=["block"])

kind("toy_block_c", "Toy block", (1.8, 1.8, 1.8), 50, [
    B(0.0, 0.0, 0.0, 1.8, 1.8, 1.8, GREEN, dec=sign_decal("C", GREEN, WHITE)),
], speed=1.05, tags=["block"])

kind("jack_in_box", "Jack-in-the-box", (2.0, 2.2, 1.8), 50, [
    B(0.0, 0.0, 0.0, 1.6, 1.6, 1.6, PURPLE, dec="party"),
    B(0.0, 1.6, 0.0, 1.7, 0.12, 1.7, YELLOW),
    S(0.85, 0.6, 0.0, 0.1, 0.4, 0.4, SILVER, m="metal"),
    B(0.95, 0.75, 0.0, 0.08, 0.5, 0.08, SILVER),
    S(0.0, 1.72, 0.0, 0.5, 0.45, 0.5, RED),
], speed=1.05, tags=["box"])

kind("rubber_duck", "Rubber duck", (1.6, 1.7, 2.0), 40, [
    S(0.0, 0.0, -0.15, 1.5, 1.0, 1.6, YELLOW),
    S(0.0, 0.75, 0.45, 0.9, 0.85, 0.85, YELLOW),
    B(0.0, 1.0, 0.85, 0.5, 0.18, 0.3, ORANGE),
    S(-0.25, 1.25, 0.8, 0.14, 0.14, 0.06, BLACK), S(0.25, 1.25, 0.8, 0.14, 0.14, 0.06, BLACK),
    B(0.0, 0.6, -0.95, 0.4, 0.3, 0.1, YELLOW),
], speed=1.08, tags=["plush"])

kind("toy_robot", "Wind-up robot", (1.9, 3.2, 1.4), 60, [
    B(-0.35, 0.0, 0.0, 0.45, 1.0, 0.6, SILVER, m="metal"),
    B(0.35, 0.0, 0.0, 0.45, 1.0, 0.6, SILVER, m="metal"),
    B(0.0, 1.0, 0.0, 1.3, 1.2, 0.9, "#7a8aa8", m="metal"),
    B(0.0, 1.35, 0.46, 0.7, 0.5, 0.04, "#2a3a4a", dec="neongrid"),
    B(-0.78, 1.2, 0.0, 0.26, 0.9, 0.3, SILVER, m="metal"),
    B(0.78, 1.2, 0.0, 0.26, 0.9, 0.3, SILVER, m="metal"),
    B(0.0, 2.2, 0.0, 0.9, 0.7, 0.8, "#7a8aa8", m="metal"),
    B(-0.2, 2.45, 0.41, 0.2, 0.16, 0.04, "#7affd8", m="neon"),
    B(0.2, 2.45, 0.41, 0.2, 0.16, 0.04, "#7affd8", m="neon"),
    C(0.0, 2.9, 0.0, 0.08, 0.2, 0.08, SILVER),
    S(0.0, 3.0, 0.0, 0.2, 0.2, 0.2, RED, m="neon"),
    B(0.0, 1.4, -0.55, 0.12, 0.12, 0.2, BRASS),
    B(0.0, 1.32, -0.63, 0.5, 0.28, 0.06, BRASS),
], tags=["robot"])

kind("toy_drum", "Toy drum", (1.9, 1.5, 1.9), 50, [
    C(0.0, 0.0, 0.0, 1.8, 0.14, 1.8, YELLOW),
    C(0.0, 0.14, 0.0, 1.7, 0.9, 1.7, RED, dec="harlequin", wrap=True),
    C(0.0, 1.04, 0.0, 1.8, 0.14, 1.8, YELLOW),
    C(0.0, 1.18, 0.0, 1.66, 0.04, 1.66, WHITE),
    B(-0.3, 1.22, 0.1, 0.12, 0.12, 0.9, WOOD_LIGHT),
    B(0.3, 1.22, -0.1, 0.12, 0.12, 0.9, WOOD_LIGHT),
], speed=1.05, tags=["box"])

kind("rocking_horse", "Rocking horse", (1.2, 3.4, 3.6), 80, [
    B(-0.45, 0.0, 0.0, 0.2, 0.25, 3.5, WOOD_DARK), B(0.45, 0.0, 0.0, 0.2, 0.25, 3.5, WOOD_DARK),
    B(-0.4, 0.25, 0.9, 0.18, 1.1, 0.18, WOOD), B(0.4, 0.25, 0.9, 0.18, 1.1, 0.18, WOOD),
    B(-0.4, 0.25, -0.9, 0.18, 1.1, 0.18, WOOD), B(0.4, 0.25, -0.9, 0.18, 1.1, 0.18, WOOD),
    R(0.0, 1.35, 0.0, 0.9, 0.9, 2.3, WHITE),
    B(0.0, 2.25, 0.05, 0.94, 0.12, 0.7, RED),
    R(0.0, 2.0, 1.05, 0.7, 1.2, 0.6, WHITE),
    R(0.0, 2.7, 1.35, 0.6, 0.55, 0.9, WHITE),
    B(0.0, 2.25, 0.82, 0.16, 0.9, 0.2, "#5a3a2a"),
    B(0.0, 1.5, -1.25, 0.2, 0.9, 0.2, "#5a3a2a"),
    B(-0.32, 2.85, 1.55, 0.04, 0.12, 0.12, BLACK), B(0.32, 2.85, 1.55, 0.04, 0.12, 0.12, BLACK),
], speed=0.92, tags=["plush"])

kind("beach_ball", "Beach ball", (1.8, 1.8, 1.8), 40, [
    S(0.0, 0.0, 0.0, 1.8, 1.8, 1.8, WHITE, dec="sp_rainbow_gores", wrap=True),
], speed=1.1, tags=["ball"])

kind("toy_rocket", "Toy rocket", (1.6, 3.8, 1.6), 60, [
    B(-0.65, 0.0, 0.0, 0.3, 0.9, 0.12, RED), B(0.65, 0.0, 0.0, 0.3, 0.9, 0.12, RED),
    B(0.0, 0.0, -0.65, 0.12, 0.9, 0.3, RED), B(0.0, 0.0, 0.65, 0.12, 0.9, 0.3, RED),
    C(0.0, 0.0, 0.0, 1.0, 2.6, 1.0, WHITE, m="metal"),
    C(0.0, 1.5, 0.0, 1.04, 0.3, 1.04, BLUE),
    S(0.0, 1.9, 0.48, 0.4, 0.4, 0.1, "#8ad8ff", m="glass"),
    K(0.0, 2.6, 0.0, 1.0, 1.2, 1.0, RED),
], tags=["tall"])

kind("spinning_top", "Spinning top", (1.7, 1.9, 1.7), 40, [
    K(0.0, 0.0, 0.0, 0.5, 0.4, 0.5, SILVER),
    C(0.0, 0.4, 0.0, 1.6, 0.5, 1.6, ORANGE, dec="sp26_gores", wrap=True),
    K(0.0, 0.9, 0.0, 1.5, 0.7, 1.5, TEAL),
    C(0.0, 1.5, 0.0, 0.16, 0.4, 0.16, WOOD_LIGHT),
], speed=1.1, tags=["ball"])

kind("gift_box", "Gift box", (1.9, 1.8, 1.9), 50, [
    B(0.0, 0.0, 0.0, 1.8, 1.3, 1.8, "#3aa07a"),
    B(0.0, 1.3, 0.0, 1.9, 0.3, 1.9, "#2a8a6a"),
    B(0.0, 0.02, 0.0, 0.3, 1.3, 1.84, RED),
    B(0.0, 0.03, 0.0, 1.84, 1.28, 0.3, RED),
    B(0.0, 1.6, 0.0, 0.32, 0.04, 1.9, RED),
    S(-0.25, 1.6, 0.0, 0.5, 0.2, 0.36, RED), S(0.25, 1.6, 0.0, 0.5, 0.2, 0.36, RED),
], speed=1.05, tags=["box"])

kind("toy_soldier", "Toy soldier", (1.3, 3.6, 1.1), 60, [
    C(0.0, 0.0, 0.0, 1.2, 0.2, 1.0, GREEN),
    B(-0.22, 0.2, 0.0, 0.36, 1.1, 0.4, "#1a2a5a"), B(0.22, 0.2, 0.0, 0.36, 1.1, 0.4, "#1a2a5a"),
    B(0.0, 1.3, 0.0, 0.9, 1.0, 0.55, RED),
    B(0.0, 1.85, 0.29, 0.1, 0.4, 0.04, GOLD),
    B(-0.54, 1.35, 0.0, 0.2, 0.85, 0.24, RED), B(0.54, 1.35, 0.0, 0.2, 0.85, 0.24, RED),
    S(0.0, 2.3, 0.0, 0.6, 0.6, 0.55, "#f2c8a0"),
    C(0.0, 2.7, 0.0, 0.62, 0.9, 0.55, BLACK),
], speed=1.0, tags=["tall"])

kind("plush_dino", "Plush dinosaur", (2.0, 2.8, 3.4), 80, [
    R(-0.45, 0.0, 0.2, 0.6, 0.7, 0.6, GREEN), R(0.45, 0.0, 0.2, 0.6, 0.7, 0.6, GREEN),
    S(0.0, 0.3, -0.1, 1.6, 1.5, 1.9, GREEN),
    S(0.0, 0.5, -1.1, 0.8, 0.7, 1.0, GREEN),
    S(0.0, 1.4, 0.8, 0.8, 1.1, 0.8, GREEN),
    S(0.0, 2.0, 1.1, 0.95, 0.75, 1.1, GREEN),
    S(-0.3, 2.35, 1.55, 0.18, 0.18, 0.08, BLACK), S(0.3, 2.35, 1.55, 0.18, 0.18, 0.08, BLACK),
    K(0.0, 1.7, -0.1, 0.36, 0.5, 0.36, YELLOW), K(0.0, 1.55, -0.6, 0.3, 0.42, 0.3, YELLOW),
    S(0.0, 0.7, 0.4, 0.95, 0.9, 0.7, "#a8e070"),
], speed=0.95, tags=["plush"])

kind("board_games", "Stack of board games", (2.2, 1.4, 1.6), 50, [
    B(0.0, 0.0, 0.0, 2.1, 0.42, 1.5, BLUE, dec=sign_decal("SNAKES", BLUE, YELLOW, 2.5)),
    B(0.05, 0.42, -0.02, 2.0, 0.4, 1.44, RED, dec=sign_decal("CASTLES", RED, WHITE, 2.5)),
    B(-0.06, 0.82, 0.03, 1.9, 0.38, 1.38, GREEN, dec=sign_decal("BLOCKOPOLY", GREEN, WHITE, 2.5)),
], speed=1.08, tags=["box"])

kind("toy_car", "Pedal car", (1.7, 1.7, 2.8), 70, [
    S(-0.7, 0.0, 0.85, 0.26, 0.6, 0.6, BLACK), S(0.7, 0.0, 0.85, 0.26, 0.6, 0.6, BLACK),
    S(-0.7, 0.0, -0.85, 0.26, 0.6, 0.6, BLACK), S(0.7, 0.0, -0.85, 0.26, 0.6, 0.6, BLACK),
    R(0.0, 0.3, 0.0, 1.3, 0.7, 2.7, RED),
    B(0.0, 1.0, -0.5, 1.0, 0.1, 0.9, BLACK),
    B(0.0, 1.0, 0.65, 1.2, 0.5, 0.9, RED),
    B(0.0, 1.5, 0.3, 1.1, 0.12, 0.08, "#8ad8ff", m="glass"),
    C(0.0, 1.0, 0.1, 0.5, 0.06, 0.5, BLACK),
    B(-0.4, 0.7, 1.36, 0.3, 0.2, 0.04, YELLOW, m="neon"),
    B(0.4, 0.7, 1.36, 0.3, 0.2, 0.04, YELLOW, m="neon"),
], tags=["box"])

kind("ball_pit_ball", "Big ball", (1.6, 1.6, 1.6), 40, [
    S(0.0, 0.0, 0.0, 1.6, 1.6, 1.6, PINK),
], speed=1.12, tags=["ball"])

kind("xylophone", "Xylophone", (2.4, 1.4, 1.4), 50, [
    B(-0.9, 0.0, 0.0, 0.2, 0.7, 1.3, WOOD), B(0.9, 0.0, 0.0, 0.2, 0.7, 1.3, WOOD),
    B(0.0, 0.7, 0.0, 2.3, 0.12, 1.3, WOOD_LIGHT),
    B(-0.84, 0.82, 0.0, 0.26, 0.16, 1.2, RED), B(-0.5, 0.82, 0.0, 0.26, 0.16, 1.1, ORANGE),
    B(-0.17, 0.82, 0.0, 0.26, 0.16, 1.0, YELLOW), B(0.17, 0.82, 0.0, 0.26, 0.16, 0.9, GREEN),
    B(0.5, 0.82, 0.0, 0.26, 0.16, 0.8, BLUE), B(0.84, 0.82, 0.0, 0.26, 0.16, 0.7, PURPLE),
    S(0.3, 1.0, 0.3, 0.3, 0.3, 0.3, RED),
], speed=1.06, tags=["box"])


# ============================================================== megamart
kind("cereal_box", "Cereal box", (1.4, 2.1, 0.7), 30, [
    B(0.0, 0.0, 0.0, 1.4, 2.0, 0.6, ORANGE, dec=sign_decal("CRUNCH O's", ORANGE, "#5a2a0a", 0.7)),
    B(0.0, 2.0, 0.0, 1.3, 0.08, 0.5, "#d8701a"),
], speed=1.12, tags=["shelf", "food"])

kind("watermelon", "Watermelon", (1.7, 1.3, 2.1), 40, [
    S(0.0, 0.0, 0.0, 1.6, 1.3, 2.1, "#2a7a2a", dec="jl_melon", wrap=True),
], speed=1.08, tags=["food", "produce"])

kind("pumpkin", "Pumpkin", (1.9, 1.8, 1.9), 50, [
    M("pumpkin", 0.0, 0.0, 0.0, 1.9, 1.5, 1.9, ORANGE),
    C(0.0, 1.45, 0.0, 0.2, 0.35, 0.2, "#4a6a2a"),
], speed=1.05, tags=["food", "produce"])

kind("trolley", "Shopping trolley", (2.0, 3.2, 3.4), 80, [
    S(-0.7, 0.0, 1.2, 0.12, 0.36, 0.36, BLACK), S(0.7, 0.0, 1.2, 0.12, 0.36, 0.36, BLACK),
    S(-0.7, 0.0, -1.2, 0.12, 0.36, 0.36, BLACK), S(0.7, 0.0, -1.2, 0.12, 0.36, 0.36, BLACK),
    B(0.0, 0.36, 0.0, 1.6, 0.12, 2.6, SILVER, m="metal"),
    B(-0.7, 0.48, 1.2, 0.1, 1.1, 0.1, SILVER, m="metal"), B(0.7, 0.48, 1.2, 0.1, 1.1, 0.1, SILVER, m="metal"),
    B(-0.7, 0.48, -1.2, 0.1, 1.1, 0.1, SILVER, m="metal"), B(0.7, 0.48, -1.2, 0.1, 1.1, 0.1, SILVER, m="metal"),
    B(0.0, 1.58, 0.15, 1.9, 1.3, 2.9, "#c8ccd0", m="metal", dec="netting"),
    B(0.0, 2.88, -1.35, 1.9, 0.12, 0.12, RED),
    B(-0.85, 2.9, -1.0, 0.1, 0.08, 0.6, SILVER, m="metal"), B(0.85, 2.9, -1.0, 0.1, 0.08, 0.6, SILVER, m="metal"),
], speed=0.92, tags=["floor"])

kind("soda_bottle", "Giant soda", (0.9, 2.6, 0.9), 30, [
    C(0.0, 0.0, 0.0, 0.85, 1.6, 0.85, "#c82a2a", dec="cola", wrap=True),
    K(0.0, 1.6, 0.0, 0.84, 0.6, 0.84, "#c82a2a"),
    C(0.0, 2.2, 0.0, 0.3, 0.26, 0.3, "#c82a2a"),
    C(0.0, 2.46, 0.0, 0.34, 0.14, 0.34, WHITE),
], speed=1.12, tags=["shelf", "food"])

kind("flour_sack", "Sack of flour", (1.6, 2.0, 1.1), 40, [
    R(0.0, 0.0, 0.0, 1.5, 1.6, 1.0, "#e8dcc0", dec=sign_decal("FLOUR", "#e8dcc0", "#6a4a2a", 1.5)),
    R(0.0, 1.6, 0.0, 0.9, 0.4, 0.6, "#d8ccb0"),
], speed=1.06, tags=["food"])

kind("paint_can", "Paint can", (1.3, 1.6, 1.3), 30, [
    C(0.0, 0.0, 0.0, 1.2, 1.3, 1.2, SILVER, m="metal"),
    C(0.0, 0.3, 0.0, 1.24, 0.7, 1.24, "#3a8ad8", dec=sign_decal("SKY BLUE", "#3a8ad8", WHITE, 1.4)),
    C(0.0, 1.3, 0.0, 1.0, 0.1, 1.0, "#3a8ad8"),
    B(0.0, 1.4, 0.0, 1.0, 0.08, 0.08, IRON),
], speed=1.1, tags=["shelf"])

kind("traffic_cone", "Traffic cone", (1.5, 2.3, 1.5), 40, [
    B(0.0, 0.0, 0.0, 1.5, 0.2, 1.5, ORANGE),
    K(0.0, 0.2, 0.0, 1.2, 2.1, 1.2, ORANGE),
    C(0.0, 0.9, 0.0, 0.84, 0.3, 0.84, WHITE),
], speed=1.1, tags=["floor"])

kind("bin", "Bin", (1.7, 2.8, 1.7), 60, [
    C(0.0, 0.0, 0.0, 1.6, 2.4, 1.6, "#2a6a4a"),
    C(0.0, 2.4, 0.0, 1.7, 0.3, 1.7, "#1a5a3a"),
    B(0.0, 1.0, 0.72, 0.6, 0.6, 0.06, WHITE, dec=sign_decal("RECYCLE", WHITE, "#2a6a4a", 1.0)),
], tags=["floor"])

kind("toilet_rolls", "Pack of toilet rolls", (1.9, 1.9, 1.9), 40, [
    B(0.0, 0.0, 0.0, 1.8, 1.8, 1.8, "#e8f0f8", dec=sign_decal("SOFT 24", "#e8f0f8", "#3a6ab0", 1.0)),
    C(-0.45, 1.8, -0.45, 0.8, 0.06, 0.8, WHITE), C(0.45, 1.8, -0.45, 0.8, 0.06, 0.8, WHITE),
    C(-0.45, 1.8, 0.45, 0.8, 0.06, 0.8, WHITE), C(0.45, 1.8, 0.45, 0.8, 0.06, 0.8, WHITE),
], speed=1.05, tags=["shelf"])

kind("fire_extinguisher", "Fire extinguisher", (0.9, 2.3, 0.9), 40, [
    C(0.0, 0.0, 0.0, 0.8, 1.7, 0.8, RED, m="metal"),
    S(0.0, 1.5, 0.0, 0.8, 0.45, 0.8, RED, m="metal"),
    C(0.0, 1.85, 0.0, 0.24, 0.2, 0.24, BLACK),
    B(0.0, 2.05, 0.0, 0.5, 0.1, 0.16, BLACK),
    B(0.0, 0.7, 0.4, 0.5, 0.5, 0.06, WHITE, dec=sign_decal("FIRE", WHITE, RED, 1.0)),
], speed=1.12, tags=["floor"])

kind("wet_floor", "Wet floor sign", (1.5, 2.5, 1.2), 40, [
    B(0.0, 0.0, 0.2, 1.4, 2.3, 0.14, YELLOW, dec=sign_decal("CAUTION WET FLOOR", YELLOW, BLACK, 0.6)),
    B(0.0, 0.0, -0.3, 1.4, 2.3, 0.14, YELLOW),
    B(0.0, 2.3, -0.05, 1.0, 0.18, 0.36, YELLOW),
], speed=1.08, tags=["floor"])

kind("basket", "Shopping basket", (1.8, 1.8, 1.3), 30, [
    B(0.0, 0.0, 0.0, 1.7, 1.0, 1.2, RED, dec="netting"),
    B(-0.5, 1.0, 0.0, 0.1, 0.7, 0.1, BLACK), B(0.5, 1.0, 0.0, 0.1, 0.7, 0.1, BLACK),
    B(0.0, 1.62, 0.0, 1.14, 0.1, 0.08, BLACK),
    S(-0.3, 0.75, 0.0, 0.6, 0.55, 0.6, "#e04040"),
    S(0.32, 0.8, 0.1, 0.5, 0.45, 0.5, YELLOW),
], speed=1.1, tags=["floor"])

kind("water_cooler", "Water cooler", (1.5, 4.4, 1.5), 60, [
    B(0.0, 0.0, 0.0, 1.4, 2.8, 1.4, WHITE),
    B(0.0, 1.8, 0.72, 0.5, 0.2, 0.06, "#3a8ad8"),
    B(0.0, 1.4, 0.71, 0.8, 0.12, 0.08, "#a8acb0"),
    C(0.0, 2.8, 0.0, 1.2, 1.4, 1.2, "#8ac8f0", m="glass"),
    C(0.0, 4.2, 0.0, 0.5, 0.2, 0.5, "#6aa8d8", m="glass"),
], tags=["tall"])

kind("box_pallet", "Pallet of boxes", (3.0, 2.9, 3.0), 100, [
    B(-1.2, 0.0, 0.0, 0.5, 0.4, 3.0, WOOD_LIGHT), B(1.2, 0.0, 0.0, 0.5, 0.4, 3.0, WOOD_LIGHT),
    B(0.0, 0.0, 0.0, 0.5, 0.4, 3.0, WOOD_LIGHT),
    B(0.0, 0.4, 0.0, 3.0, 0.1, 3.0, WOOD),
    B(-0.72, 0.5, -0.72, 1.4, 1.2, 1.4, "#c8a070", dec="crate_logo"),
    B(0.72, 0.5, -0.72, 1.4, 1.2, 1.4, "#c8a070"),
    B(-0.72, 0.5, 0.72, 1.4, 1.2, 1.4, "#c8a070"),
    B(0.72, 0.5, 0.72, 1.4, 1.2, 1.4, "#c8a070", dec="crate_logo"),
    B(-0.35, 1.7, 0.0, 1.4, 1.2, 2.1, "#b89060"),
], speed=0.86, tags=["floor"])

kind("cash_register", "Till", (1.7, 1.5, 1.4), 50, [
    B(0.0, 0.0, 0.0, 1.6, 0.6, 1.3, "#5a5e66", m="metal"),
    B(0.0, 0.6, -0.15, 1.4, 0.5, 0.9, "#3a3e44", m="metal"),
    B(0.0, 0.62, 0.45, 1.2, 0.08, 0.4, "#a8acb0", dec="keys"),
    B(0.0, 1.1, -0.3, 0.9, 0.36, 0.1, "#2a3a2a", dec=sign_decal("$9.99", "#1a2a1a", "#7aff8a", 2.5)),
], speed=1.08, tags=["table"])

kind("cheese_wheel", "Cheese wheel", (1.8, 1.1, 1.8), 40, [
    C(0.0, 0.0, 0.0, 1.8, 1.0, 1.8, "#f0c840"),
    C(0.0, 1.0, 0.0, 1.5, 0.06, 1.5, "#e8b830"),
], speed=1.1, tags=["food"])


# ================================================================ museum
kind("marble_bust", "Marble bust", (1.5, 3.6, 1.5), 60, [
    B(0.0, 0.0, 0.0, 1.4, 0.3, 1.4, STONE),
    B(0.0, 0.3, 0.0, 1.0, 1.8, 1.0, MARBLE),
    B(0.0, 2.1, 0.0, 1.3, 0.2, 1.3, STONE),
    S(0.0, 2.3, 0.0, 1.2, 0.6, 0.8, MARBLE),
    S(0.0, 2.7, 0.0, 0.7, 0.85, 0.75, MARBLE),
    B(0.0, 2.95, 0.36, 0.12, 0.26, 0.12, MARBLE),
    B(0.0, 0.9, 0.51, 0.7, 0.3, 0.04, GOLD, dec=sign_decal("AUGUSTUS", GOLD, BLACK, 2.3)),
], tags=["statue"])

kind("urn", "Urn", (1.5, 2.6, 1.5), 50, [
    C(0.0, 0.0, 0.0, 0.8, 0.3, 0.8, BRONZE, m="metal"),
    S(0.0, 0.2, 0.0, 1.5, 1.6, 1.5, BRONZE, m="metal"),
    C(0.0, 1.7, 0.0, 0.6, 0.5, 0.6, BRONZE, m="metal"),
    C(0.0, 2.2, 0.0, 0.9, 0.2, 0.9, GOLD, m="metal"),
], tags=["vase"])

kind("amphora", "Amphora", (1.4, 3.0, 1.4), 50, [
    K(0.0, 0.0, 0.0, 0.5, 0.6, 0.5, TERRACOTTA),
    S(0.0, 0.3, 0.0, 1.3, 1.8, 1.3, TERRACOTTA, dec="sp_knotband", wrap=True),
    C(0.0, 2.0, 0.0, 0.5, 0.7, 0.5, TERRACOTTA),
    C(0.0, 2.7, 0.0, 0.7, 0.2, 0.7, "#a8542e"),
    B(-0.5, 1.8, 0.0, 0.14, 0.8, 0.14, TERRACOTTA), B(0.5, 1.8, 0.0, 0.14, 0.8, 0.14, TERRACOTTA),
    B(0.0, 2.5, 0.0, 1.18, 0.14, 0.12, TERRACOTTA),
], tags=["vase"])

kind("armour", "Suit of armour", (2.0, 6.0, 1.6), 100, [
    B(0.0, 0.0, 0.0, 1.8, 0.3, 1.4, STONE),
    B(-0.32, 0.3, 0.0, 0.5, 2.1, 0.6, SILVER, m="metal"),
    B(0.32, 0.3, 0.0, 0.5, 2.1, 0.6, SILVER, m="metal"),
    B(0.0, 2.4, 0.0, 1.3, 1.7, 0.85, SILVER, m="metal"),
    B(0.0, 2.6, 0.43, 0.8, 1.1, 0.04, "#c8ccd0", m="metal"),
    S(-0.7, 3.6, 0.0, 0.6, 0.5, 0.6, SILVER, m="metal"), S(0.7, 3.6, 0.0, 0.6, 0.5, 0.6, SILVER, m="metal"),
    B(-0.82, 2.3, 0.0, 0.32, 1.3, 0.36, SILVER, m="metal"),
    B(0.82, 2.3, 0.0, 0.32, 1.3, 0.36, SILVER, m="metal"),
    B(0.0, 4.1, 0.0, 0.8, 0.9, 0.8, SILVER, m="metal"),
    B(0.0, 4.45, 0.41, 0.6, 0.12, 0.04, BLACK),
    K(0.0, 5.0, 0.0, 0.5, 0.6, 0.5, SILVER, m="metal"),
    B(0.0, 5.6, 0.0, 0.1, 0.4, 0.5, RED),
    B(0.86, 0.3, 0.38, 0.1, 3.4, 0.1, IRON),
], speed=0.84, tags=["statue", "tall"])

kind("globe", "Globe", (1.9, 3.4, 1.9), 60, [
    C(0.0, 0.0, 0.0, 1.4, 0.2, 1.4, WOOD_DARK),
    C(0.0, 0.2, 0.0, 0.26, 1.3, 0.26, WOOD),
    C(0.0, 1.5, 0.0, 1.0, 0.14, 1.0, BRASS),
    S(0.0, 1.62, 0.0, 1.6, 1.6, 1.6, "#3a6ab0", dec="xm_compass", wrap=True),
    B(0.0, 1.5, -0.85, 0.12, 1.9, 0.12, BRASS),
], tags=["tall"])

kind("stanchion", "Rope post", (0.9, 3.3, 0.9), 40, [
    C(0.0, 0.0, 0.0, 0.9, 0.2, 0.9, GOLD, m="metal"),
    C(0.0, 0.2, 0.0, 0.26, 2.6, 0.26, GOLD, m="metal"),
    S(0.0, 2.8, 0.0, 0.42, 0.42, 0.42, GOLD, m="metal"),
], speed=1.1, tags=["post"])

kind("fern", "Potted fern", (1.9, 3.2, 1.9), 50, [
    C(0.0, 0.0, 0.0, 1.3, 1.3, 1.3, "#e8e4dc"),
    C(0.0, 1.3, 0.0, 1.4, 0.16, 1.4, STONE),
    K(0.0, 1.3, 0.0, 1.9, 1.9, 1.9, LEAF),
    K(0.0, 2.0, 0.0, 1.3, 1.2, 1.3, LEAF_DARK),
], tags=["plant"])

kind("statuette", "Statuette", (1.3, 3.2, 1.3), 50, [
    B(0.0, 0.0, 0.0, 1.2, 1.0, 1.2, "#3a3a40"),
    B(0.0, 1.0, 0.0, 0.8, 0.2, 0.8, GOLD, m="metal"),
    C(0.0, 1.2, 0.0, 0.5, 1.0, 0.4, BRONZE, m="metal"),
    S(0.0, 2.1, 0.0, 0.7, 0.4, 0.5, BRONZE, m="metal"),
    S(0.0, 2.45, 0.0, 0.4, 0.45, 0.4, BRONZE, m="metal"),
    B(0.36, 2.2, 0.0, 0.14, 0.9, 0.14, BRONZE, m="metal"),
], tags=["statue"])

kind("mummy_case", "Mummy case", (2.0, 5.8, 1.5), 100, [
    B(0.0, 0.0, 0.0, 2.0, 0.3, 1.4, SAND),
    R(0.0, 0.3, 0.0, 1.5, 4.6, 1.2, GOLD),
    R(0.0, 0.5, 0.06, 1.3, 3.2, 1.2, LAPIS, dec="sp_scales"),
    R(0.0, 3.7, 0.08, 1.2, 1.4, 1.2, GOLD),
    B(0.0, 4.2, 0.69, 0.7, 0.7, 0.04, "#d8a868"),
    B(0.0, 4.9, 0.0, 1.6, 0.9, 1.0, LAPIS),
    B(0.0, 3.3, 0.66, 0.9, 0.2, 0.04, RED),
], speed=0.84, tags=["tall"])

kind("meteorite", "Meteorite", (2.2, 1.8, 2.0), 80, [
    B(0.0, 0.0, 0.0, 2.1, 0.3, 1.9, "#3a3a40"),
    S(0.0, 0.3, 0.0, 1.9, 1.5, 1.7, "#4a4048", m="metal"),
    S(0.3, 0.9, 0.3, 0.6, 0.5, 0.6, "#ff8a3a", m="neon"),
], speed=0.95, tags=["rock"])

kind("treasure_chest", "Treasure chest", (2.5, 2.2, 1.7), 80, [
    B(0.0, 0.0, 0.0, 2.4, 1.2, 1.6, WOOD_RED, dec="planks"),
    B(0.0, 1.2, 0.0, 2.4, 0.6, 1.6, WOOD_RED),
    B(0.0, 1.8, 0.0, 2.2, 0.3, 1.4, WOOD_RED),
    B(-1.0, 0.02, 0.0, 0.16, 1.8, 1.64, GOLD, m="metal"), B(1.0, 0.02, 0.0, 0.16, 1.8, 1.64, GOLD, m="metal"),
    B(0.0, 0.9, 0.82, 0.4, 0.5, 0.04, GOLD, m="metal"),
    S(-0.3, 1.82, 0.0, 0.5, 0.36, 0.5, GOLD, m="metal"), S(0.35, 1.82, 0.1, 0.42, 0.3, 0.42, GOLD, m="metal"),
], speed=0.92, tags=["box"])

kind("canopic_jar", "Canopic jar", (1.0, 1.9, 1.0), 30, [
    C(0.0, 0.0, 0.0, 0.9, 1.2, 0.9, "#e8dcc0"),
    C(0.0, 0.3, 0.0, 0.94, 0.5, 0.94, LAPIS, dec="sp_ogham"),
    S(0.0, 1.15, 0.0, 0.8, 0.75, 0.8, GOLD),
], speed=1.12, tags=["vase", "small"])

kind("dino_egg", "Dinosaur egg", (1.5, 2.2, 1.5), 50, [
    C(0.0, 0.0, 0.0, 1.4, 0.3, 1.4, "#3a3a40"),
    M("egg", 0.0, 0.3, 0.0, 1.3, 1.85, 1.3, "#d8c8a0", dec="ea24_speckle"),
], speed=1.05, tags=["rock"])

kind("totem", "Totem pole", (1.7, 5.6, 1.6), 100, [
    B(0.0, 0.0, 0.0, 1.4, 1.6, 1.4, WOOD_RED),
    B(0.0, 0.7, 0.72, 1.0, 0.5, 0.04, "#2a8a7a"),
    B(0.0, 1.6, 0.0, 1.4, 1.6, 1.4, WOOD),
    B(0.0, 2.2, 0.72, 0.8, 0.6, 0.04, YELLOW),
    B(0.0, 3.2, 0.0, 1.4, 1.6, 1.4, WOOD_RED),
    B(0.0, 3.8, 0.72, 0.9, 0.5, 0.04, "#2a8a7a"),
    B(0.0, 4.8, 0.0, 1.7, 0.4, 1.0, "#2a8a7a"),
    B(0.0, 5.2, 0.0, 1.0, 0.4, 0.9, WOOD),
], speed=0.86, tags=["tall", "statue"])

kind("ammonite", "Fossil", (1.9, 2.4, 1.0), 50, [
    B(0.0, 0.0, 0.0, 1.6, 0.4, 0.9, "#3a3a40"),
    S(0.0, 0.4, 0.0, 1.8, 1.9, 0.5, "#c8b090", dec="sp_snail"),
], speed=1.0, tags=["rock"])

kind("museum_bench", "Bench", (3.6, 1.6, 1.4), 80, [
    B(-1.5, 0.0, 0.0, 0.3, 1.0, 1.2, IRON), B(1.5, 0.0, 0.0, 0.3, 1.0, 1.2, IRON),
    B(0.0, 1.0, 0.0, 3.6, 0.3, 1.4, "#5a3a22"),
    R(0.0, 1.3, 0.0, 3.3, 0.3, 1.2, "#7a2a2a"),
], speed=0.9, tags=["sit"])

kind("vase", "Ming vase", (1.3, 2.4, 1.3), 40, [
    C(0.0, 0.0, 0.0, 0.7, 0.2, 0.7, WHITE),
    S(0.0, 0.1, 0.0, 1.3, 1.5, 1.3, WHITE, dec="sp26_quarters", wrap=True),
    C(0.0, 1.5, 0.0, 0.5, 0.7, 0.5, "#2a5ab0"),
    C(0.0, 2.2, 0.0, 0.7, 0.2, 0.7, WHITE),
], speed=1.08, tags=["vase", "small"])


# ================================================================ academy
SOOT = "#26242c"
BREW = "#6ae07a"
VELVET = "#5a2a7a"
PARCH = "#e8dcb8"
OWL_BROWN = "#8a6a4a"
OWL_LIGHT = "#d8c4a0"

kind("cauldron", "Cauldron", (2.2, 2.0, 2.2), 70, [
    B(-0.72, 0.0, -0.62, 0.3, 0.42, 0.3, SOOT), B(0.72, 0.0, -0.62, 0.3, 0.42, 0.3, SOOT),
    B(0.0, 0.0, 0.8, 0.3, 0.42, 0.3, SOOT),
    S(0.0, 0.2, 0.0, 2.2, 1.55, 2.2, SOOT, m="metal"),
    C(0.0, 1.42, 0.0, 1.76, 0.3, 1.76, "#34323c", m="metal"),
    C(0.0, 1.6, 0.0, 1.5, 0.16, 1.5, BREW, m="neon"),
    S(0.3, 1.66, -0.24, 0.42, 0.32, 0.42, "#a8ffb4", m="neon"),
    B(-0.44, 1.6, 0.34, 0.14, 0.4, 0.14, WOOD_LIGHT),
], speed=0.92, tags=["small"])

kind("spellbooks", "Pile of spellbooks", (1.7, 1.6, 1.3), 35, [
    B(0.0, 0.0, 0.0, 1.6, 0.42, 1.2, "#5a2a7a"),
    B(0.0, 0.08, 0.61, 1.2, 0.26, 0.04, GOLD),
    B(0.05, 0.42, -0.03, 1.44, 0.38, 1.1, "#2a5a3a"),
    B(-0.06, 0.8, 0.02, 1.3, 0.4, 1.04, "#7a2a2a"),
    B(-0.06, 0.88, 0.555, 0.9, 0.22, 0.04, GOLD),
    B(0.04, 1.2, 0.0, 1.1, 0.3, 0.9, "#2a3a6a"),
    C(0.3, 1.5, 0.1, 0.22, 0.1, 0.22, "#f4ecd0"),
], speed=1.1, tags=["small", "table"])

kind("crystal_ball", "Crystal ball", (1.3, 1.8, 1.3), 30, [
    C(0.0, 0.0, 0.0, 1.0, 0.3, 1.0, BRASS, m="metal"),
    C(0.0, 0.3, 0.0, 0.5, 0.36, 0.5, BRASS, m="metal"),
    R(0.0, 0.62, 0.0, 1.06, 0.22, 1.06, VELVET),
    S(0.0, 0.66, 0.0, 1.14, 1.14, 1.14, "#b8a8ff", m="glass", a=0.7),
    S(0.0, 0.98, 0.0, 0.46, 0.46, 0.46, "#e8d8ff", m="neon"),
], speed=1.12, tags=["small", "table"])

kind("potion_rack", "Rack of potions", (2.3, 1.7, 1.0), 40, [
    B(0.0, 0.0, 0.0, 2.3, 0.2, 1.0, WOOD_DARK),
    B(-1.05, 0.2, 0.0, 0.2, 1.0, 1.0, WOOD_DARK), B(1.05, 0.2, 0.0, 0.2, 1.0, 1.0, WOOD_DARK),
    B(0.0, 0.84, -0.3, 1.9, 0.12, 0.3, WOOD),
    C(-0.6, 0.2, 0.15, 0.5, 0.7, 0.5, "#d84a7a", m="glass", a=0.8),
    C(0.0, 0.2, 0.15, 0.5, 0.9, 0.5, "#4ab8e8", m="glass", a=0.8),
    C(0.6, 0.2, 0.15, 0.5, 0.6, 0.5, "#8ad84a", m="glass", a=0.8),
    C(-0.6, 0.96, -0.3, 0.3, 0.5, 0.3, "#f2c230", m="glass", a=0.8),
    C(0.4, 0.96, -0.3, 0.3, 0.7, 0.3, "#b46aff", m="glass", a=0.8),
], speed=1.08, tags=["small", "table"])

kind("potion_bottle", "Potion bottle", (1.1, 2.0, 1.1), 30, [
    S(0.0, 0.0, 0.0, 1.1, 1.1, 1.1, "#d84a9a", m="glass", a=0.75),
    S(0.0, 0.18, 0.0, 0.8, 0.7, 0.8, "#ff8ad0", m="neon"),
    C(0.0, 1.0, 0.0, 0.36, 0.6, 0.36, "#d84a9a", m="glass", a=0.75),
    C(0.0, 1.6, 0.0, 0.42, 0.3, 0.42, "#a07a52"),
    B(0.0, 0.3, 0.52, 0.5, 0.36, 0.06, PARCH),
], speed=1.12, tags=["small", "table"])

kind("broomstick", "Broomstick", (1.2, 4.6, 1.2), 40, [
    C(0.0, 0.0, 0.0, 1.0, 0.2, 1.0, WOOD_DARK),
    K(0.0, 0.2, 0.0, 1.1, 1.6, 1.1, "#c8a050"),
    C(0.0, 1.5, 0.0, 0.5, 0.3, 0.5, "#8a2a2a"),
    C(0.0, 1.8, 0.0, 0.2, 2.6, 0.2, WOOD),
    S(0.0, 4.3, 0.0, 0.3, 0.3, 0.3, WOOD_DARK),
], speed=1.08, tags=["tall"])

kind("hat_stand", "Wizard's hat on a stand", (1.6, 4.6, 1.6), 40, [
    C(0.0, 0.0, 0.0, 1.2, 0.2, 1.2, WOOD_DARK),
    C(0.0, 0.2, 0.0, 0.24, 2.4, 0.24, WOOD),
    C(0.0, 2.6, 0.0, 1.6, 0.16, 1.6, "#3a2a6a"),
    K(0.0, 2.76, 0.0, 1.1, 1.84, 1.1, "#3a2a6a"),
    C(0.0, 2.76, 0.0, 1.14, 0.24, 1.14, GOLD),
    S(0.25, 3.6, 0.42, 0.22, 0.22, 0.1, GOLD, m="neon"),
], tags=["tall"])

kind("owl_perch", "Owl on a perch", (1.9, 4.2, 1.2), 50, [
    C(0.0, 0.0, 0.0, 1.2, 0.2, 1.2, WOOD_DARK),
    C(0.0, 0.2, 0.0, 0.26, 2.4, 0.26, WOOD),
    B(0.0, 2.6, 0.0, 1.9, 0.2, 0.24, WOOD),
    S(0.0, 2.8, 0.0, 1.0, 1.0, 0.9, OWL_BROWN),
    S(0.0, 3.4, 0.05, 0.9, 0.8, 0.8, OWL_BROWN),
    S(-0.2, 3.62, 0.38, 0.3, 0.3, 0.1, "#f2c230"),
    S(0.2, 3.62, 0.38, 0.3, 0.3, 0.1, "#f2c230"),
    S(0.0, 2.9, 0.3, 0.6, 0.6, 0.2, OWL_LIGHT),
    K(-0.28, 4.0, 0.0, 0.2, 0.2, 0.2, OWL_BROWN), K(0.28, 4.0, 0.0, 0.2, 0.2, 0.2, OWL_BROWN),
], tags=["tall"])

kind("owl_cage", "Owl in a cage", (1.7, 2.5, 1.7), 50, [
    B(0.0, 0.0, 0.0, 1.7, 0.2, 1.7, WOOD_DARK),
    B(-0.78, 0.2, -0.78, 0.14, 1.9, 0.14, BRASS), B(0.78, 0.2, -0.78, 0.14, 1.9, 0.14, BRASS),
    B(-0.78, 0.2, 0.78, 0.14, 1.9, 0.14, BRASS), B(0.78, 0.2, 0.78, 0.14, 1.9, 0.14, BRASS),
    B(0.0, 0.2, 0.0, 1.5, 1.9, 1.5, "#c8b070", m="glass", a=0.3),
    S(0.0, 0.25, 0.0, 0.9, 0.9, 0.8, "#f4f0e8"),
    S(0.0, 0.95, 0.0, 0.76, 0.66, 0.7, "#f4f0e8"),
    S(-0.16, 1.15, 0.3, 0.24, 0.24, 0.1, "#2a2a2a"), S(0.16, 1.15, 0.3, 0.24, 0.24, 0.1, "#2a2a2a"),
    B(0.0, 2.1, 0.0, 1.68, 0.18, 1.68, WOOD_DARK),
    C(0.0, 2.28, 0.0, 0.3, 0.22, 0.3, BRASS, m="metal"),
], tags=["small"])

kind("candelabra", "Candelabra", (2.0, 4.4, 0.8), 50, [
    C(0.0, 0.0, 0.0, 0.8, 0.2, 0.8, SILVER, m="metal"),
    C(0.0, 0.2, 0.0, 0.2, 3.0, 0.2, SILVER, m="metal"),
    B(0.0, 3.1, 0.0, 1.9, 0.16, 0.2, SILVER, m="metal"),
    C(-0.85, 3.26, 0.0, 0.2, 0.6, 0.2, "#f4ecd8"), C(0.0, 3.2, 0.0, 0.2, 0.8, 0.2, "#f4ecd8"),
    C(0.85, 3.26, 0.0, 0.2, 0.6, 0.2, "#f4ecd8"),
    K(-0.85, 3.86, 0.0, 0.2, 0.34, 0.2, "#ffd27a", m="neon"),
    K(0.0, 4.0, 0.0, 0.2, 0.36, 0.2, "#ffd27a", m="neon"),
    K(0.85, 3.86, 0.0, 0.2, 0.34, 0.2, "#ffd27a", m="neon"),
], tags=["tall"])

kind("hourglass", "Hourglass", (1.3, 2.3, 1.3), 40, [
    B(0.0, 0.0, 0.0, 1.3, 0.2, 1.3, WOOD_DARK), B(0.0, 2.1, 0.0, 1.3, 0.2, 1.3, WOOD_DARK),
    C(-0.5, 0.2, -0.5, 0.14, 1.9, 0.14, WOOD), C(0.5, 0.2, 0.5, 0.14, 1.9, 0.14, WOOD),
    C(-0.5, 0.2, 0.5, 0.14, 1.9, 0.14, WOOD), C(0.5, 0.2, -0.5, 0.14, 1.9, 0.14, WOOD),
    K(0.0, 1.15, 0.0, 0.8, 0.95, 0.8, "#d8ecff", m="glass", a=0.5),
    S(0.0, 0.2, 0.0, 0.8, 0.95, 0.8, "#d8ecff", m="glass", a=0.5),
    C(0.0, 0.24, 0.0, 0.6, 0.36, 0.6, "#e8c878"),
], speed=1.1, tags=["small", "table"])

kind("school_trunk", "School trunk", (3.0, 1.9, 1.9), 70, [
    B(0.0, 0.0, 0.0, 3.0, 1.4, 1.8, "#6a3a24"),
    B(0.0, 1.4, 0.0, 2.9, 0.45, 1.7, "#7a4a2a"),
    B(-1.38, 0.1, 0.0, 0.2, 1.7, 1.84, BRASS),
    B(1.38, 0.1, 0.0, 0.2, 1.7, 1.84, BRASS),
    B(0.0, 1.0, 0.92, 0.4, 0.5, 0.06, BRASS),
    B(0.6, 0.4, 0.92, 0.8, 0.6, 0.06, "#2a4a9a"),
], speed=0.95, tags=["small"])

kind("jack_o_lantern", "Jack-o'-lantern", (1.9, 1.9, 1.9), 50, [
    M("pumpkin", 0.0, 0.0, 0.0, 1.9, 1.5, 1.9, ORANGE),
    B(-0.38, 0.72, 0.86, 0.34, 0.3, 0.08, "#ffd23a", m="neon"),
    B(0.38, 0.72, 0.86, 0.34, 0.3, 0.08, "#ffd23a", m="neon"),
    B(0.0, 0.34, 0.88, 0.86, 0.2, 0.06, "#ffd23a", m="neon"),
    C(0.0, 1.46, 0.0, 0.22, 0.42, 0.22, "#4a6a2a"),
], tags=["small", "garden"])

kind("goblet", "Golden goblet", (0.9, 1.5, 0.9), 25, [
    C(0.0, 0.0, 0.0, 0.8, 0.12, 0.8, GOLD, m="metal"),
    C(0.0, 0.12, 0.0, 0.2, 0.6, 0.2, GOLD, m="metal"),
    K(0.0, 0.62, 0.0, 0.86, 0.5, 0.86, GOLD, m="metal"),
    C(0.0, 1.1, 0.0, 0.86, 0.4, 0.86, GOLD, m="metal"),
    C(0.0, 1.36, 0.0, 0.7, 0.1, 0.7, "#8a2a3a"),
], speed=1.15, tags=["small", "table"])

kind("roast", "Roast on a platter", (2.3, 1.3, 1.7), 40, [
    C(0.0, 0.0, 0.0, 2.3, 0.14, 1.7, SILVER, m="metal"),
    S(0.0, 0.1, 0.0, 1.5, 0.9, 1.1, "#b8662a"),
    S(0.0, 0.4, 0.1, 1.0, 0.6, 0.7, "#c8783a"),
    C(-0.7, 0.3, 0.3, 0.16, 0.9, 0.16, "#f4ecd8"), C(0.7, 0.3, 0.3, 0.16, 0.9, 0.16, "#f4ecd8"),
    S(-0.85, 0.12, -0.5, 0.4, 0.3, 0.4, "#5aa03a"), S(0.85, 0.12, -0.5, 0.4, 0.3, 0.4, "#e8402a"),
], speed=1.1, tags=["small", "table"])

kind("pie", "Pumpkin pie", (1.6, 0.8, 1.6), 25, [
    C(0.0, 0.0, 0.0, 1.6, 0.12, 1.6, "#f4f0e8"),
    C(0.0, 0.12, 0.0, 1.36, 0.44, 1.36, "#d8a050"),
    C(0.0, 0.5, 0.0, 1.1, 0.1, 1.1, "#e88a2a"),
    B(0.2, 0.6, 0.1, 0.4, 0.14, 0.2, "#f8f4ec"),
], speed=1.15, tags=["small", "table"])

kind("mandrake_pot", "Mandrake in a pot", (1.5, 2.4, 1.5), 35, [
    C(0.0, 0.0, 0.0, 1.2, 1.0, 1.2, TERRACOTTA),
    C(0.0, 1.0, 0.0, 1.3, 0.16, 1.3, "#a8542e"),
    S(0.0, 1.0, 0.0, 0.8, 0.7, 0.7, "#c8a878"),
    S(-0.16, 1.36, 0.3, 0.16, 0.16, 0.08, "#2a2a2a"), S(0.16, 1.36, 0.3, 0.16, 0.16, 0.08, "#2a2a2a"),
    S(0.0, 1.16, 0.33, 0.22, 0.2, 0.08, "#5a2a2a"),
    K(-0.3, 1.6, 0.0, 0.4, 0.8, 0.3, LEAF), K(0.3, 1.6, 0.0, 0.4, 0.7, 0.3, LEAF),
    K(0.0, 1.62, -0.2, 0.4, 0.78, 0.3, LEAF_DARK),
], speed=1.1, tags=["small", "plant"])

kind("venus_trap", "Snapping plant", (1.9, 3.0, 1.9), 50, [
    C(0.0, 0.0, 0.0, 1.4, 1.0, 1.4, "#4a5a7a"),
    C(0.0, 1.0, 0.0, 1.2, 0.08, 1.2, SOIL),
    C(0.0, 1.0, 0.0, 0.26, 1.0, 0.26, LEAF_DARK),
    S(0.0, 1.8, 0.0, 1.4, 0.7, 1.2, "#6ab04a"),
    S(0.0, 2.3, 0.0, 1.4, 0.7, 1.2, "#c84a4a"),
    K(-0.4, 2.0, 0.55, 0.12, 0.3, 0.12, "#f4f0e8"), K(0.0, 2.0, 0.58, 0.12, 0.3, 0.12, "#f4f0e8"),
    K(0.4, 2.0, 0.55, 0.12, 0.3, 0.12, "#f4f0e8"),
    K(-0.7, 1.0, -0.3, 0.5, 1.1, 0.4, LEAF), K(0.7, 1.0, 0.3, 0.5, 1.0, 0.4, LEAF),
], tags=["plant"])

kind("telescope", "Brass telescope", (1.8, 3.7, 2.8), 60, [
    B(-0.7, 0.0, -0.6, 0.16, 2.2, 0.16, WOOD_DARK), B(0.7, 0.0, -0.6, 0.16, 2.2, 0.16, WOOD_DARK),
    B(0.0, 0.0, 0.8, 0.16, 2.2, 0.16, WOOD_DARK),
    B(0.0, 2.2, 0.0, 0.6, 0.3, 0.6, WOOD_DARK),
    C(0.0, 2.5, 0.0, 0.6, 0.3, 0.6, BRASS, m="metal"),
    B(0.0, 2.8, 0.1, 0.56, 0.56, 2.6, BRASS, m="metal"),
    B(0.0, 2.84, 1.35, 0.7, 0.7, 0.1, "#2a2a30"),
    B(0.0, 2.9, -1.25, 0.3, 0.3, 0.1, "#2a2a30"),
], speed=0.95, tags=["tall"])

kind("chess_knight", "Giant chess knight", (1.7, 3.6, 1.7), 70, [
    C(0.0, 0.0, 0.0, 1.7, 0.4, 1.7, "#f2ecdc"),
    C(0.0, 0.4, 0.0, 1.2, 1.0, 1.2, "#f2ecdc"),
    B(0.0, 1.4, -0.1, 0.9, 1.2, 1.1, "#f2ecdc"),
    B(0.0, 2.2, 0.25, 0.8, 0.9, 1.2, "#f2ecdc"),
    B(0.0, 2.6, -0.32, 0.5, 1.0, 0.4, "#d8d0c0"),
    S(-0.3, 2.6, 0.55, 0.16, 0.16, 0.1, "#2a2a2a"), S(0.3, 2.6, 0.55, 0.16, 0.16, 0.1, "#2a2a2a"),
    K(-0.22, 3.1, 0.2, 0.2, 0.5, 0.2, "#f2ecdc"), K(0.22, 3.1, 0.2, 0.2, 0.5, 0.2, "#f2ecdc"),
], speed=0.9, tags=["tall"])

kind("chess_rook", "Giant chess rook", (1.7, 3.2, 1.7), 70, [
    C(0.0, 0.0, 0.0, 1.7, 0.4, 1.7, "#2a2a32"),
    C(0.0, 0.4, 0.0, 1.2, 2.0, 1.2, "#2a2a32"),
    C(0.0, 2.4, 0.0, 1.5, 0.4, 1.5, "#2a2a32"),
    B(-0.5, 2.8, 0.0, 0.4, 0.4, 0.5, "#2a2a32"), B(0.5, 2.8, 0.0, 0.4, 0.4, 0.5, "#2a2a32"),
    B(0.0, 2.8, -0.5, 0.5, 0.4, 0.4, "#2a2a32"), B(0.0, 2.8, 0.5, 0.5, 0.4, 0.4, "#2a2a32"),
], speed=0.9, tags=["tall"])

kind("inkwell", "Inkwell and quill", (0.9, 1.9, 0.9), 20, [
    C(0.0, 0.0, 0.0, 0.8, 0.5, 0.8, "#1a2a4a", m="glass", a=0.85),
    C(0.0, 0.5, 0.0, 0.4, 0.12, 0.4, BRASS, m="metal"),
    B(0.1, 0.55, 0.0, 0.06, 1.2, 0.06, "#f4f0e8"),
    B(0.16, 1.1, 0.0, 0.1, 0.8, 0.4, "#f8f6f0"),
], speed=1.18, tags=["small", "table"])

kind("alembic", "Alchemy set", (2.4, 2.5, 1.2), 45, [
    B(0.0, 0.0, 0.0, 2.4, 0.2, 1.2, WOOD_DARK),
    S(-0.6, 0.2, 0.0, 1.0, 1.0, 1.0, "#4ab8e8", m="glass", a=0.75),
    C(-0.6, 1.1, 0.0, 0.3, 0.7, 0.3, "#d8ecff", m="glass", a=0.6),
    B(0.0, 1.7, 0.0, 1.4, 0.16, 0.16, "#d8ecff", m="glass", a=0.6),
    S(0.7, 0.2, 0.0, 0.8, 0.9, 0.8, "#e85a9a", m="glass", a=0.75),
    C(0.7, 1.0, 0.0, 0.2, 0.8, 0.2, "#d8ecff", m="glass", a=0.6),
    C(-0.6, 0.0, 0.0, 0.5, 0.04, 0.5, "#ff8a2a", m="neon"),
    S(-0.6, 0.45, 0.0, 0.5, 0.4, 0.5, "#8ae8ff", m="neon"),
], speed=1.05, tags=["small", "table"])

kind("log_basket", "Basket of logs", (1.9, 1.5, 1.5), 40, [
    B(0.0, 0.0, 0.0, 1.9, 0.9, 1.5, "#a07a4a", dec="wicker"),
    B(-0.4, 0.8, 0.0, 0.5, 0.5, 1.4, "#7a5335"),
    B(0.4, 0.82, 0.0, 0.5, 0.48, 1.38, "#6a4428"),
    B(0.0, 1.0, 0.04, 0.52, 0.5, 1.3, "#8a6440"),
], tags=["small"])

kind("lantern", "Lantern", (1.0, 2.3, 1.0), 30, [
    B(0.0, 0.0, 0.0, 1.0, 0.16, 1.0, "#2a2a30", m="metal"),
    B(0.0, 0.16, 0.0, 0.8, 1.2, 0.8, "#ffd27a", m="neon", a=0.9),
    B(-0.42, 0.16, -0.42, 0.14, 1.2, 0.14, "#2a2a30", m="metal"),
    B(0.42, 0.16, 0.42, 0.14, 1.2, 0.14, "#2a2a30", m="metal"),
    B(-0.42, 0.16, 0.42, 0.14, 1.2, 0.14, "#2a2a30", m="metal"),
    B(0.42, 0.16, -0.42, 0.14, 1.2, 0.14, "#2a2a30", m="metal"),
    K(0.0, 1.36, 0.0, 1.0, 0.6, 1.0, "#2a2a30", m="metal"),
    C(0.0, 1.96, 0.0, 0.3, 0.3, 0.3, "#2a2a30", m="metal"),
], speed=1.12, tags=["small"])

kind("toad_jar", "Toad in a jar", (1.1, 1.4, 1.1), 25, [
    C(0.0, 0.0, 0.0, 1.0, 1.1, 1.0, "#cfe8d8", m="glass", a=0.45),
    S(0.0, 0.05, 0.0, 0.7, 0.5, 0.6, "#6a8a2a"),
    S(-0.15, 0.4, 0.2, 0.16, 0.16, 0.12, "#f2c230"), S(0.15, 0.4, 0.2, 0.16, 0.16, 0.12, "#f2c230"),
    C(0.0, 1.1, 0.0, 1.04, 0.2, 1.04, "#a07a52"),
], speed=1.18, tags=["small", "table"])

kind("teacups", "Tea for divining", (1.6, 1.1, 1.6), 25, [
    C(0.0, 0.0, 0.0, 1.6, 0.1, 1.6, "#f4f0e8"),
    C(-0.4, 0.1, 0.2, 0.6, 0.5, 0.6, "#c8a8e8"),
    C(0.42, 0.1, -0.2, 0.6, 0.5, 0.6, "#a8c8e8"),
    C(0.0, 0.6, 0.0, 0.6, 0.5, 0.6, "#e8c8a8"),
    C(0.0, 1.06, 0.0, 0.5, 0.04, 0.5, "#5a3a1a"),
], speed=1.15, tags=["small", "table"])

kind("pouffe", "Velvet pouffe", (2.0, 1.3, 2.0), 50, [
    C(0.0, 0.0, 0.0, 2.0, 0.9, 2.0, VELVET),
    R(0.0, 0.8, 0.0, 1.8, 0.5, 1.8, "#7a3a9a"),
    S(0.0, 1.1, 0.0, 0.3, 0.2, 0.3, GOLD),
], speed=1.05, tags=["small", "sit"])

kind("ball_chest", "Chest of flying balls", (3.0, 2.1, 2.2), 80, [
    B(0.0, 0.0, 0.0, 3.0, 1.4, 2.0, "#6a3a24"),
    B(0.0, 1.4, 0.0, 2.9, 0.2, 1.9, "#3a2414"),
    S(-0.8, 1.44, 0.0, 0.66, 0.66, 0.66, "#2a2a2a"),
    S(0.2, 1.44, 0.0, 0.66, 0.66, 0.66, "#2a2a2a"),
    S(0.95, 1.6, 0.0, 0.4, 0.4, 0.4, GOLD, m="metal"),
    B(0.0, 0.5, 1.03, 2.6, 0.18, 0.06, BRASS),
], speed=0.92, tags=["small"])

kind("oars", "Pair of oars", (1.4, 4.8, 1.0), 40, [
    B(0.0, 0.0, 0.0, 1.4, 0.3, 1.0, WOOD_DARK),
    C(-0.32, 0.3, 0.0, 0.2, 3.2, 0.2, WOOD_LIGHT), C(0.32, 0.3, 0.0, 0.2, 3.2, 0.2, WOOD_LIGHT),
    B(-0.32, 3.5, 0.0, 0.5, 1.3, 0.14, "#2a5a8a"), B(0.32, 3.5, 0.0, 0.5, 1.3, 0.14, "#c8402a"),
], tags=["tall"])


# =========================================================== le grand chef
COPPER = "#c87a3a"
STEEL_BRIGHT = "#c8ccd2"
CREAM_ICING = "#f8f0e0"
CLARET = "#6a1a2a"

kind("stock_pot", "Stock pot", (1.9, 2.1, 1.9), 60, [
    C(0.0, 0.0, 0.0, 1.8, 1.7, 1.8, STEEL_BRIGHT, m="metal"),
    C(0.0, 1.7, 0.0, 1.86, 0.14, 1.86, "#a8acb2", m="metal"),
    C(0.0, 1.84, 0.0, 0.3, 0.26, 0.3, "#2a2a30"),
    B(-0.92, 1.2, 0.0, 0.06, 0.2, 0.6, "#a8acb2", m="metal"),
    B(0.92, 1.2, 0.0, 0.06, 0.2, 0.6, "#a8acb2", m="metal"),
], speed=0.95, tags=["small"])

kind("copper_pan", "Copper pan", (2.4, 0.7, 1.3), 30, [
    C(-0.4, 0.0, 0.0, 1.3, 0.5, 1.3, COPPER, m="metal"),
    C(-0.4, 0.46, 0.0, 1.1, 0.06, 1.1, "#8a4a1a"),
    B(0.75, 0.3, 0.0, 0.9, 0.14, 0.2, "#2a2a30"),
    S(1.1, 0.26, 0.0, 0.2, 0.2, 0.2, "#2a2a30"),
], speed=1.15, tags=["small", "table"])

kind("mixing_bowl", "Mixing bowl and whisk", (1.7, 2.0, 1.7), 35, [
    C(0.0, 0.0, 0.0, 0.8, 0.2, 0.8, STEEL_BRIGHT, m="metal"),
    S(0.0, 0.1, 0.0, 1.6, 1.1, 1.6, STEEL_BRIGHT, m="metal"),
    C(0.0, 0.96, 0.0, 1.3, 0.06, 1.3, CREAM_ICING),
    C(0.2, 0.9, 0.1, 0.12, 1.1, 0.12, "#8a8a90", m="metal"),
    S(0.2, 0.9, 0.1, 0.4, 0.5, 0.4, "#a8acb2", m="metal"),
], speed=1.12, tags=["small", "table"])

kind("knife_block", "Knife block", (1.0, 1.7, 0.8), 30, [
    B(0.0, 0.0, 0.0, 1.0, 1.0, 0.8, "#5a3a24"),
    B(-0.25, 1.0, 0.0, 0.12, 0.6, 0.5, "#2a2a30"), B(0.0, 1.0, 0.0, 0.12, 0.7, 0.5, "#2a2a30"),
    B(0.25, 1.0, 0.0, 0.12, 0.5, 0.5, "#2a2a30"),
], speed=1.15, tags=["small", "table"])

kind("gateau", "Layered gateau", (1.7, 2.2, 1.7), 30, [
    C(0.0, 0.0, 0.0, 0.6, 0.6, 0.6, SILVER, m="metal"),
    C(0.0, 0.6, 0.0, 1.7, 0.1, 1.7, SILVER, m="metal"),
    C(0.0, 0.7, 0.0, 1.5, 0.5, 1.5, "#f4c8d8"),
    C(0.0, 1.2, 0.0, 1.5, 0.08, 1.5, "#6a3a24"),
    C(0.0, 1.28, 0.0, 1.5, 0.5, 1.5, "#f4c8d8"),
    C(0.0, 1.78, 0.0, 1.56, 0.12, 1.56, CREAM_ICING),
    S(0.0, 1.86, 0.0, 0.34, 0.3, 0.34, "#d82a3a"),
], speed=1.12, tags=["small", "table"])

kind("croquembouche", "Croquembouche", (1.5, 3.0, 1.5), 40, [
    C(0.0, 0.0, 0.0, 1.5, 0.12, 1.5, GOLD, m="metal"),
    K(0.0, 0.12, 0.0, 1.4, 2.5, 1.4, "#d8a050"),
    S(-0.4, 0.3, 0.3, 0.4, 0.4, 0.4, "#e8b868"), S(0.35, 0.7, -0.25, 0.4, 0.4, 0.4, "#e8b868"),
    S(0.0, 1.2, 0.36, 0.36, 0.36, 0.36, "#e8b868"), S(-0.2, 1.6, -0.2, 0.32, 0.32, 0.32, "#e8b868"),
    S(0.0, 2.5, 0.0, 0.3, 0.3, 0.3, CREAM_ICING),
], speed=1.1, tags=["small", "table"])

kind("macarons", "Tower of macarons", (1.3, 2.5, 1.3), 30, [
    C(0.0, 0.0, 0.0, 1.3, 0.1, 1.3, CREAM_ICING),
    C(0.0, 0.1, 0.0, 1.2, 0.4, 1.2, "#f4b8c8"), C(0.0, 0.5, 0.0, 1.06, 0.4, 1.06, "#b8e8c8"),
    C(0.0, 0.9, 0.0, 0.92, 0.4, 0.92, "#f8e0a0"), C(0.0, 1.3, 0.0, 0.78, 0.4, 0.78, "#c8b8f0"),
    C(0.0, 1.7, 0.0, 0.62, 0.4, 0.62, "#f4b8c8"), S(0.0, 2.1, 0.0, 0.4, 0.4, 0.4, "#b8e8c8"),
], speed=1.12, tags=["small", "table"])

kind("baguettes", "Basket of baguettes", (1.7, 2.5, 1.1), 30, [
    B(0.0, 0.0, 0.0, 1.7, 1.1, 1.1, "#b08a5a", dec="wicker"),
    C(-0.5, 0.6, 0.0, 0.32, 1.8, 0.32, "#d8a058"), C(-0.1, 0.6, 0.15, 0.32, 1.9, 0.32, "#c89048"),
    C(0.3, 0.6, -0.15, 0.32, 1.7, 0.32, "#d8a058"), C(0.62, 0.6, 0.1, 0.3, 1.6, 0.3, "#c89048"),
], speed=1.1, tags=["small"])

kind("croissants", "Plate of croissants", (1.6, 0.8, 1.6), 25, [
    C(0.0, 0.0, 0.0, 1.6, 0.12, 1.6, CREAM_ICING),
    M("crescent", -0.3, 0.12, 0.1, 0.9, 0.5, 0.5, "#d8983a"),
    M("crescent", 0.35, 0.12, -0.25, 0.9, 0.5, 0.5, "#c8882a"),
    M("crescent", 0.1, 0.3, 0.35, 0.8, 0.44, 0.44, "#d8983a"),
], speed=1.15, tags=["small", "table"])

kind("wine_barrel", "Wine barrel", (2.5, 2.8, 2.5), 90, [
    M("cask", 0.0, 0.0, 0.0, 2.4, 2.8, 2.4, "#7a4a2a"),
    C(0.0, 0.5, 0.0, 2.44, 0.2, 2.44, "#3a3a3a", m="metal"),
    C(0.0, 2.1, 0.0, 2.44, 0.2, 2.44, "#3a3a3a", m="metal"),
    C(0.0, 2.7, 0.0, 1.8, 0.1, 1.8, CLARET),
], speed=0.85, tags=["tall"])

kind("wine_bottle", "Magnum of wine", (0.8, 2.6, 0.8), 25, [
    C(0.0, 0.0, 0.0, 0.8, 1.6, 0.8, "#1e3a1e", m="glass", a=0.9),
    C(0.0, 1.6, 0.0, 0.5, 0.3, 0.5, "#1e3a1e", m="glass", a=0.9),
    C(0.0, 1.9, 0.0, 0.26, 0.5, 0.26, "#1e3a1e", m="glass", a=0.9),
    C(0.0, 2.4, 0.0, 0.3, 0.2, 0.3, CLARET),
    B(0.0, 0.5, 0.36, 0.5, 0.6, 0.06, "#f4ecd8"),
], speed=1.15, tags=["small", "table"])

kind("wine_crate", "Crate of wine", (2.1, 1.5, 1.5), 50, [
    B(0.0, 0.0, 0.0, 2.1, 1.0, 1.5, "#a07a52", dec="planks"),
    B(0.0, 0.62, 0.73, 1.2, 0.3, 0.04, "#5a2a1a"),
    C(-0.6, 1.0, -0.3, 0.3, 0.5, 0.3, "#1e3a1e", m="glass"), C(0.0, 1.0, -0.3, 0.3, 0.5, 0.3, "#1e3a1e", m="glass"),
    C(0.6, 1.0, -0.3, 0.3, 0.5, 0.3, "#1e3a1e", m="glass"), C(-0.3, 1.0, 0.3, 0.3, 0.5, 0.3, "#1e3a1e", m="glass"),
    C(0.3, 1.0, 0.3, 0.3, 0.5, 0.3, "#1e3a1e", m="glass"),
], speed=1.0, tags=["small"])

kind("champagne_bucket", "Champagne on ice", (1.3, 3.4, 1.3), 40, [
    C(0.0, 0.0, 0.0, 1.0, 0.12, 1.0, SILVER, m="metal"),
    C(0.0, 0.12, 0.0, 0.16, 2.0, 0.16, SILVER, m="metal"),
    C(0.0, 2.1, 0.0, 1.2, 0.8, 1.2, SILVER, m="metal"),
    C(0.0, 2.84, 0.0, 1.0, 0.08, 1.0, "#e8f4ff"),
    C(0.15, 2.5, 0.0, 0.32, 0.6, 0.32, "#1e3a1e", m="glass"),
    C(0.15, 3.1, 0.0, 0.2, 0.3, 0.2, GOLD),
], tags=["tall"])

kind("ham_leg", "Ham on its stand", (2.6, 1.9, 1.1), 40, [
    B(0.0, 0.0, 0.0, 2.6, 0.3, 1.1, "#7a5335"),
    B(-0.9, 0.3, 0.0, 0.3, 0.8, 0.4, "#5a3a24"), B(0.9, 0.3, 0.0, 0.3, 0.8, 0.4, "#5a3a24"),
    S(-0.2, 0.7, 0.0, 1.6, 0.9, 0.9, "#a8482a"),
    C(0.8, 1.0, 0.0, 0.3, 0.8, 0.3, "#e8dcc0"),
], speed=1.05, tags=["small", "table"])

kind("veg_crate", "Crate of vegetables", (2.0, 1.6, 1.5), 45, [
    B(0.0, 0.0, 0.0, 2.0, 1.0, 1.5, "#b8925a", dec="planks"),
    S(-0.5, 0.8, -0.2, 0.6, 0.6, 0.6, "#e8502a"), S(0.1, 0.8, 0.25, 0.6, 0.6, 0.6, "#e8502a"),
    S(0.6, 0.85, -0.2, 0.6, 0.6, 0.6, "#5aa03a"), S(-0.1, 0.9, -0.3, 0.5, 0.5, 0.5, "#f2c230"),
], speed=1.05, tags=["small"])

kind("fish_tray", "Fish on ice", (2.5, 1.0, 1.7), 35, [
    B(0.0, 0.0, 0.0, 2.5, 0.5, 1.7, STEEL_BRIGHT, m="metal"),
    B(0.0, 0.5, 0.0, 2.3, 0.12, 1.5, "#e8f4ff"),
    S(-0.5, 0.55, -0.3, 1.2, 0.3, 0.4, "#9aa8b8"), S(0.4, 0.55, 0.2, 1.3, 0.32, 0.42, "#c8a8a0"),
    S(0.6, 0.55, -0.4, 1.0, 0.28, 0.36, "#9aa8b8"),
], speed=1.05, tags=["small", "table"])

kind("lobster_tank", "Lobster tank", (2.6, 2.6, 1.7), 60, [
    B(0.0, 0.0, 0.0, 2.6, 0.8, 1.7, "#2a2a30"),
    B(0.0, 0.8, 0.0, 2.5, 1.6, 1.6, "#8ac8e8", m="glass", a=0.45),
    S(-0.5, 0.9, 0.0, 0.9, 0.4, 0.5, "#c83a2a"), S(0.5, 1.2, 0.2, 0.8, 0.4, 0.5, "#c83a2a"),
    B(0.0, 2.4, 0.0, 2.6, 0.2, 1.7, "#2a2a30"),
], speed=0.9, tags=["small"])

kind("milk_churn", "Milk churn", (1.2, 2.3, 1.2), 40, [
    C(0.0, 0.0, 0.0, 1.2, 1.4, 1.2, STEEL_BRIGHT, m="metal"),
    K(0.0, 1.4, 0.0, 1.2, 0.5, 1.2, STEEL_BRIGHT, m="metal"),
    C(0.0, 1.8, 0.0, 0.5, 0.3, 0.5, STEEL_BRIGHT, m="metal"),
    C(0.0, 2.1, 0.0, 0.6, 0.2, 0.6, "#a8acb2", m="metal"),
], speed=1.05, tags=["small"])

kind("cloche", "Silver cloche", (1.5, 1.4, 1.5), 30, [
    C(0.0, 0.0, 0.0, 1.5, 0.1, 1.5, SILVER, m="metal"),
    S(0.0, 0.05, 0.0, 1.3, 1.1, 1.3, SILVER, m="metal"),
    S(0.0, 1.1, 0.0, 0.3, 0.3, 0.3, GOLD, m="metal"),
], speed=1.15, tags=["small", "table"])

kind("rose_vase", "Vase of roses", (1.1, 2.2, 1.1), 25, [
    C(0.0, 0.0, 0.0, 0.7, 1.2, 0.7, "#e8f0f8", m="glass", a=0.6),
    S(-0.2, 1.2, 0.1, 0.5, 0.5, 0.5, "#c82a3a"), S(0.2, 1.3, -0.1, 0.5, 0.5, 0.5, "#d83a4a"),
    S(0.0, 1.6, 0.0, 0.5, 0.5, 0.5, "#c82a3a"), K(0.25, 1.4, 0.25, 0.3, 0.6, 0.3, LEAF),
], speed=1.15, tags=["small", "table"])

kind("bistro_chair", "Bistro chair", (1.8, 3.8, 1.8), 50, [
    C(-0.6, 0.0, 0.6, 0.16, 1.7, 0.16, "#2a2a2a", m="metal"),
    C(0.6, 0.0, 0.6, 0.16, 1.7, 0.16, "#2a2a2a", m="metal"),
    C(-0.6, 0.0, -0.6, 0.16, 1.7, 0.16, "#2a2a2a", m="metal"),
    C(0.6, 0.0, -0.6, 0.16, 1.7, 0.16, "#2a2a2a", m="metal"),
    C(0.0, 1.7, 0.0, 1.6, 0.24, 1.6, "#c8a050", dec="wicker"),
    B(0.0, 1.94, -0.72, 1.4, 1.8, 0.16, "#c8a050", dec="wicker"),
    B(0.0, 3.6, -0.72, 1.5, 0.2, 0.2, "#2a2a2a", m="metal"),
], tags=["sit"])

kind("menu_easel", "Chalkboard menu", (2.0, 4.8, 1.6), 45, [
    B(-0.8, 0.0, 0.5, 0.16, 4.6, 0.16, "#5a3a24"), B(0.8, 0.0, 0.5, 0.16, 4.6, 0.16, "#5a3a24"),
    B(0.0, 0.0, -0.6, 0.16, 4.4, 0.16, "#5a3a24"),
    B(0.0, 1.2, 0.5, 1.9, 2.8, 0.14, "#2a3a2e",
      dec=sign_decal("MENU DU JOUR", "#2a3a2e", "#f4f0e8", 0.68)),
    B(0.0, 1.0, 0.62, 1.6, 0.14, 0.24, "#5a3a24"),
], tags=["tall"])

kind("herb_pot", "Pot of herbs", (1.3, 1.8, 1.3), 25, [
    C(0.0, 0.0, 0.0, 1.0, 0.9, 1.0, TERRACOTTA),
    C(0.0, 0.9, 0.0, 1.1, 0.12, 1.1, "#a8542e"),
    S(0.0, 0.9, 0.0, 1.3, 0.9, 1.3, "#5a9a3a"),
    K(-0.2, 1.3, 0.1, 0.3, 0.5, 0.3, "#4a8a2a"), K(0.25, 1.3, -0.1, 0.3, 0.5, 0.3, "#6aaa4a"),
], speed=1.12, tags=["small", "plant", "garden"])

kind("beehive", "Beehive", (2.0, 2.8, 2.0), 60, [
    B(-0.7, 0.0, -0.7, 0.2, 0.5, 0.2, "#5a3a24"), B(0.7, 0.0, -0.7, 0.2, 0.5, 0.2, "#5a3a24"),
    B(-0.7, 0.0, 0.7, 0.2, 0.5, 0.2, "#5a3a24"), B(0.7, 0.0, 0.7, 0.2, 0.5, 0.2, "#5a3a24"),
    B(0.0, 0.5, 0.0, 1.8, 0.8, 1.8, "#f4f0e8"), B(0.0, 1.3, 0.0, 1.76, 0.7, 1.76, "#f8d84a"),
    B(0.0, 2.0, 0.0, 1.8, 0.6, 1.8, "#f4f0e8"), B(0.0, 2.6, 0.0, 2.0, 0.2, 2.0, "#8a8f96"),
    B(0.0, 0.6, 0.92, 0.8, 0.12, 0.08, "#2a2a2a"),
], speed=0.95, tags=["garden"])

kind("lifebuoy", "Lifebuoy on its post", (1.8, 3.2, 1.0), 40, [
    B(0.0, 0.0, 0.0, 0.5, 3.2, 0.5, "#e8e8e8"),
    B(0.0, 1.1, 0.32, 1.8, 0.4, 0.3, "#e84a2a"), B(0.0, 2.5, 0.32, 1.8, 0.4, 0.3, "#f4f4f4"),
    B(-0.7, 1.5, 0.32, 0.4, 1.0, 0.3, "#f4f4f4"), B(0.7, 1.5, 0.32, 0.4, 1.0, 0.3, "#e84a2a"),
], speed=1.05, tags=["tall"])

kind("rope_coil", "Coil of rope", (1.9, 0.9, 1.9), 35, [
    C(0.0, 0.0, 0.0, 1.9, 0.3, 1.9, "#c8a870"),
    C(0.0, 0.3, 0.0, 1.6, 0.3, 1.6, "#b89860"),
    C(0.0, 0.6, 0.0, 1.2, 0.3, 1.2, "#c8a870"),
], speed=1.1, tags=["small"])

kind("bar_stool", "Bar stool", (1.4, 3.4, 1.4), 40, [
    C(0.0, 0.0, 0.0, 1.2, 0.2, 1.2, "#2a2a2a", m="metal"),
    C(0.0, 0.2, 0.0, 0.3, 2.6, 0.3, BRASS, m="metal"),
    C(0.0, 1.2, 0.0, 1.0, 0.1, 1.0, BRASS, m="metal"),
    C(0.0, 2.8, 0.0, 1.4, 0.5, 1.4, "#8a1a2a"),
], speed=1.08, tags=["sit"])

kind("cocktail_shaker", "Cocktail shaker", (0.8, 1.7, 0.8), 25, [
    C(0.0, 0.0, 0.0, 0.7, 1.0, 0.7, STEEL_BRIGHT, m="metal"),
    K(0.0, 1.0, 0.0, 0.7, 0.5, 0.7, STEEL_BRIGHT, m="metal"),
    C(0.0, 1.45, 0.0, 0.3, 0.25, 0.3, "#a8acb2", m="metal"),
], speed=1.2, tags=["small", "table"])


# ======================================================= fire station no. 9
FIRE_RED = "#c8241e"
TURNOUT = "#c8a050"
REFLECT = "#e8f0a0"
CHROME = "#d8dce2"

kind("fire_helmet", "Fire helmet", (1.8, 1.3, 2.2), 30, [
    C(0.0, 0.0, -0.1, 1.8, 0.16, 2.2, "#1a1a1a"),
    S(0.0, 0.1, -0.1, 1.3, 1.2, 1.5, "#1a1a1a"),
    B(0.0, 0.16, -0.7, 1.4, 0.12, 0.9, "#1a1a1a"),
    B(0.0, 0.6, 0.72, 0.7, 0.7, 0.1, BRASS, m="metal"),
    B(0.0, 0.75, 0.78, 0.4, 0.3, 0.04, FIRE_RED),
    S(0.0, 1.1, -0.1, 0.4, 0.2, 1.2, "#2a2a2a"),
], speed=1.15, tags=["small"])

kind("fire_boots", "Pair of boots", (1.9, 2.4, 1.6), 40, [
    C(-0.45, 0.0, 0.1, 0.8, 2.2, 0.8, "#1a1a1a"),
    C(0.45, 0.0, 0.1, 0.8, 2.2, 0.8, "#1a1a1a"),
    B(-0.45, 0.0, 0.4, 0.8, 0.5, 1.2, "#1a1a1a"),
    B(0.45, 0.0, 0.4, 0.8, 0.5, 1.2, "#1a1a1a"),
    C(-0.45, 1.2, 0.1, 0.84, 0.2, 0.84, REFLECT),
    C(0.45, 1.2, 0.1, 0.84, 0.2, 0.84, REFLECT),
    C(-0.45, 2.0, 0.1, 0.9, 0.4, 0.9, TURNOUT),
    C(0.45, 2.0, 0.1, 0.9, 0.4, 0.9, TURNOUT),
], speed=1.05, tags=["small", "floor"])

kind("fire_axe", "Axe in its stand", (1.4, 4.0, 1.0), 40, [
    B(0.0, 0.0, 0.0, 1.2, 0.4, 0.9, "#3a3a3a", m="metal"),
    C(0.0, 0.4, 0.0, 0.26, 3.0, 0.26, "#c8a060"),
    B(0.3, 3.0, 0.0, 0.9, 0.6, 0.12, FIRE_RED, m="metal"),
    B(-0.3, 3.15, 0.0, 0.5, 0.3, 0.12, "#4a4a4a", m="metal"),
    B(0.68, 2.95, 0.0, 0.08, 0.7, 0.14, CHROME, m="metal"),
], speed=1.1, tags=["tall"])

kind("hydrant", "Fire hydrant", (1.8, 2.8, 1.8), 70, [
    C(0.0, 0.0, 0.0, 1.5, 0.3, 1.5, FIRE_RED, m="metal"),
    C(0.0, 0.3, 0.0, 1.0, 1.8, 1.0, FIRE_RED, m="metal"),
    C(0.0, 2.1, 0.0, 1.2, 0.2, 1.2, FIRE_RED, m="metal"),
    S(0.0, 2.1, 0.0, 1.0, 0.7, 1.0, FIRE_RED, m="metal"),
    C(0.0, 2.6, 0.0, 0.3, 0.2, 0.3, CHROME, m="metal"),
    B(-0.75, 1.3, 0.0, 0.3, 0.5, 0.5, CHROME, m="metal"),
    B(0.75, 1.3, 0.0, 0.3, 0.5, 0.5, CHROME, m="metal"),
    B(0.0, 1.2, 0.68, 0.6, 0.6, 0.24, CHROME, m="metal"),
], speed=0.95, tags=["garden"])

kind("hose_reel", "Hose reel", (2.6, 2.8, 1.8), 70, [
    B(0.0, 0.0, 0.0, 2.4, 0.2, 1.7, "#3a3a3a", m="metal"),
    B(0.0, 0.2, -0.8, 0.4, 1.4, 0.2, "#3a3a3a", m="metal"),
    B(0.0, 0.2, 0.8, 0.4, 1.4, 0.2, "#3a3a3a", m="metal"),
    B(0.0, 1.4, 0.0, 0.3, 0.3, 1.8, "#3a3a3a", m="metal"),
    M("disc", 0.0, 0.45, 0.0, 2.1, 2.1, 1.0, "#e8dcc0"),
    M("disc", 0.0, 0.35, -0.58, 2.3, 2.3, 0.14, FIRE_RED, m="metal"),
    M("disc", 0.0, 0.35, 0.58, 2.3, 2.3, 0.14, FIRE_RED, m="metal"),
], speed=0.95, tags=["floor"])

kind("air_tank", "Air tank", (1.1, 2.7, 1.1), 35, [
    C(0.0, 0.0, 0.0, 1.0, 2.2, 1.0, "#e8c020", m="metal"),
    S(0.0, 1.9, 0.0, 1.0, 0.6, 1.0, "#e8c020", m="metal"),
    C(0.0, 2.3, 0.0, 0.3, 0.3, 0.3, "#2a2a2a", m="metal"),
    C(0.0, 2.5, 0.0, 0.5, 0.2, 0.5, CHROME, m="metal"),
    C(0.0, 0.7, 0.0, 1.04, 0.3, 1.04, "#1a1a1a"),
], speed=1.1, tags=["small"])

kind("first_aid", "First-aid kit", (1.7, 1.1, 1.0), 25, [
    B(0.0, 0.0, 0.0, 1.6, 1.0, 0.9, "#f4f4f4"),
    B(0.0, 0.25, 0.46, 0.5, 0.5, 0.04, "#d8202a"),
    B(0.0, 0.4, 0.46, 0.18, 0.2, 0.06, "#d8202a"),
    B(0.0, 0.1, 0.46, 0.18, 0.15, 0.06, "#d8202a"),
    B(0.0, 1.0, 0.0, 0.8, 0.1, 0.2, "#c8c8c8"),
], speed=1.15, tags=["small", "table"])

kind("megaphone", "Megaphone", (1.2, 1.6, 2.0), 25, [
    K(0.0, 0.0, 0.2, 1.2, 1.2, 1.2, "#f4f4f4"),
    C(0.0, 1.1, 0.2, 0.4, 0.5, 0.4, "#e8c020"),
    B(0.0, 0.5, -0.6, 0.3, 0.8, 0.6, "#2a2a2a"),
    B(0.0, 1.0, -0.4, 0.3, 0.3, 0.8, "#2a2a2a"),
], speed=1.15, tags=["small", "table"])

kind("fire_bell", "Brass bell", (1.8, 2.6, 1.4), 50, [
    B(0.0, 0.0, 0.0, 1.8, 0.3, 1.2, "#4a3020"),
    B(-0.75, 0.3, 0.0, 0.2, 2.2, 0.3, "#4a3020"),
    B(0.75, 0.3, 0.0, 0.2, 2.2, 0.3, "#4a3020"),
    B(0.0, 2.3, 0.0, 1.7, 0.3, 0.3, "#4a3020"),
    M("bell", 0.0, 0.8, 0.0, 1.2, 1.5, 1.2, BRASS, m="metal"),
], speed=0.95, tags=["table"])

kind("chili_pot", "Pot of chili", (2.0, 1.7, 2.0), 50, [
    C(0.0, 0.0, 0.0, 1.9, 1.3, 1.9, "#3a3a40", m="metal"),
    C(0.0, 1.3, 0.0, 1.7, 0.1, 1.7, "#8a2a14"),
    S(0.3, 1.25, 0.2, 0.4, 0.3, 0.4, "#a83a1a"),
    B(0.3, 1.0, 0.3, 0.14, 0.66, 0.14, "#8a6a44"),
    B(-0.96, 0.9, 0.0, 0.06, 0.2, 0.6, "#2a2a30", m="metal"),
    B(0.96, 0.9, 0.0, 0.06, 0.2, 0.6, "#2a2a30", m="metal"),
], speed=0.95, tags=["small", "table"])

kind("coffee_pot", "Coffee pot", (1.1, 1.7, 1.2), 20, [
    C(0.0, 0.0, 0.0, 0.9, 1.3, 0.9, CHROME, m="metal"),
    K(0.0, 1.3, 0.0, 0.9, 0.3, 0.9, CHROME, m="metal"),
    S(0.0, 1.5, 0.0, 0.24, 0.2, 0.24, "#2a2a2a"),
    B(0.0, 0.5, -0.5, 0.14, 0.7, 0.16, "#2a2a2a"),
    K(0.0, 0.8, 0.48, 0.2, 0.4, 0.2, CHROME, m="metal"),
], speed=1.2, tags=["small", "table"])

kind("dumbbells", "Dumbbells", (1.8, 0.8, 2.0), 40, [
    M("disc", -0.45, 0.0, -0.75, 0.75, 0.75, 0.3, "#2a2a2a", m="metal"),
    M("disc", -0.45, 0.0, 0.75, 0.75, 0.75, 0.3, "#2a2a2a", m="metal"),
    B(-0.45, 0.27, 0.0, 0.2, 0.2, 1.2, CHROME, m="metal"),
    M("disc", 0.45, 0.0, -0.75, 0.75, 0.75, 0.3, "#2a2a2a", m="metal"),
    M("disc", 0.45, 0.0, 0.75, 0.75, 0.75, 0.3, "#2a2a2a", m="metal"),
    B(0.45, 0.27, 0.0, 0.2, 0.2, 1.2, CHROME, m="metal"),
], speed=0.9, tags=["small", "floor"])

kind("basketball", "Basketball", (1.3, 1.3, 1.3), 25, [
    S(0.0, 0.0, 0.0, 1.3, 1.3, 1.3, "#e8742a"),
    B(0.0, 0.0, 0.0, 1.32, 1.32, 0.05, "#1a1a1a", ghost=True),
    B(0.0, 0.0, 0.0, 0.05, 1.32, 1.32, "#1a1a1a", ghost=True),
], speed=1.2, tags=["small"])

kind("toolbox", "Toolbox", (2.2, 1.6, 1.1), 40, [
    B(0.0, 0.0, 0.0, 2.1, 1.0, 1.0, FIRE_RED, m="metal"),
    B(0.0, 1.0, 0.0, 2.1, 0.2, 1.0, "#a01a14", m="metal"),
    B(-0.6, 1.2, 0.0, 0.14, 0.3, 0.14, "#2a2a2a"),
    B(0.6, 1.2, 0.0, 0.14, 0.3, 0.14, "#2a2a2a"),
    B(0.0, 1.44, 0.0, 1.34, 0.14, 0.2, "#2a2a2a"),
    B(0.0, 0.6, 0.51, 0.4, 0.2, 0.04, CHROME, m="metal"),
], speed=1.05, tags=["small", "floor"])

kind("fuel_can", "Fuel can", (1.5, 2.0, 0.9), 35, [
    B(0.0, 0.0, 0.0, 1.4, 1.6, 0.8, FIRE_RED, m="metal"),
    B(0.0, 1.6, 0.0, 0.9, 0.2, 0.2, FIRE_RED, m="metal"),
    C(0.5, 1.6, 0.0, 0.3, 0.3, 0.3, "#e8c020"),
    B(0.0, 0.8, 0.41, 0.8, 0.5, 0.04, "#e8e0c0"),
], speed=1.05, tags=["small", "floor"])

kind("spare_tyre", "Spare tyre", (2.6, 1.0, 2.6), 50, [
    M("ring", 0.0, 0.0, 0.0, 2.6, 0.9, 2.6, "#1e1e22"),
    C(0.0, 0.2, 0.0, 1.5, 0.5, 1.5, "#a8acb2", m="metal"),
    C(0.0, 0.7, 0.0, 0.5, 0.1, 0.5, "#6a6e74", m="metal"),
], speed=0.95, tags=["floor"])

kind("trophy", "Trophy", (1.1, 2.2, 1.1), 25, [
    B(0.0, 0.0, 0.0, 1.0, 0.5, 1.0, "#3a2a1a"),
    C(0.0, 0.5, 0.0, 0.3, 0.6, 0.3, "#e8c040", m="metal"),
    M("bowl", 0.0, 1.1, 0.0, 0.9, 0.85, 0.9, "#e8c040", m="metal"),
    C(0.0, 1.95, 0.0, 0.9, 0.12, 0.9, "#e8c040", m="metal"),
    B(-0.5, 1.4, 0.0, 0.1, 0.5, 0.1, "#e8c040", m="metal"),
    B(0.5, 1.4, 0.0, 0.1, 0.5, 0.1, "#e8c040", m="metal"),
], speed=1.2, tags=["small", "table"])

kind("station_dog", "Spotted china dog", (1.6, 2.8, 2.8), 45, [
    B(-0.4, 0.0, -0.7, 0.4, 1.0, 0.4, "#f4f4f4"),
    B(0.4, 0.0, -0.7, 0.4, 1.0, 0.4, "#f4f4f4"),
    B(-0.4, 0.0, 0.7, 0.4, 1.4, 0.4, "#f4f4f4"),
    B(0.4, 0.0, 0.7, 0.4, 1.4, 0.4, "#f4f4f4"),
    S(0.0, 0.9, 0.0, 1.2, 1.1, 2.0, "#f4f4f4"),
    S(0.0, 1.6, 0.8, 0.8, 0.9, 0.8, "#f4f4f4"),
    S(0.0, 2.1, 0.95, 0.8, 0.7, 0.8, "#f4f4f4"),
    S(0.0, 2.1, 1.25, 0.2, 0.2, 0.2, "#1a1a1a"),
    S(0.4, 2.4, 0.8, 0.3, 0.4, 0.2, "#1a1a1a"),
    S(-0.4, 2.4, 0.8, 0.3, 0.4, 0.2, "#1a1a1a"),
    S(0.5, 1.3, -0.2, 0.3, 0.3, 0.3, "#1a1a1a"),
    S(-0.5, 1.2, 0.3, 0.3, 0.3, 0.3, "#1a1a1a"),
    S(0.3, 1.9, -0.6, 0.3, 0.2, 0.3, "#1a1a1a"),
    B(0.0, 1.4, -1.2, 0.16, 0.16, 0.4, "#f4f4f4"),
], speed=1.0, tags=["floor"])

kind("turnout_gear", "Turnout gear on its peg", (2.4, 5.8, 1.6), 80, [
    B(0.0, 0.0, -0.5, 2.0, 0.3, 0.5, "#3a3a3a", m="metal"),
    B(0.0, 0.3, -0.55, 0.3, 5.0, 0.3, "#3a3a3a", m="metal"),
    C(-0.45, 0.0, 0.2, 0.8, 1.4, 0.8, "#1a1a1a"),
    C(0.45, 0.0, 0.2, 0.8, 1.4, 0.8, "#1a1a1a"),
    B(0.0, 1.4, 0.2, 1.8, 1.4, 1.0, TURNOUT),
    B(0.0, 2.6, 0.15, 2.2, 2.4, 1.16, TURNOUT),
    B(0.0, 2.9, 0.71, 2.22, 0.24, 0.02, REFLECT),
    B(0.0, 1.9, 0.71, 1.82, 0.24, 0.02, REFLECT),
    C(0.0, 5.0, 0.1, 1.8, 0.14, 1.4, "#1a1a1a"),
    S(0.0, 5.05, 0.1, 1.3, 0.75, 1.2, "#1a1a1a"),
    B(0.0, 5.2, 0.7, 0.6, 0.5, 0.08, BRASS, m="metal"),
], speed=0.9, tags=["tall"])

kind("coiled_hose", "Coiled hose", (2.4, 0.9, 2.4), 40, [
    C(0.0, 0.0, 0.0, 2.4, 0.4, 2.4, "#e8dcc0"),
    C(0.0, 0.4, 0.0, 2.0, 0.4, 2.0, "#e0d0b0"),
    C(0.0, 0.0, 0.0, 0.9, 0.82, 0.9, "#3a3a3a"),
    B(0.9, 0.62, 0.0, 0.6, 0.24, 0.3, CHROME, m="metal"),
], speed=0.95, tags=["floor"])

kind("pizza_boxes", "Pizza boxes", (2.3, 1.3, 2.3), 30, [
    B(0.0, 0.0, 0.0, 2.2, 0.4, 2.2, "#e8dcc0"),
    B(0.05, 0.4, 0.05, 2.2, 0.4, 2.2, "#f0e4c8"),
    B(-0.05, 0.8, -0.05, 2.2, 0.4, 2.2, "#e8dcc0"),
    B(0.0, 1.2, 0.0, 1.0, 0.04, 1.0, "#c8241e"),
], speed=1.1, tags=["small", "table"])

kind("beacon", "Warning beacon", (1.1, 1.6, 1.1), 25, [
    C(0.0, 0.0, 0.0, 1.0, 0.5, 1.0, "#2a2a2a"),
    S(0.0, 0.4, 0.0, 0.9, 1.1, 0.9, "#ff9a1a", m="glass", a=0.85),
], speed=1.15, tags=["small", "table"])

kind("step_ladder", "Step ladder", (2.0, 4.4, 1.8), 60, [
    B(-0.85, 0.0, -0.7, 0.2, 4.0, 0.2, "#c8ccd2", m="metal"),
    B(0.85, 0.0, -0.7, 0.2, 4.0, 0.2, "#c8ccd2", m="metal"),
    B(-0.85, 0.0, 0.7, 0.2, 4.0, 0.2, "#c8ccd2", m="metal"),
    B(0.85, 0.0, 0.7, 0.2, 4.0, 0.2, "#c8ccd2", m="metal"),
    B(0.0, 1.0, 0.45, 1.5, 0.16, 0.7, "#a8acb2", m="metal"),
    B(0.0, 2.0, 0.2, 1.5, 0.16, 0.7, "#a8acb2", m="metal"),
    B(0.0, 3.0, -0.05, 1.5, 0.16, 0.7, "#a8acb2", m="metal"),
    B(0.0, 4.0, 0.0, 1.9, 0.3, 1.6, FIRE_RED, m="metal"),
], speed=0.95, tags=["tall"])

kind("punch_bag", "Punch bag", (1.8, 5.6, 1.8), 80, [
    C(0.0, 0.0, 0.0, 1.8, 0.3, 1.8, "#2a2a2a", m="metal"),
    C(0.0, 0.3, 0.0, 0.3, 1.0, 0.3, "#2a2a2a", m="metal"),
    C(0.0, 1.3, 0.0, 1.4, 3.6, 1.4, "#a01a14"),
    C(0.0, 2.9, 0.0, 1.44, 0.3, 1.44, "#1a1a1a"),
    C(0.0, 4.9, 0.0, 1.0, 0.5, 1.0, "#2a2a2a"),
    C(0.0, 5.4, 0.0, 0.2, 0.2, 0.2, CHROME, m="metal"),
], speed=0.9, tags=["tall"])

kind("lunch_box", "Lunch box", (1.4, 1.2, 0.9), 20, [
    B(0.0, 0.0, 0.0, 1.3, 0.9, 0.8, "#2a6ab8", m="metal"),
    B(0.0, 0.9, 0.0, 1.2, 0.1, 0.7, "#2a6ab8", m="metal"),
    B(0.0, 1.0, 0.0, 0.8, 0.14, 0.14, "#2a2a2a"),
    B(0.0, 0.4, 0.41, 0.6, 0.3, 0.02, "#f2c230"),
], speed=1.2, tags=["small", "table"])


# ===================================================== the starlight orbital
SPACE_WHITE = "#eef0f2"
SPACE_ORANGE = "#f08a2a"
SPACE_TEAL = "#2ab0a8"
VISOR = "#c89a2a"

kind("space_helmet", "Space helmet", (1.8, 2.0, 1.8), 40, [
    C(0.0, 0.0, 0.0, 1.5, 0.3, 1.5, "#a8acb2", m="metal"),
    S(0.0, 0.2, 0.0, 1.8, 1.8, 1.8, SPACE_WHITE),
    S(0.0, 0.5, 0.42, 1.3, 1.0, 0.9, VISOR, m="glass", a=0.9),
    B(0.0, 1.7, 0.0, 0.3, 0.3, 0.3, SPACE_ORANGE),
], speed=1.1, tags=["small"])

kind("egg_chair", "Egg chair", (3.0, 4.6, 3.0), 80, [
    C(0.0, 0.0, 0.0, 1.8, 0.3, 1.8, "#d8dce2", m="metal"),
    C(0.0, 0.3, 0.0, 0.4, 0.8, 0.4, "#d8dce2", m="metal"),
    S(0.0, 0.9, -0.2, 3.0, 3.7, 2.6, SPACE_WHITE),
    S(0.0, 1.4, 0.5, 2.2, 2.6, 1.6, SPACE_ORANGE),
], speed=0.95, tags=["sit"])

kind("lava_lamp", "Lava lamp", (1.0, 2.8, 1.0), 25, [
    K(0.0, 0.0, 0.0, 1.0, 0.8, 1.0, "#c8ccd2", m="metal"),
    C(0.0, 0.8, 0.0, 0.7, 1.6, 0.7, "#ff6a8a", m="glass", a=0.8),
    S(0.0, 1.1, 0.0, 0.4, 0.5, 0.4, "#ffd23a", m="neon"),
    S(0.08, 1.7, 0.0, 0.3, 0.4, 0.3, "#ffd23a", m="neon"),
    K(0.0, 2.4, 0.0, 0.7, 0.4, 0.7, "#c8ccd2", m="metal"),
], speed=1.15, tags=["small", "table"])

kind("suitcase", "Suitcase", (2.2, 2.4, 1.0), 45, [
    B(0.0, 0.0, 0.0, 2.1, 2.0, 0.9, "#c8541e"),
    B(0.0, 0.3, 0.46, 1.8, 0.2, 0.02, "#e8e0d0"),
    B(0.0, 1.4, 0.46, 1.8, 0.2, 0.02, "#e8e0d0"),
    B(-0.4, 2.0, 0.0, 0.14, 0.3, 0.14, "#2a2a2a"),
    B(0.4, 2.0, 0.0, 0.14, 0.3, 0.14, "#2a2a2a"),
    B(0.0, 2.24, 0.0, 0.94, 0.14, 0.2, "#2a2a2a"),
    B(-0.6, 0.8, 0.46, 0.4, 0.4, 0.04, SPACE_TEAL),
], speed=1.05, tags=["small", "floor"])

kind("space_food", "Space food packs", (1.6, 1.0, 1.2), 20, [
    B(-0.4, 0.0, 0.0, 0.7, 0.9, 1.0, "#d8dce2", m="metal"),
    B(0.4, 0.0, 0.1, 0.7, 0.8, 0.9, "#c8ccd2", m="metal"),
    B(-0.4, 0.3, 0.51, 0.5, 0.4, 0.02, SPACE_ORANGE),
    B(0.4, 0.3, 0.56, 0.5, 0.3, 0.02, SPACE_TEAL),
], speed=1.2, tags=["small", "table"])

kind("satellite_model", "Satellite model", (2.6, 2.6, 1.2), 30, [
    C(0.0, 0.0, 0.0, 0.8, 0.2, 0.8, "#2a2a2a"),
    C(0.0, 0.2, 0.0, 0.14, 1.2, 0.14, "#a8acb2", m="metal"),
    C(0.0, 1.4, 0.0, 0.9, 1.0, 0.9, "#e8c050", m="metal"),
    B(-0.9, 1.7, 0.0, 0.8, 0.5, 0.06, "#2a4a8a", m="glass"),
    B(0.9, 1.7, 0.0, 0.8, 0.5, 0.06, "#2a4a8a", m="glass"),
    S(0.0, 2.3, 0.0, 0.6, 0.3, 0.6, SPACE_WHITE),
], speed=1.15, tags=["small", "table"])

kind("flight_suit", "Flight suit on a stand", (2.4, 6.0, 1.5), 80, [
    B(0.0, 0.0, -0.4, 1.8, 0.3, 0.6, "#a8acb2", m="metal"),
    B(0.0, 0.3, -0.5, 0.3, 5.0, 0.3, "#a8acb2", m="metal"),
    C(-0.45, 0.0, 0.2, 0.8, 1.6, 0.8, SPACE_WHITE),
    C(0.45, 0.0, 0.2, 0.8, 1.6, 0.8, SPACE_WHITE),
    B(0.0, 1.6, 0.2, 1.8, 1.4, 1.0, SPACE_WHITE),
    B(0.0, 3.0, 0.15, 2.2, 2.0, 1.1, SPACE_WHITE),
    B(0.0, 3.4, 0.71, 0.8, 0.8, 0.02, SPACE_ORANGE),
    S(0.0, 5.0, 0.1, 1.3, 1.0, 1.2, SPACE_WHITE),
    S(0.0, 5.2, 0.5, 0.9, 0.6, 0.4, VISOR, m="glass"),
], speed=0.9, tags=["tall"])

kind("moon_boots", "Moon boots", (1.9, 1.8, 1.8), 35, [
    C(-0.45, 0.0, 0.0, 0.9, 1.6, 0.9, "#e8e8e0"),
    C(0.45, 0.0, 0.0, 0.9, 1.6, 0.9, "#e8e8e0"),
    B(-0.45, 0.0, 0.3, 0.9, 0.5, 1.2, "#d8d8d0"),
    B(0.45, 0.0, 0.3, 0.9, 0.5, 1.2, "#d8d8d0"),
    C(-0.45, 0.5, 0.0, 0.94, 0.2, 0.94, SPACE_ORANGE),
    C(0.45, 0.5, 0.0, 0.94, 0.2, 0.94, SPACE_ORANGE),
], speed=1.1, tags=["small", "floor"])

kind("jetpack", "Jetpack", (2.0, 2.8, 1.4), 45, [
    C(-0.5, 0.4, 0.0, 0.8, 2.0, 0.8, "#c8ccd2", m="metal"),
    C(0.5, 0.4, 0.0, 0.8, 2.0, 0.8, "#c8ccd2", m="metal"),
    K(-0.5, 0.0, 0.0, 0.6, 0.4, 0.6, "#3a3a3a"),
    K(0.5, 0.0, 0.0, 0.6, 0.4, 0.6, "#3a3a3a"),
    B(0.0, 0.8, 0.55, 1.8, 1.6, 0.2, SPACE_ORANGE),
    S(-0.5, 2.2, 0.0, 0.8, 0.5, 0.8, "#c8ccd2", m="metal"),
    S(0.5, 2.2, 0.0, 0.8, 0.5, 0.8, "#c8ccd2", m="metal"),
], speed=1.0, tags=["small"])

kind("ufo_lamp", "Flying saucer lamp", (2.0, 2.2, 2.0), 30, [
    C(0.0, 0.0, 0.0, 1.0, 0.2, 1.0, "#2a2a2a"),
    C(0.0, 0.2, 0.0, 0.14, 1.0, 0.14, "#a8acb2", m="metal"),
    C(0.0, 1.2, 0.0, 2.0, 0.3, 2.0, "#c8ccd2", m="metal"),
    S(0.0, 1.3, 0.0, 1.0, 0.8, 1.0, "#8affd8", m="glass", a=0.8),
    S(0.0, 1.2, 0.0, 0.3, 0.3, 0.3, "#8affd8", m="neon"),
], speed=1.15, tags=["small", "table"])

kind("star_globe", "Star globe", (1.6, 2.4, 1.6), 30, [
    C(0.0, 0.0, 0.0, 1.2, 0.3, 1.2, "#3a2a1a"),
    C(0.0, 0.3, 0.0, 0.2, 0.6, 0.2, BRASS, m="metal"),
    S(0.0, 0.8, 0.0, 1.6, 1.6, 1.6, "#1a2a5a"),
    S(0.3, 1.9, 0.5, 0.14, 0.14, 0.14, "#fff4c8", m="neon"),
    S(-0.5, 1.4, 0.4, 0.14, 0.14, 0.14, "#fff4c8", m="neon"),
    S(0.5, 1.2, -0.4, 0.14, 0.14, 0.14, "#fff4c8", m="neon"),
], speed=1.15, tags=["small", "table"])

kind("hover_drone", "Service drone", (1.8, 1.4, 1.8), 30, [
    C(0.0, 0.0, 0.0, 0.8, 0.3, 0.8, "#3a3a3a"),
    S(0.0, 0.3, 0.0, 1.4, 0.9, 1.4, SPACE_WHITE),
    S(0.0, 0.6, 0.55, 0.5, 0.4, 0.3, "#2ab0f0", m="neon"),
    B(0.0, 1.1, 0.0, 1.8, 0.1, 0.24, "#a8acb2", m="metal"),
    B(0.0, 1.1, 0.0, 0.24, 0.1, 1.8, "#a8acb2", m="metal"),
], speed=1.15, tags=["small"])

kind("cocktail_orb", "Zero-G cocktail", (0.9, 1.6, 0.9), 20, [
    C(0.0, 0.0, 0.0, 0.7, 0.1, 0.7, "#c8ccd2", m="metal"),
    C(0.0, 0.1, 0.0, 0.1, 0.6, 0.1, "#c8ccd2", m="metal"),
    S(0.0, 0.6, 0.0, 0.9, 0.9, 0.9, "#e8f4ff", m="glass", a=0.6),
    S(0.0, 0.75, 0.0, 0.6, 0.6, 0.6, "#ff5a8a", m="glass", a=0.8),
    C(0.15, 1.2, 0.0, 0.08, 0.4, 0.08, SPACE_ORANGE),
], speed=1.2, tags=["small", "table"])

kind("space_plant", "Hydroponic pod", (1.8, 2.8, 1.8), 40, [
    C(0.0, 0.0, 0.0, 1.6, 0.9, 1.6, SPACE_WHITE),
    C(0.0, 0.9, 0.0, 1.4, 0.1, 1.4, "#3a2a1a"),
    S(0.0, 1.0, 0.0, 1.5, 1.6, 1.5, "#4ac85a"),
    S(0.3, 2.2, 0.2, 0.4, 0.4, 0.4, "#f0d83a"),
    S(-0.4, 1.9, -0.2, 0.36, 0.36, 0.36, "#ff7a3a"),
    C(0.0, 0.4, 0.81, 0.6, 0.2, 0.02, "#2ab0f0", m="neon"),
], speed=1.05, tags=["plant"])

kind("oxygen_tank", "Oxygen tank", (1.2, 3.4, 1.2), 50, [
    C(0.0, 0.0, 0.0, 1.1, 2.8, 1.1, "#e8e8e8", m="metal"),
    S(0.0, 2.5, 0.0, 1.1, 0.6, 1.1, "#e8e8e8", m="metal"),
    C(0.0, 2.9, 0.0, 0.3, 0.3, 0.3, "#3a3a3a", m="metal"),
    C(0.0, 3.1, 0.0, 0.5, 0.2, 0.5, "#2a8a3a"),
    C(0.0, 1.2, 0.0, 1.14, 0.3, 1.14, "#2a8a3a"),
], speed=1.0, tags=["tall"])

kind("ray_gun", "Toy ray gun", (2.0, 1.0, 0.6), 20, [
    B(-0.4, 0.0, 0.0, 0.4, 0.8, 0.3, "#c8241e"),
    C(0.2, 0.5, 0.0, 0.6, 0.4, 0.6, "#c8ccd2", m="metal"),
    B(0.45, 0.55, 0.0, 0.9, 0.3, 0.3, "#c8ccd2", m="metal"),
    S(0.8, 0.5, 0.0, 0.36, 0.4, 0.36, "#8aff6a", m="neon"),
], speed=1.25, tags=["small", "table"])

kind("luggage_cart", "Luggage cart", (3.4, 5.4, 2.4), 70, [
    B(0.0, 0.3, 0.0, 3.2, 0.3, 2.2, BRASS, m="metal"),
    C(-1.4, 0.0, -0.9, 0.5, 0.5, 0.5, "#2a2a2a"), C(1.4, 0.0, -0.9, 0.5, 0.5, 0.5, "#2a2a2a"),
    C(-1.4, 0.0, 0.9, 0.5, 0.5, 0.5, "#2a2a2a"), C(1.4, 0.0, 0.9, 0.5, 0.5, 0.5, "#2a2a2a"),
    B(-1.5, 0.6, 0.0, 0.14, 4.6, 0.14, BRASS, m="metal"),
    B(1.5, 0.6, 0.0, 0.14, 4.6, 0.14, BRASS, m="metal"),
    B(0.0, 5.2, 0.0, 3.14, 0.14, 0.14, BRASS, m="metal"),
    B(0.0, 0.6, 0.0, 2.6, 1.6, 1.4, "#2a4a8a"),
    B(0.2, 2.2, 0.0, 2.0, 1.2, 1.2, SPACE_ORANGE),
], speed=0.9, tags=["tall"])

kind("chrome_bot", "Chrome robot", (2.4, 4.6, 1.6), 70, [
    C(-0.4, 0.0, 0.0, 0.5, 1.6, 0.5, "#c8ccd2", m="metal"),
    C(0.4, 0.0, 0.0, 0.5, 1.6, 0.5, "#c8ccd2", m="metal"),
    C(0.0, 1.6, 0.0, 1.6, 1.8, 1.4, "#d8dce2", m="metal"),
    S(0.0, 3.4, 0.0, 1.3, 1.1, 1.2, "#d8dce2", m="metal"),
    B(0.0, 3.5, 0.6, 0.9, 0.3, 0.06, "#ff3a2a", m="neon"),
    C(0.0, 4.0, 0.0, 0.1, 0.5, 0.1, "#a8acb2", m="metal"),
    S(0.0, 4.4, 0.0, 0.2, 0.2, 0.2, "#ff3a2a", m="neon"),
    B(-0.95, 2.0, 0.0, 0.3, 1.4, 0.3, "#a8acb2", m="metal"),
    B(0.95, 2.0, 0.0, 0.3, 1.4, 0.3, "#a8acb2", m="metal"),
], speed=0.95, tags=["tall"])


# ================================================================ bowling alley (Lucky Strike Lanes)
PIN = "#f6f4ee"
kind("bowling_pin", "Bowling pin", (1.0, 3.0, 1.0), 25, [
    C(0.0, 0.0, 0.0, 0.6, 0.3, 0.6, PIN),
    S(0.0, 0.2, 0.0, 1.0, 1.4, 1.0, PIN),
    C(0.0, 1.5, 0.0, 0.45, 0.5, 0.45, PIN),
    C(0.0, 1.62, 0.0, 0.5, 0.12, 0.5, "#d8302a"),
    C(0.0, 1.84, 0.0, 0.5, 0.12, 0.5, "#d8302a"),
    S(0.0, 2.0, 0.0, 0.7, 1.0, 0.7, PIN),
], speed=1.2)
kind("bowling_ball", "Bowling ball", (1.6, 1.6, 1.6), 50, [
    S(0.0, 0.0, 0.0, 1.6, 1.6, 1.6, "#6a2ad8", m="metal"),
    S(-0.25, 1.2, 0.45, 0.24, 0.24, 0.2, "#1a0a2a"),
    S(0.25, 1.2, 0.45, 0.24, 0.24, 0.2, "#1a0a2a"),
    S(0.0, 0.95, 0.68, 0.26, 0.26, 0.2, "#1a0a2a"),
], speed=1.1)
kind("bowling_shoes", "Bowling shoes", (1.6, 0.9, 2.0), 25, [
    B(-0.4, 0.0, 0.0, 0.7, 0.2, 2.0, "#f4f0e8"),
    B(-0.4, 0.2, -0.2, 0.7, 0.6, 1.4, "#d8302a"),
    B(-0.4, 0.2, 0.6, 0.7, 0.4, 0.7, "#2a5ab0"),
    B(0.4, 0.0, 0.0, 0.7, 0.2, 2.0, "#f4f0e8"),
    B(0.4, 0.2, -0.2, 0.7, 0.6, 1.4, "#d8302a"),
    B(0.4, 0.2, 0.6, 0.7, 0.4, 0.7, "#2a5ab0"),
], speed=1.1)
kind("ball_bag", "Bowling bag", (2.2, 1.9, 1.2), 40, [
    B(0.0, 0.0, 0.0, 2.2, 1.4, 1.2, "#2a2a6a"),
    B(0.0, 0.4, 0.58, 1.8, 0.3, 0.02, "#f4d040"),
    B(-0.5, 1.4, 0.0, 0.2, 0.5, 0.2, "#1a1a3a"),
    B(0.5, 1.4, 0.0, 0.2, 0.5, 0.2, "#1a1a3a"),
    B(0.0, 1.75, 0.0, 1.2, 0.15, 0.2, "#1a1a3a"),
])
kind("jukebox", "Jukebox", (3.0, 5.0, 2.0), 90, [
    B(0.0, 0.0, 0.0, 3.0, 3.2, 2.0, "#8a2a1a"),
    S(0.0, 2.4, 0.0, 3.0, 2.6, 2.0, "#8a2a1a"),
    B(0.0, 1.0, 0.9, 2.2, 1.2, 0.2, "#f4d040", m="neon"),
    B(0.0, 2.6, 0.95, 1.6, 1.0, 0.1, "#cfe8ff", m="glass", a=0.6),
    B(-1.3, 0.4, 0.92, 0.2, 3.4, 0.12, "#ff5aa8", m="neon"),
    B(1.3, 0.4, 0.92, 0.2, 3.4, 0.12, "#4af0ff", m="neon"),
], speed=0.9, tags=["tall"])
kind("gumball_machine", "Gumball machine", (1.4, 3.4, 1.4), 40, [
    C(0.0, 0.0, 0.0, 1.2, 0.3, 1.2, "#d8302a", m="metal"),
    C(0.0, 0.3, 0.0, 0.3, 1.0, 0.3, "#d8302a", m="metal"),
    B(0.0, 1.3, 0.0, 1.0, 0.7, 1.0, "#d8302a", m="metal"),
    S(0.0, 1.9, 0.0, 1.4, 1.3, 1.4, "#cfe8ff", m="glass", a=0.5),
    S(0.2, 2.2, 0.2, 0.3, 0.3, 0.3, "#f4d040"), S(-0.2, 2.4, -0.1, 0.3, 0.3, 0.3, "#4ab0e0"),
    S(0.0, 2.0, -0.3, 0.3, 0.3, 0.3, "#7ae04a"),
    C(0.0, 3.1, 0.0, 0.5, 0.3, 0.5, "#d8302a", m="metal"),
])
kind("milkshake", "Milkshake", (0.9, 2.2, 0.9), 15, [
    C(0.0, 0.0, 0.0, 0.5, 0.2, 0.5, "#cfe8ff", m="glass", a=0.6),
    C(0.0, 0.2, 0.0, 0.2, 0.3, 0.2, "#cfe8ff", m="glass", a=0.6),
    K(0.0, 0.5, 0.0, 0.8, 1.0, 0.8, "#f8c8d8"),
    S(0.0, 1.35, 0.0, 0.8, 0.5, 0.8, "#f4f4f4"),
    S(0.0, 1.7, 0.0, 0.3, 0.3, 0.3, "#d8302a"),
    C(0.2, 1.4, 0.0, 0.1, 0.8, 0.1, "#f4d040"),
])
kind("burger_basket", "Burger basket", (1.8, 1.4, 1.4), 25, [
    B(0.0, 0.0, 0.0, 1.8, 0.4, 1.4, "#d8302a"),
    B(0.0, 0.4, 0.0, 1.6, 0.04, 1.2, "#f4f0e8"),
    C(-0.3, 0.44, 0.0, 0.9, 0.25, 0.9, "#c88a3a"), C(-0.3, 0.69, 0.0, 0.95, 0.2, 0.95, "#5a3a24"),
    C(-0.3, 0.89, 0.0, 0.9, 0.35, 0.9, "#d89a4a"),
    B(0.55, 0.44, 0.0, 0.5, 0.5, 0.8, "#f4d040"),
])
kind("napkin_holder", "Napkin dispenser", (1.2, 1.2, 0.8), 20, [
    B(0.0, 0.0, 0.0, 1.2, 1.2, 0.8, "#d8dce2", m="metal"),
    B(0.0, 0.3, 0.38, 0.8, 0.7, 0.02, "#f4f4f4"),
    C(-0.45, 0.0, 0.0, 0.2, 0.7, 0.2, "#d8302a"),
])
kind("pie_stand", "Pie under a dome", (1.6, 1.9, 1.6), 25, [
    C(0.0, 0.0, 0.0, 0.8, 0.15, 0.8, "#d8dce2", m="metal"),
    C(0.0, 0.15, 0.0, 0.2, 0.5, 0.2, "#d8dce2", m="metal"),
    C(0.0, 0.65, 0.0, 1.5, 0.1, 1.5, "#d8dce2", m="metal"),
    C(0.0, 0.75, 0.0, 1.2, 0.3, 1.2, "#e8a04a"),
    S(0.0, 0.75, 0.0, 1.6, 1.15, 1.6, "#cfe8ff", m="glass", a=0.35),
])
kind("cactus_pot", "Potted cactus", (1.6, 3.0, 1.6), 35, [
    C(0.0, 0.0, 0.0, 1.4, 0.9, 1.4, "#c86a3a"),
    C(0.0, 0.9, 0.0, 0.8, 2.1, 0.8, "#4a8a4a"),
    B(-0.55, 1.6, 0.0, 0.5, 0.3, 0.4, "#4a8a4a"), B(-0.6, 1.9, 0.0, 0.3, 0.8, 0.3, "#4a8a4a"),
    B(0.55, 1.3, 0.0, 0.5, 0.3, 0.4, "#4a8a4a"), B(0.6, 1.6, 0.0, 0.3, 0.7, 0.3, "#4a8a4a"),
    S(0.0, 2.7, 0.0, 0.4, 0.3, 0.4, "#f07aa8"),
], tags=["tall"])
kind("lawn_flamingo", "Lawn flamingo", (1.2, 3.4, 1.6), 25, [
    C(-0.15, 0.0, 0.0, 0.1, 1.6, 0.1, "#3a3a3a"), C(0.15, 0.0, 0.0, 0.1, 1.6, 0.1, "#3a3a3a"),
    S(0.0, 1.5, -0.05, 1.0, 0.9, 1.5, "#f07aa8"),
    B(0.0, 2.2, 0.45, 0.2, 0.9, 0.2, "#f07aa8"),
    S(0.0, 2.9, 0.5, 0.45, 0.45, 0.5, "#f07aa8"),
    B(0.0, 2.9, 0.62, 0.15, 0.15, 0.3, "#2a2a2a"),
], speed=1.1, tags=["tall"])
kind("gas_pump", "Gas pump", (2.0, 5.2, 1.6), 90, [
    B(0.0, 0.0, 0.0, 2.0, 0.4, 1.6, "#3a3a3a"),
    B(0.0, 0.4, 0.0, 1.8, 3.6, 1.4, "#d8302a"),
    B(0.0, 2.6, 0.71, 1.2, 0.8, 0.02, "#f4f4e8"),
    S(0.0, 4.0, 0.0, 1.6, 1.2, 1.0, "#f4f4e8", m="neon"),
    B(0.85, 1.2, 0.0, 0.2, 1.4, 0.4, "#2a2a2a"),
], speed=0.9, tags=["tall"])
kind("parking_meter", "Parking meter", (0.9, 4.0, 0.9), 40, [
    C(0.0, 0.0, 0.0, 0.3, 2.8, 0.3, "#5a5a62", m="metal"),
    B(0.0, 2.8, 0.0, 0.8, 0.9, 0.6, "#8a8e98", m="metal"),
    S(0.0, 3.4, 0.0, 0.8, 0.6, 0.6, "#8a8e98", m="metal"),
    B(0.0, 3.0, 0.31, 0.5, 0.4, 0.02, "#f4f4e8"),
], tags=["tall"])
kind("putter_bucket", "Putters in a bucket", (1.4, 3.4, 1.4), 30, [
    C(0.0, 0.0, 0.0, 1.4, 1.4, 1.4, "#2a8a4a"),
    C(-0.3, 1.4, 0.0, 0.12, 1.9, 0.12, "#d8dce2", m="metal"), C(0.3, 1.4, 0.1, 0.12, 1.7, 0.12, "#d8dce2", m="metal"),
    C(0.0, 1.4, -0.3, 0.12, 1.8, 0.12, "#d8dce2", m="metal"),
    B(-0.3, 3.2, 0.0, 0.3, 0.2, 0.2, "#1a1a1a"), B(0.3, 3.0, 0.1, 0.3, 0.2, 0.2, "#d8302a"),
    B(0.0, 3.1, -0.3, 0.3, 0.2, 0.2, "#2a5ab0"),
])
kind("pool_balls", "Racked pool balls", (1.6, 0.6, 1.6), 20, [
    B(0.0, 0.0, 0.0, 1.6, 0.1, 1.6, "#5a3a24"),
    S(-0.4, 0.1, 0.3, 0.45, 0.45, 0.45, "#f4d040"), S(0.0, 0.1, 0.3, 0.45, 0.45, 0.45, "#2a5ab0"),
    S(0.4, 0.1, 0.3, 0.45, 0.45, 0.45, "#d8302a"), S(-0.2, 0.1, -0.05, 0.45, 0.45, 0.45, "#6a2a8a"),
    S(0.2, 0.1, -0.05, 0.45, 0.45, 0.45, "#1a1a1a"), S(0.0, 0.1, -0.4, 0.45, 0.45, 0.45, "#f08a2a"),
])
kind("trophy_pin", "Bowling trophy", (1.4, 3.6, 1.4), 35, [
    B(0.0, 0.0, 0.0, 1.4, 0.8, 1.4, "#3a2a1a"),
    C(0.0, 0.8, 0.0, 0.4, 0.8, 0.4, GOLD, m="metal"),
    S(0.0, 1.6, 0.0, 0.8, 1.0, 0.8, GOLD, m="metal"),
    C(0.0, 2.5, 0.0, 0.35, 0.4, 0.35, GOLD, m="metal"),
    S(0.0, 2.8, 0.0, 0.55, 0.8, 0.55, GOLD, m="metal"),
], tags=["tall"])


# ================================================================ curiosity shop (Tock & Sons Curiosities)
kind("mantel_clock", "Mantel clock", (2.2, 2.2, 1.2), 35, [
    B(0.0, 0.0, 0.0, 2.2, 0.3, 1.2, "#5a3a24"),
    B(0.0, 0.3, 0.0, 1.8, 1.2, 1.0, "#6a4a2a"),
    S(0.0, 1.1, 0.0, 1.8, 1.1, 1.0, "#6a4a2a"),
    C(0.0, 0.6, 0.48, 1.2, 1.2, 0.06, "#e8e0c8"),
    S(0.0, 1.9, 0.0, 0.3, 0.3, 0.3, "#c8a048", m="metal"),
])
kind("carriage_clock", "Carriage clock", (1.2, 1.8, 1.0), 25, [
    B(0.0, 0.0, 0.0, 1.2, 0.2, 1.0, "#c8a048", m="metal"),
    B(0.0, 0.2, 0.0, 1.0, 1.0, 0.8, "#cfe8ff", m="glass", a=0.5),
    B(0.0, 0.3, 0.41, 0.7, 0.7, 0.02, "#e8e0c8"),
    B(0.0, 1.2, 0.0, 1.2, 0.2, 1.0, "#c8a048", m="metal"),
    C(0.0, 1.4, 0.0, 0.5, 0.4, 0.2, "#c8a048", m="metal"),
])
kind("gramophone", "Gramophone", (2.2, 3.4, 2.6), 45, [
    B(0.0, 0.0, 0.0, 2.0, 1.2, 2.0, "#5a3a24"),
    C(0.0, 1.2, 0.0, 1.8, 0.1, 1.8, "#1a1a1a"),
    C(0.6, 1.3, -0.6, 0.2, 1.0, 0.2, "#c8a048", m="metal"),
    K(0.0, 1.8, 0.2, 2.2, 1.6, 2.2, "#c8a048", m="metal"),
])
kind("diving_helmet", "Diving helmet", (2.0, 2.4, 2.0), 50, [
    C(0.0, 0.0, 0.0, 2.0, 0.5, 2.0, "#c8a048", m="metal"),
    S(0.0, 0.3, 0.0, 1.9, 2.0, 1.9, "#c88a3a", m="metal"),
    C(0.0, 0.9, 0.85, 0.9, 0.9, 0.2, "#2a3a4a", m="glass"),
    C(-0.85, 1.0, 0.0, 0.25, 0.7, 0.7, "#2a3a4a", m="glass"),
    C(0.85, 1.0, 0.0, 0.25, 0.7, 0.7, "#2a3a4a", m="glass"),
])
kind("ship_bottle", "Ship in a bottle", (2.6, 1.2, 1.0), 20, [
    B(-0.9, 0.0, 0.0, 0.3, 0.2, 0.8, "#5a3a24"), B(0.9, 0.0, 0.0, 0.3, 0.2, 0.8, "#5a3a24"),
    C(0.0, 0.2, 0.0, 2.2, 0.9, 0.9, "#cfe8ff", m="glass", a=0.4),
    B(0.0, 0.3, 0.0, 1.2, 0.3, 0.4, "#5a3a24"), B(0.0, 0.6, 0.0, 0.08, 0.45, 0.08, "#e8e0c8"),
])
kind("typewriter", "Typewriter", (2.4, 1.4, 2.0), 40, [
    B(0.0, 0.0, 0.0, 2.4, 0.6, 2.0, "#1a1a1a"),
    B(0.0, 0.6, -0.5, 2.2, 0.5, 0.8, "#1a1a1a"),
    C(0.0, 1.1, -0.5, 2.4, 0.3, 0.3, "#2a2a2a"),
    B(0.0, 0.6, 0.5, 1.8, 0.1, 0.8, "#e8e0c8"),
])
kind("phrenology_head", "Phrenology head", (1.4, 2.6, 1.4), 30, [
    C(0.0, 0.0, 0.0, 1.2, 0.4, 1.2, "#5a3a24"),
    C(0.0, 0.4, 0.0, 0.6, 0.6, 0.6, "#f4f0e8"),
    S(0.0, 1.0, 0.0, 1.3, 1.6, 1.4, "#f4f0e8"),
    B(0.0, 1.9, 0.0, 1.0, 0.05, 1.2, "#2a2a2a"),
])
kind("music_box", "Music box", (1.8, 1.4, 1.4), 25, [
    B(0.0, 0.0, 0.0, 1.8, 0.8, 1.4, "#8a2a3a"),
    B(0.0, 0.8, -0.65, 1.8, 0.6, 0.1, "#8a2a3a"),
    C(0.0, 0.8, 0.1, 0.6, 0.1, 0.6, "#c8a048", m="metal"),
    C(0.0, 0.9, 0.1, 0.2, 0.5, 0.2, "#f8d8e4"),
], speed=1.1)


# ================================================================ theatre (the Theatre Royal)
kind("yorick_skull", "Skull on a cushion", (1.6, 1.4, 1.6), 20, [
    B(0.0, 0.0, 0.0, 1.6, 0.4, 1.6, "#8a1a2a"),
    S(0.0, 0.4, 0.0, 1.0, 0.9, 1.1, "#f0ead8"),
    B(0.0, 0.4, 0.35, 0.6, 0.3, 0.3, "#f0ead8"),
    B(-0.22, 0.85, 0.5, 0.22, 0.22, 0.06, "#1a1a1a"), B(0.22, 0.85, 0.5, 0.22, 0.22, 0.06, "#1a1a1a"),
])
kind("top_hat", "Top hat", (1.6, 1.6, 1.6), 20, [
    C(0.0, 0.0, 0.0, 1.6, 0.12, 1.6, "#1a1a1a"),
    C(0.0, 0.12, 0.0, 1.1, 1.3, 1.1, "#1a1a1a"),
    C(0.0, 0.35, 0.0, 1.12, 0.25, 1.12, "#8a1a2a"),
])
kind("stage_lantern", "Stage lantern", (1.8, 4.4, 1.8), 50, [
    C(0.0, 0.0, 0.0, 1.6, 0.2, 1.6, "#2a2a2e"), C(0.0, 0.2, 0.0, 0.3, 2.6, 0.3, "#2a2a2e"),
    B(0.0, 2.8, 0.0, 1.4, 0.3, 0.3, "#2a2a2e"),
    C(0.0, 3.0, 0.0, 1.2, 1.4, 1.2, "#2a2a2e"),
    C(0.0, 3.2, 0.62, 1.0, 1.0, 0.08, "#fff4c0", m="neon"),
], tags=["tall"])
kind("prop_crown", "Prop crown", (1.4, 1.2, 1.4), 20, [
    B(0.0, 0.0, 0.0, 1.4, 0.2, 1.4, "#8a1a2a"),
    C(0.0, 0.2, 0.0, 1.1, 0.5, 1.1, "#e0b040", m="metal"),
    K(-0.4, 0.7, 0.0, 0.3, 0.4, 0.3, "#e0b040", m="metal"), K(0.4, 0.7, 0.0, 0.3, 0.4, 0.3, "#e0b040", m="metal"),
    K(0.0, 0.7, 0.4, 0.3, 0.4, 0.3, "#e0b040", m="metal"), K(0.0, 0.7, -0.4, 0.3, 0.4, 0.3, "#e0b040", m="metal"),
    S(0.0, 0.4, 0.5, 0.25, 0.25, 0.1, "#d8243a"),
])
kind("bouquet", "Bouquet", (1.4, 2.0, 1.4), 15, [
    K(0.0, 0.0, 0.0, 0.8, 1.0, 0.8, "#f4f0e8"),
    S(0.0, 0.9, 0.0, 1.4, 0.9, 1.4, "#d8243a"),
    S(0.3, 1.3, 0.2, 0.6, 0.6, 0.6, "#f07aa8"), S(-0.3, 1.3, -0.2, 0.6, 0.6, 0.6, "#f4d040"),
])
kind("makeup_case", "Make-up case", (2.0, 1.4, 1.4), 30, [
    B(0.0, 0.0, 0.0, 2.0, 0.9, 1.4, "#2a2a3a"),
    B(0.0, 0.9, -0.6, 2.0, 0.5, 0.2, "#2a2a3a"),
    B(0.0, 0.9, 0.0, 1.6, 0.05, 1.0, "#f07aa8"),
    C(-0.6, 0.9, 0.3, 0.3, 0.3, 0.3, "#d8243a"), C(0.5, 0.9, 0.3, 0.3, 0.2, 0.3, "#f4d040"),
])
kind("dress_form", "Dressmaker's dummy", (2.0, 5.6, 1.6), 60, [
    C(0.0, 0.0, 0.0, 1.6, 0.2, 1.6, "#3a2a1a"), C(0.0, 0.2, 0.0, 0.2, 2.2, 0.2, "#3a2a1a"),
    S(0.0, 2.2, 0.0, 1.6, 1.4, 1.2, "#e8d8c0"), B(0.0, 3.2, 0.0, 1.6, 1.6, 1.0, "#e8d8c0"),
    S(0.0, 4.4, 0.0, 1.9, 0.8, 1.2, "#e8d8c0"), C(0.0, 5.0, 0.0, 0.3, 0.6, 0.3, "#3a2a1a"),
], tags=["tall"])
kind("feather_fan", "Feather fan", (2.4, 2.4, 0.8), 15, [
    B(0.0, 0.0, 0.0, 0.3, 1.0, 0.3, "#3a2a1a"),
    S(-0.6, 1.0, 0.0, 0.8, 1.4, 0.3, "#f07aa8"), S(0.0, 1.0, 0.0, 0.8, 1.4, 0.3, "#f4f0e8"),
    S(0.6, 1.0, 0.0, 0.8, 1.4, 0.3, "#f07aa8"),
])


# ================================================================ farm (the Big Red Barn)
kind("hay_bale", "Hay bale", (3.0, 2.0, 2.0), 60, [
    B(0.0, 0.0, 0.0, 3.0, 1.92, 2.0, "#d8b860", dec="straw"),
    B(-0.8, 0.0, 0.0, 0.12, 2.0, 2.0, "#8a6a2a"), B(0.8, 0.0, 0.0, 0.12, 2.0, 2.0, "#8a6a2a"),
])
kind("milk_pail", "Milk pail", (1.4, 1.6, 1.4), 20, [
    C(0.0, 0.0, 0.0, 1.2, 1.3, 1.2, "#b8bcc4", m="metal"),
    C(0.0, 1.3, 0.0, 1.0, 0.05, 1.0, "#f8f8f0"),
    B(0.0, 1.35, 0.0, 1.3, 0.25, 0.12, "#8a8a92"),
])
kind("butter_churn", "Butter churn", (1.6, 3.6, 1.6), 40, [
    C(0.0, 0.0, 0.0, 1.5, 2.4, 1.5, "#a87a4a"),
    C(0.0, 0.6, 0.0, 1.56, 0.15, 1.56, "#4a4a4a"), C(0.0, 1.8, 0.0, 1.56, 0.15, 1.56, "#4a4a4a"),
    C(0.0, 2.4, 0.0, 1.1, 0.2, 1.1, "#8a5a2a"),
    C(0.0, 2.6, 0.0, 0.15, 1.0, 0.15, "#8a5a2a"),
], tags=["tall"])
kind("chicken", "Chicken", (1.0, 1.6, 2.0), 15, [
    S(0.0, 0.0, -0.1, 1.0, 1.0, 1.3, "#f4f0e8"),
    S(0.0, 0.8, 0.45, 0.6, 0.6, 0.6, "#f4f0e8"),
    B(0.0, 1.35, 0.45, 0.12, 0.25, 0.3, "#d8243a"),
    B(0.0, 0.85, 0.8, 0.2, 0.15, 0.3, "#e8a83a"),
    B(0.0, 0.6, -0.75, 0.2, 0.6, 0.3, "#e8e4dc"),
])
kind("apple_basket", "Basket of apples", (2.0, 1.8, 2.0), 30, [
    C(0.0, 0.0, 0.0, 2.0, 1.2, 2.0, "#a87a4a", dec="wicker"),
    S(-0.4, 1.0, 0.0, 0.7, 0.7, 0.7, "#c8282a"), S(0.4, 1.0, 0.2, 0.7, 0.7, 0.7, "#d83a2a"),
    S(0.0, 1.1, -0.4, 0.7, 0.7, 0.7, "#8ab83a"),
])
kind("scarecrow", "Scarecrow", (3.4, 6.4, 1.2), 70, [
    B(0.0, 0.0, 0.0, 0.3, 4.4, 0.3, "#6a4a2a"),
    B(0.0, 2.6, 0.0, 1.8, 2.0, 0.9, "#5a7a9a", dec="flannel"),
    B(0.0, 4.0, 0.0, 3.4, 0.3, 0.3, "#6a4a2a"),
    B(-1.3, 3.6, 0.0, 0.8, 0.8, 0.8, "#5a7a9a"), B(1.3, 3.6, 0.0, 0.8, 0.8, 0.8, "#5a7a9a"),
    S(0.0, 4.6, 0.0, 1.0, 1.0, 0.9, "#d8c890"),
    C(0.0, 5.5, 0.0, 1.8, 0.15, 1.2, "#c8a050"), K(0.0, 5.65, 0.0, 1.0, 0.75, 0.9, "#c8a050"),
], tags=["tall"])
kind("seed_sack", "Sack of seed", (1.8, 2.4, 1.4), 30, [
    R(0.0, 0.0, 0.0, 1.8, 2.0, 1.4, "#c8b890", dec="ea24_burlap"),
    C(0.0, 2.0, 0.0, 0.6, 0.4, 0.6, "#b8a880"),
])
kind("washtub", "Washtub", (2.6, 1.6, 2.6), 35, [
    C(0.0, 0.0, 0.0, 2.6, 1.2, 2.6, "#9aa0a8", m="metal"),
    C(0.0, 1.2, 0.0, 2.3, 0.05, 2.3, "#cfe0ef"),
    B(0.0, 0.6, 0.9, 1.2, 1.0, 0.12, "#c8c0b0"),
])


# ================================================== a place's own kinds
# A place that brings files of its own (app/models/areas/prop_panic/) brings
# the things to hide as that belong to it, from its own module, as it is
# imported::
#
#     cat.extend("postoffice", {
#         "parcel": cat.thing("Parcel", (1.8, 1.5, 1.6), 40, [
#             B(0.0, 0.0, 0.0, 1.8, 1.4, 1.6, "#c8a070"),
#             ...], tags=["small"]),
#         ...})
#
# Everywhere outside that module a kind is called after its place as well
# ("postoffice_parcel"): two places can both have a parcel, and nothing ever
# changes its name however many places are built.  place() and the rest here
# take the short name too.
BROUGHT: Dict[str, List[str]] = {}

THING_W = 3.6              # the widest (and deepest) thing a hider can be
THING_H = 6.4              # ... and the tallest
THING_MIN = 0.6
THING_PARTS = 18           # a hider wearing it is drawn part by part, every frame


def thing(name: str, size: Sequence[float], hp: int, parts: List[Part], speed: float = 1.0,
          tags: Sequence[str] = ()) -> Dict[str, Any]:
    """One thing to hide as: what the kill feed calls it, its size (w, h, d:
    every part fits inside it), how much it can take (15 for a flower, 100
    for a wardrobe), its parts, how it moves (0.85 a wardrobe, 1.15 a cup)
    and its tags.  Two tags mean something to the rules: ``metal`` (and
    ``not_metal``, for a thing drawn shiny that is not) for :func:`is_metal`."""
    return _kind(name, size, hp, parts, speed=speed, tags=tags)


def own_key(area_id: str, name: str) -> str:
    """What a place's own kind is called everywhere else."""
    return name if name.startswith(area_id + "_") else "%s_%s" % (area_id, name)


def faults(entry: Dict[str, Any]) -> List[str]:
    """What is wrong with a kind, if anything (parts poking out of its size
    most of all: they would poke through the wall it is pressed against)."""
    out = []
    w, h, d = entry["size"]
    if max(w, d) > THING_W or h > THING_H or min(w, h, d) < THING_MIN:
        out.append("its size %gx%gx%g is not between %g and %g wide and deep, %g tall" % (
            w, h, d, THING_MIN, THING_W, THING_H))
    if not 1 <= len(entry["parts"]) <= THING_PARTS:
        out.append("%d parts (1 to %d)" % (len(entry["parts"]), THING_PARTS))
    if not 10 <= entry["hp"] <= 120 or not 0.8 <= entry["speed"] <= 1.25:
        out.append("hp %d (10 to 120), speed %g (0.8 to 1.25)" % (entry["hp"], entry["speed"]))
    for i, part in enumerate(entry["parts"]):
        sx, sy, sz = part["s"]
        if part.get("turn", 0) % 2:
            sx, sz = sz, sx
        px, py, pz = part["p"]
        over = max(abs(px) + sx / 2.0 - w / 2.0, abs(pz) + sz / 2.0 - d / 2.0,
                   sy / 2.0 - py, py + sy / 2.0 - h)
        if over > 0.011:
            out.append("part %d (%s %s at %s) sticks %.2f out of its size" % (
                i, part["t"], part["s"], part["p"], over))
    return out


def extend(area_id: str, kinds: Dict[str, Dict[str, Any]]) -> None:
    """Add a place's own kinds to the catalogue (see above).  Each one is
    checked as it goes in, so a mistake stops the place's own build and
    nobody else's.  Its data module says how many there are (``DISGUISES`` in
    app/models/areas/prop_panic/<area>.py)."""
    for name, entry in kinds.items():
        key = own_key(area_id, name)
        wrong = faults(entry)
        assert key not in KINDS, "%s is already in the catalogue" % key
        assert not wrong, "%s: %s" % (key, "; ".join(wrong))
        KINDS[key] = entry
        BROUGHT.setdefault(area_id, []).append(key)


def named(area_id: str, key: str) -> str:
    """A kind as a place calls it: one of the catalogue's, or its own by its
    short name."""
    if key in KINDS:
        return key
    own = own_key(area_id, key)
    if own not in KINDS:
        raise KeyError("no %r in the catalogue, nor among %s's own" % (key, area_id))
    return own


def is_metal(key: str) -> bool:
    """Is a thing (mostly) made of metal?  It says so itself (a ``metal`` or a
    ``not_metal`` tag), or half of it is drawn in metal."""
    entry = KINDS[key]
    if "metal" in entry["tags"] or "not_metal" in entry["tags"]:
        return "metal" in entry["tags"]
    whole = shiny = 0.0
    for part in entry["parts"]:
        bulk = part["s"][0] * part["s"][1] * part["s"][2]
        whole += bulk
        if part.get("m") == "metal":
            shiny += bulk
    return shiny >= 0.5 * whole


def size_class(size: Sequence[float]) -> str:
    """``small`` (a gull could carry it, a hand could palm it), ``big`` (a
    wardrobe, a pallet) or ``middling``."""
    w, h, d = size
    if max(w, d) <= 2.0 and h <= 2.2:
        return "small"
    if h >= 4.4 or max(w, d) >= 2.8 or w * h * d >= 13.0:
        return "big"
    return "middling"


# ======================================================== using the kinds
def hull(key: str, quarter: int = 0) -> List[float]:
    """A kind's size, turned by ``quarter`` quarter turns."""
    w, h, d = KINDS[key]["size"]
    return [d, h, w] if quarter % 2 else [w, h, d]


def turned(part: Part, x: float, y: float, z: float, quarter: int) -> Part:
    """One of a kind's parts placed at (x, y, z) and turned ``quarter``
    quarter turns about the vertical."""
    q = quarter % 4
    yaw = q * math.pi / 2.0
    lx, ly, lz = part["p"]
    c, s = round(math.cos(yaw)), round(math.sin(yaw))
    out = dict(part)
    out["p"] = [round(x + lx * c + lz * s, 3), round(y + ly, 3), round(z - lx * s + lz * c, 3)]
    total = (q + int(part.get("turn", 0))) % 4
    out.pop("turn", None)
    if total:
        out["r"] = [0.0, round(total * math.pi / 2.0, 4), 0.0]
    else:
        out.pop("r", None)
    return out


def stamp(b, parts: Sequence[Part], x: float, z: float, y: float = 0.0,
          quarter: int = 0) -> None:
    """Build ``parts`` (drawn in a local frame like a kind's) into area
    ``b`` at (x, y, z), turned ``quarter`` quarter turns."""
    for part in parts:
        placed = turned(part, x, y, z, quarter)
        made = b.add(placed["t"], placed["p"], placed["s"], placed["c"], r=placed.get("r"),
                     material=placed.get("m", ""), decal=placed.get("dec", ""),
                     collide=not placed.get("ghost"), alpha=placed.get("a", 1.0))
        if placed.get("dw"):
            made["dw"] = 1


def place(b, key: str, x: float, z: float, y: float = 0.0, quarter: int = 0,
          hide: bool = True, live: bool = False) -> None:
    """Stand a ``key`` at (x, y, z) in area ``b``, facing quarter turn
    ``quarter`` (0 faces +z).  It is solid; ``hide`` puts it on the list of
    things a hider may turn into (and a hunter may mistake for one).

    ``live`` is for a thing the place's twist picks up, moves or wakes
    (app/game/worlds/prop_twists.py): it is kept out of the static map, the
    client draws it every frame where the rules say it stands, and it
    collides as one box, its size.  A few dozen of them, not every prop."""
    key = named(b.id, key)
    if live:
        b.extra.setdefault("decor", []).append(
            {"k": key, "p": b.at(x, y, z), "q": quarter % 4, "live": 1})
        return
    entry = KINDS[key]
    for part in entry["parts"]:
        placed = turned(part, x, y, z, quarter)
        made = b.add(placed["t"], placed["p"], placed["s"], placed["c"], r=placed.get("r"),
                     material=placed.get("m", ""), decal=placed.get("dec", ""), collide=True)
        if placed.get("dw"):
            made["dw"] = 1
    if hide:
        b.extra.setdefault("decor", []).append(
            {"k": key, "p": b.at(x, y, z), "q": quarter % 4})


def payload(keys: Sequence[str]) -> Dict[str, Dict[str, Any]]:
    """The kinds an area uses, as the client needs them to draw disguises."""
    return {k: {"name": KINDS[k]["name"], "size": KINDS[k]["size"], "hp": KINDS[k]["hp"],
                "speed": KINDS[k]["speed"], "parts": KINDS[k]["parts"]}
            for k in sorted(set(keys))}


def finish(b, starter: Optional[str] = None) -> None:
    """Close an area's prop list: the kinds it uses (every disguise in it)
    and the one a hider starts as if they never pick (``starter``)."""
    decor = b.extra.get("decor") or []
    keys = [d["k"] for d in decor]
    if starter:
        starter = named(b.id, starter)
    b.extra["props"] = payload(keys)
    b.extra["starter"] = starter or (keys[0] if keys else "")
    if b.id in BROUGHT:
        # a newer place's own script may want to know what is what
        for key, entry in b.extra["props"].items():
            if KINDS[key]["tags"]:
                entry["tags"] = list(KINDS[key]["tags"])
            if is_metal(key):
                entry["metal"] = 1


def live_parts(extra: Dict[str, Any]) -> List[Part]:
    """The parts of an area's live props where they start out (given its
    ``extra``, in the world's coordinates): what the tools that look at a map
    from outside a round draw and check in their place."""
    out: List[Part] = []
    for d in extra.get("decor") or []:
        if not d.get("live"):
            continue
        x, y, z = d["p"]
        for part in (extra.get("props") or {})[d["k"]]["parts"]:
            placed = turned(part, x, y, z, int(d.get("q", 0)))
            placed.pop("ghost", None)
            placed["col"] = 1
            out.append(placed)
    return out


def live_hulls(extra: Dict[str, Any], sizes: Optional[Dict[str, Any]] = None
               ) -> List[tuple]:
    """The boxes an area's live props collide as where they start out."""
    out = []
    for d in extra.get("decor") or []:
        if d.get("live"):
            w, h, depth = ((sizes or extra.get("props") or KINDS)[d["k"]])["size"]
            if int(d.get("q", 0)) % 2:
                w, depth = depth, w
            x, y, z = d["p"]
            out.append(([x - w / 2.0, y, z - depth / 2.0], [x + w / 2.0, y + h, z + depth / 2.0]))
    return out
