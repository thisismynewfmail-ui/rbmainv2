# ==================================================== the fronts of the square
# where the high road leaves the galleries: (side, from, to) along the rail
GANGWAYS: Dict[str, List[Tuple[float, float]]] = {
    "z-": [(-36.0, -28.0), (38.0, 46.0)],            # King Folly's brain, the king cake
    "z+": [(-60.0, -52.0), (52.0, 60.0)],            # Monsieur Gaston's back, the peacock's stage
    "x+": [(16.0, 24.0)],                             # the den's loading bridge to the swan
    "x-": [(30.0, 38.0)],                             # the whale's back
}


def _gallery(b: Area, side: str, lo: float, hi: float, y: float, style: str = "dark",
             gaps: Sequence[Tuple[float, float]] = (), posts: float = 10.0, foot: float = WALK,
             lit: str = "#ffdf9a", baskets: bool = True, ends: Tuple[bool, bool] = (False, False),
             open_to: Sequence[Tuple[float, float]] = (), roof: str = "") -> None:
    """An iron gallery over the banquette on ``side`` of the square's fronts
    (the way they look), from ``lo`` to ``hi``: the deck, its painted ceiling,
    posts with their brackets, the lace, lanterns and baskets under it."""
    along_x = side[0] == "z"
    face = {"z-": 102.0, "z+": -102.0, "x+": -122.0, "x-": 122.0}[side]
    ox, oz = OUT[side]
    out = oz if along_x else ox
    edge = face + out * GD
    a0, a1 = min(face, edge), max(face, edge)

    def bx(u0, u1, y0, y1, d0, d1, c, **kw):
        if along_x:
            return box(b, u0, u1, y0, y1, min(d0, d1), max(d0, d1), c, **kw)
        return box(b, min(d0, d1), max(d0, d1), y0, y1, u0, u1, c, **kw)
    bx(lo, hi, y - 0.8, y, a0, a1, PLANK, studs=True)
    bx(lo + 0.3, hi - 0.3, y - 0.9, y - 0.8, face + out * 0.2, edge - out * 0.7, HAINT, collide=False)
    ink = WHITE if style == "white" else IRON_HI
    # the fascia over the posts
    bx(lo, hi, y - 1.5, y - 0.8, edge - out * 0.45, edge - out * 0.05, ink, collide=False)
    n = max(1, int(round((hi - lo) / posts)))
    step = (hi - lo) / n
    row = edge - out * 0.45
    for k in range(n + 1):
        u = lo + step * k
        u = min(max(u, lo + 0.4), hi - 0.4)
        if any(g0 - 0.2 < u < g1 + 0.2 for g0, g1 in open_to):
            continue
        p = [u, (foot + y - 1.5) / 2.0, row] if along_x else [row, (foot + y - 1.5) / 2.0, u]
        b.box(p, [0.7, y - 1.5 - foot, 0.7], ink)
        for s2 in ((side, {"z-": "z+", "z+": "z-", "x-": "x+", "x+": "x-"}[side])):
            sticker(b, s2, row + (0.36 if s2 == side else -0.36) * (OUT[s2][1] if along_x else OUT[s2][0]) *
                    (1 if s2 == side else -1), u, y - 3.1, 6.4, 3.2, "parade_bracket_" + ("white" if style == "white" else "dark"), d=0.03)
    rail(b, "x" if along_x else "z", edge - out * 0.3, lo, hi, y, style, gaps)
    for k in range(n):
        u = lo + step * (k + 0.5)
        mid = (face + edge) / 2.0
        pos = (u, mid) if along_x else (mid, u)
        if k % 2 == 0:
            hung_lantern(b, pos[0], pos[1], y - 0.9, lit)
        elif baskets:
            basket(b, pos[0], pos[1], y - 0.9, (PINK, GOLD, "#c89aff", WHITE)[k // 2 % 4])
    if roof:
        # a light tin roof over the gallery on thin posts
        top = y + 11.0
        bx(lo, hi, top, top + 0.5, face, edge + out * 0.6, roof, collide=False)
        bx(lo, hi, top - 0.5, top, edge - out * 0.45, edge - out * 0.15, ink, collide=False)
        for k in range(n + 1):
            u = min(max(lo + step * k, lo + 0.4), hi - 0.4)
            if any(g0 - 0.2 < u < g1 + 0.2 for g0, g1 in gaps):
                continue
            p = [u, y + 3.2 + (top - 0.5 - y - 3.2) / 2.0, edge - out * 0.3] if along_x else \
                [edge - out * 0.3, y + 3.2 + (top - 0.5 - y - 3.2) / 2.0, u]
            b.box(p, [0.5, top - 0.5 - y - 3.2, 0.5], ink)


def _windows(b, side: str, at: float, lo: float, hi: float, y: float, shutter: str, n: int = 0,
             lit: Sequence[str] = ("gold", "pink", "cyan"), skip: Sequence[Tuple[float, float]] = (),
             w: float = 4.0, h: float = 8.2, sill: float = 0.4, seed: int = 0, trim: str = CREAM,
             lintel: bool = True) -> None:
    """A storey of French windows on a wall: lit, with the party's shadows on
    them, louvred shutters folded back, a moulding over each."""
    n = n or max(1, int(round((hi - lo) / 10.5)))
    step = (hi - lo) / n
    for k in range(n):
        u = lo + step * (k + 0.5)
        if any(a - w * 0.5 < u < c + w * 0.5 for a, c in skip):
            continue
        kind = lit[(k * 2 + seed) % len(lit)]
        yy = y + sill + h / 2.0
        on_wall(b, side, at, u, yy, w + 0.9, h + 0.7, trim, d=0.08)
        if kind == "shut":
            on_wall(b, side, at, u, yy, w, h, shutter, "parade_louvre", d=0.14)
        else:
            on_wall(b, side, at, u, yy, w, h, "#ffd08a", "parade_win_" + kind, d=0.13, material="neon")
            for sg in (-1.0, 1.0):
                on_wall(b, side, at, u + sg * (w * 0.75 + 0.45), yy, w * 0.5, h, shutter, "parade_louvre", d=0.16)
        if lintel:
            on_wall(b, side, at, u, yy + h / 2.0 + 0.75, w + 2.6, 0.7, trim, d=0.5, collide=False)


def _cornice(b, area: Rect, y: float, c: str, sides: Sequence[str], reach: float = 0.9, dentils: bool = True) -> None:
    """The moulding along the top of a front, toothed."""
    x0, x1, z0, z1 = area
    for side in sides:
        ox, oz = OUT[side]
        if side[0] == "z":
            at = z0 if side == "z-" else z1
            box(b, x0 - 0.2, x1 + 0.2, y, y + 1.4, min(at, at + oz * reach), max(at, at + oz * reach), c)
            if dentils:
                n = int((x1 - x0) // 3.0)
                for k in range(n):
                    u = x0 + (x1 - x0) * (k + 0.5) / n
                    b.box([u, y - 0.45, at + oz * reach * 0.4], [1.3, 0.9, reach * 0.7], c, collide=False)
        else:
            at = x0 if side == "x-" else x1
            box(b, min(at, at + ox * reach), max(at, at + ox * reach), y, y + 1.4, z0 + 0.01, z1 - 0.01, c)
            if dentils:
                n = int((z1 - z0) // 3.0)
                for k in range(n):
                    u = z0 + (z1 - z0) * (k + 0.5) / n
                    b.box([at + ox * reach * 0.4, y - 0.45, u], [reach * 0.7, 0.9, 1.3], c, collide=False)


def _mansard(b, area: Rect, y: float, c: str, trim: str, dormers: Sequence[Tuple[str, float]] = (),
             tiers: int = 3, rise: float = 2.4, inset: float = 2.2, crest: bool = True) -> float:
    """A stepped slate roof with dormers lit from inside, iron cresting on top."""
    x0, x1, z0, z1 = area
    for k in range(tiers):
        i = inset * (k + 0.35)
        slab(b, rect(x0 + i, x1 - i, z0 + i, z1 - i), y + rise * (k + 1), rise, c if k % 2 else "#4a3a7a", studs=k == tiers - 1)
    top = y + rise * tiers
    for side, u in dormers:
        ox, oz = OUT[side]
        at = {"z-": z0, "z+": z1, "x-": x0, "x+": x1}[side]
        if side[0] == "z":
            box(b, u - 2.6, u + 2.6, y, y + 5.4, min(at - oz * 0.3, at - oz * 7.0), max(at - oz * 0.3, at - oz * 7.0), trim)
            box(b, u - 3.2, u + 3.2, y + 5.4, y + 6.2, min(at + oz * 0.2, at - oz * 7.0), max(at + oz * 0.2, at - oz * 7.0), c)
            on_wall(b, side, at - oz * 0.3, u, y + 2.7, 3.2, 4.0, "#ffd08a", "parade_win_gold", d=0.14, material="neon")
        else:
            box(b, min(at - ox * 0.3, at - ox * 7.0), max(at - ox * 0.3, at - ox * 7.0), y, y + 5.4, u - 2.6, u + 2.6, trim)
            box(b, min(at + ox * 0.2, at - ox * 7.0), max(at + ox * 0.2, at - ox * 7.0), y + 5.4, y + 6.2, u - 3.2, u + 3.2, c)
            on_wall(b, side, at - ox * 0.3, u, y + 2.7, 3.2, 4.0, "#ffd08a", "parade_win_gold", d=0.14, material="neon")
    if crest:
        i = inset * (tiers - 1 + 0.35)
        for side, at, lo, hi in (("z-", z0 + i + 0.3, x0 + i, x1 - i), ("z+", z1 - i - 0.3, x0 + i, x1 - i)):
            n = max(1, int((hi - lo) // 8.0))
            for k in range(n):
                w = (hi - lo) / n
                sticker(b, side, at, lo + w * (k + 0.5), top + 1.0, w, 2.0, "parade_lace_gold", d=0.05)
    return top


def _chimney(b, x: float, z: float, y: float, h: float = 7.0) -> None:
    b.box([x, y + h / 2.0, z], [3.0, h, 4.4], BRICK_C)
    b.box([x, y + h + 0.35, z], [3.6, 0.7, 5.0], BRICK_DARK)
    for dz in (-1.1, 1.1):
        b.cyl([x, y + h + 1.5, z + dz], [1.1, 1.6, 1.1], ORANGE, collide=False)


def _shut_house(b: Area, s: Surfaces, area: Rect, colour: str, shutter: str, faces: Dict[str, float],
                storeys: int = 2, trim: str = CREAM, roof: str = "mansard", seed: int = 0,
                shop: str = "", shop_side: str = "", shop_bg: str = PURPLE, dormers: bool = True,
                lit: Sequence[str] = ("gold", "pink", "cyan", "shut")) -> float:
    """A house of the old quarter nobody is opening the door of: solid, with
    its windows lit; ``faces`` the sides with fronts on them and the ground
    each stands on.  Returns the height of its eaves."""
    x0, x1, z0, z1 = area
    s.reserve(area)
    eaves = WALK + storeys * 12.2 + (0.4 if storeys > 2 else 0.0)
    box(b, x0, x1, 0.0, eaves, z0, z1, colour)
    for side, ground in faces.items():
        at = {"z-": z0, "z+": z1, "x-": x0, "x+": x1}[side]
        lo, hi = (x0, x1) if side[0] == "z" else (z0, z1)
        mid = (lo + hi) / 2.0
        # the plinth, and the string courses between the storeys
        for k in range(storeys):
            y = WALK + 12.2 * k
            if y < ground - 4.0:
                continue
            if k == 0 or y < ground + 1.0:
                if side == shop_side and shop:
                    sign(b, side, at, mid, max(y, ground) + 10.4, min(24.0, hi - lo - 6.0), 1.8, shop, shop_bg, GOLD, d=0.3)
                    awning(b, side, at, mid, max(y, ground) + 9.2, min(26.0, hi - lo - 4.0), shop_bg, WHITE, reach=3.4)
                _windows(b, side, at, lo + 1.0, hi - 1.0, max(y, ground), shutter, seed=seed + k, trim=trim,
                         skip=[(mid - 2.0, mid + 2.0)], lit=("shut", "gold", "shut"), h=7.0, sill=1.4, lintel=False)
                on_wall(b, side, at, mid, max(y, ground) + 4.7, 5.6, 9.4, trim, d=0.1)
                on_wall(b, side, at, mid, max(y, ground) + 4.3, 4.2, 8.4, shutter, "parade_louvre", d=0.16)
            else:
                _windows(b, side, at, lo + 1.0, hi - 1.0, y, shutter, seed=seed + k, trim=trim, lit=lit)
        _corner_quoins(b, side, at, lo, hi, max(0.0, ground), eaves, trim)
    _cornice(b, area, eaves, trim, list(faces))
    if roof == "mansard":
        ds = []
        if dormers:
            for side in faces:
                lo, hi = (x0, x1) if side[0] == "z" else (z0, z1)
                n = max(1, int((hi - lo) // 16.0))
                ds += [(side, lo + (hi - lo) * (k + 0.5) / n) for k in range(n)]
        top = _mansard(b, area, eaves, "#3e3068", trim, ds)
        _chimney(b, x0 + (x1 - x0) * 0.3, z0 + (z1 - z0) * 0.62, top, 5.0)
    else:
        slab(b, area, eaves + 0.6, 0.6, "#4a3f78", studs=True)
        room_walls(b, area, 1.0, eaves + 0.6, eaves + 3.4, trim)
        _chimney(b, x1 - 6.0, z0 + (z1 - z0) * 0.35, eaves + 0.6, 7.0)
    return eaves


def _corner_quoins(b, side: str, at: float, lo: float, hi: float, y0: float, y1: float, c: str) -> None:
    """A pilaster up each corner of a front."""
    for u in (lo + 0.7, hi - 0.7):
        on_wall(b, side, at, u, (y0 + y1) / 2.0, 1.4, y1 - y0, c, d=0.16)


def _fronts(b: Area, s: Surfaces) -> None:
    """The galleries all round the square and the shut houses on it."""
    # north: masks, lane, hotel, steps, club -- one gallery, corner to corner
    _gallery(b, "z-", -122.0, -80.0, GAL, "dark", GANGWAYS["z-"], roof="#5a48a0")
    _gallery(b, "z-", -80.0, -60.0, GAL, "white", GANGWAYS["z-"], posts=20.0, baskets=False)
    _gallery(b, "z-", -60.0, 40.0, GAL, "white", GANGWAYS["z-"], lit="#ffd0f0")
    _gallery(b, "z-", 40.0, 60.0, GAL, "white", GANGWAYS["z-"], posts=20.0, baskets=False)
    _gallery(b, "z-", 60.0, 122.0, GAL, "dark", GANGWAYS["z-"], lit="#a0e8ff")
    # south: candles, lane, the market's terrace, lane, the works
    _gallery(b, "z+", -122.0, -74.0, GAL, "dark", GANGWAYS["z+"], roof="#8a3a5a")
    _gallery(b, "z+", -74.0, -54.0, GAL, "dark", GANGWAYS["z+"], posts=20.0, baskets=False)
    _gallery(b, "z+", -54.0, 50.0, GAL, "white", GANGWAYS["z+"], lit="#c8ffd0")
    _gallery(b, "z+", 50.0, 70.0, GAL, "dark", GANGWAYS["z+"], posts=20.0, baskets=False)
    _gallery(b, "z+", 70.0, 122.0, GAL, "dark", GANGWAYS["z+"], lit="#ffb87a")
    # west: either side of the den's doors; east: either side of the steps
    _gallery(b, "x+", -92.6, -44.0, GAL, "dark")
    _gallery(b, "x+", -44.0, -16.0, GAL, "gold", lit="#e0b8ff", baskets=False)
    _gallery(b, "x+", 16.0, 44.0, GAL, "gold", GANGWAYS["x+"], lit="#e0b8ff", baskets=False)
    _gallery(b, "x+", 44.0, 92.6, GAL, "dark")
    _gallery(b, "x-", 46.0, 92.6, GAL, "white", lit="#ffd0f0", roof="#d85a9a")
    _gallery(b, "x-", 30.0, 46.0, GAL, "white", GANGWAYS["x-"], posts=16.0, baskets=False)
    _gallery(b, "x-", -46.0, -30.0, GAL, "dark", posts=16.0, baskets=False)
    _gallery(b, "x-", -92.6, -46.0, GAL, "dark", lit="#c8ffd0")
    # the shut houses: two each side of the den, the candle works, and the
    # ones behind them that fill the blocks
    _shut_house(b, s, rect(-162.0, -122.0, 56.0, 79.0), FRONTS[1], SHUTTERS[0], {"x+": 0.0, "z-": 0.0}, 2, seed=1)
    _shut_house(b, s, rect(-162.0, -122.0, 79.0, 118.0), FRONTS[3], SHUTTERS[4], {"x+": 0.0}, 3, seed=2, roof="flat")
    _shut_house(b, s, rect(-222.0, -162.0, 56.0, 118.0), FRONTS[9], SHUTTERS[2], {"z-": 0.0, "x-": 0.0}, 1, seed=3,
                dormers=False)
    _shut_house(b, s, rect(-162.0, -122.0, -79.0, -56.0), FRONTS[6], SHUTTERS[5], {"x+": 0.0, "z+": 0.0}, 3, seed=2, roof="flat")
    _shut_house(b, s, rect(-162.0, -122.0, -102.0, -79.0), FRONTS[4], SHUTTERS[3], {"x+": 0.0}, 2, seed=4)
    _shut_house(b, s, rect(-222.0, -162.0, -118.0, -56.0), FRONTS[7], SHUTTERS[0], {"z+": 0.0, "x-": 0.0, "z-": 0.0}, 1,
                seed=5, dormers=False)
    _shut_house(b, s, CANDLES, FRONTS[8], SHUTTERS[6], {"z+": 0.0, "z-": 0.0, "x+": 0.0}, 2, seed=3,
                shop="CANDLES & CURES", shop_side="z+", shop_bg="#7a1c4a")
    _shut_house(b, s, rect(-162.0, -122.0, -152.0, -102.0), FRONTS[5], SHUTTERS[4], {"z-": 0.0}, 2, seed=6)
    _shut_house(b, s, rect(-122.0, -80.0, 140.0, 176.0), FRONTS[2], SHUTTERS[2], {"x+": 2.0, "z+": UP}, 2, seed=7)
    _shut_house(b, s, rect(60.0, 122.0, 160.0, 176.0), FRONTS[0], SHUTTERS[3], {"x-": 4.0, "z+": UP}, 2, seed=8, roof="flat")
    _shut_house(b, s, rect(122.0, 172.0, 102.0, 118.0), FRONTS[9], SHUTTERS[1], {"x+": 0.0}, 2, seed=9)


