# ================================================================ helpers
TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


class Kept:
    """What the map collects while it is built, for its rigs: strings of
    bulbs, lamps, flames, beads, lanterns."""

    def __init__(self) -> None:
        self.runs: List[Tuple[List[List[float]], str, float, float]] = []
        self.lamps: List[List[float]] = []
        self.flames: List[List[float]] = []
        self.beads: List[List[float]] = []
        self.lanterns: List[List[float]] = []


KEEP = Kept()


def box(b, x0, x1, y0, y1, z0, z1, c, **kw):
    """A box by its faces."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0],
                 [abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)], c, **kw)


def stairs(b, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float, c: str,
           fill: Optional[float] = None, rise: float = 1.3, **kw) -> None:
    """A flight with easy risers, solid under its treads."""
    flight(b, axis, near, far, lo, hi, y0, y1, c, fill=fill, rise=rise, **kw)


def on_wall(b, side: str, at: float, u: float, y: float, w: float, h: float, colour: str,
            decal: str = "", d: float = 0.12, base: float = 0.0, **kw):
    """Something flat on a wall that looks out along ``side`` with its face
    at ``at``: centred ``u`` along it and ``y`` up, ``d`` thick, standing
    ``base`` proud of the face already."""
    ox, oz = OUT[side]
    kw.setdefault("collide", False)
    off = base + d / 2.0
    if side[0] == "z":
        p = [u, y, at + oz * off]
    else:
        p = [at + ox * off, y, u]
    return b.box(p, [w, h, d], colour, r=[0.0, TURN[side], 0.0], decal=decal, **kw)


def sticker(b, side: str, at: float, u: float, y: float, w: float, h: float, decal: str,
            d: float = 0.06, neon: bool = False):
    """A cut-out on a plane: only the painted picture shows, the rest clear."""
    return on_wall(b, side, at, u, y, w, h, "#ffffff", decal, d=d, alpha=-1.0,
                   material="neon" if neon else "")


def flat(b, x: float, y: float, z: float, w: float, d: float, decal: str, neon: bool = False,
         yaw: float = 0.0):
    """A picture lying on the ground (light on wet stone, a puddle, litter)."""
    return b.box([x, y + 0.09, z], [w, d, 0.04], "#ffffff", r=[-math.pi / 2.0, yaw, 0.0],
                 decal=decal, collide=False, alpha=-1.0, material="neon" if neon else "")


def glow(b, x: float, y: float, z: float, size: float, colour: str = "gold", deep: float = 0.0):
    return flat(b, x, y, z, size, deep or size, "parade_glow_" + colour, neon=True)


def rail(b, axis: str, at: float, lo: float, hi: float, y: float, style: str = "dark",
         gaps: Sequence[Tuple[float, float]] = (), h: float = 3.2, colour: str = "",
         pitch: float = 7.0, both: bool = True) -> None:
    """A gallery's railing: iron posts and rails (solid) with cast-iron lace
    between them (a cut-out, seen from both sides), open at ``gaps``."""
    ink = colour or {"dark": IRON_HI, "white": WHITE, "gold": GOLD}[style]
    runs = []
    cursor = lo
    for a, c in sorted(gaps):
        if a > cursor + 0.05:
            runs.append((cursor, min(a, hi)))
        cursor = max(cursor, c)
    if hi > cursor + 0.05:
        runs.append((cursor, hi))
    for a, c in runs:
        mid, span = (a + c) / 2.0, c - a
        if axis == "x":
            b.box([mid, y + h - 0.2, at], [span, 0.4, 0.5], ink)
            b.box([mid, y + 0.35, at], [span, 0.3, 0.3], ink)
        else:
            b.box([at, y + h - 0.2, mid], [0.5, 0.4, span], ink)
            b.box([at, y + 0.35, mid], [0.3, 0.3, span], ink)
        n = max(1, int(round(span / pitch)))
        step = span / n
        for k in range(n):
            u = a + step * (k + 0.5)
            hh = h - 0.9
            for side in (("z-", "z+") if axis == "x" else ("x-", "x+")):
                if not both and side[1] == "+":
                    continue
                sticker(b, side, at, u, y + 0.5 + hh / 2.0, step - 0.1, hh, "parade_lace_" + style, d=0.04)


def bulbs(b, pts: Sequence[Sequence[float]], pal: str = "party", every: float = 2.4,
          size: float = 0.55) -> None:
    """A string of bulbs along a line of points (the parade_bulbs rig chases
    them)."""
    KEEP.runs.append(([list(p) for p in pts], pal, every, size))


def bulb_rect(b, area: Rect, y: float, pal: str = "party", every: float = 2.4, size: float = 0.55,
              out: float = 0.2) -> None:
    x0, x1, z0, z1 = area[0] - out, area[1] + out, area[2] - out, area[3] + out
    bulbs(b, [[x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1], [x0, y, z0]], pal, every, size)


def lamp(b, x: float, z: float, y: float = 0.0, h: float = 11.0, colour: str = "gold",
         pool: float = 22.0) -> None:
    """A gas lamp: a fluted iron post, a four-sided lantern under its cap, and
    the light it throws on the stones."""
    b.box([x, y + 0.7, z], [1.8, 1.4, 1.8], IRON, collide=True)
    b.cyl([x, y + 1.4 + (h - 1.4) / 2.0, z], [0.8, h - 1.4, 0.8], IRON, material="metal")
    b.box([x, y + h - 1.0, z], [3.0, 0.3, 0.3], IRON_HI, collide=False)
    lit = {"gold": "#ffdf9a", "pink": "#ff9ad0", "violet": "#c8a0ff", "green": "#a0ffc0",
           "cyan": "#a0f0ff", "amber": "#ffb870"}[colour]
    b.box([x, y + h + 1.0, z], [1.7, 2.0, 1.7], lit, material="neon")
    b.box([x, y + h + 2.25, z], [2.4, 0.5, 2.4], IRON)
    b.box([x, y + h + 2.8, z], [1.0, 0.6, 1.0], IRON)
    if pool > 0:
        glow(b, x, y, z, pool, colour)
    KEEP.lamps.append([x, y + h + 1.0, z])


def hung_lantern(b, x: float, z: float, ceiling: float, colour: str = "#ffdf9a", drop: float = 1.4) -> None:
    """A lantern on its chain under a gallery's ceiling."""
    b.box([x, ceiling - drop / 2.0, z], [0.16, drop, 0.16], IRON, collide=False)
    b.box([x, ceiling - drop - 0.75, z], [1.0, 1.5, 1.0], colour, material="neon", collide=False)
    b.box([x, ceiling - drop - 1.62, z], [1.3, 0.24, 1.3], IRON, collide=False)


