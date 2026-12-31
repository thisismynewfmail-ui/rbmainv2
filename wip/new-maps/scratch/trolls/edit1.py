import re
P='/home/user/rbmainv2/.claude/worktrees/wf_d9a437f8-324-3/app/game/maps/relay/trolls.py'
s=open(P).read()
a=s.index('# ================================================================ the land')
b=s.index('# ================================================================== helpers')
land='''# ================================================================ the land
CELL = 4.0
NX, NZ = 79, 116
ZMIN = -232.0

# The lie of the land before anything is built on it: heights at a few
# places, x from the middle outward and z from south to north; the rest is
# filled in between.  (The middle is left out: the valley between the legs
# is drawn by itself.)
SKETCH_X = (0, 32, 64, 84, 100, 128, 160, 192, 224, 256, 288, 320)
SKETCH = (
    (-232, (104, 98, 88, 84, 84, 88, 92, 98, 104, 112, 120, 128)),
    (-204, (66, 58, 52, 52, 56, 60, 66, 74, 86, 98, 110, 120)),
    (-186, (0, 0, 0, 14, 18, 22, 28, 40, 58, 78, 96, 112)),
    (-160, (0, 0, 0, 2, 10, 14, 16, 18, 26, 48, 82, 100)),
    (-136, (0, 0, 0, 2, 14, 16, 16, 20, 26, 42, 74, 96)),
    (-112, (0, 0, 0, 2, 16, 16, 16, 20, 24, 36, 66, 92)),
    (-88, (0, 0, 0, 2, 14, 16, 16, 18, 24, 30, 62, 90)),
    (-68, (0, 0, 0, 2, 6, 10, 14, 16, 24, 28, 60, 88)),
    (68, (0, 0, 0, 3, 5, 9, 14, 16, 24, 28, 60, 88)),
    (88, (0, 0, 0, 4, 5, 11, 15, 19, 24, 32, 64, 92)),
    (112, (0, 0, 0, 4, 5, 12, 16, 20, 25, 44, 78, 98)),
    (136, (0, 0, 0, 4, 6, 12, 17, 21, 30, 58, 88, 106)),
    (160, (0, 0, 0, 4, 8, 15, 22, 30, 48, 74, 98, 114)),
    (184, (0, 0, 0, 6, 16, 34, 46, 56, 70, 90, 108, 120)),
    (208, (0, 0, 6, 34, 48, 60, 70, 80, 92, 104, 116, 126)),
    (232, (0, 0, 30, 56, 68, 78, 86, 94, 104, 114, 122, 130)),
)


def _noise(x: float, z: float, seed: int = 0) -> float:
    """Smooth value noise, -1..1, the same every time."""
    def corner(i, j):
        n = (i * 374761393 + j * 668265263 + seed * 974634777) & 0xFFFFFFFF
        n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((n ^ (n >> 16)) & 0xFFFF) / 32767.5 - 1.0
    i, j = math.floor(x), math.floor(z)
    u, v = x - i, z - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    a = corner(i, j) + (corner(i + 1, j) - corner(i, j)) * u
    b = corner(i, j + 1) + (corner(i + 1, j + 1) - corner(i, j + 1)) * u
    return a + (b - a) * v


def _sketch(x: float, z: float) -> float:
    k = 0
    while k < len(SKETCH) - 2 and SKETCH[k + 1][0] < z:
        k += 1
    m = 0
    while m < len(SKETCH_X) - 2 and SKETCH_X[m + 1] < x:
        m += 1
    (za, ra), (zb, rb) = SKETCH[k], SKETCH[k + 1]
    fz = min(1.0, max(0.0, (z - za) / float(zb - za)))
    xa, xb = SKETCH_X[m], SKETCH_X[m + 1]
    fx = min(1.0, max(0.0, (x - xa) / float(xb - xa)))
    a = ra[m] + (ra[m + 1] - ra[m]) * fx
    b = rb[m] + (rb[m + 1] - rb[m]) * fx
    return a + (b - a) * fz


class Land:
    """The ground of one half, as heights on a grid of four-unit cells."""

    def __init__(self):
        self.h = [[0.0] * NZ for _ in range(NX)]
        self.top = [["turf"] * NZ for _ in range(NX)]
        self.side = [["earth"] * NZ for _ in range(NX)]
        self.gaps: List[List[Tuple]] = [[()] * NZ for _ in range(NX)]

    @staticmethod
    def span(x0, x1, z0, z1):
        z0, z1 = min(z0, z1), max(z0, z1)
        i0, i1 = max(0, int(round(x0 / CELL))), min(NX, int(round(x1 / CELL)))
        j0, j1 = max(0, int(round((z0 - ZMIN) / CELL))), min(NZ, int(round((z1 - ZMIN) / CELL)))
        return i0, i1, j0, j1

    def cells(self, x0, x1, z0, z1):
        i0, i1, j0, j1 = self.span(x0, x1, z0, z1)
        for i in range(i0, i1):
            for j in range(j0, j1):
                yield i, j, (i + 0.5) * CELL, ZMIN + (j + 0.5) * CELL

    def put(self, i, j, h=None, top=None, side=None):
        if h is not None:
            self.h[i][j] = float(h)
        if top is not None:
            self.top[i][j] = top
        if side is not None:
            self.side[i][j] = side

    def paint(self, x0, x1, z0, z1, h=None, top=None, side=None):
        for i, j, _x, _z in self.cells(x0, x1, z0, z1):
            self.put(i, j, h, top, side)

    def gap(self, x0, x1, z0, z1, y0, y1):
        """An opening right through the ground: a cave, an arch."""
        for i, j, _x, _z in self.cells(x0, x1, z0, z1):
            self.gaps[i][j] = tuple(sorted(self.gaps[i][j] + ((float(y0), float(y1)),)))

    def road(self, points, width, top="path", side=None):
        """A way ``width`` wide from point to point, each (x, z, height),
        climbing in steps of two."""
        for (xa, za, ya), (xb, zb, yb) in zip(points, points[1:]):
            r = width / 2.0
            dx, dz = xb - xa, zb - za
            n = dx * dx + dz * dz
            for i, j, x, z in self.cells(min(xa, xb) - r, max(xa, xb) + r, min(za, zb) - r, max(za, zb) + r):
                f = min(1.0, max(0.0, ((x - xa) * dx + (z - za) * dz) / n))
                if max(abs(x - xa - dx * f), abs(z - za - dz * f)) <= r:
                    self.put(i, j, 2.0 * round((ya + (yb - ya) * f) / 2.0), top, side)

    def at(self, x, z):
        i = min(NX - 1, max(0, int(abs(x) / CELL)))
        j = min(NZ - 1, max(0, int((z - ZMIN) / CELL)))
        return self.h[i][j]

    def rects(self):
        """The cells glued into rectangles of one height and one look."""
        done = [[False] * NZ for _ in range(NX)]
        keys = [[(self.h[i][j], self.top[i][j], self.side[i][j], self.gaps[i][j]) for j in range(NZ)]
                for i in range(NX)]
        for i in range(NX):
            for j in range(NZ):
                if done[i][j] or self.h[i][j] <= 0:
                    continue
                k = keys[i][j]
                # along z then x, or along x then z: whichever takes more
                a, b = i + 1, j + 1
                while b < NZ and not done[i][b] and keys[i][b] == k:
                    b += 1
                while a < NX and all(not done[a][m] and keys[a][m] == k for m in range(j, b)):
                    a += 1
                c, d = i + 1, j + 1
                while c < NX and not done[c][j] and keys[c][j] == k:
                    c += 1
                while d < NZ and all(not done[n][d] and keys[n][d] == k for n in range(i, c)):
                    d += 1
                if (c - i) * (d - j) > (a - i) * (b - j):
                    a, b = c, d
                for n in range(i, a):
                    for m in range(j, b):
                        done[n][m] = True
                yield (i * CELL, a * CELL, ZMIN + j * CELL, ZMIN + b * CELL) + k


def _survey() -> Land:
    """Draw the land: the sketch, then everything built into it."""
    L = Land()
    for i in range(NX):
        for j in range(NZ):
            x, z = (i + 0.5) * CELL, ZMIN + (j + 0.5) * CELL
            v = _sketch(x, z)
            if v < 1.0:
                continue
            if v > 32.0:
                # the mountain: blocks twice the size, in tall risers
                x, z = (i // 2) * 8.0 + 4.0, ZMIN + (j // 2) * 8.0 + 4.0
                v = _sketch(x, z)
                v += _noise(x / 30.0, z / 30.0, 1) * min(16.0, (v - 26.0) * 0.6)
                h = 8.0 * round(v / 8.0)
                look = "rock" if _noise(x / 18.0, z / 18.0, 4) > -0.15 else "turf"
                L.put(i, j, max(24.0, h), "snow" if h > 104 else look, "rock")
            else:
                v += _noise(x / 34.0, z / 34.0, 1) * min(2.2, v * 0.15)
                L.put(i, j, max(2.0, 4.0 * round(v / 4.0)))
    _harbour(L)
    _farmland(L)
    _southland(L)
    _valley(L)
    _islet(L)
    _legs(L)
    _torso(L)
    return L


def _valley(L: Land) -> None:
    """Between the legs: the landing, the church road up to the lap."""
    for x0, x1, h in ((64, 84, 0), (84, 88, 2), (88, 104, 4), (104, 120, 6), (120, 136, 8),
                      (136, 152, 10), (152, 164, 12), (164, 248, 14)):
        L.paint(x0, x1, -68, 68, h=h, top="turf")
        L.paint(x0, x1, -8, 8, top="path")
    for sz in (-1, 1):
        # banks under the legs
        L.paint(108, 160, sz * 32, sz * 40, top="rock")


def _islet(L: Land) -> None:
    for i, j, x, z in L.cells(0, 72, -76, 76):
        d = (x / 66.0) ** 4 + (abs(z) / 64.0) ** 4 + _noise(x / 11.0, z / 11.0, 7) * 0.14
        h = 6 if d < 0.62 else (4 if d < 0.86 else (2 if d < 1.12 else 0))
        if abs(z) < 12 and x < 68:
            h = 6
        L.put(i, j, h, "turf" if h > 2 else "shingle", "rock")


def _harbour(L: Land) -> None:
    """North along the water: the quay, and the way up behind it."""
    L.paint(84, 104, 68, 176, h=4, top="plank", side="pile")
    L.paint(84, 88, 68, 76, h=2, top="shingle", side="rock")


def _farmland(L: Land) -> None:
    """The farm's terraces and its yard, and the road up through them."""
    L.paint(176, 216, 88, 144, h=20)
    L.paint(148, 176, 84, 148, h=16)
    L.paint(124, 148, 84, 148, h=12)
    L.paint(108, 124, 76, 148, h=8)
    L.road(((100, 152, 4), (124, 152, 10), (124, 164, 12), (164, 160, 18), (184, 148, 20)), 8)
    L.road(((196, 116, 20), (196, 88, 20), (188, 72, 14)), 8)
    L.road(((196, 92, 20), (232, 84, 28)), 8)


def _southland(L: Land) -> None:
    """The beach, the rune meadow over the boat cave, the river's gorge."""
    L.paint(84, 96, -184, -68, h=2, top="sand")
    L.paint(100, 164, -140, -76, h=16)
    L.paint(96, 100, -140, -84, h=12, side="rock")
    L.road(((92, -72, 2), (112, -76, 12), (128, -84, 16)), 8)
    # the river: down from the pool under the falls to the sea
    for x0, x1, z0, z1, h in ((212, 236, -172, -148, 18), (188, 212, -166, -154, 16), (164, 188, -168, -156, 12),
                              (140, 164, -168, -156, 8), (112, 140, -168, -156, 6), (96, 112, -170, -154, 2),
                              (84, 96, -172, -152, 0)):
        L.paint(x0, x1, z0, z1, h=h, top="bed", side="rock")


def _legs(L: Land) -> None:
    """The troll's legs: boots dug in at the shore, knees up, an arch under
    each knee for the road to go through."""
    for sz in (-1, 1):
        for i in range(int(100 / CELL), int(248 / CELL)):
            x = i * CELL
            if x < 108:
                h, look = 34, "leather"
            elif x < 112:
                h, look = 32, "leather"
            elif x < 116:
                h, look = 26, "leather"
            elif x < 124:
                h, look = 20, "leather"
            elif x < 140:
                h, look = 18 + 2 * int((x - 124) // 4), "sock"
            elif x < 184:
                h, look = 26 + 2 * int((x - 140) // 4), "cloth"
            elif x < 200:
                h, look = 48, "cloth"
            else:
                h, look = 48 - 2 * int((x - 196) // 4), "cloth"
            for a, c, dy in ((40, 44, -6), (44, 64, 0), (64, 68, -6)):
                L.paint(x, x + CELL, sz * a, sz * c, h=h + dy, top=look, side=look)
        za, zb = sz * 40, sz * 68
        L.gap(156, 164, za, zb, 12, 22)
        L.gap(164, 172, za, zb, 14, 28)
        L.gap(172, 200, za, zb, 14, 34)
        L.gap(200, 208, za, zb, 14, 28)
        L.gap(208, 212, za, zb, 14, 22)


CHEST = (60, 72, 80, 88, 96, 100)     # the sweater's front, a step back every four


def _torso(L: Land) -> None:
    """The belt to walk along, the chest leaning back over it, the
    shoulders the villages stand on, the belly's cave."""
    for i, j, x, z in L.cells(232, NX * CELL, -100, 100):
        az = abs(z)
        if az < 68 and x < 244:
            h = 42 if az < 48 else 42 - 2 * (int((az - 48) // 4) + 1)
            L.put(i, j, h, "belt", "belt")
            continue
        back = 0 if az < 44 else (4 if az < 60 else (8 if az < 72 else (12 if az < 84 else 20)))
        d = x - 244 - back
        if d < 0:
            continue
        h = CHEST[min(5, int(d // 4))]
        if az > 96:
            h = min(h, 88)
        elif az > 92:
            h = min(h, 96)
        ground = L.h[i][j]
        if ground >= h:
            continue
        L.put(i, j, h, "moss" if h >= 96 else "wool", "wool")
        if az > 76 and ground < 40:
            L.gaps[i][j] = ((ground, 66.0),)
    L.gap(248, 296, -36, 36, 14, 52)
    L.gap(232, 248, -4, 4, 14, 26)
    L.gap(244, 248, -4, 4, 42, 52)


'''
s=s[:a]+land+s[b:]
# looks
a=s.index('LOOK = {'); b=s.index('def _raise(')
s=s[:a]+'''LOOK = {
    "path": PATH, "sand": SAND, "shingle": "#aeb4b8", "rock": SCREE, "snow": "#f2f6fb", "moss": MOSS,
    "cloth": CLOTH[0], "leather": LEATHER[0], "sock": SOCK[0], "belt": "#4a3222", "plank": PLANK,
    "bed": "#56707a",
}
SIDE = {
    "earth": EARTH, "rock": ROCK, "cloth": CLOTH, "leather": LEATHER, "sock": SOCK,
    "belt": ("#4a3222", "#523828"), "pile": ("#7a6a58", "#726250"),
}


'''+s[b:]
a=s.index('        wool = WOOL[h.team]\n        body ='); b=s.index('        solid = [(0.0, top)]')
s=s[:a]+'''        body = WOOL[h.team] if side == "wool" else SIDE[side]
        tone = body[rng.randrange(len(body))]
        if look == "turf":
            lid = TURFS[int(top // 2) % len(TURFS)]
        else:
            lid = WOOL[h.team][0] if look == "wool" else LOOK[look]
'''+s[b:]
s=s.replace('TURF = "#44b04e"\nTURF2 = "#58bf52"\nTURF3 = "#349a4a"\n','TURFS = ("#44b04e", "#50ba50", "#3ba54c", "#5cc054", "#349a4a")\n')
s=s.replace('''        hbox(h, 300.0 - u1, 300.0 - u0,''','''        hbox(h, 312.0 - u1, 312.0 - u0,''')
open(P,'w').write(s)
