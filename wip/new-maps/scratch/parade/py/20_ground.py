# ================================================================= ground
UPPER = (rect(-296.0, 296.0, 176.0, 296.0), rect(-296.0, -122.0, 118.0, 176.0),
         rect(122.0, 296.0, 118.0, 176.0))


def _ground(b: Area, s: Surfaces) -> None:
    """One plane of dark setts over the soil, cut for the square's pit, the
    river and the shafts; the upper quarter six units up on its terrace."""
    h = b.half + b.margin
    holes = [PIT, RIVER, DEN_SHAFT, CLUB_SHAFT, PUMP_SHAFT, CHAPEL_SHAFT]
    for r in holes:
        s.reserve(r)
    pieces = carve(rect(-h, h, -h, h), holes)
    plate(b, pieces, 0.0, 0.6, STREET, studs=True)
    plate(b, pieces, -0.6, 5.4, SOIL)
    # the upper quarter: a stone terrace, setts on top of it
    for r in UPPER:
        s.reserve(r)
        for q in carve(r, [CHAPEL_SHAFT]):
            slab(b, q, UP - 0.6, UP - 0.6, PAVE_DARK)
            slab(b, q, UP, 0.6, STREET, studs=True)


def _square(b: Area, s: Surfaces) -> None:
    """The square: a rim of flags at the street's edge, steps down all round
    to the dance floor four below, its tiles lit from under."""
    x0, x1, z0, z1 = PIT
    s.reserve(SQUARE)
    for r in carve(SQUARE, [PIT]):
        slab(b, r, WALK, WALK, PAVE, studs=True)
    # the kerb round the rim
    for (a0, a1, c0, c1) in ((SQUARE[0] - 1.0, SQUARE[1] + 1.0, SQUARE[2] - 1.0, SQUARE[2]),
                             (SQUARE[0] - 1.0, SQUARE[1] + 1.0, SQUARE[3], SQUARE[3] + 1.0),
                             (SQUARE[0] - 1.0, SQUARE[0], SQUARE[2], SQUARE[3]),
                             (SQUARE[1], SQUARE[1] + 1.0, SQUARE[2], SQUARE[3])):
        r = rect(a0, a1, c0, c1)
        s.reserve(r)
        slab(b, r, WALK - 0.1, WALK - 0.1, KERB)
    # three broad steps, each a colour of the krewe, down to the floor
    shafts = [SQ_SHAFT_A, SQ_SHAFT_B]
    t = 3.6
    for k, (top, c) in enumerate(((-0.4, PURPLE), (-1.6, GREEN), (-2.8, GOLD))):
        outer = rect(x0 + t * k, x1 - t * k, z0 + t * k, z1 - t * k)
        inner = rect(x0 + t * (k + 1), x1 - t * (k + 1), z0 + t * (k + 1), z1 - t * (k + 1))
        for r in carve(outer, [inner]):
            slab(b, r, top, top + 7.0, {PURPLE: "#6a48a8", GREEN: "#3f8a68", GOLD: "#b08a48"}[c], studs=True)
        # the nosing, picked out in the krewe's colour
        for (a0, a1, c0, c1) in ((outer[0], outer[1], inner[2] - 0.5, inner[2]), (outer[0], outer[1], inner[3], inner[3] + 0.5),
                                 (inner[0] - 0.5, inner[0], inner[2], inner[3]), (inner[1], inner[1] + 0.5, inner[2], inner[3])):
            if a1 - a0 > 60.0:
                a0, a1 = inner[0] - 0.5, inner[1] + 0.5
            box(b, a0, a1, top, top + 0.1, c0, c1, c, collide=False, material="neon")
    floor = rect(x0 + t * 3, x1 - t * 3, z0 + t * 3, z1 - t * 3)
    for r in carve(floor, shafts):
        slab(b, r, PIT_Y, 3.0, "#5a4f86", studs=True)
    # the dance floor: eight by eight, glass over lights (the parade_floor rig
    # works them); each tile a hair above the flags
    cols = ("#3a2a6e", "#4a2a78", "#2e3a7c", "#5a2a6a")
    for i in range(8):
        for j in range(8):
            cx, cz = -16.0 + i * 6.0, -21.0 + j * 6.0
            if any(sh[0] - 3.0 < cx < sh[1] + 3.0 and sh[2] - 3.0 < cz < sh[3] + 3.0 for sh in shafts):
                continue
            b.box([cx, PIT_Y + 0.1, cz], [5.7, 0.2, 5.7], cols[(i * 3 + j) % 4])
    # the rim's fence: low iron, open at the middle of every side and the
    # corners, with a lamp at each opening
    for zz, gaps in ((SQUARE[2] + 0.8, [(-50.0, -38.0), (-8.0, 8.0), (24.0, 62.0)]),
                     (SQUARE[3] - 0.8, [(-62.0, -36.0), (-6.0, 8.0), (36.0, 50.0)])):
        rail(b, "x", zz, -62.0, 62.0, WALK, "dark", gaps, h=2.6, pitch=8.0)
    for xx, gaps in ((SQUARE[0] + 0.8, [(-10.0, 10.0)]), ):
        rail(b, "z", xx, -42.0, 42.0, WALK, "dark", gaps, h=2.6, pitch=8.0)
    for (x, z) in ((-10.0, -43.5), (10.0, -43.5), (-52.0, -43.5), (22.0, -43.5), (-8.0, 43.5), (10.0, 43.5),
                   (52.0, 43.5), (-63.5, -12.0), (-63.5, 12.0), (63.5, 40.0)):
        lamp(b, x, z, WALK, 10.0)
    for (x, z) in ((-22.0, 43.0), (22.0, 43.0), (-28.0, -43.0)):
        bench(b, x, z, "x", GREEN, y=WALK)


