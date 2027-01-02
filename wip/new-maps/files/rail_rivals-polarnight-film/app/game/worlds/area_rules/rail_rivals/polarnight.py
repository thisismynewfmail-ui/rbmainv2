"""Polar Night Line's twist, ``thinice``: the ice counts heads.

Three stretches of each line run over clear, thin ice (``extra["thinice"]``:
``stretches[lane]``, each ``d0``, ``d1`` and ``name``).  While a cart is on
one, everybody near it is a load on that ice, whichever company they work
for:

* as many as it bears (two) are nothing, and cracks close up again;
* one too many cracks it, and the cracks run so far and no further;
* two too many put the cart through it in a few seconds, more sooner.

The ice opens under the cart (its ``pieces``, which are switchable solids,
with the rails and sleepers frozen into them), the cart sits in the slush,
and everybody who stood round it is thrown up, soaked, and slow for a while
-- the raiders who jumped on it as well.  Nobody dies of it.  The company
winches its cart out by holding E beside it: the more hands the quicker.
What freezes over behind the winch is thick, so a cart is not put through
twice in the same breath.

A sledge of planks (``points["planks"]``) stands by every stretch.  Anybody
can take a load of them (hold E), carry it, and lay it along a third of a
stretch of their own line; for a while that third bears a crowd.

So a big crew is for thick ice, two are for thin, and a raider on the other
company's thin ice is worth three anywhere else.  The bots know all of it:
the two nearest stay on the cart, everybody else stands off at a distance
and keeps the raiders away from it, raiders pile on theirs, and somebody is
usually walking over with planks.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from ...rail_twists import Twist, flat, now, register

LOAD_R = 11.0                # this near a cart you are standing on its ice
LOAD_DY = 6.0
BEARS = 2                    # what the bare ice carries without a murmur
PLANKED = 6                  # ... and with planks over it
CRACK_IN = 5.0               # seconds one too many takes to run the cracks out
CRACK_TO = 0.4               # ... and how far towards breaking they run
BREAK_IN = 3.2               # seconds two too many take to put the cart through
QUICKER = 0.28               # and how much quicker each one more makes it
HEAL_IN = 4.0                # seconds cracks take to freeze over again
HOLE = 6.5                   # the ice opens this far before and behind the cart
SOAKED = 4.5                 # seconds somebody who went in is slow for
SOAKED_PACE = 0.55
SLUSH_PACE = 0.7             # wading about in the hole
WINCH_R = 9.5
WINCH_WORK = 11.0            # seconds one pair of hands takes to winch a cart out
HANDS = (0.35, 1.0, 1.7, 2.25, 2.7)   # the winch's pace by hands on it (none: it is ratcheting up by itself)
DOWN_MIN = 3.0               # a cart is never out again sooner than this
THICK_D = 20.0               # fresh ice behind a winch is thick for this far ...
THICK_T = 16.0               # ... or this long
RUNS = 3                     # a stretch takes this many loads of planks
PLANK_TIME = 45.0
SLEDGE_R = 6.5
SLEDGE_HOLD = 0.7
LAY_HOLD = 1.1
LAY_OFF = 12.5               # planks are laid from the ice itself
CRACK_SAID = 18.0            # seconds between two alarms about the same cart
STAND_OFF = 17.0             # where a bot waits while two others push


@register
class ThinIce(Twist):
    kind = "thinice"
    welcome = ("Where the ice is clear it is THIN (black and yellow flags): two at a cart, no more. Crowd THEIR cart to sink "
               "it, hold E beside yours to winch it out, and lay planks from the sledges so yours can take a crowd.")
    jobs = ("winched", "planks", "ice_breaks", "ice_clean")
    award = ("ice_breaks", "Icebreaker", "put %d carts through the ice")
    continuous = ("winch_ice",)
    job_lines = {"winch_ice": ["on the winch", "winching us out", "hold E at the cart"],
                 "sledge": ["getting planks", "planks for the thin ice", "fetching wood"],
                 "stand_off": ["standing off, its thin", "two on the cart only", "giving it room"],
                 "pile_on": ["everyone on their ice", "jump on it", "sinking their cart"]}

    # ------------------------------------------------------------ round
    def setup(self, area, extra, points, moment):
        ice = extra.get("thinice") or {}
        self.top = float(ice.get("top") or 0.0)
        self.stretches: Dict[str, List[Dict[str, Any]]] = {
            lane: [dict(s) for s in rows] for lane, rows in (ice.get("stretches") or {}).items()}
        self.pieces: Dict[str, List[Dict[str, Any]]] = {
            lane: [dict(p) for p in rows] for lane, rows in (ice.get("pieces") or {}).items()}
        self.sledges = [{"p": list(m["p"]), "lane": m.get("lane", ""), "s": int(m.get("stretch", 0))}
                        for m in points.get("planks", [])]
        self.rows: Dict[str, Dict[str, Any]] = {lane: self._row() for lane in self.stretches}
        self.planks: Dict[Tuple[str, int, int], float] = {}
        self.wet: Dict[int, float] = {}
        self.cracks = self.breaks = self.outs = self.laid = self.clean = 0
        self.w.set_dynamic_keys([p["key"] for rows in self.pieces.values() for p in rows], True)

    @staticmethod
    def _row() -> Dict[str, Any]:
        """One line's ice: which stretch its cart is on, how many are on it
        and how far it has cracked; the hole the cart is in, if it is."""
        return {"s": -1, "n": 0, "cap": BEARS, "strain": 0.0, "sunk": None, "said": -99.0, "thick_d": -1.0, "thick_t": 0.0,
                "broke": False, "by": {}, "sent": None, "sent_at": 0.0, "crew": set(), "crew_at": 0.0}

    # ------------------------------------------------------------ the ice
    def stretch_at(self, lane: str, d: float, short: float = 0.0) -> int:
        """Which thin stretch of a line ``d`` is on (or within ``short`` of
        coming to), or -1."""
        for i, s in enumerate(self.stretches.get(lane, [])):
            if s["d0"] - short <= d <= s["d1"]:
                return i
        return -1

    def run_at(self, lane: str, s: int, d: float) -> int:
        row = self.stretches[lane][s]
        return max(0, min(RUNS - 1, int((d - row["d0"]) / max(0.1, row["d1"] - row["d0"]) * RUNS)))

    def run_mid(self, lane: str, s: int, r: int) -> float:
        row = self.stretches[lane][s]
        return row["d0"] + (row["d1"] - row["d0"]) * (r + 0.5) / RUNS

    def planked(self, lane: str, s: int, r: int, moment: float) -> float:
        """Seconds the planks over a run of a stretch have left."""
        return max(0.0, self.planks.get((lane, s, r), 0.0) - moment)

    def bodies(self, cart, playing: Sequence[Any]) -> List[Any]:
        at = cart.pos()
        return [p for p in playing if p.alive and abs(p.pos[1] - at[1]) <= LOAD_DY and flat(p.pos, at) <= LOAD_R]

    def tick(self, playing, dt, moment):
        for key in [k for k, until in self.planks.items() if until <= moment]:
            del self.planks[key]
        for lane, row in self.rows.items():
            cart = self.cart_on(lane)
            if cart is not None:
                self._ice(lane, row, cart, playing, dt, moment)

    def _ice(self, lane, row, cart, playing, dt, moment):
        if row["sunk"] is not None:
            self._winch(lane, row, cart, playing, dt, moment)
            self._tell(lane, row, moment)
            return
        s = self.stretch_at(lane, cart.d)
        if s != row["s"]:
            if row["s"] >= 0:
                self._over(lane, row, cart)
            row.update({"s": s, "n": 0, "strain": 0.0, "broke": False, "by": {}})
        if s < 0:
            self._tell(lane, row, moment)
            return
        for pid in cart.pushers:
            row["by"][pid] = row["by"].get(pid, 0.0) + cart.speed * dt
        crowd = self.bodies(cart, playing)
        row["n"] = len(crowd)
        row["cap"] = PLANKED if self.planked(lane, s, self.run_at(lane, s, cart.d), moment) > 0 else BEARS
        over = row["n"] - row["cap"]
        thick = cart.d <= row["thick_d"] and moment < row["thick_t"]
        if thick or over <= 0:
            row["strain"] = max(0.0, row["strain"] - dt / HEAL_IN)
        elif over == 1:
            row["strain"] = max(row["strain"], min(CRACK_TO, row["strain"] + dt * CRACK_TO / CRACK_IN))
        else:
            row["strain"] += dt / BREAK_IN * (1.0 + QUICKER * (over - 2))
        if over > 0 and not thick and row["strain"] > 0.12 and moment - row["said"] > CRACK_SAID:
            row["said"] = moment
            self.cracks += 1
            self.event("rr_ice_crack", None, cart.team, what=self.stretches[lane][s].get("name", ""))
        if row["strain"] >= 1.0:
            self._break(lane, row, cart, crowd, moment)
        self._tell(lane, row, moment)

    def _over(self, lane, row, cart) -> None:
        """The cart has come off a stretch: whoever pushed it over without
        anybody going through is light on their feet."""
        if row["broke"] or cart.d < self.stretches[lane][row["s"]]["d1"]:
            return
        names = []
        for pid, units in row["by"].items():
            player = self.w.players.get(pid)
            if player is not None and units >= 12.0 and player.team == cart.team:
                self.score(player, 8, "ice_clean", "rr_ice_clean")
                names.append(player.username)
        self.clean += 1
        self.send({"t": "rrx", "k": "ice_clean", "lane": lane, "s": row["s"], "team": cart.team, "by": names})

    def _break(self, lane, row, cart, crowd, moment) -> None:
        at = cart.pos()
        keys = [p["key"] for p in self.pieces.get(lane, [])
                if p["s"] == row["s"] and p["d1"] > cart.d - HOLE and p["d0"] < cart.d + HOLE]
        row["sunk"] = {"left": WINCH_WORK, "since": moment, "keys": keys, "hands": 0, "by": {}}
        row["broke"] = True
        row["strain"] = 1.0
        self.breaks += 1
        foes = [p for p in crowd if p.team != cart.team]
        for player in crowd:
            self._dunk(player, at, moment)
        for player in foes:
            self.score(player, 12, "ice_breaks", "rr_ice_breaks")
        foes.sort(key=lambda p: flat(p.pos, at))
        self.w.set_dynamic_keys(keys, False)
        self.send({"t": "rrx", "k": "ice_break", "lane": lane, "team": cart.team, "d": round(cart.d, 1),
                   "p": [round(v, 1) for v in at], "wet": [p.pid for p in crowd], "by": [p.username for p in foes]})
        self.event("rr_ice_break", foes[0] if foes else None, cart.team,
                   what=self.stretches[lane][row["s"]].get("name", ""))
        self.w._broadcast_state()

    def _dunk(self, player, at, moment) -> None:
        """Up in the air, away from the hole, and soaked."""
        dx, dz = player.pos[0] - at[0], player.pos[2] - at[2]
        far = math.hypot(dx, dz)
        if far < 0.3:
            a = (player.pid * 2.399963) % (2.0 * math.pi)
            dx, dz, far = math.sin(a), math.cos(a), 1.0
        self.w.gear.push(player, [dx / far * 11.0, 17.0, dz / far * 11.0])
        self.wet[player.pid] = moment + SOAKED

    def _winch(self, lane, row, cart, playing, dt, moment) -> None:
        sunk = row["sunk"]
        hands = [p for p in playing if p.alive and p.team == cart.team
                 and (p.extra.get("act") or {}).get("k") == "winch_ice" and p.extra["act"].get("key") == lane]
        sunk["hands"] = len(hands)
        for player in hands:
            sunk["by"][player.pid] = sunk["by"].get(player.pid, 0.0) + dt
        sunk["left"] -= dt * HANDS[min(len(hands), len(HANDS) - 1)]
        if moment - sunk["since"] < DOWN_MIN:
            sunk["left"] = max(0.2, sunk["left"])
        if sunk["left"] > 0.0:
            return
        row["sunk"] = None
        row["strain"] = 0.0
        row["n"] = 0
        row["thick_d"] = cart.d + THICK_D
        row["thick_t"] = moment + THICK_T
        self.outs += 1
        self.w.set_dynamic_keys(sunk["keys"], True)
        best, best_t = None, 0.0
        names = []
        for pid, spent in sunk["by"].items():
            player = self.w.players.get(pid)
            if player is None or spent < 0.8:
                continue
            self.score(player, 8, "winched")
            player.extra.pop("act", None)
            names.append(player.username)
            if spent > best_t:
                best, best_t = player, spent
        self.send({"t": "rrx", "k": "ice_out", "lane": lane, "team": cart.team, "d": round(cart.d, 1), "by": names})
        self.event("rr_ice_out", best, cart.team, what=self.stretches[lane][row["s"]].get("name", "") if row["s"] >= 0 else "")
        self.w._broadcast_state()

    def _tell(self, lane, row, moment) -> None:
        """The load meter, a few times a second and only while it changes."""
        sunk = row["sunk"]
        mark = (row["s"], row["n"], row["cap"], int(row["strain"] * 20.0),
               int((1.0 - sunk["left"] / WINCH_WORK) * 20.0) if sunk else -1, sunk["hands"] if sunk else 0)
        if mark == row["sent"] or moment - row["sent_at"] < 0.2:
            return
        row["sent"], row["sent_at"] = mark, moment
        msg = self._public(lane, row, moment)
        msg.update({"t": "rrx", "k": "ice", "lane": lane})
        self.send(msg)

    # ------------------------------------------------------------ carts
    def limit(self, cart, moment):
        row = self.rows.get(cart.lane)
        if row is None or row["sunk"] is None:
            return None
        return (cart.d, "ice")

    # ------------------------------------------------------- holding E
    def what_here(self, player, moment):
        team = player.team
        own = self.w.lane_for(team)
        cart = self.cart_on(own)
        row = self.rows.get(own)
        carrying = self.carrying(player) == "planks"
        if cart is not None and row is not None and row["sunk"] is not None and \
                self.near(player, cart.pos(), WINCH_R, 6.0):
            return ("winch_ice", own, WINCH_WORK)
        if carrying:
            spot = self._run_here(player, own, moment)
            return ("lay_planks", spot, LAY_HOLD) if spot is not None else None
        if player.extra.get("coal"):
            return None
        for i, sledge in enumerate(self.sledges):
            if self.near(player, sledge["p"], SLEDGE_R, 4.5):
                return ("sledge", i, SLEDGE_HOLD)
        return None

    def _run_here(self, player, lane: str, moment: float) -> Optional[Tuple[str, int, int]]:
        path = self.w.lanes.get(lane)
        if path is None:
            return None
        d, off = path.project(player.pos[0], player.pos[2])
        s = self.stretch_at(lane, d)
        if s < 0 or off > LAY_OFF or abs(player.pos[1] - path.height(d)) > 5.0:
            return None
        r = self.run_at(lane, s, d)
        return (lane, s, r) if self.planked(lane, s, r, moment) < 8.0 else None

    def do(self, player, kind, key, moment):
        if kind == "sledge":
            if not self.carrying(player):
                player.extra["carry"] = "planks"
                player.send({"t": "rrx", "k": "planks_take"})
            return True
        if kind == "lay_planks":
            lane, s, r = key
            if self.carrying(player) != "planks" or lane != self.w.lane_for(player.team):
                return True
            player.extra.pop("carry", None)
            self.planks[(lane, s, r)] = moment + PLANK_TIME
            self.laid += 1
            self.score(player, 8, "planks")
            self.send({"t": "rrx", "k": "planks", "lane": lane, "s": s, "r": r, "left": PLANK_TIME,
                       "team": player.team, "by": player.username})
            self.event("rr_ice_planks", player, player.team, what=self.stretches[lane][s].get("name", ""))
            self.w._broadcast_state()
            return True
        return kind == "winch_ice"

    def act_progress(self, player, act):
        row = self.rows.get(act.get("key"))
        if row is None or row["sunk"] is None:
            return 1.0
        return 1.0 - row["sunk"]["left"] / WINCH_WORK

    # ----------------------------------------------------------- people
    def _soaked(self, player) -> float:
        return max(0.0, self.wet.get(player.pid, 0.0) - now())

    def _in_hole(self, player) -> bool:
        """Down in the slush where a cart went through."""
        if player.pos[1] > self.top - 0.9 or player.pos[1] < self.top - 3.5:
            return False
        for lane, row in self.rows.items():
            cart = self.cart_on(lane) if row["sunk"] is not None else None
            if cart is not None and flat(player.pos, cart.pos()) < 16.0:
                return True
        return False

    def move_scale(self, player):
        pace = 1.0
        if self.carrying(player):
            pace = 0.86
        if self._soaked(player) > 0:
            pace = min(pace, SOAKED_PACE)
        elif self._in_hole(player):
            pace = min(pace, SLUSH_PACE)
        return pace if pace < 1.0 else None

    def drop(self, player):
        super().drop(player)
        self.wet.pop(player.pid, None)

    def me(self, player):
        out = super().me(player)
        wet = self._soaked(player)
        if wet > 0:
            out["wet"] = round(wet, 1)
        return out

    # ------------------------------------------------------------ state
    def _public(self, lane: str, row: Dict[str, Any], moment: float) -> Dict[str, Any]:
        out = {"s": row["s"], "n": row["n"], "cap": row["cap"], "x": round(min(1.0, row["strain"]), 2)}
        cart = self.cart_on(lane)
        if cart is not None and cart.d <= row["thick_d"] and moment < row["thick_t"] and row["sunk"] is None:
            out["thick"] = 1
        if row["sunk"] is not None:
            out.update({"sunk": 1, "w": round(max(0.0, 1.0 - row["sunk"]["left"] / WINCH_WORK), 2),
                        "hands": row["sunk"]["hands"], "keys": row["sunk"]["keys"]})
        return out

    def state(self, moment):
        return {"ice": {lane: self._public(lane, row, moment) for lane, row in self.rows.items()},
                "planks": [[lane, s, r, round(until - moment, 1)] for (lane, s, r), until in self.planks.items()]}

    def context(self):
        lines = []
        for lane, row in self.rows.items():
            who = self.w.team_name(self.lane_team(lane))
            if row["sunk"] is not None:
                lines.append("%s's cart has gone through the ice and is being winched out." % who)
            elif row["s"] >= 0:
                lines.append("%s's cart is on thin ice at %s: %d people are standing on it and it bears %d." % (
                    who, self.stretches[lane][row["s"]].get("name", "the flags"), row["n"], row["cap"]))
        return lines

    # ------------------------------------------------------------- bots
    def _crew(self, cart, row, moment: float) -> Set[int]:
        """Which of a company's bots stay at its cart while it is on thin
        ice: as many as it bears less whoever else is standing there (their
        people, and raiders), the nearest first and then the same ones."""
        if moment - row["crew_at"] < 1.0:
            return row["crew"]
        row["crew_at"] = moment
        s = row["s"] if row["s"] >= 0 else self.stretch_at(cart.lane, cart.d, 16.0)
        cap = BEARS
        if s >= 0 and self.planked(cart.lane, s, self.run_at(cart.lane, s, cart.d), moment) > 2.0:
            cap = PLANKED
        at = cart.pos()
        others = 0
        mine: List[Tuple[float, int]] = []
        for player in self.w.playing():
            if not player.alive:
                continue
            far = flat(player.pos, at)
            if player.team != cart.team or player.brain is None:
                if far <= LOAD_R and abs(player.pos[1] - at[1]) <= LOAD_DY:
                    others += 1
                continue
            role = getattr(player.brain, "role", "")
            if role == "sniper" or self.carrying(player) or player.extra.get("coal"):
                continue
            # (pushers before the rest, and whoever is on it already before both)
            mine.append((far + (0.0 if role == "pusher" else 25.0) - (9.0 if player.pid in row["crew"] else 0.0), player.pid))
        mine.sort()
        row["crew"] = {pid for _far, pid in mine[:max(0, cap - others)]}
        return row["crew"]

    def _off_spot(self, brain, cart) -> List[float]:
        """A place on the thick ice beside the cart, each bot its own."""
        seed = (brain.p.pid * 2654435761) % 1000 / 1000.0
        path = cart.path
        d = max(0.0, min(path.length, cart.d + (seed - 0.35) * 26.0))
        x, z, yaw = path.at(d)
        rx, rz = math.cos(yaw), -math.sin(yaw)
        side = 1.0 if (x + rx - brain.p.pos[0]) ** 2 + (z + rz - brain.p.pos[2]) ** 2 < \
            (x - rx - brain.p.pos[0]) ** 2 + (z - rz - brain.p.pos[2]) ** 2 else -1.0
        off = STAND_OFF + (seed * 7.0) % 1.0 * 3.5
        return [x + rx * side * off, path.height(d) + 1.5, z + rz * side * off]

    def _reckless(self, brain) -> bool:
        """Some never listen."""
        return brain.t("chaos", 0.1) > 0.55 or (brain.p.pid * 7919) % 100 > 55 + self.w.pct("twist") * 42.0

    def _crowded_out(self, brain, cart, row, moment) -> bool:
        return brain.role != "sniper" and not self._reckless(brain) and brain.p.pid not in self._crew(cart, row, moment)

    def urgent(self, brain):
        cart = self.w.carts.get(brain.p.team)
        row = self.rows.get(cart.lane) if cart is not None else None
        if row is None:
            return False
        near = flat(brain.p.pos, cart.pos()) < 60.0
        return (row["sunk"] is not None and near and brain.role != "sniper") or \
            (row["s"] >= 0 and row["strain"] > 0.1 and flat(brain.p.pos, cart.pos()) < LOAD_R + 2.0)

    def flee(self, brain):
        """Off the ice, if it is cracking under our own cart and two others
        are staying with it."""
        p = brain.p
        if self.carrying(p) or p.extra.get("coal"):
            return None
        cart = self.w.carts.get(p.team)
        row = self.rows.get(cart.lane) if cart is not None else None
        if row is None or row["sunk"] is not None or row["s"] < 0 or row["n"] <= row["cap"]:
            return None
        moment = now()
        if cart.d <= row["thick_d"] and moment < row["thick_t"]:
            return None
        if flat(p.pos, cart.pos()) > LOAD_R + 1.0 or not self._crowded_out(brain, cart, row, moment):
            return None
        return self._off_spot(brain, cart)

    def _next_run(self, lane: str, d: float, moment: float) -> Optional[Tuple[int, int]]:
        """The first run of thin ice from ``d`` on with no planks over it."""
        for s, row in enumerate(self.stretches.get(lane, [])):
            if row["d1"] < d + 4.0:
                continue
            for r in range(RUNS):
                mid = self.run_mid(lane, s, r)
                half = (row["d1"] - row["d0"]) / RUNS / 2.0
                if mid + half < d + 3.0 or self.planked(lane, s, r, moment) > 12.0:
                    continue
                return (s, r)
        return None

    def carry_job(self, brain):
        p = brain.p
        lane = self.w.lane_for(p.team)
        cart = self.cart_on(lane)
        moment = now()
        spot = self._next_run(lane, cart.d, moment) if cart is not None else None
        if spot is None:
            p.extra.pop("carry", None)
            return None
        path = self.w.lanes[lane]
        x, z, yaw = path.at(self.run_mid(lane, *spot))
        side = 5.0 if p.pid % 2 else -5.0
        return {"k": "lay_planks", "at": [x + math.cos(yaw) * side, path.height(self.run_mid(lane, *spot)), z - math.sin(yaw) * side],
                "r": 5.0, "key": "lay%s%d%d" % (lane, spot[0], spot[1]), "say": "laying planks over the thin ice"}

    def _busy(self, team: str, kind: str) -> int:
        return sum(1 for p in self.w.playing() if p.team == team and (p.extra.get("rr_job") or {}).get("k") == kind)

    def bot_job(self, brain, own, rival, moment):
        p = brain.p
        role = brain.role
        rng = brain.rng
        eager = self.w.pct("twist")
        row = self.rows.get(own.lane)
        theirs = self.rows.get(rival.lane)
        near = flat(p.pos, own.pos())
        # our cart is in the water: three of us to the winch
        if row is not None and row["sunk"] is not None:
            if role != "sniper" and near < 150.0 and self._busy(p.team, "winch_ice") < 3 and rng.random() < 0.5 + eager * 0.5:
                spot = self.w._beside(own, brain, 0.0)
                return {"k": "winch_ice", "lane": own.lane, "at": spot, "r": 5.0, "key": "winch%s%d" % (own.lane, int(own.d)),
                        "say": "winching the cart out of the ice", "for": 25.0}
            return None
        # their cart is on thin ice and nearly through: everybody on it
        if theirs is not None and theirs["sunk"] is None and theirs["s"] >= 0 and role in ("raider", "flex") and \
                flat(p.pos, rival.pos()) < 110.0 and theirs["n"] >= 1 and rng.random() < 0.35 + eager * 0.6:
            return {"k": "pile_on", "lane": rival.lane, "at": self.w._beside(rival, brain, 0.0), "r": 4.5, "hold": False,
                    "key": "pile%s%d" % (rival.lane, int(rival.d / 6.0)), "say": "piling onto their thin ice", "for": 5.0}
        if row is None:
            return None
        # planks, before our cart gets there or while it is crawling over
        coming = self.stretch_at(own.lane, own.d, 150.0)
        if coming >= 0 and role in ("flex", "pusher") and not p.extra.get("coal") and not own.contested and \
                self._busy(p.team, "sledge") == 0 and \
                sum(1 for q in self.w.playing() if q.team == p.team and self.carrying(q)) < 2 and \
                (role == "flex" or p.pid not in self._crew(own, row, moment)) and \
                self._next_run(own.lane, own.d, moment) is not None and rng.random() < 0.06 + eager * 0.22:
            sledge = self._sledge_for(own.lane, coming, p.pos)
            if sledge is not None:
                x, y, z = sledge["p"]
                return {"k": "sledge", "lane": own.lane, "at": [x, max(0.0, y - 1.0), z], "r": SLEDGE_R - 1.4,
                        "key": "sledge%s%d" % (own.lane, coming), "say": "fetching planks for the thin ice", "for": 35.0}
        # thin ice under our cart, or just ahead of it: two push, the rest
        # stand off and keep the raiders away
        s = self.stretch_at(own.lane, own.d, 12.0)
        if s >= 0 and near < 70.0 and role in ("pusher", "flex") and self._crowded_out(brain, own, row, moment) and \
                not (own.d <= row["thick_d"] and moment < row["thick_t"]):
            return {"k": "stand_off", "lane": own.lane, "at": self._off_spot(brain, own), "r": 4.5, "hold": False,
                    "key": "off%s%d" % (own.lane, int(own.d / 9.0)), "say": "standing off the thin ice so the cart gets over",
                    "for": 4.0}
        return None

    def _sledge_for(self, lane: str, s: int, pos) -> Optional[Dict[str, Any]]:
        best, best_d = None, 170.0
        for sledge in self.sledges:
            d = flat(sledge["p"], pos) + (0.0 if sledge["lane"] == lane and sledge["s"] == s else 40.0)
            if d < best_d:
                best, best_d = sledge, d
        return best

    def job_valid(self, job, team):
        kind = job["k"]
        if kind not in ("winch_ice", "pile_on", "sledge", "stand_off"):
            return None
        row = self.rows.get(job["lane"])
        cart = self.cart_on(job["lane"])
        if row is None or cart is None:
            return False
        if kind == "winch_ice":
            return row["sunk"] is not None
        if kind == "pile_on":
            return row["sunk"] is None and row["s"] >= 0
        if kind == "sledge":
            return self._next_run(job["lane"], cart.d, now()) is not None
        return row["sunk"] is None and self.stretch_at(job["lane"], cart.d, 12.0) >= 0

    # ------------------------------------------------------------ tests
    def observe(self):
        return {"cracks": self.cracks, "breaks": self.breaks, "outs": self.outs, "laid": self.laid, "clean": self.clean,
                "strain": {lane: round(row["strain"], 2) for lane, row in self.rows.items()},
                "on": {lane: row["n"] for lane, row in self.rows.items() if row["s"] >= 0}}

    def selftest(self, observations):
        def most(key: str) -> int:
            return max([o.get(key, 0) for o in observations] or [0])
        crossed = most("clean") + most("breaks")
        return [("a cart comes to the thin ice", crossed > 0, crossed),
                ("one body too many cracks it", most("cracks") > 0, most("cracks")),
                ("a crowd puts a cart through it", most("breaks") > 0, most("breaks")),
                ("its company winches it out", most("outs") > 0, most("outs")),
                ("somebody lays planks over it", most("laid") > 0, most("laid"))]