def basket(b, x: float, z: float, ceiling: float, flower: str = PINK) -> None:
    """A hanging basket: ferns, and whatever is in flower."""
    b.box([x, ceiling - 0.7, z], [0.14, 1.4, 0.14], IRON, collide=False)
    b.sphere([x, ceiling - 2.2, z], [2.8, 2.0, 2.8], LEAF_HI, collide=False)
    b.sphere([x + 0.5, ceiling - 1.7, z - 0.4], [1.3, 1.0, 1.3], flower, collide=False)


def sign(b, side: str, at: float, u: float, y: float, w: float, h: float, text: str, bg: str, fg: str,
         neon: bool = False, base: float = 0.0, d: float = 0.5) -> None:
    """A painted board on a wall."""
    on_wall(b, side, at, u, y, w, h, bg, sign_decal(text, bg, fg, w / h), d=d, base=base, collide=True,
            material="neon" if neon else "")


def awning(b, side: str, at: float, u: float, y: float, w: float, c1: str, c2: str, reach: float = 4.0,
           pitch: float = 2.0) -> None:
    """A striped awning over a shop's door: out of reach, in two steps down."""
    n = max(2, int(round(w / pitch)))
    step = w / n
    ox, oz = OUT[side]
    for k in range(n):
        uu = u - w / 2.0 + step * (k + 0.5)
        c = c1 if k % 2 else c2
        for j in range(2):
            o0, o1 = reach * j / 2.0, reach * (j + 1) / 2.0
            yy = y - j * 0.8
            if side[0] == "z":
                box(b, uu - step / 2.0, uu + step / 2.0, yy - 0.4, yy, at + oz * o0, at + oz * o1, c, collide=False)
            else:
                box(b, at + ox * o0, at + ox * o1, yy - 0.4, yy, uu - step / 2.0, uu + step / 2.0, c, collide=False)
        # the valance
        o = reach
        if side[0] == "z":
            box(b, uu - step / 2.0, uu + step / 2.0, y - 2.3, y - 1.2, at + oz * o, at + oz * (o + 0.16), c, collide=False)
        else:
            box(b, at + ox * o, at + ox * (o + 0.16), y - 2.3, y - 1.2, uu - step / 2.0, uu + step / 2.0, c, collide=False)