def _streets(b: Area, s: Surfaces) -> None:
    """The banquettes round the parade street with their granite kerb, the
    lanes off it, the stepped streets up to the upper quarter."""
    x0, x1, z0, z1 = RING
    # the kerb first, then the bricks behind it
    for r in (rect(x0 - 1.0, x1 + 1.0, z1, z1 + 1.0), rect(x0 - 1.0, x1 + 1.0, z0 - 1.0, z0),
              rect(x0 - 1.0, x0, z0, z1), rect(x1, x1 + 1.0, z0, z1)):
        s.lay(r, WALK - 0.1, KERB)
    for r in (rect(-122.0, 122.0, 93.0, 102.0), rect(-122.0, 122.0, -102.0, -93.0),
              rect(-122.0, -113.0, -93.0, 93.0), rect(113.0, 122.0, -93.0, 93.0)):
        s.lay(r, WALK, BANQ_C, studs=True)
    for k in range(24):
        u = -117.0 + k * 10.2
        for z in (97.5, -97.5):
            flat(b, u, WALK, z, 10.0, 8.6, "parade_herring")
    for k in range(18):
        u = -87.5 + k * 10.3
        for x in (-117.5, 117.5):
            flat(b, x, WALK, u, 8.6, 10.0, "parade_herring")
    # the lanes: flagged, a step up from the street, a drain down the middle
    for r in (rect(-230.0, -122.0, 44.0, 56.0), rect(-230.0, -122.0, -56.0, -44.0),
              rect(-74.0, -54.0, -152.0, -102.0), rect(50.0, 70.0, -152.0, -102.0),
              rect(122.0, 182.0, 30.0, 46.0), rect(122.0, 182.0, -46.0, -30.0)):
        along = r[1] - r[0] > r[3] - r[2]
        mid = (r[2] + r[3]) / 2.0 if along else (r[0] + r[1]) / 2.0
        s.lay(rect(r[0], r[1], mid - 0.8, mid + 0.8) if along else rect(mid - 0.8, mid + 0.8, r[2], r[3]),
              0.2, STREET_DARK)
        s.lay(r, 0.5, PAVE_DARK, studs=True)
    # the stepped streets: five risers, broad treads, up to the upper quarter
    for (a, c, stair) in ((-80.0, -60.0, rect(-80.0, -72.0, 102.0, 126.0)),
                          (40.0, 60.0, rect(40.0, 48.0, 102.0, 126.0))):
        s.reserve(rect(a, c, 102.0, 176.0))
        zs = [102.0, 116.0, 131.0, 146.0, 161.0, 176.0]
        for k in range(5):
            top = WALK + 1.04 * k
            for r in carve(rect(a, c, zs[k], zs[k + 1]), [stair]):
                slab(b, r, top, top, PAVE if k % 2 else PAVE_DARK, studs=True)
            box(b, a if k else a + 8.0, c, top, top + 0.08, zs[k + 1] - 0.5, zs[k + 1], KERB, collide=False)
        # the stair up the side of it to the gallery's bridge
        stairs(b, "z", 126.0, 102.0, stair[0], stair[1], WALK + 1.04, GAL, PLANK_DARK, fill=0.0)
    # the stairs up the flat lanes to the galleries
    stairs(b, "z", -127.0, -102.0, -74.0, -66.0, 0.5, GAL, PLANK_DARK, fill=0.5)
    stairs(b, "z", -127.0, -102.0, 62.0, 70.0, 0.5, GAL, PLANK_DARK, fill=0.5)
    stairs(b, "x", 147.0, 122.0, 38.0, 46.0, 0.5, GAL, PLANK_DARK, fill=0.5)
    stairs(b, "x", 147.0, 122.0, -46.0, -38.0, 0.5, GAL, PLANK_DARK, fill=0.5)


