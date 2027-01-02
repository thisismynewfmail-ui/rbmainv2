"""Serpent's Coil: THE SERPENT STIRS (app/game/maps/events/plunder_bay/serpent.py).

The islets are joined by the humps of a sleeping sea serpent, ten of them in
five mirrored pairs (``extra["humps"]``: where each lies, slice by slice, how
high it stands and how far it goes down).  Each is a switchable solid
(``hump_1``...) with a second one for the low ridge it leaves on the sea bed
(``hump_1_low``).  A haul starts with all of them up.

Every so often the drums on Skald's Rock change, the water trembles, and six
seconds later she moves: some of her humps go down into the sea and others
come up somewhere else, a pair at a time, and lie that way until the next
time.  Three pairs of the five are always left up, one of them at least at a
crew's own landing islet; with the bar of sand through Fang Pass (which is
only ankle deep) and the tunnels under the sea there are never fewer than two
dry ways across.

* While a hump is moving it is a solid that moves (:meth:`Coils.lay`), a
  little every tick, on the same curve as the client draws it: whoever is in
  the water over one that rises is carried up on its back (a *ride*, and a
  feat), whoever is on one that sinks is let down into the sea, whoever is
  under its arch is washed out from under it.
* What comes up brings up what was stuck in its scales; what was lying on one
  that goes down slides off onto the shore.  The swell it makes shoves
  everybody swimming near.
* Then she looks for the richest thief on the islands, and sneezes at them:
  out past her grandmother's skull, on the side of it they are on.

**The feather.**  On the end of her nose somebody has planted a feather.  Hold
E there and she is tickled: a long breath in, and she sneezes -- a gale out
over the south-east or the south-west that throws whoever is on her nose, bowls
over everybody with no rock between them and it, tears chests out of carriers'
arms, and blows the gold out of her nostrils all over the southern islets.

**The bots** get a map of the island of their own (:class:`Ways`): their
graph as the map lays it out has every hump up, so it is joined with one of
the same water with every hump down, and the steps onto and off each are
opened and shut as she moves.
"""
from __future__ import annotations

import math
import threading
from array import array
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from .... import instance as engine
from ....bots.nav import INF, NavGrid
from ...plunder_twists import Twist, ballistic, flat, r2, register

MOVE = 4.2                    # seconds a hump takes, up or down
PAIRS = {0: (1, 4), 1: (2, 3), 2: (5, 8), 3: (6, 7), 4: (9, 10)}
HOME = (0, 2)                 # the pairs at the crews' own landing islets
KEEP_UP = 3
SCHEDULE = (0.4, 2.2, 8.4, 10.2)      # when the pairs move, down and up in turn, after she stirs
SNEEZE_AT = 17.0
BED = -5.2
SWELL = 13.0                  # how far the swell of a hump reaches, and its shove
SWELL_PUSH = (15.0, 8.0)
WASH = 11.0                   # how fast the sea washes somebody out from under an arch
BROUGHT = (("pouch", 0.34), ("bar", 0.4), ("gem", 0.26))

TICKLE_SECONDS = 2.2
TICKLE_REACH = 5.8
ITCHY = 34.0                  # how long before she can be tickled again
INHALE = 1.9
GUST_REACH = 100.0
GUST_WIDE = 0.56              # radians either side of where she is aiming
GUST_AIM = (0.62, 1.16)       # which is always past her grandmother's skull, on one side or the other
GUST_PUSH = 30.0
GUST_TEAR = 0.8
SNEEZED = (("pouch", 0.4), ("bar", 0.38), ("gem", 0.22))
GOLD = 5


def smooth(k: float) -> float:
    k = 0.0 if k < 0.0 else (1.0 if k > 1.0 else k)
    return k * k * (3.0 - 2.0 * k)


def pick(rng, table: Sequence[Tuple[str, float]]) -> str:
    roll = rng.random()
    for kind, share in table:
        roll -= share
        if roll <= 0:
            return kind
    return table[0][0]


# ================================================================== the graph
class Ways:
    """The bots' graph, as this instance's bots see it: on Serpent's Coil the
    island as her humps lie at the moment, anywhere else (and until that is
    ready) the one every instance shares.  It stands in for the shared
    :class:`~app.game.bots.nav.NavGrid`, whose every attribute it hands on."""

    def __init__(self, world, shared: NavGrid):
        self.__dict__["world"] = world
        self.__dict__["shared"] = shared
        self.__dict__["twist"] = None
        self.__dict__["own"] = None

    def grid(self) -> NavGrid:
        d = self.__dict__
        own = d["own"]
        return own if own is not None and d["world"].tw is d["twist"] else d["shared"]

    def __getattr__(self, name: str) -> Any:
        return getattr(self.grid(), name)


class Coast(NavGrid):
    """The island's own graph: every place a body can stand with a hump up or
    with it down, and which steps belong to which."""

    def __init__(self):                    # (made by :func:`survey`, not from a map)
        pass

    def lie(self, up: Dict[int, Optional[bool]]) -> None:
        """Open and shut the steps for the way her humps lie: True up, False
        down, None on the move (neither)."""
        cost, back = self.out_cost, self.in_cost
        for k, hump, want, base in self.gates_out:
            cost[k] = base if up.get(hump) is want else 1e6
        for k, hump, want, base in self.gates_in:
            back[k] = base if up.get(hump) is want else 1e6
        for key, nodes in self.shore.items():
            ids = tuple(n for n in nodes if self.tag[n] is None or up.get(self.tag[n][0]) is self.tag[n][1])
            if ids:
                self.cols[key] = ids
            else:
                self.cols.pop(key, None)
        self.fields = {}


