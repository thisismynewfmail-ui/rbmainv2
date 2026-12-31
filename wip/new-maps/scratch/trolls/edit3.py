P='/home/user/rbmainv2/.claude/worktrees/wf_d9a437f8-324-3/app/game/maps/relay/trolls.py'
s=open(P).read()
a=s.index('def _arms(b, h: Half) -> None:')
troll='''# =============================================================== the trolls
SLEEVE_X = (128.0, 260.0)


def _sleeve(x: float) -> Tuple[float, float, float]:
    """An arm at ``x``: how far out its middle is, its top and half its width."""
    f = (x - SLEEVE_X[0]) / (SLEEVE_X[1] - SLEEVE_X[0])
    return 20.0 + 52.0 * f, 62.0 + 38.0 * f, 11.0 + 4.0 * f


def _arms(b, h: Half) -> None:
    """The sleeves, hand to shoulder: every fold is a step up."""
    wool = WOOL[h.team]
    n = 22
    step = (SLEEVE_X[1] - SLEEVE_X[0]) / n
    for sz in (-1, 1):
        for k in range(n):
            x0 = SLEEVE_X[0] + k * step
            zc, _t, w = _sleeve(x0 + step / 2.0)
            top = _sleeve(x0 + step)[1]
            zc *= sz
            cuff, band = k == 0, k % 5 == 3
            c = CREAM if cuff or band else wool[k % 3]
            if cuff:
                w += 1.2
            for y0, y1, ww in ((top - 2.0, top, w - 2.6), (top - 14.0, top - 2.0, w),
                               (top - 19.0, top - 14.0, w - 4.0)):
                hbox(h, x0, x0 + step, y0, y1, zc - ww, zc + ww, c, studs=(y1 == top))


def _rope_top(x: float) -> float:
    return ROPE_Y + 6.0 * min(1.0, max(0.0, (x - 24.0) / 60.0))


def _rope(b, h: Half) -> None:
    """The rope, thick as a street: three strands with the walk between."""
    n = 28
    for k in range(n):
        x0 = 5.0 * k
        top = round(_rope_top(x0 + 5.0), 2)
        c, d = ROPE[k % 2], ROPE[(k + 1) % 2]
        hbox(h, x0, x0 + 5.0, top - 10.0, top, -6.0, 6.0, c, decal="trolls_rope")["dw"] = 1
        for sz in (-1, 1):
            up = 2.5 if k % 2 else 2.8
            hbox(h, x0, x0 + 5.0, top - 8.5, top + up, *sorted((sz * 6.0, sz * 8.2)), d,
                 decal="trolls_rope")["dw"] = 1
        hbox(h, x0, x0 + 5.0, top - 12.6, top - 10.0, -4.2, 4.2, d, decal="trolls_rope")["dw"] = 1


def _fists(b, h: Half) -> None:
    """Two fists on the rope: four fingers over it like four low steps, a
    thumb along it, a wrist going back into each cuff."""
    for x0, side in ((88.0, 1), (109.0, -1)):
        for f in range(4):
            xa = x0 + f * 4.4
            xb = xa + 4.1
            top = _rope_top(xa) + (1.7, 3.2, 3.2, 1.7)[f]
            tone = STONE[(f + (side > 0)) % 4]
            hbox(h, xa, xb, top - 6.0, top, -10.4, 10.4, tone, studs=True)
            for sz in (-1, 1):
                lo, hi = sorted((sz * 8.2, sz * (12.0 if sz == side else 11.2)))
                hbox(h, xa, xb, 45.0 + (f % 2) * 1.2, top - 1.4, lo, hi, STONE[(f + 1) % 4])
            hbox(h, xa, xb, 44.2, 48.6, -8.2, 8.2, tone)
            # the nails, on the side the fingers come round to
            zf = -side * 11.2
            hbox(h, xa + 0.8, xb - 0.8, 46.4, 50.0, *sorted((zf, zf - side * 0.3)), "#d6d2c6", collide=False)
        # the thumb, laid along the rope
        lo, hi = sorted((side * 8.2, side * 13.4))
        hbox(h, x0 - 5.6, x0 - 0.3, 57.4, 66.4, lo, hi, STONE[2], studs=True)
        # the heel of the hand and the wrist, back into the cuff
        for k in range(5):
            f = k / 4.0
            xa = x0 + 17.6 + (SLEEVE_X[0] - x0 - 17.6) * k / 5.0
            xb = x0 + 17.6 + (SLEEVE_X[0] - x0 - 17.6) * (k + 1) / 5.0
            zc = side * (13.0 + 6.0 * f)
            hbox(h, xa, xb, 46.0, 60.0 + f * 1.4, zc - 5.4, zc + 9.0 * 1.0 if side > 0 else zc + 5.4,
                 STONE[k % 4], studs=True)


def _seg(p, a, c, ra, rc) -> bool:
    """Is ``p`` inside a rounded bar from ``a`` to ``c``, ``ra`` thick at one
    end and ``rc`` at the other?"""
    d = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
    q = (p[0] - a[0], p[1] - a[1], p[2] - a[2])
    n = d[0] * d[0] + d[1] * d[1] + d[2] * d[2]
    f = min(1.0, max(0.0, (q[0] * d[0] + q[1] * d[1] + q[2] * d[2]) / n))
    r = ra + (rc - ra) * f
    return sum((q[k] - d[k] * f) ** 2 for k in range(3)) < r * r


def _ell(p, c, r) -> bool:
    x, y, z = (p[0] - c[0]) / r[0], (p[1] - c[1]) / r[1], (p[2] - c[2]) / r[2]
    return x * x + y * y + z * z < 1.0


def _skrubb(u, v, w):
    """Old Skrubb, red's: a cap down to his brows, a nose like a boulder,
    his teeth gritted.  (u toward the middle of the map, v up, w along z.)"""
    aw = abs(w)
    p, q = (u, v, w), (u, v, aw)
    # the cap, its band, and the tail of it flopped over one ear
    if v > 20 and _ell(p, (-6, 22, 0), (37, 32, 41)):
        return "band" if v < 28 and _ell(p, (-6, 22, 0), (40, 60, 44)) else "cap"
    if 19 < v < 28 and _ell((u, 0, w), (-6, 0, 0), (40, 1, 44)):
        return "band"
    if _seg(p, (-8, 48, 6), (-12, 58, 26), 17, 13) or _seg(p, (-12, 58, 26), (-8, 38, 50), 13, 8):
        return "cap"
    if _ell(p, (-7, 31, 53), (8, 8, 8)):
        return "bobble"
    if _ell(q, (35, 4, 16), (10, 8.6, 9.6)):
        return ""
    if abs(v + 26 + (aw / 20.0) ** 2 * 3.5) < 5.0 and aw < 22 and u > 20:
        return ""
    if _seg(q, (31, 10, 5), (24, 19, 34), 6.4, 5.4):
        return "brow"
    if _seg(p, (30, 8, 0), (45, -6, 0), 7.5, 12) or _seg(p, (45, -6, 0), (46, -13, 0), 12, 12.5) or \\
            _ell(q, (38, -15, 10.5), (9, 7.5, 7.5)):
        return "nose"
    if _ell(p, (57, -10, 5), (3.6, 3.6, 3.6)):
        return "wart"
    if (_ell(p, (-4, 8, 0), (33, 34, 37)) or _ell(p, (6, -22, 0), (31, 25, 39)) or
            _ell(q, (24, -10, 23), (14, 12, 14)) or _ell(p, (19, -36, 0), (18, 10, 27))):
        return "stone"
    if (_ell(q, (-4, 2, 47), (6.5, 17, 14)) or _seg(q, (-6, 12, 54), (-12, 26, 62), 6, 2.5)) and \\
            not _ell(q, (3, 2, 50), (6, 10, 8)):
        return "ear"
    return ""


def _knurr(u, v, w):
    """Mother Knurr, blue's: a spotted headscarf, a long nose turned up at
    the end, her jaw stuck out and her tongue between her teeth."""
    aw = abs(w)
    p, q = (u, v, w), (u, v, aw)
    if v > 14 + max(0.0, u) * 0.16 and _ell(p, (-6, 14, 0), (37, 37, 40)):
        spot = int(u // 9 + v // 9 + w // 9) % 3 == 0 and (int(u // 4.5) + int(v // 4.5) + int(w // 4.5)) % 2 == 0
        return "spot" if spot else "scarf"
    if _seg(q, (-14, 14, 38), (6, -30, 36), 6, 5) and v < 16:
        return "scarf"
    if _ell(q, (34, 5, 15.5), (10, 9, 9.5)):
        return ""
    if abs(v + 25 - (aw / 20.0) ** 2 * 3.0) < 4.4 and aw < 20 and u > 20:
        return "tongue" if 7 < w < 14 and v < -25 and u < 44 else ""
    if _seg(p, (26, -30, 10.5), (46, -35, 10.5), 4.0, 4.4):
        return "tongue"
    if _seg(q, (32, 14, 6), (24, 16, 32), 5.4, 5.0):
        return "brow"
    if _seg(p, (30, 6, 0), (48, -3, 0), 7.5, 9) or _seg(p, (48, -3, 0), (62, 7, 0), 9, 6.4) or \\
            _ell(q, (38, -7, 9), (7, 6, 6)):
        return "nose"
    if _ell(p, (50, 7, -3), (3.4, 3.4, 3.4)):
        return "wart"
    if (_ell(p, (-4, 6, 0), (32, 32, 35)) or _ell(p, (8, -24, 0), (30, 22, 33)) or
            _ell(q, (24, -11, 21), (13, 11, 13)) or _ell(p, (27, -36, 0), (17, 9, 19))):
        return "stone"
    if _ell(q, (-2, -4, 44), (6, 15, 14)) and not _ell(q, (4, -4, 47), (6, 9, 8)):
        return "ear"
    return ""


HEAD = (314.0, 167.0, 1.18)      # where the middle of a head is, and its size


def _head(b, h: Half) -> None:
    """A head: cut out of blocks, far out of anybody's reach."""
    red = h.team == "red"
    wool = WOOL[h.team]
    tone = {"stone": STONE, "brow": STONE_DARK, "nose": NOSE, "ear": STONE, "wart": ("#8a9a6a",),
            "cap": wool, "band": (CREAM, "#e6dcc4"), "bobble": (CREAM,), "scarf": wool, "spot": (CREAM,),
            "tongue": ("#d87a86", "#cc6c7a")}
    rng = random.Random(5)
    x0, y0, k = HEAD
    s = 3.0
    blocks = _voxels(_skrubb if red else _knurr, (-50.0, -48.0, -69.0), (39, 42, 46), s)
    tops: Dict[Tuple[float, float], float] = {}
    for u0, u1, v0, v1, w0, w1, c in blocks:
        hbox(h, x0 - u1 * k, x0 - u0 * k, y0 + v0 * k, y0 + v1 * k, w0 * k, w1 * k,
             rng.choice(tone[c]), collide=False)
    del tops
    # teeth: the upper row gritted on the lower
    for row in (0, 1):
        for i in range(-4, 5):
            if (red and row == 0 and i == 2) or (not red and row == 0 and i in (-1, 3)):
                continue                                  # the ones they lost
            w = i * 4.3
            bow = (abs(w) / 20.0) ** 2 * (-3.5 if red else 3.0)
            v = (-26.0 if red else -25.0) + bow + (2.2 if row == 0 else -2.6)
            tall = 4.6 + (i * i % 3) * 0.5
            hbox(h, x0 - (34.0 - abs(i) * 0.9) * k, x0 - (27.0 - abs(i) * 0.9) * k, y0 + (v - tall / 2.0) * k,
                 y0 + (v + tall / 2.0) * k, (w - 1.95) * k, (w + 1.95) * k,
                 ("#e8dfc4", "#ded4b6")[(i + row) % 2], collide=False)
    # a tusk each, up from the lower jaw
    for sz in ((-1, 1) if red else (-1,)):
        for j, wd in enumerate((4.6, 3.8, 2.6)):
            hbox(h, x0 - 36.5 * k, x0 - (36.5 - wd) * k, y0 + (-30.0 + j * 4.0) * k, y0 + (-26.0 + j * 4.0) * k,
                 (sz * 17.5 - wd / 2.0) * k, (sz * 17.5 + wd / 2.0) * k, "#f2ead2", collide=False)
    # the neck, and the sweater's ribbed collar round it
    hbox(h, 284.0, 316.0, 100.0, 126.0, -26.0, 26.0, STONE[1])
    for k2 in range(12):
        z0 = -36.0 + k2 * 6.0
        hbox(h, 278.0, 284.0, 100.0, 109.0 + (k2 % 2) * 0.7, z0, z0 + 6.0, (wool[0], CREAM)[k2 % 2])
    for sz in (-1, 1):
        for k2 in range(5):
            xa = 284.0 + k2 * 6.4
            hbox(h, xa, xa + 6.4, 100.0, 109.0 + (k2 % 2) * 0.7, *sorted((sz * 26.0, sz * 36.0)),
                 (CREAM, wool[0])[k2 % 2])


def _beard(b, h: Half) -> None:
    """What hangs from the chin over the chest: Skrubb's beard, mossy and
    long, or Knurr's two plaits with a bow at the end of each.  (The falls
    come down through them: see the rigs.)"""
    rng = random.Random(0xBEA)
    if h.team == "red":
        greys = ("#8f9a8c", "#7f8c80", "#9aa694", "#76857a")
        for k in range(13):
            z = -36.0 + k * 6.0
            mid = 1.0 - abs(z) / 44.0
            low = 60.0 + (1.0 - mid) * 26.0 + rng.uniform(-3.0, 5.0)
            front = 252.0 + (1.0 - mid) * 6.0 + (k % 2) * 1.6
            if k in (4, 8):
                continue                        # the falls run here
            c = greys[k % 4]
            hbox(h, front + 6.0, front + 18.0, 113.0, 124.0 + mid * 4.0, z - 2.9, z + 2.9, c, collide=False)
            hbox(h, front, front + 6.0, low + 14.0, 121.0, z - 2.9, z + 2.9, c, collide=False)
            hbox(h, front + 0.6, front + 5.0, low, low + 14.0, z - 2.0, z + 2.0, greys[(k + 1) % 4], collide=False)
            if k % 3 == 1:
                hbox(h, front - 0.4, front + 6.4, 121.0, 121.7, z - 3.2, z + 3.2, MOSS, collide=False)
        for sz in (-1, 1):                      # the moustache, swept out to the ears
            for j in range(4):
                hbox(h, 262.0 + j * 1.4, 270.0 + j * 1.4, 139.0 - j * 1.0, 145.0 + j * 1.2,
                     *sorted((sz * (4.0 + j * 7.0), sz * (11.0 + j * 7.0))), greys[(j + 1) % 4], collide=False)
        return
    straw = ("#d8b04a", "#c89c3a", "#e4c060")
    for sz in (-1, 1):
        zc = sz * 34.0
        hbox(h, 262.0, 276.0, 118.0, 134.0, zc - 5.0, zc + 5.0, straw[1], collide=False)
        for j in range(8):
            y = 118.0 - j * 7.0
            off = 1.6 if j % 2 else -1.6
            wide = 6.4 - j * 0.24
            hbox(h, 253.0, 262.0, y - 7.0, y, zc + off - wide, zc + off + wide, straw[j % 3], collide=False)
        hbox(h, 252.0, 262.6, 58.0, 62.0, zc - 5.4, zc + 5.4, BLUE_BOW, collide=False)
        for sy in (-1, 1):
            hbox(h, 251.4, 254.4, 60.0 + sy * 1.2 - 2.6, 60.0 + sy * 1.2 + 2.6,
                 *sorted((zc + sy * 5.4, zc + sy * 12.0)), BLUE_BOW, collide=False)
        hbox(h, 254.0, 261.0, 50.0, 58.0, zc - 3.6, zc + 3.6, straw[2], collide=False)


def _yoke(b, h: Half, L: Land) -> None:
    """The knitting: rows of roses, stars and zigzags across the chest,
    each on a riser of the sweater's front."""
    rows = ((48.0, 8.0, "trolls_rose", 2), (62.0, 8.0, "trolls_star", 2), (72.6, 6.8, "trolls_zigzag", 2),
            (80.6, 6.8, "trolls_rose", 2), (88.6, 6.8, "trolls_heart", 2))
    for y, tall, art, wide in rows:
        mid = y + tall / 2.0
        run, at = [], None
        for j in range(NZ + 1):
            z = ZMIN + (j + 0.5) * CELL
            face = None
            if j < NZ and abs(z) < 76:
                for i in range(int(240 / CELL), NX):
                    if L.h[i][j] >= mid and L.side[i][j] == "wool" and L.h[i][j] > 44:
                        face = i * CELL
                        break
            if face != at or (run and len(run) == wide):
                if run and at is not None:
                    za, zb = ZMIN + run[0] * CELL, ZMIN + (run[-1] + 1) * CELL
                    if abs((za + zb) / 2.0) < 5.0 and y < 56:
                        run = []                          # the hole where a button was
                    else:
                        panel(b, h.x(at), mid, (za + zb) / 2.0, zb - za, tall, h.inward,
                              WOOL[h.team][0], decal=art, d=0.24)
                run, at = [], face
            if face is not None:
                run.append(j)


def _boots(b, h: Half) -> None:
    """The soles, turned up at the fjord: a tread, hobnails, a heel."""
    for sz in (-1, 1):
        z0, z1 = sorted((sz * 40.0, sz * 68.0))
        zc = (z0 + z1) / 2.0
        hbox(h, 96.0, 100.0, 6.0, 30.0, z0 + 2.0, z1 - 2.0, "#3a2a20")
        hbox(h, 96.0, 100.0, 30.0, 36.0, z0 + 6.0, z1 - 6.0, "#3a2a20")
        hbox(h, 93.0, 96.0, 4.0, 13.0, z0 + 3.0, z1 - 3.0, "#2c201a")
        panel(b, h.x(96.0), 25.0, zc, 20.0, 20.0, h.inward, "#3a2a20", decal="trolls_sole", d=0.3)
        for j in range(4):                                   # laces across the instep
            x = 111.0 + j * 3.6
            y = L_BOOT[j]
            hbox(h, x, x + 1.2, y, y + 0.5, z0 + 7.0, z1 - 7.0, CREAM, collide=False)


L_BOOT = (32.0, 26.0, 20.0, 20.0)


def _voxels(fn, lo, n, s):
    """Cut a shape into boxes: every cell of a grid that ``fn`` says is
    inside, glued to its neighbours of the same stuff."""
    g = {}
    for i in range(n[0]):
        for j in range(n[1]):
            for k in range(n[2]):
                c = fn(lo[0] + (i + 0.5) * s, lo[1] + (j + 0.5) * s, lo[2] + (k + 0.5) * s)
                if c:
                    g[(i, j, k)] = c
    left, out = dict(g), []
    for key in sorted(g):
        if key not in left:
            continue
        c, (i, j, k) = left[key], key
        k1 = k + 1
        while left.get((i, j, k1)) == c:
            k1 += 1
        i1 = i + 1
        while all(left.get((i1, j, m)) == c for m in range(k, k1)):
            i1 += 1
        j1 = j + 1
        while all(left.get((a, j1, m)) == c for a in range(i, i1) for m in range(k, k1)):
            j1 += 1
        for a in range(i, i1):
            for q in range(j, j1):
                for m in range(k, k1):
                    del left[(a, q, m)]
        out.append((lo[0] + i * s, lo[0] + i1 * s, lo[1] + j * s, lo[1] + j1 * s, lo[2] + k * s, lo[2] + k1 * s, c))
    return out
'''
s=s[:a]+troll
# helpers: panel
s=s.replace('''def hbox(h: Half, x0,''','''TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


def panel(b, x, y, z, w, hgt, facing, colour, decal="", d=0.12, **kw):
    """A flat board whose face looks along ``facing``; ``x, z`` is the plane
    of its back."""
    ox, oz = OUT[facing]
    kw.setdefault("collide", False)
    return b.box([x + ox * d / 2.0, y, z + oz * d / 2.0], [w, hgt, d], colour,
                 r=[0.0, TURN[facing], 0.0], decal=decal, **kw)


def hbox(h: Half, x0,''',1)
s=s.replace('''ROPE = ("#d2ae6c", "#c6a05e")
''','''ROPE = ("#d8b474", "#c8a262")
BLUE_BOW = "#f2ead8"
ROPE_Y = 56.0
''')
s=s.replace('''        _arms(b, h)
        _rope(b, h)
        _head(b, h)
''','''        _arms(b, h)
        _rope(b, h)
        _fists(b, h)
        _head(b, h)
        _beard(b, h)
        _yoke(b, h, land)
        _boots(b, h)
        for sz in (-1, 1):
            h.sphere(313.0 - 33.5 * 1.18, 167.0 + 4.0 * 1.18, sz * 15.8 * 1.18, 17.0, 17.0, 17.0, "#efe8d6", collide=False)
            h.sphere(313.0 - 40.0 * 1.18, 167.0 + 3.0 * 1.18, sz * 15.0 * 1.18, 7.0, 7.0, 7.0, "#2a2430", collide=False)
''')
open(P,'w').write(s)
