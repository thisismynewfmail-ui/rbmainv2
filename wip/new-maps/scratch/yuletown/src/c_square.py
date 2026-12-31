

# ================================================================ the ring
RING = (rect(-64.0, -54.0, -62.0, 60.0), rect(-54.0, 54.0, -62.0, -52.0), rect(54.0, 64.0, -62.0, 60.0))
TRAIN_X, TRAIN_ZS, TRAIN_ZN, TRAIN_Y = 55.2, -53.2, 53.2, 19.6
ST_SW = rect(-92.0, -64.0, -54.0, -46.0)
ST_SE = rect(64.0, 92.0, -60.0, -52.0)


def _stair_sides(b: Area, near: float, far: float, y0: float, y1: float, steps: int, zs: Sequence[float],
                 colour: str, h: float = 2.8) -> None:
    """The balustrade of a stair that runs along x: a block to a step."""
    run = (far - near) / steps
    dy = (y1 - y0) / steps
    for z in zs:
        for i in range(steps):
            a, c = near + run * i, near + run * (i + 1)
            top = y0 + dy * (i + 1)
            b.box([(a + c) / 2.0, top + h / 2.0, z], [abs(run), h, 0.7], colour if i % 2 else WHITE)


def _ring(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The ring of balconies round three sides of the square at the first
    floor, on candy columns, an arcade under it and the toy train's track
    along the top of its parapet; the terrace is the fourth side."""
    deck = "#c99a66"
    for r in RING:
        slab(b, r, R, 0.8, deck, studs=True)
    for sgn in (-1.0, 1.0):
        x0, x1 = sorted((sgn * 64.0, sgn * 54.0))
        flight(b, "z", 66.0, 60.0, x0, x1, T, R, deck, fill=T - 0.8, rise=1.5)
        # the parapet: green boards, a white coping
        px0, px1 = sorted((sgn * 56.4, sgn * 54.0))
        slab(b, (px0, px1, -52.0, 60.0), TRAIN_Y - 0.4, 2.2, GREEN)
        slab(b, (px0, px1, -52.0, 60.0), TRAIN_Y, 0.4, WHITE)
        for z in (-46.0, -31.0, -16.0, 8.0, 22.0, 37.0, 51.0):
            _column(b, sgn * TRAIN_X, z)
        for z in (-38.0, -8.0 if sgn > 0 else -24.0, 30.0):
            b.box([sgn * 59.6, R - 0.95, z], [1.6, 0.3, 9.0], LIT, material="neon", collide=False)
    slab(b, (-56.4, 56.4, -54.4, -52.0), TRAIN_Y - 0.4, 2.2, GREEN)
    slab(b, (-56.4, 56.4, -54.4, -52.0), TRAIN_Y, 0.4, WHITE)
    for x in (-46.0, -29.5, -13.0, 13.0, 29.5, 46.0):
        _column(b, x, TRAIN_ZS)
    for x in (-38.0, -21.0, 21.0, 38.0):
        b.box([x, R - 0.95, -57.0], [9.0, 0.3, 1.6], LIT, material="neon", collide=False)
    # the viaduct that carries the track across the north side, over the stairs
    slab(b, (-54.0, 54.0, 52.0, 54.4), TRAIN_Y, 0.8, WHITE)
    for k in range(9):
        b.box([-48.0 + k * 12.0, TRAIN_Y - 1.25, 53.2], [5.0, 0.9, 1.6], RED if k % 2 else GREEN)
    for x in (-52.6, -37.0, -21.8, 21.8, 37.0, 52.6):
        _candy(b, x, 53.2, V, TRAIN_Y - 0.8, 1.5)
        b.box([x, V + 0.4, 53.2], [2.8, 0.8, 2.8], WHITE)
    # the track itself: a black bed with its sleepers, two bright rails
    for (x, z, w, d) in ((-TRAIN_X, 0.0, 1.7, 105.0), (TRAIN_X, 0.0, 1.7, 105.0), (0.0, TRAIN_ZS, 109.0, 1.7),
                         (0.0, TRAIN_ZN, 109.0, 1.7)):
        n = 6
        for k in range(n):
            if w > d:
                part = b.box([x - w / 2.0 + w * (k + 0.5) / n, TRAIN_Y + 0.07, z], [w / n, 0.14, d], "#4a3a34",
                             collide=False, decal="yule_sleepers_x")
            else:
                part = b.box([x, TRAIN_Y + 0.07, z - d / 2.0 + d * (k + 0.5) / n], [w, 0.14, d / n], "#4a3a34",
                             collide=False, decal="yule_sleepers")
            _wrap(part)
        for off in (-0.55, 0.55):
            if w > d:
                b.box([x, TRAIN_Y + 0.23, z + off], [w, 0.18, 0.16], "#e8ecf4", material="metal", collide=False)
            else:
                b.box([x + off, TRAIN_Y + 0.23, z], [0.16, 0.18, d], "#e8ecf4", material="metal", collide=False)
    # the outside stairs up to it, at the two southern corners
    flight(b, "x", ST_SW[0], ST_SW[1], ST_SW[2], ST_SW[3], V, R, COBBLE_DK, fill=V, rise=1.45)
    _stair_sides(b, ST_SW[0], ST_SW[1], V, R, 9, (ST_SW[2] + 0.35, ST_SW[3] - 0.35), RED)
    flight(b, "x", ST_SE[1], ST_SE[0], ST_SE[2], ST_SE[3], V, R, COBBLE_DK, fill=V, rise=1.45)
    _stair_sides(b, ST_SE[1], ST_SE[0], V, R, 9, (ST_SE[2] + 0.35, ST_SE[3] - 0.35), GREEN)
    # Candy Cane Lane's arch, under the bridge
    for sx in (-11.6, 11.6):
        _candy(b, sx, -60.4, V, R - 0.8, 1.8)
    wall_sign(b, 0.0, R + 0.7, -62.35, 23.0, 3.4, sign_decal("CANDY CANE LANE", RED, WHITE, 6.8), "z-", RED)
    wall_sign(b, 0.0, R + 0.5, -51.65, 23.0, 2.6, sign_decal("SEASON'S GREETINGS", GREEN_DK, GOLD, 8.8), "z+", GREEN_DK)


def _column(b: Area, x: float, z: float) -> None:
    _candy(b, x, z, V + 0.8, R - 1.4, 1.5)
    b.box([x, V + 0.4, z], [2.6, 0.8, 2.6], WHITE)
    b.box([x, R - 1.1, z], [2.4, 0.6, 2.4], GOLD)


# =============================================================== the diner
ST_D1 = rect(-114.0, -90.0, 16.0, 24.0)     # up to the parlour
ST_D2 = rect(-114.0, -90.0, -32.0, -24.0)   # up to the roof, and the pie


def _diner(b: Area, s: Surfaces, rng: random.Random) -> None:
    """Mrs. Claus's Diner: the safe room.  Chrome, checks and cherry pie on
    the ground floor, her parlour over it, and on the roof the pie itself."""
    x0, x1, z0, z1 = DIN
    f = V + FLOOR
    # ---- the ground floor
    doors = {"x+": [(-10.0, 2.0, V + 10.4)], "x-": [(-4.0, 5.0, V + 9.0)], "z-": [(-88.0, -78.0, V + 9.0)],
             "z+": [(-88.0, -78.0, V + 9.0)]}
    building(b, DIN, V, R - 0.8 - V, PINK, doors=doors, roof=False, lights="", glass=True,
             windows={"x+": [(-31.0, -13.6, V + 3.2, V + 9.6), (5.6, 23.0, V + 3.2, V + 9.6)],
                      "z-": [(-114.0, -96.0, V + 3.6, V + 8.8)], "z+": [(-76.0, -67.0, V + 3.6, V + 8.8)]})
    for side, spans in doors.items():
        for a, c, _h in spans:
            threshold(b, DIN, side, (a, c), y0=V)
    for i in range(4):
        for j in range(4):
            q = rect(x0 + 2.0 + 13.0 * i, x0 + 2.0 + 13.0 * (i + 1), z0 + 2.0 + 14.0 * j, z0 + 2.0 + 14.0 * (j + 1))
            _wrap(slab(b, q, f, FLOOR, WHITE, decal="yule_checker"))
    # chrome to the windowsills, a red stripe, white corners
    for side, at, lo, hi in (("x+", x1, z0, z1), ("x-", x0, z0, z1), ("z-", z0, x0, x1), ("z+", z1, x0, x1)):
        spans = [(a, c) for a, c, _h in doors[side]]
        u = lo
        for a, c in spans + [(hi, hi)]:
            n = max(1, int(round((a - u) / 9.0)))
            for k in range(n):
                ua, uc = u + (a - u) * k / n, u + (a - u) * (k + 1) / n
                if uc - ua > 0.5:
                    _panel(b, side, at, ua, uc, V, V + 2.9, "#dfe6ee", "xm_quilt", t=0.34, material="metal")
            u = c
        _band_side(b, side, at, lo, hi, V + 2.9, 0.4, RED, 0.6, spans)
        _band_side(b, side, at, lo, hi, V + 10.9, 1.0, WHITE, 0.6, [])
    _posts(b, DIN, V, R - 0.8, WHITE)
    # the awnings: striped, over the big windows and round the door
    for (a, c) in ((-31.6, -13.0), (5.0, 23.6)):
        for k in range(3):
            _wrap(b.box([x1 + 0.9 + k * 1.3, V + 10.5 - k * 0.55, (a + c) / 2.0], [1.4, 0.4, c - a], WHITE,
                        decal="yule_awning", collide=False))
    # ---- the floor between, and the lights in its underside
    hole = rect(-114.0, -92.0, 16.0, 24.0)
    for q in carve(DIN, [hole]):
        slab(b, q, R, 0.8, "#b06a44", studs=True)
    for z in (-20.0, -5.0, 10.0):
        strip_light(b, -91.0, z, R - 0.8, 34.0, "x", LIT)
    flight(b, "x", ST_D1[1], ST_D1[0], ST_D1[2], ST_D1[3], f, R, RED_DK, fill=f, rise=1.45)
    # ---- upstairs: the parlour
    up = {"x+": [(-26.0, -16.0, R + 9.0), (6.0, 16.0, R + 9.0)]}
    building(b, DIN, R, 12.0, BUTTER, doors=up, glass=True, lights="", roof=False,
             windows={"x+": [(-12.0, 2.0, R + 3.0, R + 8.6)], "z-": [(-88.0, -74.0, R + 3.0, R + 8.4)],
                      "z+": [(-88.0, -74.0, R + 3.0, R + 8.4)], "x-": [(-14.0, -4.0, R + 3.4, R + 8.4),
                                                                      (4.0, 12.0, R + 3.4, R + 8.4)]})
    _posts(b, DIN, R, R + 12.0, RED)
    _band(b, DIN, R + 0.02, 1.0, RED, sides=("x-", "z-", "z+"))
    _band(b, DIN, R + 9.8, 0.9, GREEN)
    for (side, at, us) in (("x+", x1, (-31.0, 21.0)), ("z-", z0, (-112.0, -100.0, -68.5)), ("z+", z1, (-112.0, -100.0, -68.5))):
        for u in us:
            _window(b, side, at, u, R + 6.0, 5.0, 5.4, "yule_win_warm" if int(u) % 2 else "yule_win_tree", shutters=GREEN)
    top = R + 13.2
    hole2 = rect(-114.0, -92.0, -32.0, -24.0)
    for q in carve((x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), [hole2]):
        slab(b, q, top, 1.2, SNOW, studs=True)
    for z in (-14.0, 0.0, 12.0):
        strip_light(b, -90.0, z, R + 12.0, 34.0, "x", LIT)
    # the roof's edge: a candy-striped parapet hung with polyester
    room_walls(b, (x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), 1.2, top, top + 2.8, RED)
    for (axis, at) in (("x", z0 - 0.4), ("x", z1 + 0.4)):
        b.box([(x0 + x1) / 2.0, top + 3.05, at], [x1 - x0 + 2.6, 0.5, 1.8], SNOW)
    for at in (x0 - 0.4, x1 + 0.4):
        b.box([at, top + 3.05, (z0 + z1) / 2.0], [1.8, 0.5, z1 - z0 - 1.0], SNOW)
    _drips(b, "x+", x1 + 1.0, z0 + 1.0, z1 - 1.0, top + 2.8, rng, SNOW, 3.0, 2.0)
    _drips(b, "z-", z0 - 1.0, x0 + 1.0, x1 - 1.0, top + 2.8, rng, SNOW, 3.0, 2.0)
    # the sign on the front, and the rail round the head of the stairs
    b.box([x1 + 1.4, top + 5.6, -4.0], [0.8, 7.6, 46.0], RED_DK)
    for z in (-22.0, 14.0):
        b.box([x1 + 0.4, top + 3.2, z], [1.2, 6.4, 1.2], STEEL)
    board_letters(b, x1 + 1.8, top + 7.2, -4.0, "MRS. CLAUS'S", 3.8, RED_DK, WHITE, facing="x+")
    board_letters(b, x1 + 1.8, top + 3.6, -4.0, "DINER", 2.8, RED_DK, GOLD, facing="x+")
    _rail(b, "x", -23.4, -114.0, -91.6, top, WHITE)
    _rail(b, "z", -91.4, -32.4, -23.8, top, WHITE)
    # ---- furniture: the counter and its stools, the kitchen line, the booths
    cz = -21.0
    b.box([-106.0, f + 1.7, cz], [21.0, 3.4, 2.4], RED)
    _wrap(b.box([-106.0, f + 1.7, cz + 1.3], [20.0, 2.6, 0.2], "#dfe6ee", decal="xm_quilt", collide=False))
    b.box([-106.0, f + 3.6, cz + 0.2], [21.6, 0.4, 3.2], WHITE)
    for k in range(6):
        b.cyl([-114.5 + k * 3.4, f + 1.1, cz + 3.6], [0.7, 2.2, 0.7], STEEL, material="metal")
        b.cyl([-114.5 + k * 3.4, f + 2.4, cz + 3.6], [2.2, 0.5, 2.2], RED)
    for k, c in enumerate(("#c8602a", "#d8a83a", "#8a2a3a")):       # under glass: today's pies
        b.cyl([-112.0 + k * 3.4, f + 4.1, cz + 0.2], [2.2, 0.6, 2.2], c)
        b.cyl([-112.0 + k * 3.4, f + 4.6, cz + 0.2], [2.5, 1.4, 2.5], SKYB, material="glass", alpha=0.25, collide=False)
    b.box([-98.0, f + 4.5, cz + 0.2], [2.4, 1.4, 1.8], GREEN)
    for k, (w, h, c) in enumerate(((5.0, 5.0, "#c8ccd4"), (4.0, 7.6, "#dfe6ee"), (6.0, 4.0, "#c8ccd4"), (4.4, 7.0, WHITE))):
        b.box([-115.5 + k * 5.6, f + h / 2.0, -30.0], [w, h, 3.6], c, material="metal")
    b.box([-115.5, f + 5.4, -30.6], [3.0, 0.8, 2.0], "#3a3a44")
    b.box([-104.3, f + 1.9, -28.14], [3.6, 1.8, 0.1], "#ff8a3a", material="neon", collide=False)
    b.box([-105.0, f + 8.6, -31.4], [20.0, 0.5, 1.6], WOOD_LIGHT)
    for k in range(7):
        b.cyl([-113.6 + k * 2.8, f + 9.5, -31.4], [1.3, 1.4, 1.3], [RED, GREEN, WHITE][k % 3])
    for zt in (-21.0, 13.4):
        b.box([-69.0, f + 1.3, zt], [1.0, 2.6, 1.0], STEEL, material="metal")
        b.box([-69.4, f + 2.8, zt], [5.6, 0.4, 3.4], WHITE)
        for dz in (-3.6, 3.6):
            b.box([-69.4, f + 0.9, zt + dz], [6.0, 1.8, 2.4], RED, studs=True)
            b.box([-69.4, f + 2.9, zt + dz * 1.42], [6.0, 2.2, 0.8], RED_DK)
        b.cyl([-67.6, f + 3.5, zt], [0.7, 1.0, 0.7], RED)
        b.cyl([-67.6, f + 3.4, zt + 0.9], [0.6, 0.8, 0.6], WHITE)
    # the gumball machine by the door and the coat stand nobody has used
    b.cyl([-67.4, f + 1.4, 3.7], [1.2, 2.8, 1.2], RED)
    b.sphere([-67.4, f + 3.8, 3.7], [2.4, 2.4, 2.4], "#ffd0e0", material="glass", alpha=0.6)
    supply_ammo(b, -71.6, f, 21.9, "z-")
    supply_med(b, -71.6, f, -30.6, "z+")
    # ---- the pads: sixteen, on the checks
    for i in range(4):
        for j in range(4):
            x, z = -106.0 + i * 8.0, -13.5 + j * 7.6
            deploy_pad(b, x, z, f, [RED, GREEN][(i + j) % 2], 5.0)
            b.safe_spawn(x, f + 0.6, z, math.pi / 2.0)
    # ---- the parlour: the hearth and its stockings, the chair, the dinner
    b.box([-116.4, R + 3.6, 0.0], [3.2, 7.2, 5.0], BRICK)
    for dz in (-4.0, 4.0):
        b.box([-116.0, R + 3.6, dz], [4.0, 7.2, 3.0], BRICK)
    b.box([-116.0, R + 7.6, 0.0], [5.0, 0.8, 13.0], WOOD_DARK)
    b.box([-116.6, R + 10.0, 0.0], [2.8, 4.0, 8.0], BRICK)
    b.box([-114.7, R + 1.4, 0.0], [0.16, 2.4, 4.2], "#ff8a3a", material="neon", collide=False)
    for k in range(5):
        c = [RED, GREEN, WHITE, RED, GREEN][k]
        b.box([-113.4, R + 6.2, -4.8 + k * 2.4], [0.4, 2.0, 0.9], c, collide=False)
        b.box([-113.4, R + 5.4, -4.8 + k * 2.4 + 0.5], [0.42, 0.7, 1.4], c, collide=False)
    _wrap(b.box([-104.0, R + 0.06, 0.0], [15.0, 0.12, 13.0], "#8a2a3a", decal="xm_fairisle", collide=False))
    for (tx, tz) in ((-78.0, -6.0), (-78.0, 4.0)):
        b.box([tx, R + 2.7, tz], [14.0, 0.5, 4.2], WHITE)
        for dx in (-5.6, 5.6):
            b.box([tx + dx, R + 1.25, tz], [0.9, 2.45, 3.0], TIMBER)
        for dx in (-4.0, 0.0, 4.0):
            b.cyl([tx + dx, R + 3.0, tz - 1.2], [1.4, 0.12, 1.4], RED, collide=False)
            b.cyl([tx + dx, R + 3.0, tz + 1.2], [1.4, 0.12, 1.4], GREEN, collide=False)
        b.box([tx + 1.0, R + 3.6, tz], [2.6, 1.3, 1.6], "#b8702a")
        for dz in (-3.4, 3.4):
            b.box([tx, R + 0.8, tz + dz], [13.0, 1.6, 1.4], RED_DK)
    b.box([-104.0, R + 1.4, -8.6], [3.0, 0.6, 3.0], TIMBER)
    b.box([-104.0, R + 0.6, -8.6], [2.4, 1.1, 2.6], WOOD_DARK)
    b.box([-104.0, R + 3.4, -10.0], [3.0, 3.6, 0.5], TIMBER)
    b.sphere([-101.0, R + 0.7, -7.0], [1.4, 1.4, 1.4], RED)
    b.box([-85.0, R + 4.0, 23.0], [7.0, 8.0, 1.8], WOOD_DARK)
    _rail(b, "x", 15.6, -114.0, -91.6, R, WHITE)
    _rail(b, "z", -91.4, 15.2, 24.0, R, WHITE)
    supply_ammo(b, -72.0, R, 21.9, "z-")
    # ---- on the roof: the pie's dish and filling (its lattice turns: a rig)
    b.cyl([-90.0, top + 0.6, 4.0], [10.0, 1.2, 10.0], STEEL_DARK, material="metal")
    b.cyl([-90.0, top + 2.0, 4.0], [27.0, 1.8, 27.0], "#c8d0da", material="metal")
    b.cyl([-90.0, top + 3.6, 4.0], [28.4, 1.6, 28.4], "#d89a4a")
    b.cyl([-90.0, top + 4.7, 4.0], [24.0, 0.8, 24.0], "#c4183a")
    supply_med(b, -108.0, top, 22.6, "z-")
    barrel_spot(b, -70.0, top, -26.0)


def _band_side(b: Area, side: str, at: float, lo: float, hi: float, y: float, h: float, colour: str, proud: float,
               gaps: Sequence[Tuple[float, float]]) -> None:
    along_x, out = _facing(side)
    u = lo
    for a, c in list(gaps) + [(hi, hi)]:
        if a - u > 0.3:
            mid = (u + a) / 2.0
            if along_x:
                b.box([mid, y + h / 2.0, at + out * proud / 2.0], [a - u, h, proud], colour)
            else:
                b.box([at + out * proud / 2.0, y + h / 2.0, mid], [proud, h, a - u], colour)
        u = c


# ========================================================= gingerbread row
HOUSES = {
    # name: (footprint, roof, trim, sign, sign colours, lane side)
    "sweets": (rect(-58.0, -12.0, -86.0, -62.0), PINK, MINT, "SUGARPLUM'S", ("#7a3ab8", WHITE), "x+"),
    "bakery": (rect(-58.0, -12.0, -114.0, -94.0), MINT, PINK, "THE BAKERY", (RED, ICING), "x+"),
    "tinsel": (rect(12.0, 58.0, -86.0, -62.0), SKYB, BUTTER, "TINSEL & SONS", ("#2450b0", GOLD), "x-"),
    "grotto": (rect(12.0, 58.0, -114.0, -94.0), BUTTER, SKYB, "SANTA'S GROTTO", (GREEN, WHITE), "x-"),
}
CANDIES = (RED, GOLD, GREEN, SKYB, "#c86ae8", "#ff8a3a")


def _row(b: Area, s: Surfaces, rng: random.Random) -> None:
    """Gingerbread Row: four houses of cake along Candy Cane Lane, iced,
    buttoned with sweets, gumdrops on every ridge -- the back pair's roofs
    can be got at from the balcony."""
    doors = {
        "sweets": {"z+": [(-41.0, -31.0, V + 9.0)], "x+": [(-79.0, -70.0, V + 9.0)], "z-": [(-54.0, -45.0, V + 9.0)]},
        "bakery": {"x+": [(-108.0, -100.0, V + 9.0)], "z+": [(-38.0, -29.0, V + 9.0)], "x-": [(-108.0, -100.0, V + 9.0)]},
        "tinsel": {"z+": [(31.0, 41.0, V + 9.0)], "x-": [(-79.0, -70.0, V + 9.0)], "z-": [(45.0, 54.0, V + 9.0)]},
        "grotto": {"x-": [(-108.0, -100.0, V + 9.0)], "z+": [(27.0, 36.0, V + 9.0)], "x+": [(-108.0, -100.0, V + 9.0)]},
    }
    for name, (area, roof, trim, sign, (sbg, sfg), lane) in HOUSES.items():
        x0, x1, z0, z1 = area
        first = len(b.parts)
        building(b, area, V, R - V - 0.8, GINGER, doors=doors[name], roof=False, lights="", floor_colour="#8a5a3a")
        for p in b.parts[first:]:
            if p["c"] == GINGER:
                p["dec"] = "xm_gingerbread"
                p["dw"] = 1
        for side, spans in doors[name].items():
            along_x, out = _facing(side)
            for a, c, head in spans:
                threshold(b, area, side, (a, c), y0=V)
                at = {"x-": x0, "x+": x1, "z-": z0, "z+": z1}[side]
                # the doorcase: two sticks of candy and a biscuit over them
                for u in (a - 0.7, c + 0.7):
                    px, pz = (u, at + out * 0.7) if along_x else (at + out * 0.7, u)
                    _candy(b, px, pz, V, head, 1.3, RED if name in ("sweets", "grotto") else GREEN)
                size = [c - a + 3.6, 1.5, 1.5] if along_x else [1.5, 1.5, c - a + 3.6]
                p = [(a + c) / 2.0, head + 0.75, at + out * 0.75] if along_x else [at + out * 0.75, head + 0.75, (a + c) / 2.0]
                b.box(p, size, GINGER_DK)
                p[1] += 1.0
                size[1] = 0.5
                b.box(p, [v + 0.4 for v in size], ICING)
        slab(b, area, R, 0.8, GINGER_DK)
        for zz in ((z0 + z1) / 2.0,):
            strip_light(b, (x0 + x1) / 2.0, zz, R - 0.8, 34.0, "x", LIT)
        _posts(b, area, V, R - 0.8, ICING, 1.8, 0.4)
        # the iced frieze, the sweets in a row, windows with candy frames
        for side in ("x-", "x+", "z-", "z+"):
            along_x, out = _facing(side)
            at = {"x-": x0, "x+": x1, "z-": z0, "z+": z1}[side]
            lo, hi = (x0, x1) if along_x else (z0, z1)
            n = max(2, int(round((hi - lo) / 11.0)))
            for k in range(n):
                _panel(b, side, at, lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n, R - 3.2, R - 0.8, GINGER_DK,
                       "xm_icingzag", t=0.36)
            _drips(b, side, at + out * 0.3, lo + 0.4, hi - 0.4, R - 0.8, rng, ICING, 2.4, 1.6)
            taken = [(a - 2.4, c + 2.4) for a, c, _h in doors[name].get(side, ())]
            m = max(1, int((hi - lo) // 11.0))
            for k in range(m):
                u = lo + (hi - lo) * (k + 0.5) / m
                if any(a - 2.6 < u < c + 2.6 for a, c in taken):
                    continue
                _window(b, side, at, u, V + 5.6, 4.6, 5.0, ["yule_win_warm", "yule_win_tree", "yule_win_elf"][(k + len(name)) % 3],
                        frame=trim, box=trim)
            for k in range(int((hi - lo) // 4.0)):
                u = lo + 2.0 + k * 4.0
                if any(a - 0.4 < u < c + 0.4 for a, c in taken):
                    continue
                p = [u, V + 1.1, at + out * 0.3] if along_x else [at + out * 0.3, V + 1.1, u]
                b.box(p, [1.2, 1.2, 0.6] if along_x else [0.6, 1.2, 1.2], CANDIES[(k + len(sign)) % 6])
        # the roof: tiers of icing in a colour, gumdrops along the ridge
        top = _gable(b, area, R, roof, "x", tiers=5, rise=1.5, over=0.0, snow=ICING)
        zc = (z0 + z1) / 2.0
        for k in range(6):
            gx = x0 + 4.0 + k * (x1 - x0 - 8.0) / 5.0
            b.sphere([gx, top + 0.7, zc], [3.4, 3.4, 3.4], CANDIES[k])
        for k in range(8):
            gx = x0 + 3.0 + k * (x1 - x0 - 6.0) / 7.0
            for sgn in (-1.0, 1.0):
                if sgn > 0 and name in ("sweets", "tinsel"):
                    continue
                b.sphere([gx, R + 1.9, zc + sgn * ((z1 - z0) / 2.0 - 0.75)], [1.5, 1.5, 1.5], CANDIES[(k + 2) % 6])
        # its chimney: striped, with a dollop on it
        cx = x0 + 9.0 if lane == "x+" else x1 - 9.0
        _wrap(b.box([cx, top - 0.5, zc - 5.0], [4.0, 9.0, 4.0], WHITE, decal="yule_awning"))
        b.box([cx, top + 4.4, zc - 5.0], [5.0, 0.9, 5.0], ICING)
        # the sign on the lane
        out = 1.0 if lane == "x+" else -1.0
        at = x1 if lane == "x+" else x0
        mid = (doors[name][lane][0][0] + doors[name][lane][0][1]) / 2.0
        wall_sign(b, at + out * 1.75, R - 1.4, mid, 15.0, 2.6, sign_decal(sign, sbg, sfg, 5.8), lane, sbg)
    f = V + FLOOR
    # ---- Sugarplum's: jars to the ceiling, a lollipop wood, the big scales
    for k in range(3):
        b.box([-55.0, f + 2.0 + k * 3.0, -76.0], [2.0, 0.4, 13.0], WHITE)
        for j in range(5):
            b.cyl([-55.0, f + 3.1 + k * 3.0, -81.0 + j * 2.5], [1.5, 1.8, 1.5], CANDIES[(j + k * 2) % 6], material="glass",
                  alpha=0.85)
    b.box([-55.0, f + 1.0, -76.0], [2.6, 1.6, 13.0], "#7a3ab8")
    b.box([-38.0, f + 1.7, -78.0], [16.0, 3.4, 2.6], PINK)
    b.box([-38.0, f + 3.6, -78.0], [16.8, 0.4, 3.2], WHITE)
    for k in range(4):
        b.cyl([-44.0 + k * 4.0, f + 4.4, -78.0], [1.6, 1.2, 1.6], CANDIES[(k + 1) % 6])
    for k, (lx, lz) in enumerate(((-21.0, -82.0), (-17.0, -66.0), (-26.0, -66.6), (-48.0, -66.0))):
        b.cyl([lx, f + 2.6, lz], [0.5, 5.2, 0.5], WHITE)
        b.box([lx, f + 6.4, lz], [3.8, 3.8, 0.7], CANDIES[k], r=[0.0, k * math.pi / 2.0, 0.0], decal="xm_swirl")
    # ---- the bakery: the oven wall, trays of people, the table with the mouse's bowl on it
    b.box([-36.0, f + 3.4, -111.0], [18.0, 6.8, 2.8], BRICK)
    for k in range(3):
        b.box([-42.0 + k * 6.0, f + 2.6, -109.54], [4.0, 2.6, 0.1], "#ff9a3a", material="neon", collide=False)
        b.box([-42.0 + k * 6.0, f + 4.4, -109.4], [4.8, 0.6, 0.5], STEEL_DARK)
    b.box([-36.0, f + 7.2, -110.8], [19.0, 0.8, 3.6], GINGER_DK)
    for (tx, tz) in ((-36.0, -101.4), (-50.0, -98.0)):
        _table(b, tx, tz, f, 9.0, 4.0, 3.0, WOOD_LIGHT, WOOD_DARK)
        for k in range(3):
            gx = tx - 3.0 + k * 3.0
            b.box([gx, f + 3.1, tz], [1.4, 0.2, 2.4], GINGER, collide=False)
            b.box([gx, f + 3.1, tz + 0.5], [2.2, 0.2, 0.7], GINGER, collide=False)
            b.box([gx, f + 3.22, tz + 0.2], [0.3, 0.08, 1.2], ICING, collide=False)
    b.box([-20.5, f + 3.0, -112.0 + 1.2], [5.0, 6.0, 2.2], WOOD_LIGHT)
    for k in range(3):
        b.box([-20.5, f + 1.4 + k * 2.0, -109.6], [4.4, 0.8, 0.4], GINGER, collide=False)
    wall_sign(b, -50.0, f + 9.2, -96.35, 11.0, 1.6, sign_decal("NOT A CREATURE IS STIRRING", ICING, RED, 6.9), "z-", ICING)
    supply_ammo(b, -18.4, f, -98.6, "z-")
    # ---- Tinsel & Sons: baubles on shelves, trees dressed for sale, the ring toss
    for k in range(3):
        b.box([55.0, f + 2.0 + k * 3.0, -76.0], [2.0, 0.4, 13.0], WHITE)
        for j in range(5):
            b.sphere([55.0, f + 3.0 + k * 3.0, -81.0 + j * 2.5], [1.6, 1.6, 1.6], CANDIES[(j * 2 + k) % 6], material="metal")
    b.box([55.0, f + 1.0, -76.0], [2.6, 1.6, 13.0], "#2450b0")
    _pine(b, 46.0, -66.4, f, 0.62, PINE, True, GOLD)
    _pine(b, 18.0, -82.4, f, 0.62, "#e8ecf8", False, NEON_PNK)
    _pine(b, 25.0, -66.4, f, 0.62, "#c8387a", False, GOLD)
    b.box([32.0, f + 1.6, -80.0], [15.0, 3.2, 2.4], GREEN)
    b.box([32.0, f + 3.4, -80.0], [15.6, 0.4, 3.0], WHITE)
    for k in range(5):                                              # day five
        b.cyl([26.0 + k * 3.0, f + 4.4, -80.0], [0.5, 1.8, 0.5], WHITE)
        b.add("torus", [26.0 + k * 3.0, f + 3.9 + 0.1 * k, -80.0], [2.3, 0.8, 2.3], GOLD, material="metal", collide=False)
    wall_sign(b, 32.0, f + 8.6, -83.65, 13.0, 1.6, sign_decal("5 GOLD RINGS  $1", "#2450b0", GOLD, 8.1), "z+", "#2450b0")
    supply_med(b, 20.0, f, -65.4, "z-")
    # ---- the grotto: the throne on its dais, polyester drifts, the rope, the camera
    slab(b, rect(38.0, 54.0, -112.0, -104.0), f + 0.8, 0.8, SNOW, studs=True)
    slab(b, rect(41.0, 51.0, -112.0, -106.0), f + 1.6, 0.8, SNOW_SH, studs=True)
    b.box([46.0, f + 2.8, -109.6], [5.0, 2.4, 3.6], RED)
    b.box([46.0, f + 6.2, -111.2], [5.4, 9.2, 0.9], GOLD)
    b.box([46.0, f + 6.0, -110.7], [4.2, 6.6, 0.2], RED, collide=False)
    for sgn in (-1.0, 1.0):
        b.box([46.0 + sgn * 2.7, f + 3.8, -109.6], [0.7, 4.4, 3.6], GOLD)
        b.sphere([46.0 + sgn * 2.7, f + 11.0, -111.2], [1.4, 1.4, 1.4], RED)
    wall_sign(b, 46.0, f + 3.6, -107.6, 3.6, 1.8, sign_decal("BACK IN 5 MINUTES", WHITE, RED, 2.0), "z+", WHITE)
    for (sx, sz) in ((40.0, -110.6), (52.4, -110.4), (36.6, -111.0)):
        b.sphere([sx, f + 1.9 + (0.8 if sx > 38 else -0.6), sz], [2.6, 3.4, 2.4], "#8a5a34")
        b.cyl([sx, f + 3.7 + (0.8 if sx > 38 else -0.6), sz], [1.0, 0.8, 1.0], "#6a4426", collide=False)
    for k in range(4):
        px = 18.0 + k * 5.0
        b.cyl([px, f + 1.6, -103.0], [0.5, 3.2, 0.5], GOLD, material="metal")
        if k < 3:
            b.box([px + 2.5, f + 2.7, -103.0], [4.6, 0.35, 0.35], RED)
    b.box([42.0, f + 2.4, -98.4], [0.5, 4.8, 0.5], STEEL_DARK)
    b.box([42.0, f + 5.4, -98.6], [2.0, 1.6, 2.4], "#26222c")
    b.cyl([42.0, f + 5.4, -100.2], [1.1, 0.8, 1.1], "#3a4a5a", r=[math.pi / 2.0, 0.0, 0.0])
    b.box([20.0, f + 1.6, -111.0], [8.0, 3.2, 2.2], RED)
    b.box([20.0, f + 3.4, -111.0], [8.6, 0.4, 2.8], WHITE)
    # behind the houses: the alleys' bins and a drainpipe or two
    for (x, z, c) in ((-22.0, -87.6, GREEN_DK), (22.0, -92.2, GREEN_DK)):
        b.box([x, V + 2.2, z], [6.0, 4.4, 2.6], c, material="metal")
        b.box([x, V + 4.6, z], [6.4, 0.4, 3.0], "#2a2430", material="metal")
