"""Xochi Gardens' twist: the drift (app/game/maps/events/plunder_bay/xochi.py).

Five flower gardens float in five lanes of water across the island, each
moored at a dock: the west one, the middle one or the east one.  Two or three
times in a haul the conch sounds.  Under the lake the Old One turns over in
its sleep, and the gardens come loose.

Loose, a garden goes where it is pushed.  Everybody aboard pushes towards
their own ship: a pair of hands counts one, and somebody working one of its
two striped poles (hold E beside it) counts three.  The crew with more of them
aboard moves it, the faster the more it has over; level, it lies still and the
two crews settle it among themselves; empty, it goes with the current, towards
the crew that is behind.  Whatever is on it goes with it -- people, treasure,
an X and the chest under it -- and whatever it meets in the water it scoops up
onto its deck.  A garden brought to a crew's own dock, from as far as the
middle at least, throws its harvest into the air, and the riders who brought
it home have earned it.

When the water is still again every garden eases in to the nearest dock and
stays there until the next conch, so the lake is never the same twice.

How it is done.  The map has each garden as a switchable solid (``garden0``
to ``garden4``) where it is moored at the start.  As the haul begins this
twist switches them off and answers for them itself: their blocks, moved to
wherever each garden is now, are added to what the world finds when it asks
what is solid near a place (``_near``).  The browsers do the same from the
snapshots (static/js/worlds/plunder_bay/xochi.js): a garden is at ``x`` along
its lane, going at ``v``.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ....bots import body
from ... import plunder_twists
from ...plunder_twists import Twist, flat

# how fast a garden goes with so many pairs of hands more aboard than the
# other crew has, with nobody aboard at all, and on its way in to a dock
SPEEDS = (0.0, 4.6, 6.0, 7.2, 8.2, 8.8)
CURRENT = 2.4
MOORING = 6.0
GATHER = 4.5                # how quickly it picks up and loses way
POLE_COUNTS = 3             # what somebody working a pole is worth
POLE_REACH = 3.6
HOME_FROM = 40.0            # it has to have come this far to be a harvest
ABOARD = 0.35               # feet this far under the deck are not on it
TALL = 12.5                 # ... nor anything this high over it
HARVEST = ("bar", "pouch", "pouch")
HARVEST_BEST = ("gem", "bar", "pouch")       # brought in by three or more
SIDE = {"red": -1.0, "blue": 1.0}            # where each crew's own dock is
STATES = ("moored", "warned", "loose", "mooring")


def smooth(f: float) -> float:
    f = 0.0 if f < 0.0 else (1.0 if f > 1.0 else f)
    return f * f * (3.0 - 2.0 * f)


class Garden:
    """One garden: where it is, how fast it goes, what it is made of."""

    __slots__ = ("i", "key", "name", "said", "side", "mid", "at", "z_at", "x", "z", "v", "boxes", "now", "lo", "hi", "digs",
                 "loots", "hands", "crew", "since", "dock")

    def __init__(self, i: int, info: Dict[str, Any], boxes: Sequence[Any]):
        self.i = i
        self.key = info["key"]
        self.name, self.said = info["name"], info["said"]
        self.side, self.mid = float(info["side"]), float(info["mid"])
        self.at = float(info["at"])         # where the map moored it
        self.z_at = 0.0
        self.x, self.z, self.v = self.at, 0.0, 0.0
        self.boxes = [(tuple(lo), tuple(hi)) for lo, hi in boxes]
        self.now: List[Tuple[List[float], List[float]]] = []
        self.lo = [min(b[0][k] for b in self.boxes) for k in range(3)]
        self.hi = [max(b[1][k] for b in self.boxes) for k in range(3)]
        self.digs, self.loots = list(info["digs"]), list(info["loots"])
        self.hands = {"red": 0, "blue": 0}
        self.crew: Dict[str, List[Any]] = {"red": [], "blue": []}
        self.since = self.x                 # where its harvest was last counted from
        self.dock = self.x


def _tests_moved(c: Dict[str, int]) -> bool:
    return c.get("drift_ons", 0) >= 1 and c.get("drift_way", 0) >= 60


def _tests_crewed(c: Dict[str, int]) -> bool:
    return c.get("drift_boarded", 0) >= 2 and c.get("drift_poled", 0) >= 1


@plunder_twists.register
class Drift(Twist):
    kind = "drift"
    title = "the drift"
    tests = (("the gardens come loose and go somewhere", _tests_moved,
              lambda c: "%d drifts, %d units in all, %d brought home" % (
                  c.get("drift_ons", 0), c.get("drift_way", 0), c.get("drift_homes", 0))),
             ("crews board them and work the poles", _tests_crewed,
              lambda c: "%d boarded, %d at a pole, %d scooped up, %d pieces of treasure along" % (
                  c.get("drift_boarded", 0), c.get("drift_poled", 0), c.get("drift_scoops", 0),
                  c.get("drift_cargo", 0))))

    # --------------------------------------------------------------- the haul
    def setup(self, area, extra, points) -> None:
        super().setup(area, extra, points)
        drift = extra["drift"]
        self.cx, self.cz = area["centre"][0], area["centre"][2]
        self.flat, self.bend = float(drift["flat"]), float(drift["bend"])
        self.hx, self.hz = (float(v) for v in drift["half"])
        self.deck = float(drift["deck"])
        self.poles = [(float(a), float(c)) for a, c in drift["poles"]]
        self.docks = [float(v) for v in drift["docks"]]
        self.end = max(self.docks)
        solid = area.get("dynamic") or {}
        self.gardens = [Garden(i, info, solid[info["key"]]["boxes"]) for i, info in enumerate(drift["gardens"])]
        for g in self.gardens:
            g.z_at = g.z = self._lane(g, g.x)
            self._put(g)
        self.afloat = False                 # the map's own solids still stand for them
        self.state = 0
        self.still = True
        self.way = 0.0
        self.parties: Dict[int, int] = {}   # bot -> the garden it is off to
        self.next_muster = 0.0
        self.warned_at = 0.0

    def _lane(self, g: Garden, x: float) -> float:
        """The z of a lane's middle line at ``x`` (as the map's lane_z)."""
        return g.side + (g.mid - g.side) * smooth((self.bend - abs(x)) / (self.bend - self.flat))

    def _put(self, g: Garden) -> None:
        """The garden's blocks where it is now."""
        dx, dz = g.x - g.at, g.z - g.z_at
        g.now = [([lo[0] + dx, lo[1], lo[2] + dz], [hi[0] + dx, hi[1], hi[2] + dz]) for lo, hi in g.boxes]

    def _near(self, lo: Sequence[float], hi: Sequence[float]):
        """What is solid near a place, the gardens where they are among it.
        (In the world's own place of the same name while this haul lasts.)"""
        w = self.w
        out = type(w)._colliders_near(w, lo, hi)
        if w.tw is not self or not self.afloat:
            w.__dict__.pop("_colliders_near", None)
            return out
        more = []
        for g in self.gardens:
            dx, dz = g.x - g.at, g.z - g.z_at
            if hi[0] < g.lo[0] + dx or lo[0] > g.hi[0] + dx or hi[2] < g.lo[2] + dz or lo[2] > g.hi[2] + dz \
                    or hi[1] < g.lo[1] or lo[1] > g.hi[1]:
                continue
            for b in g.now:
                if b[0][0] <= hi[0] and b[1][0] >= lo[0] and b[0][1] <= hi[1] and b[1][1] >= lo[1] \
                        and b[0][2] <= hi[2] and b[1][2] >= lo[2]:
                    more.append(b)
        return out + more if more else out

    def _cast_off(self) -> None:
        """From here on the gardens are this twist's, not the map's."""
        self.afloat = True
        self.w._colliders_near = self._near
        self.w.set_dynamic_keys([g.key for g in self.gardens], False)

    # ------------------------------------------------------------- on and off
    def on(self, moment: float) -> None:
        self.count("drift_ons")
        for g in self.gardens:
            g.since = g.x

    def off(self, moment: float) -> None:
        for p in self.w.players.values():
            p.extra.pop("pb_pole", None)
        for g in self.gardens:
            # a garden between docks goes in to the nearer one -- or on to the
            # one it was heading for, if it has way on it
            lead = g.x + g.v * 1.6
            g.dock = min(self.docks, key=lambda d: abs(d - lead))

    def tick(self, dt: float, moment: float) -> None:
        if not self.afloat:
            self._cast_off()
        tw = self.w.twist
        if self.on_now:
            self.state = 2
        elif tw.get("warned"):
            self.state = 1
        else:
            self.state = 0 if self.still else 3
        if self.state == 2:
            self._loose(dt, moment)
        elif not self.still:
            self._moor(dt, moment)

    def _loose(self, dt: float, moment: float) -> None:
        w = self.w
        self.still = False
        behind = {"red": -1.0, "blue": 1.0}.get(
            "red" if w.points.get("red", 0) < w.points.get("blue", 0) else
            ("blue" if w.points.get("blue", 0) < w.points.get("red", 0) else ""), 0.0)
        for g in self.gardens:
            self._count_hands(g)
            over = g.hands["blue"] - g.hands["red"]
            if over:
                want = math.copysign(SPEEDS[min(abs(over), len(SPEEDS) - 1)], over)
            elif g.hands["red"]:
                want = 0.0
            else:
                want = CURRENT * (behind or (1.0 if g.i % 2 else -1.0))
            self._sail(g, want, dt)
            self._home(g, moment)
        self._after(moment)

    def _moor(self, dt: float, moment: float) -> None:
        """Every garden in to its dock."""
        still = True
        for g in self.gardens:
            gap = g.dock - g.x
            if abs(gap) < 0.02 and abs(g.v) < 0.5:
                if g.x != g.dock or g.v:
                    self._shift(g, g.dock - g.x)
                    g.v = 0.0
                continue
            still = False
            want = math.copysign(min(MOORING, math.sqrt(2.0 * GATHER * 0.8 * abs(gap)) + 0.15), gap)
            self._sail(g, want, dt, g.dock)
        self._after(moment)
        self.still = still

    def _sail(self, g: Garden, want: float, dt: float, stop: Optional[float] = None) -> None:
        """One tick of a garden under way: it gathers way and loses it, and
        slows for the end of its lane."""
        end = self.end if want > 0 or (not want and g.v > 0) else -self.end
        if stop is None:
            room = abs(end - g.x)
            limit = math.sqrt(2.0 * GATHER * room)
            want = max(-limit, min(limit, want))
        step = GATHER * (1.6 if want * g.v < 0 or stop is not None else 1.0) * dt
        g.v += max(-step, min(step, want - g.v))
        move = g.v * dt
        if stop is not None and (stop - g.x) * (stop - g.x - move) <= 0:
            move = stop - g.x
        x = max(-self.end, min(self.end, g.x + move))
        if abs(x) >= self.end and g.v * x > 0:
            g.v = 0.0
        if x != g.x:
            self._shift(g, x - g.x)

    # ------------------------------------------------------ what goes with it
    def _on_deck(self, g: Garden, pos: Sequence[float], pad: float = 0.0) -> bool:
        return abs(pos[0] - self.cx - g.x) <= self.hx + pad and abs(pos[2] - self.cz - g.z) <= self.hz + pad and \
            self.deck - ABOARD <= pos[1] <= self.deck + TALL

    def _count_hands(self, g: Garden) -> None:
        g.hands = {"red": 0, "blue": 0}
        g.crew = {"red": [], "blue": []}
        for p in self.w.playing():
            if p.team not in g.hands or not self._on_deck(g, p.pos, 1.6):
                continue
            worth = 1
            if p.extra.get("pb_pole") == g.i:
                if p.extra.get("using") and self._pole(g, p.pos) is not None:
                    worth = POLE_COUNTS
                else:
                    p.extra.pop("pb_pole", None)
            g.hands[p.team] += worth
            g.crew[p.team].append(p)

    def _shift(self, g: Garden, dx: float) -> None:
        """Move a garden ``dx`` along its lane, and everything on it."""
        w = self.w
        x0, z0 = g.x, g.z
        x1 = x0 + dx
        z1 = self._lane(g, x1)
        dz = z1 - z0
        riders = []
        if w.bots is not None:
            for brain in w.bots.brains.values():
                p = brain.p
                if p.alive and self._on_deck(g, p.pos, 1.15):
                    riders.append(brain)
        cargo = [item for item in w.items.values() if item["state"] == "ground" and self._on_deck(g, item["p"], 0.3)]
        g.x, g.z = x1, z1
        self._put(g)
        self.way += abs(dx)
        for brain in riders:
            p = brain.p
            p.pos[0] += dx
            p.pos[2] += dz
            brain.ground = [brain.ground[0] + dx, brain.ground[1], brain.ground[2] + dz]
            if brain.dest_key.startswith("pb_deck"):
                for point in brain.waypoints:
                    point[0] += dx
                    point[2] += dz
        for item in cargo:
            at = item["p"]
            item["p"] = [at[0] + dx, at[1], at[2] + dz]
        for i in g.digs:
            at = w.digs[i]["p"]
            w.digs[i]["p"] = [at[0] + dx, at[1], at[2] + dz]
        for k in g.loots:
            at = w.spots[k]["p"]
            w.spots[k]["p"] = [at[0] + dx, at[1], at[2] + dz]
        if w.bots is not None:
            for brain in w.bots.brains.values():
                if brain.p.alive:
                    self._clear(g, brain)

    def _clear(self, g: Garden, brain) -> None:
        """A body a garden has just run into: aside if it was only brushed,
        otherwise up onto it."""
        p = brain.p
        x, y, z = p.pos
        gx, gz = self.cx + g.x, self.cz + g.z
        if abs(x - gx) > self.hx + 2.0 or abs(z - gz) > self.hz + 2.0 or y > self.deck + TALL or y < self.deck - 5.0:
            return
        over = [b for b in g.now if body._overlaps(b, x - body.HALF_W, x + body.HALF_W, y + 0.05, y + body.HEIGHT,
                                                  z - body.HALF_D, z + body.HALF_D)]
        if not over:
            return
        near = self.w._colliders_near([x - 4.0, y - 3.0, z - 4.0], [x + 4.0, y + 14.0, z + 4.0])
        spots = []
        if abs(z - gz) > self.hz - 0.3:
            spots.append([x, y, gz + math.copysign(self.hz + body.HALF_D + 0.02, z - gz)])
        for top in sorted({b[1][1] for b in over}):
            if y < top <= y + 4.0:
                spots.append([x, top + 0.02, z])
        ahead = 1.0 if x > gx else -1.0
        spots.append([gx + ahead * (self.hx - 1.9), self.deck + 0.02, max(gz - 3.2, min(gz + 3.2, z))])
        spots.append([gx + ahead * (self.hx + body.HALF_W + 0.05), y, z])
        for spot in spots:
            if not body.blocked(near, *spot):
                if spot[1] > y + 0.5:
                    self.count("drift_scoops")
                p.pos[0], p.pos[1], p.pos[2] = spot
                brain.airborne = False
                brain.vy = 0.0
                brain.ground = list(spot)
                brain.repath_at = 0.0
                return

    def _after(self, moment: float) -> None:
        """Once the gardens have moved: treasure lying in the water comes up
        onto whichever has come over it, and nothing is left hanging where a
        garden was."""
        w = self.w
        for item in w.items.values():
            if item["state"] != "ground":
                continue
            x, y, z = item["p"]
            if y > self.deck + 2.0 or abs(x - self.cx) > self.end + self.hx + 2.0:
                continue
            on = None
            for g in self.gardens:
                if abs(x - self.cx - g.x) <= self.hx and abs(z - self.cz - g.z) <= self.hz:
                    on = g
                    break
            if on is not None:
                if y < self.deck - ABOARD:
                    floor = w._floor_under(x, self.deck + 1.6, z)
                    item["p"] = [x, self.deck if floor is None else max(self.deck, floor), z]
                    item["spot"] = item["spot"] if item["spot"] in on.loots else self._off_spot(item, moment)
                    self.count("drift_cargo")
                    w.items_dirty = True
            elif y > -0.5 and any(abs(z - self.cz - self._lane(g, x - self.cx)) <= self.hz - 0.1 for g in self.gardens):
                floor = w._floor_under(x, y + 0.2, z)
                if floor is not None and floor < y - 0.3:
                    item["p"] = [x, floor, z]
                    w.items_dirty = True
        if w.bots is not None:
            # nobody is left standing on air where a garden was
            for brain in w.bots.brains.values():
                p = brain.p
                if not p.alive or brain.airborne or not -0.2 < p.pos[1] < self.deck + TALL or abs(p.pos[0] - self.cx) > 80.0:
                    continue
                x, y, z = p.pos
                near = w._colliders_near([x - 1.3, y - 0.5, z - 1.0], [x + 1.3, y + 0.2, z + 1.0])
                if not body.supported(near, x, y, z, 0.25):
                    brain.airborne = True
        whole = int(self.way)
        if whole:
            self.way -= whole
            self.count("drift_way", whole)

    def _off_spot(self, item: Dict[str, Any], moment: float) -> int:
        self.unspot(item, moment)
        return item["spot"]

    # ------------------------------------------------------------- brought home
    def _home(self, g: Garden, moment: float) -> None:
        if abs(g.x) < self.end - 0.05 or abs(g.x - g.since) < HOME_FROM:
            return
        team = "blue" if g.x > 0 else "red"
        g.since = g.x
        crew = g.crew.get(team) or []
        if not crew:
            return
        w = self.w
        self.count("drift_homes")
        kinds = HARVEST_BEST if len(crew) >= 3 else HARVEST
        x, z = self.cx + g.x, self.cz + g.z
        for k, kind in enumerate(kinds):
            a = k * 2.0 * math.pi / len(kinds) + w.rng.uniform(-0.3, 0.3)
            to = [x + math.cos(a) * 9.6, self.deck, z + math.sin(a) * 2.6]
            item = w._new_item(kind, [x, self.deck + 1.4, z], "harvest")
            item["feat"] = True
            w._launch(item, [x + 0.9 * math.cos(a), self.deck + 1.6, z + 0.9 * math.sin(a)],
                      plunder_twists.ballistic([x, self.deck + 1.6, z], to, 1.15 + 0.12 * k), moment)
        for p in crew:
            w.badge(p, "pb_gardens")
        who = max(crew, key=lambda p: (p.brain is None, p.extra.get("pb_pole") == g.i))
        self.say("home", i=g.i, team=team, by=[p.pid for p in crew][:6], p=[round(x, 2), self.deck, round(z, 2)])
        w._event("pb_garden_home", who, team, what=g.said)
        for p in crew:
            if p.brain is not None and w.callout(p.brain, ["garden's home", "we brought it home", "flowers for everybody",
                                                           "land ahoy"], "pb_garden", chance=0.6, every=30.0, team=True):
                break

    # ----------------------------------------------------------------- hold E
    def _pole(self, g: Garden, pos: Sequence[float]) -> Optional[int]:
        """Which of a garden's poles is within reach."""
        if abs(pos[1] - self.deck) > 2.4:
            return None
        for k, (px, pz) in enumerate(self.poles):
            if math.hypot(pos[0] - self.cx - g.x - px, pos[2] - self.cz - g.z - pz) <= POLE_REACH:
                return k
        return None

    def use(self, player, moment: float) -> bool:
        if not self.on_now:
            return False
        for g in self.gardens:
            if self._on_deck(g, player.pos, 1.6) and self._pole(g, player.pos) is not None:
                if player.extra.get("pb_pole") != g.i:
                    player.extra["pb_pole"] = g.i
                    self.count("drift_poled")
                    self.say("pole", id=player.pid, i=g.i)
                return True
        return False

    def unuse(self, player) -> None:
        if player.extra.pop("pb_pole", None) is not None:
            self.say("pole", id=player.pid, i=-1)

    # --------------------------------------------------------------- the bots
    def _muster(self, moment: float) -> None:
        """Every couple of seconds: which bots make for which garden.  Two or
        three to a garden, no more than half of a crew, the gardens that are
        furthest from home and nearest to somebody first."""
        w = self.w
        self.next_muster = moment + 1.6
        brains = {b.p.pid: b for b in self.bots()}
        self.parties = {pid: i for pid, i in self.parties.items() if pid in brains}
        for team, side in SIDE.items():
            crew = [b for b in brains.values() if b.p.team == team]
            if not crew:
                continue
            free = [b for b in crew if b.p.pid not in self.parties and w._carried(b.p) is None and not b.p.extra.get("pb_act")]
            room = max(2, int(len(crew) * 0.55)) - (len(crew) - len([b for b in crew if b.p.pid not in self.parties]))
            want = []
            for g in self.gardens:
                away = self.end - g.x * side                  # how far it is from this crew's dock
                rivals = g.hands["red" if team == "blue" else "blue"]
                if away < 2.0 and not rivals:
                    continue
                posted = sum(1 for pid, i in self.parties.items() if i == g.i and brains[pid].p.team == team)
                need = (3 if rivals else 2) - posted
                if need <= 0 or not free:
                    continue
                close = min(flat(b.p.pos, [self.cx + g.x, 0.0, self.cz + g.z]) for b in free)
                want.append((close - 0.35 * away - (30.0 if posted else 0.0), g, need))
            for _, g, need in sorted(want, key=lambda row: row[0]):
                spot = [self.cx + g.x, 0.0, self.cz + g.z]
                for b in sorted(free, key=lambda b: flat(b.p.pos, spot))[:need]:
                    if room <= 0 or flat(b.p.pos, spot) > 110.0:
                        break
                    self.parties[b.p.pid] = g.i
                    free.remove(b)
                    room -= 1

    def bot_tick(self, moment: float) -> None:
        if self.state not in (1, 2):
            if self.parties:
                self.parties = {}
            return
        if moment >= self.next_muster:
            if self.state == 1:
                for g in self.gardens:
                    self._count_hands(g)
            self._muster(moment)

    def bot_job(self, brain, mind, moment, item) -> bool:
        p = brain.p
        if self.state not in (1, 2):
            return False
        mine = self.parties.get(p.pid)
        aboard = next((g for g in self.gardens if self._on_deck(g, p.pos, 1.15)), None)
        side = SIDE.get(p.team, 1.0)
        if item is not None:
            # treasure in hand, and a garden under them that is going home: ride it
            if aboard is not None and self.state == 2 and aboard.v * side > 1.5 and self.end - aboard.x * side > 10.0:
                brain.waypoints = []
                self.w.doing(brain, "riding %s home with the treasure" % aboard.said)
                return True
            self.parties.pop(p.pid, None)
            return False
        if mine is None:
            return False
        g = self.gardens[mine]
        rivals = g.crew["red" if p.team == "blue" else "blue"]
        if self.end - g.x * side < 0.6 and not rivals and self.state == 2:
            self.parties.pop(p.pid, None)            # it is home: back to the digging
            return False
        if aboard is not g:
            self._board(brain, g, moment)
            return True
        if not mind.get("drift_aboard"):
            mind["drift_aboard"] = True
            self.count("drift_boarded")
        self._crew(brain, g, rivals, moment)
        return True

    def _board(self, brain, g: Garden, moment: float) -> None:
        """To the bank beside one end of a garden, and step across."""
        p = brain.p
        self.w._mind(p)["drift_aboard"] = False
        gx, gz = self.cx + g.x + g.v * 0.9, self.cz + g.z
        side = 1.0 if p.pos[2] >= gz else -1.0
        end = 1.0 if p.pos[0] >= gx else -1.0
        bank = [gx + end * 9.9, self.deck - 1.0, gz + side * (self.hz + 2.1)]
        self.w.doing(brain, "making for %s" % g.said)
        off = max(abs(p.pos[2] - gz) - self.hz, abs(p.pos[0] - self.cx - g.x) - self.hx)
        if off < 5.0 and p.pos[1] > self.deck - 3.2 and flat(p.pos, bank) < 9.0:
            brain.waypoints = [[gx + end * 9.9, self.deck, gz + side * 4.4]]
            brain.dest_key = "pb_step"
            brain.repath_at = moment + 0.4
            return
        brain.go(bank, "pb_board%d" % g.i, precise=True)
        if self.state == 1:
            self.w.callout(brain, ["the gardens are coming loose", "to the gardens", "all aboard", "grab a garden"], "pb_drift",
                           chance=0.35, every=60.0, team=True)

    def _crew(self, brain, g: Garden, rivals: Sequence[Any], moment: float) -> None:
        """Aboard: one to each pole, the rest keep the deck."""
        w = self.w
        p = brain.p
        mates = sorted(pid for pid, i in self.parties.items() if i == g.i and w.players[pid].team == p.team)
        place = mates.index(p.pid) if p.pid in mates else 2
        gx, gz = self.cx + g.x, self.cz + g.z
        if place > 1:
            stand = [gx + 4.4 * (1.0 if p.pid % 2 else -1.0), self.deck, gz]
            if flat(p.pos, stand) > 1.5:
                self._walk(brain, g, stand, moment)
            else:
                brain.waypoints = []
            w.doing(brain, "keeping the deck of %s" % g.said)
            return
        px, pz = self.poles[place]
        stand = [gx + px, self.deck, gz + pz - math.copysign(2.6, pz)]
        if flat(p.pos, stand) > 1.3:
            p.extra.pop("using", None)
            self._walk(brain, g, stand, moment)
            w.doing(brain, "going to a pole on %s" % g.said)
            return
        brain.waypoints = []
        if brain.target is None:
            p.yaw = math.atan2(px, pz)
        if self.state == 2:
            p.extra["using"] = True
            w.use(p, {})
            w.doing(brain, "poling %s home" % g.said)
            w.callout(brain, ["push", "heave", "row row", "she's moving", "keep pushing"], "pb_pole", chance=0.2, every=35.0, team=True)
        else:
            w.doing(brain, "waiting at a pole on %s" % g.said)

    def _walk(self, brain, g: Garden, to: Sequence[float], moment: float) -> None:
        """Across a deck: down the middle of it, where nothing grows."""
        p = brain.p
        gx, gz = self.cx + g.x, self.cz + g.z
        points = []
        if (p.pos[0] - gx) * (to[0] - gx) < 0 or abs(p.pos[0] - gx) < 8.4 and abs(p.pos[2] - gz) > 1.6:
            points.append([p.pos[0], self.deck, gz])
            points.append([to[0], self.deck, gz])
        points.append([to[0], self.deck, to[2]])
        brain.waypoints = points
        brain.dest_key = "pb_deck%d" % g.i
        brain.repath_at = moment + 0.6

    def bot_urgent(self, brain) -> bool:
        if self.state not in (1, 2):
            return False
        mine = self.parties.get(brain.p.pid)
        if mine is None:
            return False
        rivals = self.gardens[mine].crew["red" if brain.p.team == "blue" else "blue"]
        # somebody else's hands aboard: that has to be seen to first
        return not rivals

    def haul_weight(self, pos: Sequence[float], p) -> float:
        if self.still:
            return 1.0
        for g in self.gardens:
            if self._on_deck(g, pos, 0.5):
                if self._on_deck(g, p.pos, 1.0):
                    return 2.5
                return 0.9 if abs(g.v) < 0.5 and min(abs(g.x - d) for d in self.docks) < 2.0 else 0.15
        return 1.0

    # ------------------------------------------------------------- the client
    def snapshot(self) -> Any:
        out: List[Any] = [self.state]
        for g in self.gardens:
            out.append([round(g.x, 2), round(g.v, 2), g.hands["red"], g.hands["blue"]] if self.state >= 2 else [round(g.x, 2)])
        return out