# ======================================================== the edge of town
def _edges(b: Area, rng: random.Random) -> None:
    """The far sides of the outermost streets: rows of tall houses, lit, with
    the old quarter's roofs and spires behind them; and to the south the river
    going by, its far bank, the bridge."""
    h = b.half
    lim = h + b.margin
    # what stops you: a wall inside the houses, and over the river nothing you
    # can see
    for x in (-1, 1):
        box(b, x * h, x * lim, 0.0, 22.0, -244.0, lim, "#2a1e48")
    box(b, -h, h, 0.0, 22.0, h, lim, "#2a1e48")
    for x in (-1, 1):
        box(b, x * h, x * lim, BED, 60.0, -lim, -244.0, "#1c2a5a", alpha=0.0)
    box(b, -h, h, BED, 60.0, -lim, -h - 4.0, "#1c2a5a", alpha=0.0)
    # the rows: (side, along from, along to, ground)
    k = 0
    for side, lo, hi in (("x+", -244.0, 280.0), ("x-", -244.0, 280.0), ("z-", -274.0, 274.0)):
        u = lo
        while u < hi - 8.0:
            w = min(rng.uniform(27.0, 38.0), hi - u)
            if hi - u - w < 20.0:
                w = hi - u
            _row_house(b, rng, side, u, u + w, k)
            u += w
            k += 1
    # the roofs behind: dark blocks with a few windows lit, two spires, a
    # water tower with the krewe's crown on it
    for side in ("x+", "x-", "z-"):
        for i in range(13):
            u = -230.0 + i * 41.0 + rng.uniform(-8.0, 8.0)
            d = lim + rng.uniform(18.0, 60.0)
            w, tall = rng.uniform(26.0, 44.0), rng.uniform(44.0, 78.0)
            c = rng.choice(["#221848", "#2a1c54", "#1e1a4a"])
            x, z = {"x+": (-d, u), "x-": (d, u), "z-": (u, d)}[side]
            b.box([x, tall / 2.0 - 2.0 - i * 0.07, z], [w, tall + 4.0, w * 0.8], c, collide=False)
            b.box([x, tall + 2.0, z], [w * 0.6, 4.0, w * 0.5], c, collide=False)
            face = {"x+": x + w / 2.0, "x-": x - w / 2.0, "z-": z - w * 0.4}[side]
            for j in range(4):
                if rng.random() < 0.6:
                    on_wall(b, side, face, u + rng.uniform(-w * 0.28, w * 0.28), 36.0 + j * 9.0 if 36.0 + j * 9.0 < tall - 3 else 30.0 + j * 0.9,
                            2.4, 3.2, rng.choice(["#ffc86a", "#ff8ac8", "#8ad8ff"]), d=0.3, material="neon")
    for (x, z, tall) in ((-70.0, 330.0, 92.0), (-42.0, 330.0, 92.0), (330.0, 150.0, 74.0)):
        b.box([x, tall / 2.0, z], [15.0, tall, 15.0], "#3a2a6e", collide=False)
        b.cone([x, tall + 15.0, z], [15.0, 30.0, 15.0], "#241a50", collide=False)
        b.box([x, tall - 8.0, z - 7.7], [5.0, 8.0, 0.5], "#ffd27a", collide=False, material="neon")
        b.box([x, tall + 33.0, z], [0.8, 7.0, 0.8], GOLD, collide=False)
        b.box([x, tall + 33.6, z], [4.0, 0.8, 0.8], GOLD, collide=False)
    tx, tz = -340.0, -40.0
    for dx in (-9.0, 9.0):
        for dz in (-9.0, 9.0):
            b.box([tx + dx, 26.0, tz + dz], [2.0, 56.0, 2.0], "#241a50", collide=False)
    b.cyl([tx, 64.0, tz], [30.0, 22.0, 30.0], "#5a3aa0", collide=False)
    b.cyl([tx, 76.0, tz], [32.0, 2.4, 32.0], GOLD, collide=False)
    for k in range(7):
        a = k / 7.0 * math.pi * 2.0
        b.cone([tx + math.cos(a) * 14.0, 81.0, tz + math.sin(a) * 14.0], [6.0, 9.0, 6.0], GOLD, collide=False)
    # the river beyond the wall you cannot see, and the far bank
    b.box([0.0, WATER - 3.0, -520.0], [1500.0, 5.6, 448.0], "#1a2358", collide=False)
    for x in (-1, 1):
        b.box([x * 520.0, WATER - 3.0, -270.0], [448.0, 5.6, 52.0], "#1a2358", collide=False)
        b.box([x * 520.0, 2.0, 60.0], [440.0, 8.0, 560.0], "#1e1846", collide=False)
    b.box([0.0, 0.0, -760.0], [1500.0, 12.0, 40.0], "#1c1a44", collide=False)
    for k in range(34):
        x = -640.0 + k * 39.0 + rng.uniform(-9.0, 9.0)
        tall = rng.uniform(10.0, 26.0)
        if k % 3:
            b.sphere([x, 8.0, -746.0], [rng.uniform(34.0, 60.0), tall * 1.6, 24.0], "#18173c", collide=False)
        else:
            b.box([x, 6.0 + tall / 2.0, -744.0], [26.0, tall, 18.0], "#241c50", collide=False)
            b.box([x, 6.0 + tall * 0.6, -734.9], [14.0, 2.4, 0.4], "#ffc86a", collide=False, material="neon")
    # the bridge: two steel towers and the long truss, strung with lights
    bx = -430.0
    for z in (-360.0, -640.0):
        for dx in (-10.0, 10.0):
            b.box([bx + dx, 44.0, z], [5.0, 100.0, 7.0], "#3a3478", collide=False)
        b.box([bx, 92.0, z], [26.0, 4.0, 7.0], "#3a3478", collide=False)
        b.box([bx, 70.0, z], [26.0, 3.0, 6.0], "#3a3478", collide=False)
    b.box([bx, 40.0, -500.0], [24.0, 4.0, 560.0], "#4a4288", collide=False)
    for k in range(20):
        z = -230.0 - k * 28.0
        d1 = min(abs(z + 360.0), abs(z + 640.0))
        y = max(46.0, 90.0 - d1 * 0.42)
        for dx in (-10.0, 10.0):
            b.box([bx + dx, (42.0 + y) / 2.0, z], [1.4, y - 42.0, 1.4], "#3a3478", collide=False)
        b.box([bx - 12.4, y, z], [1.6, 1.6, 1.6], ["#ffd27a", "#ff8ac8", "#8affc8"][k % 3], collide=False, material="neon")