class Loc:
    """A float's own coordinates: ``u`` along it (forward is +u), ``v`` across
    it (to its left), ``y`` up from the street; ``turn`` quarter turns put
    the front to +x (0), +z (1), -x (2) or -z (3)."""

    AXES = {0: ((1, 0), (0, 1)), 1: ((0, 1), (-1, 0)), 2: ((-1, 0), (0, -1)), 3: ((0, -1), (1, 0))}

    def __init__(self, b, cx: float, cz: float, turn: int, y: float = 0.0):
        self.b, self.cx, self.cz, self.y0 = b, cx, cz, y
        self.uu, self.vv = self.AXES[turn]
        self.turn = turn
        # the yaw that looks along +u, for rigs
        self.yaw = math.atan2(self.uu[0], self.uu[1])

    def xz(self, u: float, v: float) -> Tuple[float, float]:
        return (self.cx + self.uu[0] * u + self.vv[0] * v, self.cz + self.uu[1] * u + self.vv[1] * v)

    def p(self, u: float, y: float, v: float) -> List[float]:
        x, z = self.xz(u, v)
        return [x, self.y0 + y, z]

    def r(self, u0: float, u1: float, v0: float, v1: float) -> Rect:
        ax, az = self.xz(u0, v0)
        bx, bz = self.xz(u1, v1)
        return rect(ax, bx, az, bz)

    def side(self, s: str) -> str:
        """"u+", "u-", "v+", "v-" as a world side."""
        d = self.uu if s[0] == "u" else self.vv
        k = 1 if s[1] == "+" else -1
        dx, dz = d[0] * k, d[1] * k
        return ("x+" if dx > 0 else "x-") if dx else ("z+" if dz > 0 else "z-")

    def box(self, u0, u1, y0, y1, v0, v1, c, **kw):
        x0, x1, z0, z1 = self.r(u0, u1, v0, v1)
        return box(self.b, x0, x1, self.y0 + y0, self.y0 + y1, z0, z1, c, **kw)

    def slab(self, u0, u1, v0, v1, top, thick, c, **kw):
        return slab(self.b, self.r(u0, u1, v0, v1), self.y0 + top, thick, c, **kw)

    def cyl(self, u, y, v, d, h, c, **kw):
        x, z = self.xz(u, v)
        return self.b.cyl([x, self.y0 + y, z], [d, h, d], c, **kw)

    def wheel(self, u, y, v, d, w, c, **kw):
        """A disc whose axle runs across the float."""
        x, z = self.xz(u, v)
        r = [math.pi / 2.0, 0.0, 0.0] if self.vv[1] else [0.0, 0.0, math.pi / 2.0]
        kw.setdefault("collide", False)
        return self.b.cyl([x, self.y0 + y, z], [d, w, d], c, r=r, **kw)

    def ball(self, u, y, v, su, sy, sv, c, **kw):
        x, z = self.xz(u, v)
        sx, sz = (su, sv) if self.uu[0] else (sv, su)
        kw.setdefault("collide", False)
        return self.b.sphere([x, self.y0 + y, z], [sx, sy, sz], c, **kw)

    def shape(self, t, u, y, v, su, sy, sv, c, **kw):
        x, z = self.xz(u, v)
        sx, sz = (su, sv) if self.uu[0] else (sv, su)
        kw.setdefault("collide", False)
        return self.b.add(t, [x, self.y0 + y, z], [sx, sy, sz], c, **kw)

    def tilt(self, u, y, v, su, sy, sv, c, roll: float = 0.0, pitch: float = 0.0, **kw):
        """A box leaning: ``pitch`` tips it forward along +u, ``roll`` over to
        +v.  Drawn, never solid.  Its long sides are given along u, y, v."""
        x, z = self.xz(u, v)
        kw["collide"] = False
        # local +z is the float's +u, local +x its -v
        return self.b.box([x, self.y0 + y, z], [sv, sy, su], c, r=[pitch, self.yaw, roll], **kw)

    def flight(self, axis: str, near, far, lo, hi, y_near, y_far, c, fill=None, **kw):
        """Stairs along ``axis`` ("u" or "v")."""
        if axis == "u":
            a, d = self.xz(near, lo), self.xz(far, hi)
            ax = "x" if self.uu[0] else "z"
        else:
            a, d = self.xz(lo, near), self.xz(hi, far)
            ax = "x" if self.vv[0] else "z"
        i, j = (0, 1) if ax == "x" else (1, 0)
        stairs(self.b, ax, a[i], d[i], min(a[j], d[j]), max(a[j], d[j]), self.y0 + y_near, self.y0 + y_far, c,
               fill=(self.y0 + fill) if fill is not None else self.y0 + min(y_near, y_far), **kw)

    def rail(self, axis: str, at, lo, hi, y, style="gold", gaps=(), **kw):
        ax_u = axis == "u"
        a = self.xz(lo, at) if ax_u else self.xz(at, lo)
        d = self.xz(hi, at) if ax_u else self.xz(at, hi)
        along_x = abs(a[0] - d[0]) > abs(a[1] - d[1])
        i, j = (0, 1) if along_x else (1, 0)
        sgn = 1 if d[i] > a[i] else -1

        def pos(w):
            return a[i] + sgn * (w - lo)
        g = [tuple(sorted((pos(g0), pos(g1)))) for g0, g1 in gaps]
        rail(self.b, "x" if along_x else "z", a[j], min(a[i], d[i]), max(a[i], d[i]), self.y0 + y, style, g, **kw)

    def wall(self, s: str, at, u, y, w, h, c, decal="", **kw):
        """Something flat on a face of the float: ``s`` the way it looks
        ("u+"...), ``at`` where that face is along it, ``u`` the other way."""
        side = self.side(s)
        px, pz = (self.xz(at, u) if s[0] == "u" else self.xz(u, at))
        if side[0] == "z":
            return on_wall(self.b, side, pz, px, self.y0 + y, w, h, c, decal, **kw)
        return on_wall(self.b, side, px, pz, self.y0 + y, w, h, c, decal, **kw)

    def bulbs(self, pts, pal="party", every=2.4, size=0.55):
        bulbs(self.b, [self.p(*q) for q in pts], pal, every, size)

    def bulb_rect(self, u0, u1, v0, v1, y, pal="party", every=2.4, size=0.55):
        bulb_rect(self.b, self.r(u0, u1, v0, v1), self.y0 + y, pal, every, size)


