

# ================================================================= ground
WELLS = [STREAM, POND, GULLY, GUL_S, GUL_N, ST_CUPS, ST_THE, ST_VAULT, ST_GATE, ST_BACK]


def _ground(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The desert floor under everything: scorched turf, open where the
    stream, the pond, the gully and the staff stairs go down through it."""
    h = b.half + b.margin
    for r in WELLS + [VIL, TER]:
        s.reserve(r)
    plate(b, carve(rect(-h, h, -h, h), WELLS), 0.0, 0.6, GRASS, studs=True, material="grass")
    # the stream and the pond it ends in: a bed, banks, water dyed peppermint blue
    bank = "#a08a6a"
    slab(b, STREAM, -2.6, 1.0, "#5f8fa8", studs=True)
    slab(b, POND, -3.0, 1.0, "#5f8fa8", studs=True)
    for r, y, gaps in ((STREAM, -2.6, {"z-": [(STREAM[0], STREAM[1], 0.0)]}),
                       (POND, -3.0, {"z+": [(STREAM[0], STREAM[1], 0.0)]})):
        x0, x1, z0, z1 = r
        room_walls(b, (x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), 1.0, y, -0.6, bank,
                   doors={k: v for k, v in gaps.items()})
    for r, y in ((STREAM, -0.75), (POND, -0.75)):
        x0, x1, z0, z1 = r
        b.box([(x0 + x1) / 2.0, y - 0.2, (z0 + z1) / 2.0], [x1 - x0, 0.4, z1 - z0], "#58c4e8", collide=False,
              material="glass", alpha=0.62)
    # sun-burnt patches and the odd green one round a leaking sprinkler
    for k in range(46):
        cx, cz = rng.uniform(-262.0, 262.0), rng.uniform(-262.0, 262.0)
        w, d = rng.uniform(14.0, 34.0), rng.uniform(10.0, 26.0)
        r = rect(cx - w / 2.0, cx + w / 2.0, cz - d / 2.0, cz + d / 2.0)
        if any(r[0] < o[1] and r[1] > o[0] and r[2] < o[3] and r[3] > o[2] for o in s.laid):
            continue
        PATCHES.append((r, [GRASS_HI, GRASS_GR, DUST][k % 3]))


PATCHES: List[Tuple[Rect, str]] = []


def _patches(b: Area, s: Surfaces, rng: random.Random) -> None:
    """Whatever ground is still bare at the end: patched, never flat."""
    keep = [box for box in b._solids() if box[1][1] > 0.3 and box[0][1] < 3.0]
    for r, colour in PATCHES:
        if any(r[0] < o[1] and r[1] > o[0] and r[2] < o[3] and r[3] > o[2] for o in s.laid):
            continue
        if any(r[0] < hi[0] and r[1] > lo[0] and r[2] < hi[2] and r[3] > lo[2] for lo, hi in keep):
            continue
        s.laid.append(r)
        slab(b, r, 0.35, 0.35, colour, studs=True, material="grass")
        q = (r[0] + 3.0, r[1] - 4.0, r[2] + 2.5, r[3] - 3.0)
        if q[1] - q[0] > 4.0 and q[3] - q[2] > 4.0:
            slab(b, q, 0.95, 0.6, colour, studs=True, material="grass")
    PATCHES[:] = []


# =============================================================== backdrop
def _backdrop(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The edge of the world: a painted night sky on a wall, the Alps on
    plywood in front of it, a row of flat pines in front of those, footlights
    along the bottom -- and, over the top of it all, the real July outside."""
    h, m = b.half, b.margin
    tall = {"x-": 32.0, "x+": 38.0, "z-": 32.0, "z+": 58.0}
    for side, top in tall.items():
        room_walls(b, rect(-h - m, h + m, -h - m, h + m), m, 0.0, top, "#31256e", sides=[side])
    rock = ("#5b4fa6", "#6a5cb8", "#514596")
    snow = ("#e9edff", "#d5dcfa")

    def panel(side: str, u: float, y0: float, y1: float, w: float, t: float, c: str, solid: bool, **kw) -> None:
        along_x, out = _facing(side)
        at = out * (h - t / 2.0)
        u0, u1 = max(-h + 0.5, u - w / 2.0), min(h - 0.5, u + w / 2.0)
        if u1 - u0 < 0.6:
            return
        p = [(u0 + u1) / 2.0, (y0 + y1) / 2.0, at] if along_x else [at, (y0 + y1) / 2.0, (u0 + u1) / 2.0]
        size = [u1 - u0, y1 - y0, t] if along_x else [t, y1 - y0, u1 - u0]
        b.box(p, size, c, collide=solid, **kw)

    for side, top in tall.items():
        n = 7
        for k in range(n):
            u = -h + (k + 0.5) * 2 * h / n + rng.uniform(-14.0, 14.0)
            peak = top * rng.uniform(0.92, 1.32)
            wide = rng.uniform(84.0, 118.0)
            t = 1.0 + 0.5 * (k % 3)
            layers = 7
            for j in range(layers):
                f0, f1 = j / layers, (j + 1) / layers
                w = wide * (1.0 - f0) ** 0.9 * rng.uniform(0.92, 1.05) + 3.0
                lean = (rng.uniform(-3.0, 3.0) if j else 0.0)
                c = snow[(j + k) % 2] if f1 > 0.62 else rock[(j + k) % 3]
                panel(side, u + lean, peak * f0, peak * f1, w, t, c, f0 * peak < 14.0)
                if 0.4 < f0 < 0.6:      # the ragged edge of the snow line
                    for q in range(3):
                        panel(side, u + lean + (q - 1) * w * 0.3, peak * f0 + peak / layers * 0.35, peak * f1,
                              w * 0.14, t + 0.12, snow[k % 2], False)
        # painted foothills of snow and the pines on them
        k, u = 0, -h + 4.0
        while u < h - 4.0:
            w = rng.uniform(26.0, 44.0)
            panel(side, u + w / 2.0, 0.0, rng.uniform(3.5, 7.0), w - 0.3, 2.9 + 0.14 * (k % 2), snow[k % 2], True)
            if k % 2 == 0:
                tx, th = u + w * 0.5 + rng.uniform(-6, 6), rng.uniform(9.0, 15.0)
                for j in range(3):
                    panel(side, tx, 2.0 + j * th * 0.27, 2.0 + (j + 1) * th * 0.27 + 0.6, 8.5 - j * 2.5, 3.4 + 0.1 * j,
                          [GREEN_DK, PINE, PINE_HI][j], j < 2)
            u += w
            k += 1
        # the footlights in their trough
        for k in range(8):
            u = -h + (k + 0.5) * 2 * h / 8.0
            along_x, out = _facing(side)
            at = out * (h - 5.2)
            p = [u, 0.5, at] if along_x else [at, 0.5, u]
            size = [30.0, 1.0, 1.6] if along_x else [1.6, 1.0, 30.0]
            if side == "z+" and abs(u + 20.0) < 90.0:
                continue
            b.box(p, size, "#3a3350")
            q = [u, 1.02, at] if along_x else [at, 1.02, u]
            b.box(q, [28.0, 0.12, 1.0] if along_x else [1.0, 0.12, 28.0], [NEON_PNK, "#8a7aff"][k % 2],
                  material="neon", collide=False)
    # over the top: real palms, a water tower, the motorway billboard
    for k in range(18):
        a = (k + rng.uniform(-0.2, 0.2)) / 18.0 * math.pi * 2.0
        r = 334.0 + rng.uniform(0.0, 30.0)
        x, z = math.sin(a) * r, math.cos(a) * r
        x, z = max(-330.0, min(330.0, x * 1.25)), max(-330.0, min(330.0, z * 1.25))
        if max(abs(x), abs(z)) < h + m + 6.0:
            continue
        top = rng.uniform(44.0, 58.0) + (18.0 if z > 290.0 else 0.0)
        b.cyl([x, top / 2.0, z], [2.4, top, 2.4], "#1c1430", collide=False)
        for j in range(7):
            aa = j / 7.0 * math.pi * 2.0
            b.box([x + math.sin(aa) * 6.4, top - 0.6, z + math.cos(aa) * 6.4], [3.0, 0.8, 13.0], "#1c1430",
                  r=[0.34, aa, 0.0], collide=False)
    tx, tz = -322.0, -150.0
    for dx in (-7.0, 7.0):
        for dz in (-7.0, 7.0):
            b.box([tx + dx, 22.0, tz + dz], [1.4, 44.0, 1.4], "#241a3c", collide=False)
    b.cyl([tx, 54.0, tz], [26.0, 20.0, 26.0], "#4a3a6a", collide=False)
    b.cone([tx, 68.0, tz], [28.0, 8.0, 28.0], "#33264e", collide=False)
    b.box([tx + 13.2, 54.0, tz], [22.0, 7.0, 0.5], "#4a3a6a", r=[0.0, math.pi / 2.0, 0.0], collide=False,
          decal=sign_decal("SIZZLE FLATS  POP. 1,225", "#4a3a6a", "#ffd9a8", 3.1))


# ================================================================ village
PIT = rect(84.0, 108.0, -29.0, 29.0)


def _village(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The village's terrace: stone, a cap of cobbles, steps up to it on every
    side, and polyester snow wherever nobody was supposed to walk."""
    holes = [ST_CUPS, ST_THE, PIT]
    for r in carve(VIL, holes):
        slab(b, r, V - 0.8, V - 0.8, STONE)
        slab(b, r, V, 0.8, COBBLE, studs=True)
    # snow heaped along the foot of the terrace, and a lip of it round the edge
    x0, x1, z0, z1 = VIL
    for (axis, at, lo, hi) in (("x", z0, x0, -52.0), ("x", z0, 52.0, x1), ("z", x0, z0, -104.0), ("z", x0, -72.0, -12.0),
                               ("z", x0, 12.0, z1), ("z", x1, z0 + 14.0, 18.0), ("z", x1, 40.0, z1)):
        u = lo
        k = 0
        while u < hi - 2.0:
            w = min(hi - u, rng.uniform(9.0, 17.0))
            out = rng.uniform(1.6, 3.4)
            hh = rng.uniform(0.9, 2.0)
            sgn = -1.0 if at in (z0, x0) else 1.0
            if axis == "x":
                r = (u, u + w - 0.1, *sorted((at, at + sgn * out)))
            else:
                r = (*sorted((at, at + sgn * out)), u, u + w - 0.1)
            slab(b, r, hh, hh, SNOW if k % 2 else SNOW_SH, studs=True)
            u += w
            k += 1
    # the ways up: the main steps from the gate, two more, one down to the gully
    flight(b, "z", -130.0, z0, -16.0, 16.0, 0.0, V, COBBLE_DK, fill=0.0, rise=1.0)
    flight(b, "z", -126.0, z0, -104.0, -92.0, 0.0, V, COBBLE_DK, fill=0.0, rise=1.0)
    flight(b, "z", -126.0, z0, 92.0, 104.0, 0.0, V, COBBLE_DK, fill=0.0, rise=1.0)
    flight(b, "x", 138.0, x1, -108.0, -98.0, 0.0, V, COBBLE_DK, fill=0.0, rise=1.0)
    flight(b, "x", -136.0, x0, -100.0, -90.0, 0.0, V, COBBLE_DK, fill=0.0, rise=1.0)
    for r in (rect(-16, 16, -130, -116), rect(-104, -92, -126, -116), rect(92, 104, -126, -116)):
        s.reserve(r)
    # Candy Cane Lane, from the steps to the square: red brick, a striped kerb
    slab(b, rect(-9.0, 9.0, z0 + 0.3, -52.0), V + 0.12, 0.12, "#d9808a", collide=False, studs=True)
    for sx in (-10.2, 10.2):
        for k in range(8):
            za = z0 + 1.0 + k * 7.6
            _wrap(b.box([sx, V + 0.3, za + 3.7], [1.6, 0.6, 7.4], WHITE, decal="yule_kerb"))
    # the square's own paving: a border of stripes and a great peppermint
    for sgn in (-1.0, 1.0):
        for k in range(6):
            u = -42.5 + k * 17.0
            if abs(u) > 12.0 or sgn > 0:
                _wrap(b.box([u, V + 0.06, sgn * 47.0 - 1.5], [16.8, 0.12, 1.8], WHITE, decal="yule_kerb_x", collide=False))
            _wrap(b.box([sgn * 50.0, V + 0.06, -40.0 + k * 15.5], [1.8, 0.12, 15.3], WHITE, decal="yule_kerb",
                        collide=False))
    tx, tz = TREE
    b.cyl([tx, V + 0.05, tz], [60.0, 0.1, 60.0], WHITE, collide=False)
    n = 16
    for k in range(n):
        a = k / n * math.pi * 2.0
        for (r0, r1, w, twist) in ((13.5, 19.5, 3.0, 0.0), (19.0, 24.6, 4.0, 0.17), (24.2, 29.4, 5.0, 0.36)):
            rr = (r0 + r1) / 2.0
            aa = a + twist
            b.box([tx + math.sin(aa) * rr, V + 0.07, tz + math.cos(aa) * rr], [w, 0.14 + 0.005 * (k % 2), r1 - r0 + 1.2],
                  RED, r=[0.0, aa + 0.5, 0.0], collide=False)
    # snowflakes let into the cobbles
    for (fx, fz) in ((-40.0, -40.0), (40.0, -40.0), (-40.0, 36.0), (40.0, 36.0), (-88.0, 46.0), (88.0, 54.0),
                     (-88.0, -52.0), (88.0, -84.0)):
        b.box([fx, V + 0.04, fz], [11.0, 11.0, 0.08], COBBLE, r=[-math.pi / 2.0, 0.0, 0.0], collide=False,
              decal="yule_flake")


# ================================================================= square
def _square(b: Area, s: Surfaces, rng: random.Random) -> None:
    """Santa's Square: Old Tannenbob in his tub (he is a rig: he turns to look
    at people, and he sings), the presents heaped round him, benches, the
    canes, the two nutcrackers outside the theatre."""
    tx, tz = TREE
    # the tub: two steps of parcels round the trunk
    _present(b, tx, V, tz, 17.0, 2.0, 17.0, GREEN, GOLD, bow=False)
    _present(b, tx, V + 2.0, tz, 11.0, 2.0, 11.0, RED, WHITE, bow=False)
    b.cyl([tx, V + 4.0 + 4.5, tz], [6.4, 9.0, 6.4], TIMBER)
    for k in range(4):
        a = DIAG + k * math.pi / 2.0
        b.box([tx + math.sin(a) * 3.0, V + 4.6, tz + math.cos(a) * 3.0], [1.6, 1.4, 3.4], "#4a2818", collide=False,
              r=[0.0, a, 0.0])
    wraps = (("yule_wrap_star", RED, GOLD), ("yule_wrap_stripe", GREEN, WHITE), ("", SKYB, WHITE), ("", GOLD, RED),
             ("yule_wrap_star", "#7a3ab8", GOLD), ("yule_wrap_stripe", RED, WHITE), ("", PINK, WHITE), ("", GREEN, RED))
    for k, (dx, dz, w, h, d) in enumerate(((-15.0, -9.0, 6.0, 5.0, 6.0), (14.0, -11.0, 7.0, 4.0, 5.0),
                                           (-13.0, 12.0, 5.0, 3.6, 7.0), (15.0, 9.0, 6.4, 6.0, 6.4),
                                           (-20.5, 2.0, 4.0, 3.0, 4.0), (20.0, -2.0, 4.4, 3.4, 4.4),
                                           (3.0, 17.0, 5.0, 4.4, 5.0), (-7.0, -17.0, 4.6, 3.0, 5.6))):
        dec, paper, ribbon = wraps[k]
        _present(b, tx + dx, V, tz + dz, w, h, d, paper, ribbon, dec, bow=k != 3)
    for (x, z, way) in ((-42.0, -30.0, "x+"), (42.0, -30.0, "x-"), (-42.0, 26.0, "x+"), (42.0, 30.0, "x-"),
                        (-24.0, 40.0, "z-"), (24.0, 40.0, "z-")):
        _cane(b, x, z, V, 14.0, way)
    for (x, z, along) in ((-34.0, -46.0, "x"), (34.0, -46.0, "x"), (-47.0, -16.0, "z"), (-47.0, 32.0, "z"),
                          (47.0, 34.0, "z")):
        _bench(b, x, z, V, along)
    # the nutcrackers: drums to stand on, boots, tunics, crossed belts; the
    # heads and the jaws are rigs, and they watch
    for z in (-19.0, 19.0):
        _nutcracker(b, 46.0, V, z, RED if z < 0 else "#2450b0")
    # the mulled-wine hut (it has been selling iced tea) and the wishing post
    hut = rect(-37.0, -25.0, 30.0, 38.0)
    slab(b, hut, V + 0.4, 0.4, TIMBER)
    room_walls(b, hut, 0.8, V + 0.4, V + 3.8, GINGER, doors={"z+": [(-33.0, -29.0, V + 9.0)]})
    for cx in (hut[0] + 0.5, hut[1] - 0.5):
        for cz in (hut[2] + 0.5, hut[3] - 0.5):
            b.box([cx, V + 6.2, cz], [1.0, 4.8, 1.0], WHITE)
    slab(b, (hut[0] - 1.2, hut[1] + 1.2, hut[2] - 1.6, hut[3] + 1.0), V + 9.2, 0.6, RED)
    slab(b, (hut[0] + 0.4, hut[1] - 0.4, hut[2] + 0.4, hut[3] - 0.8), V + 10.6, 1.4, RED)
    slab(b, (hut[0] - 0.8, hut[1] + 0.8, hut[2] - 1.2, hut[3] + 0.6), V + 9.6, 0.4, SNOW, collide=False)
    b.box([-31.0, V + 4.1, hut[2] - 0.5], [11.0, 0.5, 2.2], WOOD_LIGHT)
    wall_sign(b, -31.0, V + 8.2, hut[2] - 1.4, 10.0, 1.6, sign_decal("MULLED WINE (ICED)", GREEN_DK, GOLD, 6.2), "z-",
              GREEN_DK)
    for k in range(3):
        b.cyl([-34.0 + k * 3.0, V + 4.95, hut[2] - 0.6], [1.0, 1.2, 1.0], [RED, GREEN, RED][k])
    b.cyl([-27.0, V + 0.4 + 1.6, 33.6], [2.6, 3.2, 2.6], "#b8742c", material="metal")
    barrel_spot(b, -20.0, V, -36.0)
    barrel_spot(b, 22.0, V, -28.0)
    barrel_spot(b, 34.0, V, 14.0)
    barrel_spot(b, -30.0, V, 14.0)


def _nutcracker(b: Area, x: float, y: float, z: float, coat: str) -> None:
    """One of the pair outside the theatre, facing the square: everything but
    his head, which turns."""
    b.cyl([x, y + 1.0, z], [9.0, 2.0, 9.0], GOLD)
    b.cyl([x, y + 2.05, z], [8.2, 0.1, 8.2], RED_DK, collide=False)
    y += 2.0
    for dz in (-1.5, 1.5):
        b.box([x, y + 1.5, z + dz], [2.6, 3.0, 2.2], "#1c1a22")
        b.box([x - 0.7, y + 0.5, z + dz], [1.6, 1.0, 2.2], "#1c1a22")
        b.box([x, y + 4.4, z + dz], [2.2, 2.8, 1.9], WHITE)
        b.box([x, y + 3.1, z + dz], [2.7, 0.4, 2.3], GOLD)
    b.box([x, y + 8.6, z], [4.2, 5.6, 5.6], coat)
    b.box([x, y + 6.2, z], [4.4, 0.8, 5.8], "#1c1a22")
    b.box([x - 2.25, y + 6.2, z], [0.2, 1.0, 1.2], GOLD)
    for k in range(3):
        for dz in (-0.9, 0.9):
            b.box([x - 2.18, y + 7.6 + k * 1.3, z + dz], [0.2, 0.5, 0.5], GOLD, collide=False)
    b.box([x - 2.14, y + 8.9, z], [0.12, 5.4, 0.7], WHITE, collide=False)
    for sgn in (-1.0, 1.0):
        b.box([x, y + 8.0, z + sgn * 3.7], [2.2, 5.4, 1.8], coat)
        b.box([x, y + 11.1, z + sgn * 3.5], [3.2, 0.7, 2.6], GOLD)
        b.box([x, y + 5.0, z + sgn * 3.7], [2.3, 0.8, 1.9], WHITE)


# ================================================================ terrace
W2V = rect(-62.0, -52.0, 90.0, 112.0)      # the stairs from the Vault up into the Workshop
L2P = rect(52.0, 62.0, 90.0, 112.0)        # and from the dead letters up into the post office
CHUTE = rect(38.0, 47.0, 98.0, 106.0)
SHOWS = (rect(-52.0, -37.0, 66.0, 69.4), rect(37.0, 52.0, 66.0, 69.4))
VDOOR = rect(-34.0, -23.0, 66.0, 70.0)
LDOOR = rect(23.0, 34.0, 66.0, 70.0)


def _panel(b: Area, side: str, at: float, u0: float, u1: float, y0: float, y1: float, colour: str,
           decal: str = "", t: float = 0.3, **kw) -> None:
    """A facing on a wall: a thin panel proud of it, its print outwards."""
    along_x, out = _facing(side)
    turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[side]
    c = (u0 + u1) / 2.0
    p = [c, (y0 + y1) / 2.0, at + out * t / 2.0] if along_x else [at + out * t / 2.0, (y0 + y1) / 2.0, c]
    b.box(p, [u1 - u0, y1 - y0, t], colour, r=[0.0, turn, 0.0], decal=decal, **kw)


def _terrace(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The upper terrace: ten feet of retaining wall with the grand stairs up
    the middle of it, the store's Christmas windows either side, and two
    rooms inside it -- the toy vault under the Workshop, the dead letters
    under the post office."""
    cut = [VAULT, LETT, VDOOR, LDOOR] + list(SHOWS)
    for r in carve(TER, cut):
        slab(b, r, T - 1.0, T - 1.0, STONE)
    for r in carve(TER, [W2V, L2P, CHUTE]):
        slab(b, r, T, 1.0, COBBLE, studs=True)
    for d in SHOWS:
        slab(b, d, 6.0, 6.0, STONE)
        slab(b, d, T - 1.0, 1.0, STONE)
    for d in (VDOOR, LDOOR):
        slab(b, d, V, V, COBBLE_DK)
        slab(b, d, T - 1.0, 1.0, STONE)
    for r, stair in ((VAULT, [ST_VAULT]), (LETT, [])):
        for q in carve(r, stair):
            slab(b, q, V, V, "#8a7486", studs=True)
    # the wall's face: brick between white pilasters, a cornice of snow
    f = 66.0
    for (u0, u1) in ((-54.0, -52.6), (-36.4, -34.6), (-22.4, -20.4), (20.4, 22.4), (34.6, 36.4), (52.6, 54.0)):
        _panel(b, "z-", f, u0, u1, V, T - 1.0, WHITE, t=0.6)
    for d in SHOWS:
        _panel(b, "z-", f, d[0] - 0.6, d[1] + 0.6, V, 6.0, BRICK, "bricks")
    for sgn in (-1.0, 1.0):
        u0, u1 = sorted((sgn * 36.4, sgn * 20.4))
        # over the doors
        _panel(b, "z-", f, u0 + (2.0 if sgn > 0 else 1.8), u1 - (1.8 if sgn > 0 else 2.0), T - 1.0, T - 0.04, GOLD, t=0.2)
        slab(b, (*sorted((sgn * 54.0, sgn * 20.2)), f - 1.4, f), T + 0.4, 0.8, SNOW)
        _drips(b, "z-", f - 1.2, *sorted((sgn * 53.8, sgn * 20.4)), T - 0.4, rng, SNOW, 2.8, 1.7)
    wall_sign(b, -28.5, T - 1.9, f - 0.35, 10.0, 1.6, sign_decal("THE TOY VAULT", RED, WHITE, 6.2), "z-", RED)
    wall_sign(b, 28.5, T - 1.9, f - 0.35, 10.0, 1.6, sign_decal("DEAD LETTERS", GREEN, WHITE, 6.2), "z-", GREEN)
    # the store windows: glass, a gold frame, a lit back; what moves in them is a rig
    for k, d in enumerate(SHOWS):
        x0, x1 = d[0], d[1]
        b.box([(x0 + x1) / 2.0, 9.5, d[3] - 0.1], [x1 - x0, 7.0, 0.2], ["#2a4aa8", "#a82a5a"][k], collide=False)
        b.box([(x0 + x1) / 2.0, 6.1, 67.6], [x1 - x0, 0.2, 3.2], SNOW, collide=False)
        b.box([(x0 + x1) / 2.0, 12.9, 67.4], [x1 - x0 - 1.0, 0.2, 1.4], LIT, material="neon", collide=False)
        b.box([(x0 + x1) / 2.0, 9.5, 66.2], [x1 - x0, 7.0, 0.16], SKYB, material="glass", alpha=0.18)
        for u in (x0 + 0.2, x1 - 0.2):
            b.box([u, 9.5, 65.7], [0.8, 7.0, 0.6], GOLD, material="metal")
        for y in (6.0, 12.9):
            b.box([(x0 + x1) / 2.0, y, 65.7], [x1 - x0 + 1.2, 0.7, 0.62], GOLD, material="metal")
        _pool(b, (x0 + x1) / 2.0, 62.6, V, 9.0, LIT)
    # the grand stairs: eight broad steps, a carpet, stepped balustrades
    g0, g1, z0, z1 = GRAND
    flight(b, "z", z0, z1, g0, g1, V, T, COBBLE, fill=V, rise=1.25)
    for k in range(8):
        top = V + 1.25 * (k + 1)
        b.box([0.0, top + 0.05, z0 + 2.5 * k + 1.25], [11.0, 0.1, 2.5], RED, collide=False)
        for sx in (-5.8, 5.8):
            b.box([sx, top + 0.06, z0 + 2.5 * k + 1.25], [0.6, 0.12, 2.5], GOLD, collide=False)
        b.box([0.0, top - 0.2, z0 + 2.5 * k - 0.04], [35.0, 0.24, 0.1], SNOW, collide=False)
    for sx in (-19.4, 19.4):
        for k in range(4):
            za = z0 + 5.0 * k
            top = V + 2.5 * (k + 1) + 2.2
            b.box([sx, (V + top) / 2.0, za + 2.5], [2.8, top - V, 5.0], STONE_DK)
            b.box([sx, top + 0.25, za + 2.5], [3.2, 0.5, 5.0], SNOW)
        _present(b, sx, V, z0 - 2.4, 3.6, 3.6, 3.6, RED if sx < 0 else GREEN, GOLD)
    # round the terrace's edge: a balustrade, and steps off it at both ends
    for (a, c) in ((-54.0, -20.8), (20.8, 54.0)):
        _rail(b, "x", 66.6, a, c, T, GREEN)
    _rail(b, "z", -129.4, 66.4, 112.0, T, GREEN)
    _rail(b, "z", -129.4, 126.0, 149.6, T, GREEN)
    _rail(b, "x", 66.6, -129.0, -64.4, T, GREEN)
    _rail(b, "x", 66.6, 64.4, 129.0, T, GREEN)
    _rail(b, "z", 129.4, 66.4, 118.0, T, GREEN)
    # down the west face to the stream, down the east side to the North Pole
    flight(b, "z", 84.0, 114.0, -137.8, -130.0, 0.0, T, STONE_DK, fill=0.0, rise=1.4)
    slab(b, (-137.8, -130.0, 114.0, 124.0), T, T, STONE_DK, studs=True)
    _rail(b, "z", -137.3, 114.2, 123.0, T, GREEN)
    _rail(b, "x", 123.6, -137.6, -130.0, T, GREEN)
    s.reserve(rect(-137.8, -130.0, 84.0, 124.0))
    flight(b, "x", 160.0, 130.0, 119.0, 131.0, 0.0, T, STONE_DK, fill=0.0, rise=1.4)
    s.reserve(rect(130.0, 160.0, 119.0, 131.0))
    # polyester on the terrace's lawns: a blanket and a hummock on each
    for r in (rect(-34.0, -28.4, 70.0, 82.0), rect(28.4, 34.0, 70.0, 82.0), rect(-124.0, -114.0, 69.0, 80.0),
              rect(-96.0, -72.0, 69.0, 78.0), rect(76.0, 100.0, 69.0, 80.0), rect(114.0, 126.0, 72.0, 86.0),
              rect(-34.0, -28.4, 124.0, 144.0), rect(28.4, 34.0, 110.0, 140.0), rect(114.0, 126.0, 134.0, 147.0),
              rect(44.0, 100.0, 138.0, 147.0)):
        slab(b, r, T + 0.35, 0.35, SNOW, studs=True)
        q = (r[0] + 1.6, r[1] - 1.8, r[2] + 1.8, r[3] - 1.6)
        slab(b, q, T + 0.95, 0.6, SNOW_SH, studs=True)