def _row_house(b, rng: random.Random, side: str, u0: float, u1: float, k: int) -> None:
    """One tall house of the far rows, eleven parts of it: the front with its
    windows in rows, a gallery or two, the door, the roof."""
    h = b.half
    ground = UP if side == "z-" or u0 > 118.0 else 0.0
    if side != "z-" and u0 < 118.0 < u1:
        ground = 0.0
    storeys = rng.choice([2, 3, 3])
    tall = ground + storeys * 11.5 + 2.0
    front = h - rng.choice([3.0, 4.2, 5.4])          # how far the front stands out
    c = FRONTS[(k * 3 + 1) % len(FRONTS)]
    # darker than the houses round the square: they are further off
    out = {"x+": -front, "x-": front, "z-": front}[side]
    back = {"x+": -(h + 9.0 + (k % 3) * 0.3), "x-": h + 9.0 + (k % 3) * 0.3, "z-": h + 9.0 + (k % 3) * 0.3}[side]
    lift = (k % 4) * 0.02
    if side[0] == "x":
        box(b, min(back, out), max(back, out), 0.0, tall + lift, u0 + 0.05, u1 - 0.05, c)
    else:
        box(b, u0 + 0.05, u1 - 0.05, 0.0, tall + lift, out, back, c)
    mid, w = (u0 + u1) / 2.0, u1 - u0
    for j in range(storeys):
        y = ground + 0.8 + j * 11.5
        if j == 0:
            # the door and a window either side of it, shut for the night
            on_wall(b, side, out, mid, y + 4.6, 5.2, 9.2, CREAM, d=0.14)
            on_wall(b, side, out, mid, y + 4.3, 4.0, 8.4, SHUTTERS[k % len(SHUTTERS)], "parade_louvre", d=0.18)
            for sg in (-1.0, 1.0):
                on_wall(b, side, out, mid + sg * w * 0.32, y + 5.0, 4.4, 7.4, SHUTTERS[(k + 2) % len(SHUTTERS)],
                        "parade_louvre", d=0.14)
        else:
            sticker(b, side, out, mid, y + 5.0, w * 0.86, 7.6, "parade_row_" + "abc"[(k + j) % 3], d=0.1, neon=True)
            # its gallery: a slab and its lace
            ox, oz = OUT[side]
            reach = 4.4
            if side[0] == "x":
                box(b, min(out, out + ox * reach), max(out, out + ox * reach), y - 0.8, y, u0 + 1.0, u1 - 1.0, WHITE if k % 3 else IRON_HI)
            else:
                box(b, u0 + 1.0, u1 - 1.0, y - 0.8, y, min(out, out + oz * reach), max(out, out + oz * reach), WHITE if k % 3 else IRON_HI)
            edge = out + (ox if side[0] == "x" else oz) * (reach - 0.2)
            n = max(2, int(w // 12))
            for q in range(n):
                sticker(b, side, edge, u0 + 1.0 + (w - 2.0) * (q + 0.5) / n, y + 1.7, (w - 2.0) / n, 3.4,
                        "parade_lace_white" if k % 3 else "parade_lace_dark", d=0.1)
    # the cornice, the roof behind it, a chimney with its pots
    y = tall
    ox, oz = OUT[side]
    if side[0] == "x":
        box(b, out - 0.7 * abs(ox), out + 0.7 * abs(ox), y, y + 1.6, u0, u1, CREAM, collide=False)
        box(b, min(back, out - ox * 2.0), max(back, out - ox * 2.0), y, y + 4.0, u0 + 1.4, u1 - 1.4, "#3a2a68", collide=False)
        box(b, min(back, out - ox * 5.0), max(back, out - ox * 5.0), y + 4.0, y + 7.0, u0 + 5.0, u1 - 5.0, "#32245c", collide=False)
        cx, cz = out - ox * 7.0, mid + w * 0.3
    else:
        box(b, u0, u1, y, y + 1.6, out - 0.7, out + 0.7, CREAM, collide=False)
        box(b, u0 + 1.4, u1 - 1.4, y, y + 4.0, out + 2.0, back, "#3a2a68", collide=False)
        box(b, u0 + 5.0, u1 - 5.0, y + 4.0, y + 7.0, out + 5.0, back, "#32245c", collide=False)
        cx, cz = mid + w * 0.3, out + 7.0
    b.box([cx, y + 7.0, cz], [3.4, 9.0, 3.4], BRICK_DARK, collide=False)