def survey(shared: NavGrid, world_map: Dict[str, Any], colliders: Sequence[Any], rect: Sequence[float],
           humps: Sequence[Dict[str, Any]], low: Sequence[Any]) -> Coast:
    """The island with every hump up (the shared graph) and the water round
    them with every hump down, joined into one graph with gates in it."""
    pad = 2.0 * shared.spacing + 0.1
    x0, x1, z0, z1 = rect
    near = [box for box in colliders if box[1][0] > x0 and box[0][0] < x1 and box[1][2] > z0 and box[0][2] < z1]
    down = NavGrid("serpent-down", world_map, near + list(low), spacing=shared.spacing)
    down.regions = [(h["foot"][0] - pad, h["foot"][1] + pad, h["foot"][2] - pad, h["foot"][3] + pad) for h in humps]
    down.x0, down.z0, down.nx, down.nz = shared.x0, shared.z0, shared.nx, shared.nz
    down.build()

    def of(x: float, z: float, by: float) -> Optional[int]:
        best, best_d = None, 1e9
        for h in humps:
            f = h["foot"]
            if f[0] - by <= x <= f[1] + by and f[2] - by <= z <= f[3] + by:
                d = math.hypot(x - (f[0] + f[1]) / 2.0, z - (f[2] + f[3]) / 2.0)
                if d < best_d:
                    best, best_d = h["i"], d
        return best

    out = Coast()
    out.name, out.map, out.boxes, out.spacing = "serpent", world_map, [], shared.spacing
    out.ready, out.building, out.error = True, False, ""
    out.fields, out._field_lock, out._pending_fields, out._field_busy = {}, threading.Lock(), [], False
    out.x0, out.z0, out.nx, out.nz = shared.x0, shared.z0, shared.nx, shared.nz
    out.kill_y, out.regions, out.build_ms = shared.kill_y, [tuple(rect)], 0.0
    out.px, out.py, out.pz = array("f"), array("f"), array("f")
    out.cols, out.tag = {}, []
    # ---- the nodes: the island's own out of the shared graph ...
    mine: Dict[int, int] = {}
    for key, ids in shared.cols.items():
        keep = []
        for n in ids:
            if x0 <= shared.px[n] <= x1 and z0 <= shared.pz[n] <= z1:
                mine[n] = len(out.px)
                keep.append(mine[n])
                out.px.append(shared.px[n])
                out.py.append(shared.py[n])
                out.pz.append(shared.pz[n])
                out.tag.append(None)
        if keep:
            out.cols[key] = tuple(keep)
    # ... and those of the water with the humps down that it has not got
    theirs: Dict[int, int] = {}
    seen: Set[int] = set()
    for key, ids in down.cols.items():
        have = list(out.cols.get(key, ()))
        for n in ids:
            same = next((m for m in have if abs(out.py[m] - down.py[n]) < 0.03), None)
            if same is None:
                same = len(out.px)
                have.append(same)
                out.px.append(down.px[n])
                out.py.append(down.py[n])
                out.pz.append(down.pz[n])
                hump = of(down.px[n], down.pz[n], shared.spacing)
                out.tag.append((hump, False) if hump is not None else None)
            else:
                seen.add(same)
            theirs[n] = same
        out.cols[key] = tuple(have)
    fresh = set(theirs.values())
    for key in down.cols:
        for m in out.cols.get(key, ()):
            if m not in fresh and m not in seen and out.tag[m] is None:
                # only there with a hump up: on her back
                hump = of(out.px[m], out.pz[m], shared.spacing)
                if hump is not None:
                    out.tag[m] = (hump, True)
    out.shore = {key: out.cols[key] for key in down.cols if any(out.tag[m] is not None for m in out.cols.get(key, ()))}
    # ---- the steps between them, and what each depends on
    edges: Dict[Tuple[int, int], List[Any]] = {}
    for n, a in mine.items():
        for k in range(shared.out_off[n], shared.out_off[n + 1]):
            b = mine.get(shared.out_to[k])
            if b is not None:
                edges[(a, b)] = [shared.out_cost[k], True, False]
    for n, a in theirs.items():
        for k in range(down.out_off[n], down.out_off[n + 1]):
            b = theirs.get(down.out_to[k])
            if b is None:
                continue
            found = edges.get((a, b))
            if found is None:
                edges[(a, b)] = [down.out_cost[k], False, True]
            else:
                found[2] = True
    known = set(theirs.values())
    size = len(out.px)
    goes: List[List[Tuple[int, float, Optional[Tuple[int, bool]]]]] = [[] for _ in range(size)]
    comes: List[List[Tuple[int, float, Optional[Tuple[int, bool]]]]] = [[] for _ in range(size)]
    for (a, b), (cost, was_up, was_down) in edges.items():
        gate = out.tag[a] or out.tag[b]
        if gate is None and a in known and b in known and was_up is not was_down:
            # two spots that are always there, with her body between them (or
            # only the water she leaves)
            hump = of((out.px[a] + out.px[b]) / 2.0, (out.pz[a] + out.pz[b]) / 2.0, shared.spacing)
            gate = (hump, was_up) if hump is not None else None
        goes[a].append((b, cost, gate))
        comes[b].append((a, cost, gate))
    for name, table in (("out", goes), ("in", comes)):
        off, to, costs, gates = array("I", [0]), array("I"), array("f"), []
        for row in table:
            for other, cost, gate in row:
                if gate is not None:
                    gates.append((len(to), gate[0], gate[1], cost))
                to.append(other)
                costs.append(cost)
            off.append(len(to))
        setattr(out, name + "_off", off)
        setattr(out, name + "_to", to)
        setattr(out, name + "_cost", costs)
        setattr(out, "gates_" + name, gates)
    out.runs = array("I", [0])
    return out


# ================================================================== the twist
def _ok(c: Dict[str, int]) -> bool:
    return c.get("coil_sinks", 0) >= 2


@register
class Coils(Twist):
    kind = "coils"
    title = "the serpent"
    tests = (
        ("the serpent stirs and her humps change places", _ok,
         lambda c: "%d stirs, %d humps down, %d up, %d rides, %d let down, %d in the swell, %d washed out, "
                   "%d pieces brought up, %d slid off" % (
                       c.get("coil_stirs", 0), c.get("coil_sinks", 0), c.get("coil_rises", 0), c.get("coil_rides", 0),
                       c.get("coil_dunked", 0), c.get("coil_swept", 0), c.get("coil_washed", 0),
                       c.get("coil_brought", 0), c.get("coil_slid", 0))),
        ("she sneezes", lambda c: c.get("coil_sneezes", 0) >= 1,
         lambda c: "%d sneezes (%d of them tickled), %d blown over, %d thrown off her nose, %d loads torn away, %d in the "
                   "lee, %d pieces of gold" % (
                       c.get("coil_sneezes", 0), c.get("coil_tickles", 0), c.get("coil_blown", 0), c.get("coil_flung", 0),
                       c.get("coil_torn", 0), c.get("coil_lee", 0), c.get("coil_gold", 0))),
    )

    def setup(self, area, extra, points) -> None:
        super().setup(area, extra, points)
        centre = area.get("centre") or [0.0, 0.0, 0.0]
        self.rect = area.get("rect") or [-200.0, 200.0, -200.0, 200.0]
        self.cx, self.cz = centre[0], centre[2]
        self.humps: Dict[int, Dict[str, Any]] = {}
        for h in extra.get("humps") or []:
            along_x = h["axis"] == "x"
            a, b, c = h["a"], h["b"], h["c"]
            foot = [a + self.cx, b + self.cx, c - h["body"] + self.cz, c + h["body"] + self.cz] if along_x else \
                [c - h["body"] + self.cx, c + h["body"] + self.cx, a + self.cz, b + self.cz]
            self.humps[h["i"]] = dict(h, foot=foot, along_x=along_x, origin=self.cx if along_x else self.cz,
                                      mid=self.cz + c if along_x else self.cx + c, low_key=h["key"] + "_low")
        self.up: Dict[int, bool] = {i: True for i in self.humps}
        self.moving: Dict[int, Dict[str, Any]] = {}
        self.plan: Optional[Dict[str, List[int]]] = None
        self.queue: List[Tuple[float, int, bool]] = []          # (when, pair, up?)
        self.first = True
        # her nose
        marks = points.get("tickle") or []
        self.nose = list(marks[0]["p"]) if marks else [self.cx, 20.4, self.cz + 5.2]
        self.snout = [self.nose[0], self.nose[1] - 1.6, self.nose[2] + 4.4]
        self.tickling: Dict[int, float] = {}
        self.itchy_at = 0.0
        self.sneeze: Optional[Dict[str, Any]] = None
        self.sneezed = False
        self.look = 0
        self.look_at = 0.0
        self.ticklers: Dict[int, float] = {}
        self.coast: Optional[Coast] = None
        self.surveying = False

    # ------------------------------------------------------------ her shape
    def sunk(self, i: int, moment: float) -> float:
        """How far under a hump is: 0 up, 1 down."""
        mv = self.moving.get(i)
        if mv is None:
            return 0.0 if self.up[i] else 1.0
        k = smooth((moment - mv["t0"]) / MOVE)
        return 1.0 - k if mv["up"] else k

    def span(self, h: Dict[str, Any], pos: Sequence[float]) -> Tuple[float, float]:
        """Where a body is along a hump and across it (its own coordinates)."""
        if h["along_x"]:
            return pos[0] - h["origin"], pos[2] - h["mid"]
        return pos[2] - h["origin"], pos[0] - h["mid"]

    def atop(self, h: Dict[str, Any], pos: Sequence[float], pad: float = 0.0) -> bool:
        u, v = self.span(h, pos)
        return h["a"] - pad <= u <= h["b"] + pad and abs(v) <= h["body"] + pad

    def height(self, h: Dict[str, Any], pos: Sequence[float], drop: float) -> Optional[Tuple[float, float]]:
        """Her back under a body at ``pos`` and her underside over it, with
        the hump ``drop`` lower than it stands; None beside her."""
        u, v = self.span(h, pos)
        hu, hv = (1.2, 0.9) if h["along_x"] else (0.9, 1.2)
        if abs(v) >= h["body"] + hv:
            return None
        ledge = 0.0 if abs(v) < h["back"] + hv else 1.5
        top, low = None, None
        for u0, u1, t, _side, under in h["slices"]:
            if u1 > u - hu and u0 < u + hu:
                top = t if top is None else max(top, t)
                low = under if low is None else min(low, under)
        if top is None:
            return None
        return top - ledge - drop, low - drop

    # ------------------------------------------------------------- her plans
    def pairs_up(self) -> List[int]:
        return [p for p, ids in PAIRS.items() if self.up.get(ids[0])]

    def think(self) -> Dict[str, List[int]]:
        """Which pairs go down and which come up: three are left up, one at
        least of the two at the crews' own islets among them."""
        rng = self.w.rng
        up = self.pairs_up()
        down = [p for p in PAIRS if p not in up]
        choices = []
        for a in range(len(up)):
            for b in range(a + 1, len(up)):
                left = [p for p in up if p not in (up[a], up[b])] + down
                if any(p in HOME for p in left) and len(left) >= KEEP_UP:
                    choices.append((up[a], up[b]))
        going = list(rng.choice(choices)) if choices else up[:2]
        return {"down": going, "up": down}

    def warned(self) -> bool:
        return bool(self.w.twist.get("warned")) and not self.on_now

    def humps_of(self, pairs: Sequence[int]) -> List[int]:
        return [i for p in pairs for i in PAIRS[p] if i in self.humps]

    def tell(self, moment: float) -> None:
        """The drums change: what she is about to do goes out to everybody."""
        self.plan = self.think()
        left = max(0.5, self.w.twist.get("next", moment + 6.0) - moment)
        self.say("coils", s="plan", down=self.humps_of(self.plan["down"]), up=self.humps_of(self.plan["up"]),
                 t=round(left, 2))
        self.gates()

    def on(self, moment: float) -> None:
        if self.plan is None:
            self.tell(moment)
        plan = self.plan or {"down": [], "up": []}
        self.queue = []
        for k, at in enumerate(SCHEDULE):
            pairs, rising = (plan["up"], True) if k % 2 else (plan["down"], False)
            if k // 2 < len(pairs):
                self.queue.append((moment + at, pairs[k // 2], rising))
        self.sneezed = False
        self.count("coil_stirs")
        self.say("coils", s="stir")

    def off(self, moment: float) -> None:
        for _at, pair, rising in self.queue:
            for i in PAIRS[pair]:
                self.start(i, rising, moment)
        self.queue = []
        self.plan = None
        self.say("coils", s="still")

    # --------------------------------------------------------- a hump on its way
    def start(self, i: int, rising: bool, moment: float) -> None:
        h = self.humps.get(i)
        if h is None or i in self.moving or self.up[i] is rising:
            return
        w = self.w
        self.moving[i] = {"t0": moment, "up": rising, "swept": set(), "aboard": set(), "stuck": []}
        self.say("coils", s="move", i=i, up=int(rising), t=MOVE)
        w.set_dynamic_keys([h["key"], h["low_key"]], False)
        mv = self.moving[i]
        if rising:
            # what lies on the bottom there comes up with her
            for item in list(w.items.values()):
                if item["state"] == "ground" and item["kind"] != "idol" and self.atop(h, item["p"], 1.0) and \
                        item["p"][1] < w.water_y + 0.5:
                    self.unspot(item, moment)
                    mv["stuck"].append(item["kind"])
                    w.items.pop(item["id"], None)
                    w.items_dirty = True
            for p in w.playing():
                if self.atop(h, p.pos, 0.6) and p.pos[1] < w.water_y + 2.0:
                    mv["aboard"].add(p.pid)
            self.count("coil_rises")
        else:
            self.slide(h, moment)
            for p in w.playing():
                if self.atop(h, p.pos) and p.pos[1] > w.water_y + 1.0:
                    mv["aboard"].add(p.pid)
            self.count("coil_sinks")
        self.gates()
        self.lay(moment)

    def slide(self, h: Dict[str, Any], moment: float) -> None:
        """Whatever is lying on a hump that goes down slides off it, along
        her back, onto the shore it is nearer."""
        w = self.w
        for item in list(w.items.values()):
            if item["state"] != "ground" or not self.atop(h, item["p"], 0.5) or item["p"][1] < w.water_y + 1.0:
                continue
            self.unspot(item, moment)
            u, v = self.span(h, item["p"])
            end = h["a"] - 5.0 if u < (h["a"] + h["b"]) / 2.0 else h["b"] + 5.0
            u2, v2 = end + w.rng.uniform(-1.5, 1.5), max(-4.0, min(4.0, v)) + w.rng.uniform(-1.0, 1.0)
            x, z = (u2 + h["origin"], v2 + h["mid"]) if h["along_x"] else (v2 + h["mid"], u2 + h["origin"])
            origin = [item["p"][0], item["p"][1] + 1.0, item["p"][2]]
            to = [x, w._ground_at(x, z, origin[1] + 12.0), z]
            item["thrown"] = (0, "")
            w._launch(item, origin, ballistic(origin, to, w.rng.uniform(0.9, 1.3)), moment)
            self.count("coil_slid")

    def finish(self, i: int, moment: float) -> None:
        h, mv = self.humps[i], self.moving.pop(i)
        w = self.w
        self.up[i] = mv["up"]
        w.set_dynamic(h["key"] if mv["up"] else h["low_key"], True)
        if mv["up"]:
            self.bring_up(h, mv, moment)
        for pid in mv["aboard"]:
            p = w.players.get(pid)
            if p is None or not w.in_play(p):
                continue
            if mv["up"] and self.atop(h, p.pos, 0.6) and p.pos[1] > w.water_y + 2.0:
                self.count("coil_rides")
                w._feat(p)
                w.badge(p, "pb_coilrides")
                w._stat(p, "rides")
                p.score += 2
                self.say("coils", s="ride", who=p.pid)
            elif not mv["up"] and p.pos[1] < w.water_y:
                self.count("coil_dunked")
                self.say("coils", s="dunk", who=p.pid)
        self.gates()

    def bring_up(self, h: Dict[str, Any], mv: Dict[str, Any], moment: float) -> None:
        """What was stuck in her scales, thrown up onto her back."""
        w = self.w
        kinds = mv["stuck"][:3] + [pick(w.rng, BROUGHT) for _ in range(w.rng.choice((1, 2, 2)))]
        mid = (h["a"] + h["b"]) / 2.0
        half = (h["b"] - h["a"]) / 2.0
        for kind in kinds:
            u, v = mid + w.rng.uniform(-0.55, 0.55) * half, w.rng.uniform(-3.0, 3.0)
            x, z = (u + h["origin"], v + h["mid"]) if h["along_x"] else (v + h["mid"], u + h["origin"])
            top = w._ground_at(x, z, h["crown"] + 6.0)
            self.throw(kind, [x + w.rng.uniform(-1.0, 1.0), top + 1.0, z + w.rng.uniform(-1.0, 1.0)], (x, z),
                       w.rng.uniform(0.5, 0.8), moment, src="sunken")
            self.count("coil_brought")

    def lay(self, moment: float) -> None:
        """The humps on the move, as solids where they are this tick."""
        w = self.w
        w._rebuild_dynamic()
        if not self.moving:
            return
        from ...arena import COLLIDER_CELL as cell
        boxes, grid = w._dyn_boxes, w._dyn_grid

        def add(h: Dict[str, Any], u0: float, u1: float, half: float, y0: float, y1: float) -> None:
            if y1 - y0 < 0.05:
                return
            a0, a1, m = u0 + h["origin"], u1 + h["origin"], h["mid"]
            lo, hi = ([a0, y0, m - half], [a1, y1, m + half]) if h["along_x"] else ([m - half, y0, a0], [m + half, y1, a1])
            index = len(boxes)
            boxes.append((lo, hi))
            for gx in range(int(math.floor(lo[0] / cell)), int(math.floor(hi[0] / cell)) + 1):
                for gz in range(int(math.floor(lo[2] / cell)), int(math.floor(hi[2] / cell)) + 1):
                    grid.setdefault((gx, gz), []).append(index)

        for i in self.moving:
            h = self.humps[i]
            drop = h["down"] * self.sunk(i, moment)
            for u0, u1, top, _side, low in h["slices"]:
                t = top - drop
                if t <= BED + 0.05:
                    continue
                y0 = max(BED - 0.4, low - drop)
                add(h, u0, u1, h["body"], y0, t - 1.5)
                add(h, u0, u1, h["back"], max(y0, t - 1.5), t)

    def carry(self, i: int, moment: float) -> None:
        """Bodies on, over and under a hump on the move, and the swell round
        it.  (A person's own browser carries them, on the same curve.)"""
        w = self.w
        h, mv = self.humps[i], self.moving[i]
        drop = h["down"] * self.sunk(i, moment)
        k = (moment - mv["t0"]) / MOVE
        for p in list(w.playing()):
            u, v = self.span(h, p.pos)
            out = max(h["a"] - u, u - h["b"], abs(v) - h["body"])
            if out > SWELL:
                continue
            got = self.height(h, p.pos, drop) if out < 1.4 else None
            if got is not None:
                top, low = got
                y = p.pos[1]
                if p.brain is None and mv["up"] and abs(y - top) < 2.6:
                    mv["aboard"].add(p.pid)
                if p.brain is not None and y < top - 0.01 and (y + 5.4 > low or y > low):
                    if mv["up"] or y > top - 2.6 or p.pid in mv["aboard"] or low <= BED + 0.1:
                        # on her back: up (or down) with it
                        p.pos[1] = top + 0.01
                        p.brain.ground = list(p.pos)
                        p.brain.airborne = False
                        p.brain.vy = 0.0
                        mv["aboard"].add(p.pid)
                        continue
                if not mv["up"] and y + 5.4 > low - 3.4 and y < low and low > BED + 0.1:
                    # her underside is coming down: the sea washes them out
                    side = 1.0 if v >= 0 else -1.0
                    if p.brain is not None:
                        vx, vz = (0.0, side * WASH) if h["along_x"] else (side * WASH, 0.0)
                        p.extra["pb_push"] = (vx, vz, moment + 0.2)
                        if y + 5.4 > low - 0.2 and abs(v) < h["body"] + 1.0:
                            # too slow: she comes up under them instead
                            p.pos[1] = top + 0.01
                            p.brain.ground = list(p.pos)
                            p.brain.airborne = False
                            p.brain.vy = 0.0
                    if p.pid not in mv["swept"]:
                        mv["swept"].add(p.pid)
                        self.count("coil_washed")
                continue
            # the swell, once, as she breaks the surface or goes under it
            if 0.3 < k < 0.75 and p.pid not in mv["swept"] and p.pos[1] < w.water_y - 0.4 and w.depth(p.pos) > 0.0:
                mv["swept"].add(p.pid)
                f = 1.0 - max(0.0, out) / SWELL * 0.6
                side = 1.0 if v >= 0 else -1.0
                along = 0.0 if h["a"] < u < h["b"] else (1.0 if u >= h["b"] else -1.0)
                across = side if along == 0.0 else side * 0.4
                push = SWELL_PUSH[0] * f
                vx, vz = (along * push, across * push) if h["along_x"] else (across * push, along * push)
                w._knock(p, vx, SWELL_PUSH[1] * f, vz)
                self.count("coil_swept")
                self.say("coils", s="swell", who=p.pid)

    # -------------------------------------------------------------- the sneeze
    def use(self, player, moment: float) -> bool:
        w = self.w
        if w._carried(player) is not None or not self.at_nose(player.pos):
            return False
        if self.sneeze is not None or moment < self.itchy_at:
            player.send({"t": "notice", "m": "She has only just sneezed. Give her a moment to itch.", "bad": True})
            return True
        self.tickling.setdefault(player.pid, 0.0)
        return True

    def unuse(self, player) -> None:
        self.tickling.pop(player.pid, None)

    def at_nose(self, pos: Sequence[float]) -> bool:
        return flat(pos, self.nose) < TICKLE_REACH and abs(pos[1] - self.nose[1]) < 3.0

    def tickle(self, dt: float, moment: float) -> None:
        w = self.w
        for pid in list(self.tickling):
            p = w.players.get(pid)
            if p is None or not w.in_play(p) or not p.extra.get("using") or not self.at_nose(p.pos) or \
                    w._carried(p) is not None or self.sneeze is not None:
                self.tickling.pop(pid, None)
                continue
            self.tickling[pid] += dt
            if self.tickling[pid] >= TICKLE_SECONDS:
                p.extra.pop("using", None)
                self.tickling = {}
                self.inhale(moment, p)
                return

    def richest(self):
        """Who has her eye: the idol's bearer, then a chest's, then whoever
        has hauled the most."""
        w = self.w
        best, best_s = None, 0.0
        for p in w.playing():
            item = w._carried(p)
            s = {"idol": 90.0, "chest": 60.0, "gem": 34.0, "bar": 30.0, "pouch": 26.0}.get(item["kind"], 0.0) if item else 0.0
            s += min(24.0, w.round_stats.get(p.pid, {}).get("plunder", 0.0) * 0.2)
            if s > best_s:
                best, best_s = p, s
        return best

    def inhale(self, moment: float, by=None) -> None:
        """A long breath in.  Which way she is going to sneeze is settled now:
        at the richest thief, past her grandmother's skull on whichever side
        of it they are (dead ahead there is only the skull, and its lee)."""
        rng = self.w.rng
        target = self.richest()
        aim = rng.uniform(*GUST_AIM) * rng.choice((1.0, -1.0))
        if target is not None and by is None:
            dx, dz = target.pos[0] - self.snout[0], target.pos[2] - self.snout[2]
            side = 1.0 if dx >= 0.0 else -1.0
            aim = side * max(GUST_AIM[0], min(GUST_AIM[1], abs(math.atan2(dx, max(1.0, dz)))))
        self.sneeze = {"at": moment + INHALE, "by": by.pid if by is not None else 0, "aim": aim}
        self.itchy_at = moment + INHALE + ITCHY
        if by is not None:
            self.count("coil_tickles")
        self.say("coils", s="ah", t=INHALE, a=round(aim, 2), by=by.pid if by is not None else 0)

    def in_gust(self, pos: Sequence[float], aim: float) -> float:
        """How much of her sneeze gets to a body: 0 none, 1 all of it."""
        dx, dz = pos[0] - self.snout[0], pos[2] - self.snout[2]
        d = math.hypot(dx, dz)
        if d > GUST_REACH or dz < -2.0:
            return 0.0
        if d > 6.0 and abs(math.atan2(dx, dz) - aim) > GUST_WIDE:
            return 0.0
        return 1.0 - 0.6 * d / GUST_REACH

    def atchoo(self, moment: float) -> None:
        w = self.w
        sn, self.sneeze = self.sneeze or {}, None
        aim = float(sn.get("aim", 0.0))
        self.count("coil_sneezes")
        self.say("coils", s="choo", a=round(aim, 2), p=r2(self.snout))
        for p in list(w.playing()):
            if self.at_nose(p.pos) or (flat(p.pos, self.nose) < 9.0 and p.pos[1] > self.nose[1] - 1.5):
                # on her nose when it goes off
                item = w._carried(p)
                if item is not None:
                    w._drop(p, moment, "sneeze", fling=[math.sin(aim) * 16.0, 14.0, math.cos(aim) * 16.0])
                w._knock(p, math.sin(aim) * 24.0 + w.rng.uniform(-6.0, 6.0), 31.0, math.cos(aim) * 24.0)
                self.count("coil_flung")
                self.say("coils", s="flung", who=p.pid)
                continue
            k = self.in_gust(p.pos, aim)
            if k <= 0.0:
                continue
            if not w.line_of_sight(self.snout, [p.pos[0], p.pos[1] + 3.2, p.pos[2]]):
                self.count("coil_lee")
                continue
            dx, dz = p.pos[0] - self.snout[0], p.pos[2] - self.snout[2]
            d = math.hypot(dx, dz) or 1.0
            item = w._carried(p)
            if item is not None and item["kind"] in ("chest", "idol") and w.rng.random() < GUST_TEAR:
                w._drop(p, moment, "sneeze", fling=[dx / d * 13.0, 11.0, dz / d * 13.0])
                if item["kind"] != "idol":
                    item["feat"] = True
                self.count("coil_torn")
            w._knock(p, dx / d * GUST_PUSH * k, 6.0 + 7.0 * k, dz / d * GUST_PUSH * k)
            self.count("coil_blown")
            self.say("coils", s="blown", who=p.pid)
        self.blow_gold(moment, aim)
        by = w.players.get(sn.get("by") or 0)
        if by is not None and w.in_play(by):
            w._feat(by)
            w.badge(by, "pb_sneezes")
            w._stat(by, "sneezes")
            by.score += 4
            self.say("coils", s="bless", who=by.pid)
            w.system_message("%s tickled the serpent! Bless you!" % by.username)

    def blow_gold(self, moment: float, aim: float) -> None:
        """What she has had up her nose since the last ship that annoyed her."""
        w = self.w
        spots = self.marks("sneezed")
        w.rng.shuffle(spots)
        spots.sort(key=lambda q: abs(math.atan2(q[0] - self.snout[0], q[2] - self.snout[2]) - aim) > 1.0)
        if w._loose() >= 54:
            return
        for k in range(GOLD):
            if k < len(spots):
                x, z = spots[k][0] + w.rng.uniform(-2.0, 2.0), spots[k][2] + w.rng.uniform(-2.0, 2.0)
            else:
                a, d = aim + w.rng.uniform(-0.5, 0.5), w.rng.uniform(30.0, 70.0)
                x, z = self.snout[0] + math.sin(a) * d, self.snout[2] + math.cos(a) * d
            origin = [self.snout[0] + w.rng.uniform(-3.0, 3.0), self.snout[1] + 5.0, self.snout[2] + 0.6]
            self.throw(pick(w.rng, SNEEZED), origin, (x, z), w.rng.uniform(1.7, 2.6), moment)
            self.count("coil_gold")

    # -------------------------------------------------------------- the round
    def tick(self, dt: float, moment: float) -> None:
        w = self.w
        if self.first:
            self.first = False
            self.itchy_at = moment + 6.0
        if self.plan is None and self.warned():
            self.tell(moment)
        # the next pair's turn
        while self.queue and moment >= self.queue[0][0]:
            _at, pair, rising = self.queue.pop(0)
            for i in PAIRS[pair]:
                self.start(i, rising, moment)
        if self.moving:
            for i in list(self.moving):
                if moment >= self.moving[i]["t0"] + MOVE:
                    self.finish(i, moment)
            self.lay(moment)
            for i in list(self.moving):
                self.carry(i, moment)
        # her sneezes: one of her own while she is about, and any she is tickled into
        self.tickle(dt, moment)
        if self.on_now and not self.sneezed and moment >= float(w.twist.get("at", moment)) + SNEEZE_AT and \
                self.sneeze is None:
            self.sneezed = True
            self.inhale(moment)
        if self.sneeze is not None and moment >= self.sneeze["at"]:
            self.atchoo(moment)
        if moment >= self.look_at:
            self.look_at = moment + 0.7
            who = self.richest()
            self.look = who.pid if who is not None else 0

    # --------------------------------------------------------------- the bots
    def gates(self) -> None:
        """Open and shut the bots' ways for how her humps lie -- and are
        about to: one that is going down is no way anywhere from the warning on."""
        if self.coast is None:
            return
        doomed = set(self.humps_of(self.plan["down"])) if self.plan is not None else set()
        lie: Dict[int, Optional[bool]] = {}
        for i in self.humps:
            if i in self.moving or (i in doomed and self.up[i]):
                lie[i] = None
            else:
                lie[i] = self.up[i]
        self.coast.lie(lie)

    def chart(self) -> None:
        """Have the island surveyed (once, off the tick) and hand the bots the
        graph with the gates in it."""
        w = self.w
        runner = w.bots
        shared = getattr(w.host, "nav", None)
        if runner is None or shared is None or not shared.ready:
            return
        ways = runner.nav
        if not isinstance(ways, Ways):
            ways = Ways(w, shared)
            runner.nav = ways
        d = ways.__dict__
        if d["twist"] is not self:
            d["twist"], d["own"] = self, None
        if self.coast is not None:
            if d["own"] is not self.coast:
                d["own"] = self.coast
                self.gates()
            return
        if self.surveying:
            return
        self.surveying = True
        low = [box for h in self.humps.values()
               for box in ((w.area.get("dynamic") or {}).get(h["low_key"]) or {}).get("boxes") or []]
        humps = list(self.humps.values())
        rect = self.rect

        def work() -> None:
            try:
                self.coast = survey(shared, w.map, w.colliders, rect, humps, low)
            except Exception:                         # (the shared graph does, then)
                import traceback
                traceback.print_exc()

        threading.Thread(target=work, daemon=True, name="nav-serpent").start()

    def bot_tick(self, moment: float) -> None:
        w = self.w
        self.chart()
        stirring = self.plan is not None
        if not stirring and self.sneeze is None and not self.moving:
            return
        doomed = self.humps_of(self.plan["down"]) if stirring else []
        for brain in self.bots():
            p = brain.p
            mind = w._mind(p)
            # on a hump that is about to go, or on its way down: off it, the short way
            for i in doomed:
                h = self.humps[i]
                if not (self.up[i] or i in self.moving) or not self.atop(h, p.pos, 1.0):
                    continue
                if p.pos[1] < w.water_y + 1.0:
                    # in the water under it: out from under
                    if moment >= mind.get("coil_until", 0.0) and i not in self.moving:
                        _u, v = self.span(h, p.pos)
                        side = 1.0 if v >= 0 else -1.0
                        far = side * (h["body"] + 9.0)
                        spot = [p.pos[0], p.pos[1], h["mid"] + far] if h["along_x"] else [h["mid"] + far, p.pos[1], p.pos[2]]
                        self.send(brain, mind, spot, moment, 1.2, "getting out from under her")
                    break
                if moment < mind.get("coil_until", 0.0):
                    break
                u, _v = self.span(h, p.pos)
                end = h["a"] - 6.0 if u < (h["a"] + h["b"]) / 2.0 else h["b"] + 6.0
                x, z = (end + h["origin"], h["mid"]) if h["along_x"] else (h["mid"], end + h["origin"])
                spot = [x, w._ground_at(x, z, 12.0), z]
                self.send(brain, mind, spot, moment, 1.4, "getting off the serpent's back before it goes")
                w.callout(brain, ["she's going down", "get off the hump", "it's sinking!", "jump!"], "pb_coils",
                          chance=0.4, every=25.0)
                break
            # the breath before a sneeze: out of the way of it
            if self.sneeze is not None and moment >= mind.get("coil_until", 0.0) and not self.at_nose(p.pos) and \
                    self.in_gust(p.pos, self.sneeze["aim"]) > 0.35:
                mind["coil_until"] = self.sneeze["at"] + 0.3
                if brain.rng.random() > 0.25 + brain.skill * 0.5:
                    continue
                spot = self.lee(brain)
                if spot is not None:
                    self.send(brain, mind, spot, moment, max(0.4, self.sneeze["at"] - moment), "getting out of her sneeze")

    def send(self, brain, mind: Dict[str, Any], spot: List[float], moment: float, seconds: float, why: str) -> None:
        brain.waypoints = [spot]
        brain.dest_key = "pb_coil"
        brain.repath_at = moment + 1.0
        mind["dodge_until"] = moment + seconds
        mind["coil_until"] = moment + seconds
        self.w.doing(brain, why)

    def lee(self, brain) -> Optional[List[float]]:
        """Somewhere close with something solid between it and her nose."""
        w = self.w
        p = brain.p
        for r in (5.0, 10.0):
            for k in range(8):
                a = k * math.tau / 8.0
                x, z = p.pos[0] + math.sin(a) * r, p.pos[2] + math.cos(a) * r
                y = w._floor_under(x, p.pos[1] + 2.0, z)
                if y is None or abs(y - p.pos[1]) > 2.0:
                    continue
                if not w.line_of_sight(self.snout, [x, y + 3.2, z]):
                    return [x, y, z]
        return None

    def bot_job(self, brain, mind: Dict[str, Any], moment: float, item: Optional[Dict[str, Any]]) -> bool:
        w = self.w
        p = brain.p
        if item is not None:
            return False
        # ---- up on her nose with nothing in hand: the feather
        if p.pid in self.tickling:
            brain.waypoints = []
            w.doing(brain, "tickling the serpent's nose")
            return True
        wants = self.ticklers.get(p.pid, 0.0)
        if self.sneeze is None and moment > self.itchy_at:
            if wants <= moment:
                self.ticklers = {pid: until for pid, until in self.ticklers.items() if until > moment}
                if len(self.ticklers) < 1 and moment >= mind.get("tickle_think", 0.0):
                    mind["tickle_think"] = moment + 9.0
                    near = flat(p.pos, self.nose)
                    if near < 70.0 and brain.rng.random() < 0.16 + 0.2 * brain.t("chaos", 0.1) + (0.2 if near < 30.0 else 0.0):
                        self.ticklers[p.pid] = wants = moment + 22.0
            if wants > moment:
                if self.at_nose(p.pos) and flat(p.pos, self.nose) < TICKLE_REACH - 1.4:
                    brain.waypoints = []
                    p.extra["using"] = True
                    w.use(p, {})
                    w.doing(brain, "tickling the serpent's nose")
                    w.callout(brain, ["watch this", "bless you", "tickle tickle", "stand clear"], "pb_tickle", chance=0.5,
                              every=30.0)
                    return True
                brain.go(list(self.nose), "pb_nose", precise=True)
                w.doing(brain, "off to tickle the serpent's nose")
                return True
        # ---- a hump about to come up close by: ride it
        if self.plan is not None:
            for i in self.humps_of(self.plan["up"]):
                h = self.humps[i]
                if self.up[i] and i not in self.moving:
                    continue
                if i in self.moving:
                    if p.pid in self.moving[i]["aboard"]:
                        brain.waypoints = []
                        w.doing(brain, "riding the serpent up out of the sea")
                        return True
                    continue
                u, v = self.span(h, p.pos)
                if max(h["a"] - u, u - h["b"], abs(v)) > 26.0:
                    continue
                if mind.get("ride") != i:
                    if moment < mind.get("ride_think", 0.0):
                        continue
                    mind["ride_think"] = moment + 12.0
                    if brain.rng.random() > 0.3 + 0.4 * brain.t("chaos", 0.1) + 0.3 * brain.t("explore", 0.2):
                        continue
                    mind["ride"] = i
                mid = (h["a"] + h["b"]) / 2.0 + (p.pid % 5 - 2) * 2.0
                x, z = (mid + h["origin"], h["mid"]) if h["along_x"] else (h["mid"], mid + h["origin"])
                if flat(p.pos, [x, 0.0, z]) < 3.0:
                    brain.waypoints = []
                    w.doing(brain, "waiting for the serpent to come up under them")
                else:
                    brain.go([x, w._floor_under(x, 2.0, z) or BED, z], "pb_ride%d" % i, precise=True)
                    w.doing(brain, "swimming out to ride the serpent")
                return True
        if mind.get("ride") is not None:
            mind["ride"] = None
        return False

    def over(self) -> None:
        """The haul is done: the bots go back to the graph everybody shares."""
        ways = getattr(self.w.bots, "nav", None) if self.w.bots is not None else None
        if isinstance(ways, Ways):
            ways.__dict__["own"] = None

    def bot_urgent(self, brain) -> bool:
        return brain.p.pid in self.tickling or self.ticklers.get(brain.p.pid, 0.0) > engine.now()

    def haul_weight(self, pos: Sequence[float], p) -> float:
        """Nothing on a hump that is about to go is worth it."""
        if self.plan is None:
            return 1.0
        for i in self.humps_of(self.plan["down"]):
            if (self.up[i] or i in self.moving) and self.atop(self.humps[i], pos, 1.0) and pos[1] > self.w.water_y:
                return 0.15
        return 1.0

    # -------------------------------------------------------------- the client
    def lies(self) -> int:
        """Which humps are up, a bit each."""
        return sum(1 << i for i, up in self.up.items() if up)

    def snapshot(self) -> Any:
        out: Dict[str, Any] = {"u": self.lies()}
        if self.look:
            out["lk"] = self.look
        if self.tickling:
            pid, t = max(self.tickling.items(), key=lambda e: e[1])
            out["tk"] = [pid, round(min(1.0, t / TICKLE_SECONDS), 2)]
        wait = self.itchy_at - engine.now()
        if wait > 0.0:
            out["it"] = round(wait, 1)
        return out

    def join(self, player) -> None:
        moment = engine.now()
        player.send({"t": "pbx", "k": "tw_coils", "s": "state", "up": [i for i, up in self.up.items() if up],
                     "mv": [[i, int(mv["up"]), round(moment - mv["t0"], 2)] for i, mv in self.moving.items()], "t": MOVE,
                     "plan": {"down": self.humps_of(self.plan["down"]), "up": self.humps_of(self.plan["up"])}
                     if self.plan is not None else None, "on": int(self.on_now)})
