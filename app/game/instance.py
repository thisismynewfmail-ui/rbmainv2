"""The shared game-instance engine.

Every world subclasses :class:`GameInstance`.  The base class owns everything
that is common to all of them: players, server-authoritative movement checks,
hit detection, damage, the kill feed, chat, respawning, the end-of-round
shuffle vote and the playtime/visit accounting.

Authority rules
---------------
* The client simulates its own movement (so it feels responsive) but the
  server validates every update: distance travelled per tick is capped, a
  player that never touches the ground is snapped back, and the server's copy
  of the position is what every other player and every hit test sees.
* Shots are validated against the server's copy of positions, the server's
  fire-rate timer and the server's ammo count.  A modified client can send
  whatever it likes; it cannot fire faster, reach further or hit through a
  wall.
* Scores, kills, health, currency and objective progress exist only on the
  server and are broadcast down.
"""
from __future__ import annotations

import json
import math
import random
import threading
import time
import traceback
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..family import shield
from ..models import catalog
from . import admin_tools
from .gear import CHARGED_KINDS, GEAR_KINDS, Gear, Minion

TICK_RATE = 20
TICK_DT = 1.0 / TICK_RATE
GRAVITY = 62.0
WALK_SPEED = 22.0
SPRINT_MULT = 1.0
JUMP_SPEED = 34.0
MAX_HEALTH = 100
RESPAWN_SECONDS = 4.0
PLAYER_SIZE = (3.2, 5.4, 2.0)
HEAD_MIN_Y = 4.0
HEAD_MAX_Y = 5.45
# Must match Avatar.EYE_HEIGHT in static/js/engine/avatar.js, otherwise the
# crosshair and the server's shot origin disagree.
EYE_HEIGHT = 5.05
CHAT_MAX = 160
VISIT_SECONDS = 30
# How long a connection may say nothing before the world lets it go.  The
# client pings every 2.5 seconds from a timer, and browsers keep timers
# running (slowly) in a background tab, so a player who alt-tabs still
# counts as present.  A socket that has gone away without closing -- a
# killed tab, a laptop lid, a dropped link -- does not, and it must not be
# able to hold a flag, a seat against the player cap or a place on the
# scoreboard for the rest of the round.
SILENT_SECONDS = 45.0
# Collision broad-phase bucket size.  Wide enough that a big map does not
# build a huge dictionary, tight enough that one shot only tests the handful
# of solids actually near its line.
COLLIDER_CELL = 48.0
COLLIDER_CELL_Y = 32.0
RAY_CELL = 16.0             # the squares of ground a ray is followed over, three to a bucket

DEFAULT_WEAPON = {
    "kind": "hitscan", "damage": 20, "headshot": 2.0, "rpm": 240, "mag": 12,
    "reload": 1.5, "spread": 1.0, "pellets": 1, "range": 200, "auto": False,
    "reserve": 60,
}


def now() -> float:
    return time.monotonic()


def max_health(player) -> float:
    """The most health this player can have: 100, or a Titan Tonic's
    10,000 (app/game/admin_tools.py) for the rest of that life."""
    flags = getattr(player, "flags", None)
    if isinstance(flags, dict) and flags.get("max_hp"):
        return float(flags["max_hp"])
    return float(MAX_HEALTH)


def clamp(value: float, low: float, high: float) -> float:
    return low if value < low else (high if value > high else value)


def vec_len(v) -> float:
    return math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])


def normalise(v) -> List[float]:
    length = vec_len(v)
    if length < 1e-6:
        return [0.0, 0.0, 1.0]
    return [v[0] / length, v[1] / length, v[2] / length]


def ray_aabb(origin, direction, box_min, box_max) -> Optional[float]:
    """Slab test. Returns the distance to the near hit, or None."""
    tmin, tmax = 0.0, float("inf")
    for axis in range(3):
        o, d = origin[axis], direction[axis]
        lo, hi = box_min[axis], box_max[axis]
        if abs(d) < 1e-8:
            if o < lo or o > hi:
                return None
            continue
        inv = 1.0 / d
        t1 = (lo - o) * inv
        t2 = (hi - o) * inv
        if t1 > t2:
            t1, t2 = t2, t1
        tmin = max(tmin, t1)
        tmax = min(tmax, t2)
        if tmin > tmax:
            return None
    return tmin if tmin >= 0 else (tmax if tmax >= 0 else None)


# What the client sends, and the server broadcasts, for "hands empty".  It is
# deliberately outside the hotbar so a renderer that simply indexes the hotbar
# with it gets nothing, which is exactly what should be drawn.
STOW_SLOT = -1


class Player:
    """One connected participant."""

    __slots__ = ("pid", "user_id", "username", "avatar", "ws", "team",
                 "pos", "vel", "yaw", "pitch", "anim", "grounded", "health",
                 "alive", "respawn_at", "kills", "deaths", "score", "assists",
                 "pk", "zk", "pd",
                 "slot", "stowed", "ammo", "reserve", "reload_until",
                 "next_fire",
                 "joined_at", "last_input", "last_pos_time", "playtime",
                 "visit_recorded", "chat_times", "airborne_since",
                 "last_ground_pos", "spawn_protect_until", "connected",
                 "vote", "extra", "last_damage_from", "last_damage_at",
                 "seq", "corrections", "ping", "streak", "last_seen_alive",
                 "last_message",
                 "coins", "plot", "session_key", "flags", "admin", "brain",
                 "family")

    def __init__(self, pid: int, user_id: int, username: str,
                 avatar: Dict[str, Any], ws, admin: bool = False):
        self.pid = pid
        self.user_id = user_id
        self.username = username
        self.avatar = avatar
        self.ws = ws
        self.admin = admin
        self.team = ""
        self.pos = [0.0, 5.0, 0.0]
        self.vel = [0.0, 0.0, 0.0]
        self.yaw = 0.0
        self.pitch = 0.0
        self.anim = "idle"
        self.grounded = True
        self.health = MAX_HEALTH
        self.alive = True
        self.respawn_at = 0.0
        self.kills = 0
        self.deaths = 0
        self.score = 0
        self.assists = 0
        # What goes on the player's record (host.report_player), counted
        # apart from the scoreboard's kills and deaths, which a world may
        # reset every round and which Last Light also runs up on the
        # infected: players killed, infected killed, deaths -- this session.
        self.pk = 0
        self.zk = 0
        self.pd = 0
        self.slot = 0
        # Hands empty, weapon still chosen.  Keeping the slot means the ammo
        # and the reload state survive putting something away and taking it
        # back out, which is why this is a flag and not slot = -1.
        self.stowed = False
        self.ammo = [0] * catalog.HOTBAR_SIZE
        self.reserve = [0] * catalog.HOTBAR_SIZE
        self.reload_until = 0.0
        self.next_fire = 0.0
        self.joined_at = now()
        self.last_input = now()
        # Anything at all arriving from this connection, not just movement:
        # a dead player waiting on a respawn sends no input, and the client
        # pings every couple of seconds whether or not it is drawing frames.
        self.last_message = now()
        self.last_pos_time = now()
        self.playtime = 0.0
        self.visit_recorded = False
        self.chat_times: List[float] = []
        self.airborne_since = 0.0
        self.last_ground_pos = [0.0, 5.0, 0.0]
        self.spawn_protect_until = 0.0
        self.connected = True
        self.vote: Optional[bool] = None
        self.extra: Dict[str, Any] = {}
        self.last_damage_from: Optional[int] = None
        self.last_damage_at = 0.0
        self.seq = 0
        self.corrections = 0
        self.ping = 0
        self.streak = 0
        self.last_seen_alive = now()
        self.coins = 0
        self.plot: Optional[int] = None
        self.flags: Dict[str, Any] = {}
        # A synthetic player's decision maker (app/game/bots/brain.py); None
        # for every person.  Everything else about a bot is an ordinary
        # Player going through the ordinary paths.
        self.brain = None
        # A child account's family settings from the signed join ticket
        # ({"chat": "safe" | "off"}), or None for everybody else.  Never in
        # public(): nobody else in the round is told.
        self.family: Optional[Dict[str, Any]] = None

    # ------------------------------------------------------------- weapons
    def held_slot(self) -> int:
        """The slot as everyone else sees it: -1 while the hands are empty.

        The wire carries one number because the renderer only asks one
        question -- what is in this player's hands -- and an index that is
        not in the hotbar answers it without a second field to keep in step.
        """
        return -1 if self.stowed else self.slot

    def weapon(self, slot: Optional[int] = None) -> Optional[Dict[str, Any]]:
        slot = self.slot if slot is None else slot
        if not (0 <= slot < catalog.HOTBAR_SIZE):
            return None
        # the Admin Tools (app/game/admin_tools.py) beat everything; then a
        # world can hand out its own kit for a round (a dodgeball, a
        # detective's revolver) in place of what the avatar carries
        entry = self.extra.get("admin_kit")
        if entry is None:
            entry = self.extra.get("loadout")
        if entry is None:
            entry = self.avatar.get("hotbar", [])
        if slot >= len(entry) or not entry[slot]:
            return None
        return entry[slot]

    def weapon_stats(self, slot: Optional[int] = None) -> Dict[str, Any]:
        item = self.weapon(slot)
        if not item:
            return dict(DEFAULT_WEAPON)
        stats = dict(DEFAULT_WEAPON)
        stats.update((item.get("data") or {}).get("stats") or {})
        return stats

    def reset_ammo(self) -> None:
        for i in range(catalog.HOTBAR_SIZE):
            stats = self.weapon_stats(i)
            self.ammo[i] = int(stats.get("mag", 0) or 0)
            self.reserve[i] = int(stats.get("reserve", 0) or 0)

    def hitbox(self) -> Tuple[List[float], List[float]]:
        w, h, d = PLAYER_SIZE
        x, y, z = self.pos
        return ([x - w / 2, y, z - d / 2], [x + w / 2, y + h, z + d / 2])

    def head_box(self) -> Tuple[List[float], List[float]]:
        x, y, z = self.pos
        return ([x - 0.9, y + HEAD_MIN_Y, z - 0.8],
                [x + 0.9, y + HEAD_MAX_Y, z + 0.8])

    def public(self) -> Dict[str, Any]:
        """What everyone else is told about this player.

        The position is in here because the welcome payload carries it: a
        joining client used to fall back to the middle of the map and get
        yanked to its real spawn a few ticks later by a correction, which on
        a big map is a visible drop from the sky.  Remote players get their
        first position from the same field instead of waiting a frame for
        the next snapshot.
        """
        return {
            "id": self.pid, "uid": self.user_id, "name": self.username,
            "team": self.team, "avatar": self.avatar, "hp": self.health,
            "alive": self.alive, "kills": self.kills, "deaths": self.deaths,
            "score": self.score, "slot": self.held_slot(), "admin": self.admin,
            "coins": self.coins, "plot": self.plot,
            "pos": [round(v, 2) for v in self.pos], "yaw": round(self.yaw, 3),
        }

    def send(self, payload: Dict[str, Any]) -> None:
        if not self.connected or self.ws is None:
            return
        try:
            self.ws.send_json(payload)
        except Exception:
            self.connected = False


class Projectile:
    __slots__ = ("pid_owner", "team", "pos", "vel", "stats", "born", "kind",
                 "ident", "weapon", "data")
    _next_id = 1

    def __init__(self, owner: Player, pos, vel, stats, kind="rocket",
                 weapon: str = "Blast Launcher"):
        self.pid_owner = owner.pid
        self.team = owner.team
        self.pos = list(pos)
        self.vel = list(vel)
        self.stats = stats
        self.born = now()
        self.kind = kind
        self.weapon = weapon
        self.ident = Projectile._next_id
        Projectile._next_id += 1
        # what the gear (gear.py) keeps on it: stuck to whom, on its way
        # back, which item fired it
        self.data: Dict[str, Any] = {}


class GameInstance:
    """Base class for every world."""

    mode = "generic"
    friendly_fire = False
    shuffle_enabled = True
    respawn_seconds = RESPAWN_SECONDS

    def __init__(self, host, world_def: Dict[str, Any], instance_id: int,
                 map_data: Dict[str, Any]):
        self.host = host
        self.world = world_def
        self.world_id = world_def["id"]
        self.instance_id = instance_id
        self.map = map_data
        self.colliders = self._build_colliders(map_data)
        self.collider_grid = self._build_collider_grid(self.colliders)
        self._ray_levels = sorted({key[1] for key in self.collider_grid})
        self._ray_cells: Dict[Tuple[int, int], List[Tuple[List[float], List[float]]]] = {}
        self.coord_limit = self._coord_limit(map_data)
        self.max_players = int(world_def.get("max_players", 16))
        self.players: Dict[int, Player] = {}
        self.projectiles: List[Projectile] = []
        self.lock = threading.RLock()
        self.tick_count = 0
        self.created_at = now()
        self.next_pid = 1
        self.round_number = 1
        self.phase = "active"          # active | ended | voting | restarting
        self.phase_until = 0.0
        self.vote_open = False
        self.vote_ends = 0.0
        self.events: List[Dict[str, Any]] = []
        self.chat_log: List[Dict[str, Any]] = []
        self.last_broadcast_state = 0.0
        # The bots in this round, if any (app/game/bots/runner.py).  Created
        # on the first bot; an instance nobody synthetic has joined never
        # pays for it.
        self.bots = None
        self.sleep_at = 0.0
        # what event weapons do beyond damage: statuses, minions, turrets,
        # zones, strikes (app/game/gear.py)
        self.gear = Gear(self)
        self.setup()

    # ------------------------------------------------------------ lifecycle
    def setup(self) -> None:
        """Subclass hook, called once at construction."""

    def on_tick(self, dt: float) -> None:
        """Subclass hook, called every tick with the state lock held."""

    def on_player_join(self, player: Player) -> None:
        """State changes for a joining player (team assignment and so on)."""

    def on_player_ready(self, player: Player) -> None:
        """Called once the welcome payload has been sent.

        Anything a world wants to *send* a joining player belongs here, so the
        client can rely on ``welcome`` always arriving first.
        """

    def on_player_leave(self, player: Player) -> None:
        pass

    def on_kill(self, killer: Optional[Player], victim: Player,
                weapon_name: str) -> None:
        pass

    def on_action(self, player: Player, message: Dict[str, Any]) -> None:
        pass

    def round_state(self) -> Dict[str, Any]:
        return {}

    def pick_team(self, player: Player) -> str:
        teams = self.team_names()
        if not teams:
            return ""
        counts = {t: 0 for t in teams}
        for other in self.players.values():
            if other.team in counts:
                counts[other.team] += 1
        return min(teams, key=lambda t: (counts[t], t))

    def team_names(self) -> List[str]:
        return ["red", "blue"]

    def map_payload(self, player: Optional["Player"] = None) -> Dict[str, Any]:
        """The map a joining client is sent.

        The whole map, normally.  A world built from several separate places
        (Last Light keeps one per round) sends only the ones the player can
        currently be in, so nobody downloads -- or draws -- geometry they will
        never see this round.
        """
        return self.map

    def entity(self, eid: Optional[int]):
        """Whatever can be shot, by id: a player here, and in worlds with
        creatures of their own (the infected in Last Light) those too.  The
        bots resolve their targets through this, so a target that is not a
        player is still something they can track, chase and fire at."""
        if eid is None:
            return None
        return self.players.get(eid)

    # ------------------------------------------------------------- geometry
    @staticmethod
    def _build_colliders(map_data: Dict[str, Any]) -> List[Tuple[List[float], List[float]]]:
        boxes = []
        for part in map_data.get("parts", []):
            if not part.get("col"):
                continue
            size = list(part["s"])
            if "r" in part:
                rx, ry, rz = part["r"]
                if abs(rx) > 1e-3 or abs(rz) > 1e-3:
                    continue
                # A quarter turn either way.  ``ry % (pi / 2)`` is not the
                # test: Python's remainder of -pi/2 (stored to four places)
                # is pi/2 less a hair, so a part turned -90 degrees lost its
                # collision here while the client, which tests the same thing
                # with abs(), kept it.
                turns = ry / (math.pi / 2.0)
                if abs(turns - round(turns)) > 1e-3:
                    continue
                if int(round(turns)) % 2:
                    size = [size[2], size[1], size[0]]
            kind = part.get("t", "box")
            if kind == "sph":
                size = [s * 0.78 for s in size]
            elif kind == "cyl":
                size = [size[0] * 0.86, size[1], size[2] * 0.86]
            elif kind == "cone":
                size = [size[0] * 0.62, size[1], size[2] * 0.62]
            elif kind == "torus":
                continue
            px, py, pz = part["p"]
            boxes.append(([px - size[0] / 2, py - size[1] / 2, pz - size[2] / 2],
                          [px + size[0] / 2, py + size[1] / 2, pz + size[2] / 2]))
        return boxes

    @staticmethod
    def _coord_limit(map_data: Dict[str, Any]) -> float:
        """How far from the origin a reported position may be before it is
        thrown out as nonsense.

        It was a flat 5000, which every map fitted inside until Blackout
        Relay's rotation laid its maps out along the z axis, 1600 apart: the
        fifth pair sits 6400 out, and every move a player made there was
        refused, so they stood stuck where they spawned.  So it is the map's
        own reach (its farthest part, decoration included) and a margin, and
        never less than the old figure.
        """
        reach = 0.0
        for part in map_data.get("parts", ()):
            p, s = part.get("p"), part.get("s")
            if not p or not s:
                continue
            try:
                for i in range(3):
                    reach = max(reach, abs(float(p[i])) + abs(float(s[i])) / 2.0)
            except (TypeError, ValueError, IndexError):
                continue
        return max(5000.0, reach + 1000.0)

    @staticmethod
    def _build_collider_grid(
            boxes: List[Tuple[List[float], List[float]]]
    ) -> Dict[Tuple[int, int, int], List[int]]:
        """Bucket the collision boxes so a shot only tests what is near it.

        Without this every pellet is one slab test per solid on the map, and
        a shotgun fires eight of them twice a second per player.  The buckets
        are coarse and a query asks for the ray's whole bounding box, so what
        comes back is always a superset of what the ray could possibly reach:
        the answer is unchanged, only the work is.
        """
        grid: Dict[Tuple[int, int, int], List[int]] = {}
        for index, (lo, hi) in enumerate(boxes):
            for cx in range(int(math.floor(lo[0] / COLLIDER_CELL)),
                            int(math.floor(hi[0] / COLLIDER_CELL)) + 1):
                for cy in range(int(math.floor(lo[1] / COLLIDER_CELL_Y)),
                                int(math.floor(hi[1] / COLLIDER_CELL_Y)) + 1):
                    for cz in range(int(math.floor(lo[2] / COLLIDER_CELL)),
                                    int(math.floor(hi[2] / COLLIDER_CELL)) + 1):
                        grid.setdefault((cx, cy, cz), []).append(index)
        return grid

    def _colliders_near(self, lo, hi) -> List[Tuple[List[float], List[float]]]:
        """Every solid whose bucket overlaps the box ``lo``..``hi``."""
        grid = self.collider_grid
        if not grid:
            return self.colliders
        boxes = self.colliders
        seen: set = set()
        out = []
        for cx in range(int(math.floor(lo[0] / COLLIDER_CELL)),
                        int(math.floor(hi[0] / COLLIDER_CELL)) + 1):
            for cy in range(int(math.floor(lo[1] / COLLIDER_CELL_Y)),
                            int(math.floor(hi[1] / COLLIDER_CELL_Y)) + 1):
                for cz in range(int(math.floor(lo[2] / COLLIDER_CELL)),
                                int(math.floor(hi[2] / COLLIDER_CELL)) + 1):
                    for index in grid.get((cx, cy, cz), ()):
                        if index in seen:
                            continue
                        seen.add(index)
                        out.append(boxes[index])
        return out

    def ray_world(self, origin, direction, max_dist: float) -> float:
        """Distance to the first solid surface along a ray (or max_dist).

        The ray is followed square by square over the ground it crosses, and
        no further than the first thing it strikes: a long look across a map
        of ten thousand solids is a few dozen slab tests, not every solid in
        the rectangle its two ends span."""
        ox, oy, oz = origin[0], origin[1], origin[2]
        dx, dy, dz = direction[0], direction[1], direction[2]
        flat_x, flat_y, flat_z = abs(dx) < 1e-8, abs(dy) < 1e-8, abs(dz) < 1e-8
        ix = 0.0 if flat_x else 1.0 / dx
        iy = 0.0 if flat_y else 1.0 / dy
        iz = 0.0 if flat_z else 1.0 / dz

        def nearest(boxes, best: float) -> float:
            # ray_aabb's slab test, unrolled
            for lo, hi in boxes:
                near, far = 0.0, best
                if flat_x:
                    if ox < lo[0] or ox > hi[0]:
                        continue
                else:
                    a, b = (lo[0] - ox) * ix, (hi[0] - ox) * ix
                    if a > b:
                        a, b = b, a
                    if a > near:
                        near = a
                    if b < far:
                        far = b
                    if near > far:
                        continue
                if flat_z:
                    if oz < lo[2] or oz > hi[2]:
                        continue
                else:
                    a, b = (lo[2] - oz) * iz, (hi[2] - oz) * iz
                    if a > b:
                        a, b = b, a
                    if a > near:
                        near = a
                    if b < far:
                        far = b
                    if near > far:
                        continue
                if flat_y:
                    if oy < lo[1] or oy > hi[1]:
                        continue
                else:
                    a, b = (lo[1] - oy) * iy, (hi[1] - oy) * iy
                    if a > b:
                        a, b = b, a
                    if a > near:
                        near = a
                    if b < far:
                        far = b
                    if near > far:
                        continue
                if near < best:
                    best = near
            return best

        end = [origin[i] + direction[i] * max_dist for i in range(3)]
        best = nearest(self._switched_near([min(origin[i], end[i]) for i in range(3)],
                                           [max(origin[i], end[i]) for i in range(3)]), max_dist)
        if not self.collider_grid:
            return nearest(self.colliders, best)
        cx, cz = int(math.floor(ox / RAY_CELL)), int(math.floor(oz / RAY_CELL))
        sx, sz = (1 if dx > 0 else -1), (1 if dz > 0 else -1)
        # how far along the ray the next line of squares is, each way
        tx = float("inf") if dx == 0 else ((cx + (dx > 0)) * RAY_CELL - ox) / dx
        tz = float("inf") if dz == 0 else ((cz + (dz > 0)) * RAY_CELL - oz) / dz
        over_x = float("inf") if dx == 0 else RAY_CELL / abs(dx)
        over_z = float("inf") if dz == 0 else RAY_CELL / abs(dz)
        cells = self._ray_cells
        while True:
            boxes = cells.get((cx, cz))
            best = nearest(boxes if boxes is not None else self._ray_cell(cx, cz), best)
            t = tx if tx < tz else tz
            if t > best or t == float("inf"):
                return best
            if abs(tx - tz) <= 1e-6:
                # over a corner: both squares beside it, then the one across
                best = nearest(self._ray_cell(cx + sx, cz), best)
                best = nearest(self._ray_cell(cx, cz + sz), best)
                cx, cz, tx, tz = cx + sx, cz + sz, tx + over_x, tz + over_z
            elif tx < tz:
                cx, tx = cx + sx, tx + over_x
            else:
                cz, tz = cz + sz, tz + over_z

    def _ray_cell(self, cx: int, cz: int) -> List[Tuple[List[float], List[float]]]:
        """Every solid over or under one square of ground (kept once asked for)."""
        out = self._ray_cells.get((cx, cz))
        if out is None:
            x0, z0 = cx * RAY_CELL, cz * RAY_CELL
            x1, z1 = x0 + RAY_CELL, z0 + RAY_CELL
            gx, gz = int(math.floor(x0 / COLLIDER_CELL)), int(math.floor(z0 / COLLIDER_CELL))
            found = {index for cy in self._ray_levels
                     for index in self.collider_grid.get((gx, cy, gz), ())}
            boxes = self.colliders
            out = self._ray_cells[(cx, cz)] = [
                boxes[index] for index in sorted(found)
                if boxes[index][1][0] >= x0 and boxes[index][0][0] <= x1
                and boxes[index][1][2] >= z0 and boxes[index][0][2] <= z1]
        return out

    def _switched_near(self, lo, hi) -> Sequence[Tuple[List[float], List[float]]]:
        """The solids that are not the map's own: none here (a world with
        switchable or moving ones hands them over)."""
        return ()

    def line_of_sight(self, a, b) -> bool:
        delta = [b[0] - a[0], b[1] - a[1], b[2] - a[2]]
        dist = vec_len(delta)
        if dist < 0.01:
            return True
        direction = [delta[0] / dist, delta[1] / dist, delta[2] / dist]
        return self.ray_world(a, direction, dist) >= dist - 0.35

    # ------------------------------------------------------------- spawning
    def spawn_points(self, team: str) -> List[Dict[str, Any]]:
        spawns = self.map.get("spawns", {})
        if team in spawns and spawns[team]:
            return spawns[team]
        merged: List[Dict[str, Any]] = []
        for value in spawns.values():
            merged.extend(value)
        return merged or [{"p": [0, 6, 0], "yaw": 0}]

    # the client's movement box (static/js/game/physics.js SIZE)
    BODY_HALF_W, BODY_HALF_D, BODY_HEIGHT = 1.2, 0.9, 5.4

    def body_fits(self, x: float, y: float, z: float) -> bool:
        """Is there room for a player's body standing at (x, y, z)?"""
        lo = [x - self.BODY_HALF_W, y + 0.05, z - self.BODY_HALF_D]
        hi = [x + self.BODY_HALF_W, y + self.BODY_HEIGHT, z + self.BODY_HALF_D]
        return not any(b_hi[0] > lo[0] and b_lo[0] < hi[0] and b_hi[1] > lo[1]
                       and b_lo[1] < hi[1] and b_hi[2] > lo[2] and b_lo[2] < hi[2]
                       for b_lo, b_hi in self._colliders_near(lo, hi))

    def _floored(self, x: float, y: float, z: float) -> bool:
        lo = [x - self.BODY_HALF_W, y - 2.5, z - self.BODY_HALF_D]
        hi = [x + self.BODY_HALF_W, y + 0.3, z + self.BODY_HALF_D]
        return any(b_hi[0] > lo[0] and b_lo[0] < hi[0] and b_hi[2] > lo[2]
                   and b_lo[2] < hi[2] and lo[1] <= b_hi[1] <= hi[1]
                   for b_lo, b_hi in self._colliders_near(lo, hi))

    def clear_spawns(self, points: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """The spawn points with every one a body would be stuck in moved out.

        A spawn inside a solid part puts whoever lands on it inside the wall.
        A blocked point is moved to the nearest spot a body fits, with floor
        under it, in sight of where it was meant to be (so it stays in the
        same room) and clear of the other spawns; one with nowhere to go is
        dropped, unless that would leave none at all.
        """
        kept: List[Dict[str, Any]] = []
        spots: List[List[float]] = []
        for point in points:
            x, y, z = (float(v) for v in point["p"])
            if self.body_fits(x, y, z):
                kept.append(point)
                spots.append([x, y, z])
                continue
            moved = None
            for radius in (2.0, 3.5, 5.0, 6.5, 8.0, 10.0):
                steps = max(8, int(radius * 4))
                for k in range(steps):
                    angle = 2.0 * math.pi * k / steps
                    nx, nz = x + math.cos(angle) * radius, z + math.sin(angle) * radius
                    if not self.body_fits(nx, y, nz) or not self._floored(nx, y, nz):
                        continue
                    if any(math.dist((nx, nz), (sx, sz)) < 3.5 for sx, _sy, sz in spots):
                        continue
                    eye = y + 3.2
                    if not self.line_of_sight([x, eye, z], [nx, eye, nz]):
                        continue
                    moved = [round(nx, 2), y, round(nz, 2)]
                    break
                if moved:
                    break
            if moved:
                kept.append(dict(point, p=moved))
                spots.append(moved)
        return kept or list(points)

    def spawn_player(self, player: Player) -> None:
        points = self.spawn_points(player.team)
        best = None
        best_score = -1.0
        random.shuffle(points)
        for point in points[:8]:
            score = 1000.0
            for other in self.players.values():
                if other is player or not other.alive:
                    continue
                d = math.dist(other.pos, point["p"])
                if other.team != player.team:
                    score = min(score, d)
                else:
                    score = min(score, d * 3.0)
            if score > best_score:
                best_score = score
                best = point
        point = best or points[0]
        player.pos = [float(point["p"][0]), float(point["p"][1]),
                      float(point["p"][2])]
        player.last_ground_pos = list(player.pos)
        player.vel = [0.0, 0.0, 0.0]
        player.yaw = float(point.get("yaw", 0.0))
        player.pitch = 0.0
        player.flags.pop("max_hp", None)        # a Titan Tonic lasts one life
        player.health = MAX_HEALTH
        player.alive = True
        player.grounded = True
        player.airborne_since = 0.0
        player.spawn_protect_until = now() + 2.0
        self.gear.respawned(player)
        player.reset_ammo()
        player.reload_until = 0.0
        # Putting something away belongs to the life you did it in: coming
        # back with empty hands and no way to tell why would read as a bug.
        was_stowed = player.stowed
        player.stowed = False
        player.send({"t": "spawn", "p": player.pos, "yaw": player.yaw,
                     "hp": player.health, "prot": 2.0, "stowed": False})
        if was_stowed:
            self.broadcast({"t": "slot", "id": player.pid, "i": player.slot},
                           exclude=player.pid)
        self.broadcast({"t": "respawned", "id": player.pid, "p": player.pos,
                        "hp": player.health}, exclude=player.pid)

    # -------------------------------------------------------------- players
    def add_player(self, user_id: int, username: str, avatar: Dict[str, Any],
                   ws, admin: bool = False,
                   family: Optional[Dict[str, Any]] = None,
                   tools: bool = False) -> Player:
        with self.lock:
            pid = self.next_pid
            self.next_pid += 1
            player = Player(pid, user_id, username, avatar, ws, admin)
            if isinstance(family, dict):
                player.family = {"chat": "off" if family.get("chat") == "off" else "safe"}
            if tools:
                player.flags["tools"] = True
            player.team = self.pick_team(player)
            self.players[pid] = player
            self.spawn_player(player)
            self.on_player_join(player)
            payload = {
                "t": "welcome",
                "you": player.public(),
                "world": {
                    "id": self.world_id, "name": self.world["name"],
                    "mode": self.world.get("mode"),
                    "max_players": self.max_players,
                    "instance": self.instance_id,
                    "round_label": self.world.get("round_label", ""),
                    "team_count": self.world.get("team_count", 2),
                    "shuffle": self.world.get("shuffle", True),
                },
                "map": self.map_payload(player),
                "players": [p.public() for p in self.players.values()],
                "state": self.full_state(),
                "tick_rate": TICK_RATE,
                "constants": {
                    "gravity": GRAVITY, "walk": WALK_SPEED, "jump": JUMP_SPEED,
                    "size": list(PLAYER_SIZE), "respawn": self.respawn_seconds,
                },
                "chat": self.chat_history_for(player),
            }
            if player.flags.get("tools"):
                payload["tools"] = True        # only ever in their own welcome
            player.send(payload)
            self.broadcast({"t": "join", "player": player.public()},
                           exclude=pid)
            self.on_player_ready(player)
            # anyone already holding the Admin Tools, as they look in hand
            for other in self.players.values():
                if other is not player and other.extra.get("admin_kit"):
                    player.send({"t": "akit", "id": other.pid, "on": True,
                                 "hotbar": other.extra["admin_kit"]})
            self.system_message("%s joined the server." % username)
            if self.bots is not None:
                self.bots.on_human_join(player)
            return player

    def add_bot(self, user_id: int, username: str, avatar: Dict[str, Any],
                team: str = "", quiet: bool = False) -> Player:
        """Seat a synthetic player.

        The same path a person takes -- a team, a spawn, the world's own join
        rules (a tycoon plot, say) -- minus the socket.  ``quiet`` is for
        waking a sleeping round: its bots were already in the round, so
        nobody is told they just joined.
        """
        from .bots.runner import BotRunner
        with self.lock:
            if self.bots is None:
                self.bots = BotRunner(self)
            pid = self.next_pid
            self.next_pid += 1
            player = Player(pid, user_id, username, avatar, None, False)
            player.team = team if team in self.team_names() else self.pick_team(player)
            self.players[pid] = player
            self.spawn_player(player)
            self.on_player_join(player)
            if not quiet:
                self.broadcast({"t": "join", "player": player.public()},
                               exclude=pid)
                self.system_message("%s joined the server." % username)
            return player

    def drop_user(self, user_id: int, reason: str = "",
                  keep_pid: int = 0, kind: str = "") -> int:
        """Disconnect every connection belonging to one account.

        Used to enforce one live session per player: opening a world in a
        second window pulls the first one out of whatever it was in before the
        new connection is allowed to join.  The socket is closed rather than
        just forgotten, so the reader thread unwinds and ``remove_player``
        runs through the normal path (stats flushed, everybody told).
        """
        with self.lock:
            doomed = [p for p in self.players.values()
                      if p.user_id == user_id and p.pid != keep_pid]
        for player in doomed:
            try:
                message = {"t": "kicked", "reason": reason or
                           "You opened this game in another window."}
                if kind:
                    # "family": a child's limit or quiet hours, which the
                    # client words as a goodbye rather than a takeover
                    message["kind"] = kind
                player.send(message)
            except Exception:
                pass
            player.connected = False
            try:
                if player.ws is not None:
                    player.ws.close()
            except Exception:
                pass
            self.remove_player(player.pid)
        return len(doomed)

    def remove_player(self, pid: int) -> None:
        with self.lock:
            player = self.players.pop(pid, None)
            if player is None:
                return
            player.connected = False
            if self.bots is not None:
                self.bots.forget(pid)
            self.gear.forget(pid)
            self.on_player_leave(player)
            self.flush_player_stats(player, final=True)
            self.broadcast({"t": "leave", "id": pid})
            self.system_message("%s left the server." % player.username)

    def flush_player_stats(self, player: Player, final: bool = False) -> None:
        elapsed = now() - player.joined_at
        player.playtime = elapsed
        self.host.report_player(self, player, final=final)

    # ---------------------------------------------------------- broadcasting
    def broadcast(self, payload: Dict[str, Any], exclude: Optional[int] = None,
                  team: Optional[str] = None) -> None:
        for pid, player in list(self.players.items()):
            if exclude is not None and pid == exclude:
                continue
            if team is not None and player.team != team:
                continue
            player.send(payload)

    def badge(self, player, stat: str, amount: int = 1, mode: str = "add") -> None:
        """Count towards one of ``player``'s badges (app/models/badges.py).

        The host batches these into its heartbeat; a host without badge
        support (a test double, say) simply does not count them."""
        report = getattr(self.host, "report_badge", None)
        if report is not None and player is not None:
            report(player, stat, amount, mode)

    def system_message(self, text: str, kind: str = "system") -> None:
        entry = {"t": "chat", "kind": kind, "m": text, "from": "", "id": 0,
                 "at": time.time()}
        self.chat_log.append(entry)
        del self.chat_log[:-120]
        self.broadcast(entry)

    def push_event(self, kind: str, **data: Any) -> None:
        payload = {"t": "evt", "k": kind}
        payload.update(data)
        self.broadcast(payload)
        if self.bots is not None:
            # the bots in the round hear about it too (Speech Events)
            self.bots.on_game_event(kind, data)

    # ------------------------------------------------------------- messages
    def handle(self, player: Player, message: Dict[str, Any]) -> None:
        kind = message.get("t")
        player.last_message = now()
        if kind == "in":
            self.handle_input(player, message)
        elif kind == "fire":
            if player.extra.get("admin_kit"):
                # the Admin Tools go round every world's own rules about
                # when a player may fire (a warm-up, a race, a hiding phase)
                self.handle_admin_fire(player, message)
            else:
                self.handle_fire(player, message)
        elif kind == "reload":
            self.handle_reload(player)
        elif kind == "slot":
            self.handle_slot(player, message)
        elif kind == "chat":
            self.handle_chat(player, message)
        elif kind == "vote":
            self.handle_vote(player, message)
        elif kind == "respawn":
            with self.lock:
                if not player.alive and now() >= player.respawn_at:
                    self.spawn_player(player)
        elif kind == "act":
            with self.lock:
                self.on_action(player, message)
        elif kind == "admin":
            admin_tools.handle(self, player, message)
        elif kind == "ping":
            player.send({"t": "pong", "c": message.get("c"),
                         "st": round(time.time() * 1000)})

    # -------------------------------------------------------------- movement
    def handle_input(self, player: Player, message: Dict[str, Any]) -> None:
        with self.lock:
            if not player.alive:
                return
            pos = message.get("p")
            if not (isinstance(pos, list) and len(pos) == 3):
                return
            try:
                pos = [float(pos[0]), float(pos[1]), float(pos[2])]
            except (TypeError, ValueError):
                return
            if any(math.isnan(v) or math.isinf(v) or abs(v) > getattr(self, "coord_limit", 5000.0)
                   for v in pos):
                self.correct(player)
                return
            moment = now()
            dt = max(0.016, min(0.5, moment - player.last_pos_time))
            player.last_pos_time = moment
            player.last_input = moment

            # Horizontal speed cap (with headroom for knockback and lag).
            dx = pos[0] - player.pos[0]
            dz = pos[2] - player.pos[2]
            travelled = math.hypot(dx, dz)
            allowance = self.max_speed(player) * self.gear.speed_cap(player) * dt * 1.9 + 2.0
            if self.gear.launched(player):
                allowance *= 2.5             # a dash, a launch, a glide
            grace = self.gear.grace(player)  # just teleported: the old spot is still in flight
            if not grace and not self.gear.can_move(player) and travelled > 1.5:
                # rooted, stunned or frozen: stay put
                self.correct(player)
                return
            if grace:
                pass
            elif travelled > allowance:
                player.corrections += 1
                if player.corrections > 2:
                    self.correct(player)
                    return
                scale = allowance / travelled
                pos[0] = player.pos[0] + dx * scale
                pos[2] = player.pos[2] + dz * scale
            else:
                player.corrections = max(0, player.corrections - 1)

            # Vertical: rising faster than a jump, or hovering, is rejected.
            dy = pos[1] - player.pos[1]
            if dy > JUMP_SPEED * dt * 1.9 + 1.5 and not self.gear.launched(player) \
                    and not grace:
                self.correct(player)
                return
            grounded = bool(message.get("g"))
            if grounded:
                player.airborne_since = 0.0
                player.last_ground_pos = list(pos)
            else:
                if player.airborne_since == 0.0:
                    player.airborne_since = moment
                elif moment - player.airborne_since > (20.0 if self.gear.launched(player) else 9.0):
                    player.pos = list(player.last_ground_pos)
                    player.airborne_since = 0.0
                    self.correct(player)
                    return
            if pos[1] < self.map.get("kill_y", -60.0):
                player.pos = pos
                self.kill(player, None, "the void")
                return

            player.pos = pos
            player.grounded = grounded
            vel = message.get("v")
            if isinstance(vel, list) and len(vel) == 3:
                try:
                    player.vel = [float(vel[0]), float(vel[1]), float(vel[2])]
                except (TypeError, ValueError):
                    player.vel = [0.0, 0.0, 0.0]
            try:
                player.yaw = float(message.get("y", player.yaw))
                player.pitch = clamp(float(message.get("pi", player.pitch)),
                                     -1.55, 1.55)
            except (TypeError, ValueError):
                pass
            anim = message.get("a")
            if isinstance(anim, str) and len(anim) < 12:
                player.anim = anim
            seq = message.get("seq")
            if isinstance(seq, int):
                player.seq = seq

    def max_speed(self, player: Player) -> float:
        return WALK_SPEED * SPRINT_MULT

    def correct(self, player: Player) -> None:
        player.send({"t": "correct", "p": player.pos, "seq": player.seq})

    # -------------------------------------------------------------- shooting
    def handle_slot(self, player: Player, message: Dict[str, Any]) -> None:
        """Draw a hotbar item, or -- with i = -1 -- put the held one away.

        The client sends -1 when the key for the slot already in hand is
        pressed again.  It is checked here rather than trusted, because
        whether a player is holding a weapon decides whether they may fire.
        """
        try:
            slot = int(message.get("i", 0))
        except (TypeError, ValueError):
            return
        with self.lock:
            if slot == STOW_SLOT:
                if player.stowed:
                    return
                player.stowed = True
                player.reload_until = 0.0
                # Same short delay as drawing something: stowing must not be
                # a way to skip the pause between weapons.
                player.next_fire = max(player.next_fire, now() + 0.25)
                self.broadcast({"t": "slot", "id": player.pid, "i": STOW_SLOT},
                               exclude=player.pid)
                player.send({"t": "you", "slot": player.slot, "stowed": True,
                             "ammo": player.ammo[player.slot],
                             "reserve": player.reserve[player.slot]})
                return
            if not (0 <= slot < catalog.HOTBAR_SIZE):
                return
            if player.weapon(slot) is None:
                return
            player.slot = slot
            player.stowed = False
            player.reload_until = 0.0
            player.next_fire = max(player.next_fire, now() + 0.25)
            self.broadcast({"t": "slot", "id": player.pid, "i": slot},
                           exclude=player.pid)
            player.send({"t": "you", "slot": slot, "stowed": False,
                         "ammo": player.ammo[slot],
                         "reserve": player.reserve[slot]})

    def handle_admin_fire(self, player: Player, message: Dict[str, Any]) -> None:
        """An Admin Tool used (app/game/admin_tools.py).  No phase, stun,
        ammo or reload rules and no world's own say about firing: alive, the
        tool in hand, each tool's own rate (so a slow Purge never holds up a
        Smite), and the ticket's say-so, which admin_tools checks again."""
        with self.lock:
            if not player.alive or player.stowed:
                return
            stats = player.weapon_stats()
            if not stats.get("admin"):
                return
            moment = now()
            gates = player.extra.setdefault("admin_next", {})
            op = str(stats.get("admin"))
            if moment < gates.get(op, 0.0):
                return
            rpm = float(stats.get("rpm", 240) or 240)
            gates[op] = moment + max(0.03, 60.0 / max(1.0, rpm))
            direction = message.get("d")
            if not (isinstance(direction, list) and len(direction) == 3):
                return
            try:
                direction = normalise([float(direction[0]), float(direction[1]),
                                       float(direction[2])])
            except (TypeError, ValueError):
                return
            origin = [player.pos[0], player.pos[1] + EYE_HEIGHT, player.pos[2]]
            admin_tools.fire(self, player, stats, direction, origin)

    def handle_reload(self, player: Player) -> None:
        with self.lock:
            if player.stowed:
                return
            stats = player.weapon_stats()
            if stats.get("kind") == "melee":
                return
            slot = player.slot
            mag = int(stats.get("mag", 0) or 0)
            if mag <= 0 or player.ammo[slot] >= mag or player.reserve[slot] <= 0:
                return
            if player.reload_until > now():
                return
            player.reload_until = now() + float(stats.get("reload", 1.5))
            player.send({"t": "reloading", "time": float(stats.get("reload", 1.5))})
            self.broadcast({"t": "anim", "id": player.pid, "a": "reload"},
                           exclude=player.pid)

    def finish_reload(self, player: Player) -> None:
        stats = player.weapon_stats()
        slot = player.slot
        mag = int(stats.get("mag", 0) or 0)
        need = mag - player.ammo[slot]
        take = min(need, player.reserve[slot])
        player.ammo[slot] += take
        player.reserve[slot] -= take
        player.reload_until = 0.0
        player.send({"t": "you", "ammo": player.ammo[slot],
                     "reserve": player.reserve[slot], "slot": slot})

    def _refused(self, player: Player, message: Dict[str, Any]) -> None:
        """A fire turned away before it got anywhere.  A charged item
        (a summoning staff, a jar to drink, a strike to call) greys out on
        the client the moment it is pressed, so the client is told its real
        cooldown -- otherwise a press that came a moment too soon after
        drawing it, or while the round was not running, would leave it
        spent for a minute having done nothing.  The client names the item
        it pressed (``w``): the slot it holds may not be the one here yet."""
        named = message.get("w")
        item = ""
        if isinstance(named, str) and named:
            for i in range(catalog.HOTBAR_SIZE):
                held = player.weapon(i) or {}
                if held.get("item_id") == named and player.weapon_stats(i).get("kind") in CHARGED_KINDS:
                    item = named
                    break
        if not item and player.weapon_stats().get("kind") in CHARGED_KINDS:
            item = (player.weapon() or {}).get("item_id", "")
        if item:
            player.send({"t": "cd", "w": item, "s": round(self.gear.cooldown_left(player, item), 2)})

    def handle_fire(self, player: Player, message: Dict[str, Any]) -> None:
        with self.lock:
            if not player.alive or self.phase not in ("active", "setup"):
                self._refused(player, message)
                return
            # Nothing in your hands, nothing to fire.  The client stops this
            # too; this is the half that a modified client cannot skip.
            if player.stowed:
                self._refused(player, message)
                return
            stats = player.weapon_stats()
            if stats.get("admin"):
                self.handle_admin_fire(player, message)
                return
            # stunned, frozen solid or a toad: nothing works
            if not self.gear.can_fire(player):
                self._refused(player, message)
                return
            moment = now()
            if moment < player.next_fire or moment < player.reload_until:
                self._refused(player, message)
                return
            stats = player.weapon_stats()
            slot = player.slot
            kind = stats.get("kind", "hitscan")
            rpm = float(stats.get("rpm", 240) or 240)
            player.next_fire = moment + max(0.03, 60.0 / max(1.0, rpm))

            direction = message.get("d")
            if not (isinstance(direction, list) and len(direction) == 3):
                self._refused(player, message)
                return
            try:
                direction = normalise([float(direction[0]), float(direction[1]),
                                       float(direction[2])])
            except (TypeError, ValueError):
                self._refused(player, message)
                return

            origin = [player.pos[0], player.pos[1] + EYE_HEIGHT, player.pos[2]]
            item = player.weapon() or {}
            weapon_name = item.get("name", "Unknown")
            item_id = item.get("item_id", "")
            # the event weapons' own kinds: beams, cones, strikes, turrets,
            # summons, abilities, things to eat (app/game/gear.py)
            if kind in GEAR_KINDS:
                self.gear.fire(player, slot, stats, direction, origin)
                return
            if kind == "melee":
                reaping = self.spend_souls(player, stats)
                if reaping is not None:
                    stats = reaping
                stats = self.gear.prepare(player, stats)
                with self.gear.using(player, stats, weapon_name, item_id) as ctx:
                    self.do_melee(player, direction, stats)
                self.gear.after(player, stats, ctx)
                self.broadcast({"t": "fx", "k": "swing", "id": player.pid},
                               exclude=player.pid)
                if self.gear.has(player, "cloak"):
                    self.gear.remove(player, "cloak")
                return
            if kind == "support":
                if player.ammo[slot] <= 0:
                    self.handle_reload(player)
                    return
                player.ammo[slot] -= 1
                self.do_support(player, direction, stats, origin)
                player.send({"t": "you", "ammo": player.ammo[slot],
                             "reserve": player.reserve[slot], "slot": slot})
                return

            if player.ammo[slot] <= 0:
                self.handle_reload(player)
                return
            player.ammo[slot] -= 1
            player.spawn_protect_until = 0.0
            if self.gear.has(player, "cloak"):
                self.gear.remove(player, "cloak")
            player.send({"t": "you", "ammo": player.ammo[slot],
                         "reserve": player.reserve[slot], "slot": slot})
            stats = self.gear.prepare(player, stats)

            if kind == "projectile":
                self.gear.launch(player, stats, origin, direction, weapon_name, item_id)
                return

            direction = self.gear.aim(player, stats, origin, direction)
            with self.gear.using(player, stats, weapon_name, item_id) as ctx:
                self.do_hitscan(player, origin, direction, stats)
            self.gear.after(player, stats, ctx)
            self.broadcast({"t": "fx", "k": "shot", "id": player.pid,
                            "o": origin, "d": direction,
                            "w": item_id, "c": stats.get("tracer") or ""},
                           exclude=player.pid)

    def do_hitscan(self, player: Player, origin, direction,
                   stats: Dict[str, Any]) -> None:
        pellets = int(stats.get("pellets", 1) or 1)
        spread = float(stats.get("spread", 1.0)) * math.pi / 180.0
        max_range = float(stats.get("range", 200))
        weapon_name = (player.weapon() or {}).get("name", "Unknown")
        hits = 0
        rng = random.Random()
        for _ in range(pellets):
            aim = direction
            if spread > 0:
                yaw_off = rng.gauss(0, spread * 0.5)
                pitch_off = rng.gauss(0, spread * 0.5)
                aim = self._offset_direction(direction, yaw_off, pitch_off)
            wall = self.ray_world(origin, aim, max_range)
            # a piercing round goes on through whoever it hits, up to
            # ``pierce`` more, each a little weaker
            through = int(stats.get("pierce", 0) or 0)
            start, gone = list(origin), 0.0
            for depth in range(through + 1):
                victim, distance, headshot = self.nearest_player_hit(
                    player, start, aim, min(wall, max_range) - gone)
                if victim is None:
                    break
                damage = float(stats.get("damage", 20)) * (0.8 ** depth)
                if headshot:
                    damage *= float(stats.get("headshot", 1.0))
                falloff = float(stats.get("falloff", 0.0))
                if falloff > 0:
                    ratio = clamp((gone + distance) / max_range, 0.0, 1.0)
                    damage *= (1.0 - falloff * ratio)
                hits += 1
                self.apply_damage(victim, player, damage, weapon_name, headshot)
                step = distance + 1.6
                gone += step
                start = [start[0] + aim[0] * step, start[1] + aim[1] * step,
                         start[2] + aim[2] * step]
        if hits:
            player.send({"t": "hit", "n": hits})

    @staticmethod
    def _offset_direction(direction, yaw_off, pitch_off):
        yaw = math.atan2(direction[0], direction[2]) + yaw_off
        pitch = math.asin(clamp(direction[1], -1.0, 1.0)) + pitch_off
        cos_p = math.cos(pitch)
        return [math.sin(yaw) * cos_p, math.sin(pitch), math.cos(yaw) * cos_p]

    def nearest_player_hit(self, shooter: Player, origin, direction,
                           max_dist: float):
        best_victim = None
        best_dist = max_dist
        best_head = False
        for other in self.players.values():
            if other is shooter or not other.alive:
                continue
            if other.team == shooter.team and not self.friendly_fire:
                continue
            if now() < other.spawn_protect_until:
                continue
            lo, hi = other.hitbox()
            distance = ray_aabb(origin, direction, lo, hi)
            if distance is None or distance >= best_dist:
                continue
            hlo, hhi = other.head_box()
            head_hit = ray_aabb(origin, direction, hlo, hhi)
            best_victim = other
            best_dist = distance
            best_head = head_hit is not None
        if self.gear.minions:
            minion, distance = self.gear.ray_minions(shooter, origin, direction, best_dist)
            if minion is not None:
                return minion, distance, False
        return best_victim, best_dist, best_head

    # ------------------------------------------------------------- souls
    # The Hollow Harvester keeps a soul for every kill it takes (up to
    # ``souls``) and spends them all on the next swing: a wider, longer, harder
    # reaping arc that mends its wielder a little per soul.  Balanced as a
    # reward for chaining kills rather than a way to open a fight: a cold
    # swing is an ordinary, slower-than-a-sword blade.
    def bank_soul(self, killer: Optional[Player], where=None) -> None:
        if killer is None or not killer.alive:
            return
        stats = killer.weapon_stats() if not killer.stowed else {}
        cap = int(stats.get("souls", 0) or 0)
        if cap <= 0 or stats.get("kind") != "melee":
            return
        held = min(cap, int(killer.extra.get("souls", 0)) + 1)
        killer.extra["souls"] = held
        killer.send({"t": "souls", "n": held, "max": cap})
        if where is not None:
            self.broadcast({"t": "fx", "k": "soul", "p": [round(v, 2) for v in where],
                            "id": killer.pid})

    def spend_souls(self, player: Player, stats: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """The stats for a reaping swing, or None when no souls are banked."""
        held = int(player.extra.get("souls", 0) or 0)
        if held <= 0 or not stats.get("souls"):
            return None
        player.extra["souls"] = 0
        reaping = dict(stats)
        reaping["damage"] = float(stats.get("damage", 30)) + \
            float(stats.get("soul_damage", 0)) * held
        reaping["arc"] = max(float(stats.get("arc", 0.55)), float(stats.get("soul_arc", 1.0)))
        reaping["range"] = float(stats.get("range", 9.0)) + float(stats.get("soul_range", 0))
        reaping["knockback"] = float(stats.get("knockback", 0)) * 1.5
        heal = float(stats.get("soul_heal", 0)) * held
        if heal > 0:
            self.heal(player, heal, player)
        player.send({"t": "souls", "n": 0, "max": int(stats.get("souls", 0)),
                     "spent": held})
        self.broadcast({"t": "fx", "k": "reap", "id": player.pid, "n": held})
        return reaping

    def do_melee(self, player: Player, direction, stats: Dict[str, Any]) -> None:
        reach = float(stats.get("range", 9.0))
        arc = float(stats.get("arc", 0.55))
        origin = [player.pos[0], player.pos[1] + 3.4, player.pos[2]]
        weapon_name = (player.weapon() or {}).get("name", "Fists")
        hit_any = 0
        for other in list(self.players.values()):
            if other is player or not other.alive:
                continue
            if other.team == player.team and not self.friendly_fire:
                continue
            if now() < other.spawn_protect_until:
                continue
            target = [other.pos[0], other.pos[1] + 2.6, other.pos[2]]
            delta = [target[0] - origin[0], target[1] - origin[1],
                     target[2] - origin[2]]
            distance = vec_len(delta)
            if distance > reach:
                continue
            unit = normalise(delta)
            if (unit[0] * direction[0] + unit[1] * direction[1]
                    + unit[2] * direction[2]) < (1.0 - arc):
                continue
            if not self.line_of_sight(origin, target):
                continue
            hit_any += 1
            self.apply_damage(other, player, float(stats.get("damage", 30)),
                              weapon_name, False)
            knock = float(stats.get("knockback", 0))
            if knock:
                other.send({"t": "knock", "v": [unit[0] * knock, knock * 0.35,
                                                unit[2] * knock]})
        if self.gear.minions:
            hit_any += self.gear.melee_minions(player, origin, direction, reach, arc,
                                               float(stats.get("damage", 30)), weapon_name)
        if hit_any:
            player.send({"t": "hit", "n": hit_any})

    def do_support(self, player: Player, direction, stats: Dict[str, Any],
                   origin) -> None:
        reach = float(stats.get("range", 14.0))
        healed = 0
        best = None
        best_dot = 0.55
        for other in self.players.values():
            if not other.alive or other.team != player.team or other is player:
                continue
            target = [other.pos[0], other.pos[1] + 3.0, other.pos[2]]
            delta = [target[0] - origin[0], target[1] - origin[1],
                     target[2] - origin[2]]
            if vec_len(delta) > reach:
                continue
            unit = normalise(delta)
            dot = (unit[0] * direction[0] + unit[1] * direction[1]
                   + unit[2] * direction[2])
            if dot > best_dot:
                best_dot = dot
                best = other
        amount = float(stats.get("heal", 30))
        if best is not None:
            healed = self.heal(best, amount, player)
            player.send({"t": "hit", "n": 1, "heal": healed})
            player.score += 1
        else:
            self.heal(player, float(stats.get("self_heal", amount * 0.6)), player)

    def heal(self, target: Player, amount: float,
             source: Optional[Player] = None) -> int:
        before = target.health
        # never past the most this player can have -- and never pulled down
        # to it, either (a Titan Tonic's 10,000 survives a medkit)
        cap = max(max_health(target), before)
        target.health = int(clamp(target.health + amount, 0, cap))
        gained = target.health - before
        if gained:
            target.send({"t": "heal", "hp": target.health, "amt": gained,
                         "by": source.username if source else ""})
        return gained

    # ---------------------------------------------------------------- damage
    def apply_damage(self, victim: Player, attacker: Optional[Player],
                     amount: float, weapon_name: str,
                     headshot: bool = False) -> None:
        if isinstance(victim, Minion):
            self.gear.hurt_minion(victim, attacker, amount, weapon_name)
            return
        if not victim.alive or amount <= 0:
            return
        if now() < victim.spawn_protect_until:
            return
        amount = self.gear.adjust(victim, attacker, float(amount), headshot)
        if amount <= 0:
            return
        victim.health -= amount
        victim.last_damage_from = attacker.pid if attacker else None
        victim.last_damage_at = now()
        victim.send({"t": "dmg", "hp": max(0, int(victim.health)),
                     "a": round(amount, 1),
                     "from": attacker.pos if attacker else victim.pos,
                     "by": attacker.username if attacker else "",
                     "hs": headshot})
        if attacker is not None:
            attacker.send({"t": "dealt", "a": round(amount, 1),
                           "hs": headshot, "target": victim.pid,
                           "hp": max(0, int(victim.health))})
            if victim.brain is not None and attacker is not victim:
                victim.brain.hurt_by(attacker)
        if victim.health <= 0:
            self.kill(victim, attacker, weapon_name, headshot)
        self.gear.landed(victim, attacker, amount, headshot)

    # ---------------------------------------------------------- admin tools
    # What the Admin Tools (app/game/admin_tools.py) do in this world; Last
    # Light adds the infected.
    def admin_smite(self, victim, attacker: Player, headshot: bool = False) -> None:
        """Dead, whatever it is: past shields, armour and a death refused."""
        if isinstance(victim, Minion):
            self.gear.kill_minion(victim, attacker)
            return
        if isinstance(victim, Player) and victim.alive:
            self.kill(victim, attacker, "Smite", headshot)

    def admin_horde(self, player: Player, point) -> Any:
        """Zombies at ``point``.  With no infected in this world, the Horde
        Horn raises zombie minions on the admin's side instead (as many as
        the round allows, the oldest making way)."""
        made = self.gear.raise_at(player, point, admin_tools.ZOMBIE_MINION,
                                  admin_tools.ZOMBIE_MINION["count"], "admin_horn",
                                  limit=admin_tools.MINION_CAP)
        return made or "No room for more zombies in this round."

    def admin_purge(self, player: Player, radius: float) -> int:
        count = 0
        for m in list(self.gear.minions.values()):
            if math.dist(m.pos, player.pos) <= radius:
                self.gear.kill_minion(m, None, quiet=True)
                count += 1
        return count

    def kill(self, victim: Player, killer: Optional[Player],
             weapon_name: str, headshot: bool = False) -> None:
        if not victim.alive:
            return
        victim.alive = False
        victim.health = 0
        victim.deaths += 1
        victim.pd += 1
        victim.streak = 0
        victim.respawn_at = now() + self.respawn_seconds
        if killer is not None and killer is not victim:
            killer.kills += 1
            killer.pk += 1
            killer.score += 10
            killer.streak += 1
            if weapon_name == (killer.weapon() or {}).get("name"):
                self.bank_soul(killer, [victim.pos[0], victim.pos[1] + 2.6, victim.pos[2]])
        elif killer is victim:
            victim.score = max(0, victim.score - 5)
        self.broadcast({
            "t": "kill",
            "k": killer.username if killer else "",
            "kid": killer.pid if killer else 0,
            "kteam": killer.team if killer else "",
            "v": victim.username, "vid": victim.pid, "vteam": victim.team,
            "w": weapon_name, "hs": headshot,
            "streak": killer.streak if killer else 0,
        })
        victim.send({"t": "died", "in": self.respawn_seconds,
                     "by": killer.username if killer else weapon_name})
        self.on_kill(killer, victim, weapon_name)
        if self.bots is not None:
            self.bots.on_kill(killer, victim, weapon_name)

    # ------------------------------------------------------------------ chat
    def handle_chat(self, player: Player, message: Dict[str, Any]) -> None:
        text = message.get("m")
        if not isinstance(text, str):
            return
        text = " ".join(text.split())[:CHAT_MAX]
        if not text:
            return
        moment = now()
        player.chat_times = [t for t in player.chat_times if moment - t < 10.0]
        if len(player.chat_times) >= 6:
            player.send({"t": "chat", "kind": "system", "from": "",
                         "m": "You are talking too fast.", "at": time.time()})
            return
        player.chat_times.append(moment)
        text = self.family_gate(player, text)
        if text is None:
            return
        team_only = bool(message.get("team"))
        entry = {"t": "chat", "from": player.username, "id": player.pid,
                 "uid": player.user_id, "team": player.team, "m": text,
                 "kind": "team" if team_only else "all", "at": time.time(),
                 "admin": player.admin}
        if team_only:
            self.deliver_chat(entry, team=player.team)
            if self.bots is not None:
                # the team's bots read team chat too
                self.bots.on_team_chat(entry)
                if player.brain is None:
                    self.bots.wants_report = True
                    wake = getattr(self.host, "wake_heartbeat", None)
                    if wake is not None:
                        wake()
        else:
            self.chat_log.append(entry)
            del self.chat_log[:-120]
            self.deliver_chat(entry)
        if self.bots is not None and player.brain is None and not team_only:
            # somebody real said something: let the bots hear it promptly
            self.bots.wants_report = True
            wake = getattr(self.host, "wake_heartbeat", None)
            if wake is not None:
                wake()

    # ------------------------------------------------- Safe Chat (app/family)
    # A child account carries its chat setting in the signed join ticket.
    # What a child says is checked before anybody hears it; what anybody
    # says to a child is checked per child on the way out, so the rest of
    # the round's chat is untouched.  Lines a child was kept from are told to
    # the web server, which tells that child's parent.

    def family_gate(self, player: Player, text: str) -> Optional[str]:
        """The line a child may say (possibly with words blanked), or None
        when it is not to be said at all.  Everybody else's goes through."""
        fam = player.family
        if fam is None:
            return text
        if fam.get("chat") == "off":
            player.send({"t": "chat", "kind": "system", "from": "", "id": 0,
                         "m": "Chat is switched off on your account.",
                         "at": time.time()})
            return None
        verdict = shield.scan(text, author_is_child=True, channel="game")
        if verdict.flagged:
            self._family_report(player, "said", verdict, text)
        if verdict.blocked:
            player.send({"t": "chat", "kind": "system", "from": "", "id": 0,
                         "m": shield.kid_notice(verdict), "at": time.time()})
            return None
        if verdict.action == "mask":
            return verdict.masked
        return text

    def _family_report(self, player: Player, event: str, verdict: Any,
                       text: str, other: str = "") -> None:
        report = getattr(self.host, "queue_report", None)
        if report is None:
            return
        report({"kind": "family", "world": self.world_id,
                "user_id": player.user_id, "event": event,
                "categories": list(verdict.categories),
                "excerpt": shield.excerpt(text), "other": other})

    def chat_for(self, recipient: Player, entry: Dict[str, Any],
                 cache: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """``entry`` as ``recipient`` should see it: unchanged for most,
        blanked or withheld for a child.  ``cache`` holds the verdict so one
        line is scanned once however many children are listening."""
        fam = recipient.family
        if fam is None or entry.get("kind") == "system":
            return entry
        if fam.get("chat") == "off":
            return None
        if int(entry.get("uid", 0) or 0) == recipient.user_id:
            return entry
        if "verdict" not in cache:
            cache["verdict"] = shield.scan(str(entry.get("m", "")),
                                           author_is_child=False, channel="game")
        verdict = cache["verdict"]
        if verdict.blocked:
            if verdict.severity == "high" or "contact" in verdict.categories:
                self._family_report(recipient, "heard", verdict,
                                    str(entry.get("m", "")), str(entry.get("from", "")))
            return None
        if verdict.action == "mask":
            masked = dict(entry)
            masked["m"] = verdict.masked
            return masked
        return entry

    def deliver_chat(self, entry: Dict[str, Any], team: Optional[str] = None) -> None:
        """``broadcast`` for player chat lines, with Safe Chat for children."""
        cache: Dict[str, Any] = {}
        for player in list(self.players.values()):
            if team is not None and player.team != team:
                continue
            shown = self.chat_for(player, entry, cache)
            if shown is not None:
                player.send(shown)

    def chat_history_for(self, player: Player) -> List[Dict[str, Any]]:
        """The recent public chat a joining player is shown."""
        recent = self.chat_log[-25:]
        if player.family is None:
            return recent
        out = []
        for entry in recent:
            shown = self.chat_for(player, entry, {})
            if shown is not None:
                out.append(shown)
        return out

    # ------------------------------------------------------------- vote/round
    def handle_vote(self, player: Player, message: Dict[str, Any]) -> None:
        with self.lock:
            if not self.vote_open:
                return
            player.vote = bool(message.get("v"))
            self.broadcast_vote()

    def broadcast_vote(self) -> None:
        yes = sum(1 for p in self.players.values() if p.vote is True)
        no = sum(1 for p in self.players.values() if p.vote is False)
        total = max(1, len(self.players))
        self.broadcast({"t": "vote", "open": self.vote_open, "yes": yes,
                        "no": no, "total": total,
                        "needed": math.ceil(total * 0.8),
                        "ends_in": max(0.0, round(self.vote_ends - now(), 1))})

    def start_vote(self) -> None:
        from .. import config
        if not (self.shuffle_enabled and self.world.get("shuffle", True)):
            self.phase = "restarting"
            self.phase_until = now() + 6.0
            return
        self.vote_open = True
        self.vote_ends = now() + config.SHUFFLE_VOTE_SECONDS
        self.phase = "voting"
        self.phase_until = self.vote_ends
        for player in self.players.values():
            player.vote = None
        self.system_message(
            "Round over -- vote to shuffle the teams! (%ds)"
            % config.SHUFFLE_VOTE_SECONDS)
        self.broadcast_vote()
        if self.bots is not None:
            self.bots.on_vote_start(config.SHUFFLE_VOTE_SECONDS)

    def resolve_vote(self) -> None:
        from .. import config
        yes = sum(1 for p in self.players.values() if p.vote is True)
        total = max(1, len(self.players))
        ratio = yes / float(total)
        self.vote_open = False
        if ratio >= config.SHUFFLE_VOTE_RATIO:
            self.shuffle_teams()
            self.system_message(
                "Teams shuffled! (%d/%d voted yes)" % (yes, total))
        else:
            self.system_message(
                "Not enough votes to shuffle (%d/%d) -- teams stay as they are."
                % (yes, total))
        self.broadcast({"t": "vote", "open": False, "yes": yes,
                        "no": total - yes, "total": total,
                        "result": ratio >= config.SHUFFLE_VOTE_RATIO})
        self.phase = "restarting"
        self.phase_until = now() + 4.0

    def shuffle_teams(self) -> None:
        teams = self.team_names()
        if not teams:
            return
        players = list(self.players.values())
        random.shuffle(players)
        for index, player in enumerate(players):
            player.team = teams[index % len(teams)]
            player.send({"t": "team", "team": player.team})
        self.broadcast({"t": "teams",
                        "map": {p.pid: p.team for p in self.players.values()}})

    def end_round(self, winner: str, reason: str = "") -> None:
        self.phase = "ended"
        self.phase_until = now() + 8.0
        self.broadcast({"t": "round_end", "winner": winner, "reason": reason,
                        "scores": self.scoreboard()})
        for player in self.players.values():
            if player.team == winner:
                player.score += 50
            self.host.report_round(self, player, won=player.team == winner)
        if self.bots is not None:
            self.bots.on_round_end(winner, reason)

    def scoreboard(self) -> List[Dict[str, Any]]:
        rows = [{"id": p.pid, "name": p.username, "uid": p.user_id,
                 "team": p.team, "kills": p.kills, "deaths": p.deaths,
                 "score": p.score, "ping": p.ping, "coins": p.coins}
                for p in self.players.values()]
        rows.sort(key=lambda r: (-r["score"], -r["kills"], r["name"].lower()))
        return rows

    def restart_round(self) -> None:
        self.round_number += 1
        self.phase = "active"
        self.projectiles.clear()
        self.gear.reset()
        for player in self.players.values():
            player.vote = None
            player.kills = 0
            player.deaths = 0
            self.spawn_player(player)
        self.broadcast({"t": "round_start", "round": self.round_number,
                        "state": self.full_state()})
        self.system_message("Round %d -- go!" % self.round_number)
        if self.bots is not None:
            self.bots.on_round_start()

    # ------------------------------------------------------------------ tick
    def full_state(self) -> Dict[str, Any]:
        state = {
            "phase": self.phase,
            "round": self.round_number,
            "players": len(self.players),
            "max_players": self.max_players,
            "instance": self.instance_id,
            "scoreboard": self.scoreboard(),
            "vote_open": self.vote_open,
            "vote_ends_in": max(0.0, round(self.vote_ends - now(), 1))
            if self.vote_open else 0.0,
        }
        state.update(self.round_state())
        state["gear"] = self.gear.state()
        return state

    def snapshot(self) -> Dict[str, Any]:
        rows = []
        for player in self.players.values():
            rows.append([
                player.pid,
                round(player.pos[0], 2), round(player.pos[1], 2),
                round(player.pos[2], 2),
                round(player.yaw, 3), round(player.pitch, 3),
                player.anim, int(player.health), player.held_slot(),
                1 if player.alive else 0, self.gear.bits(player),
            ])
        payload: Dict[str, Any] = {"t": "snap", "k": self.tick_count, "ps": rows}
        if self.projectiles:
            payload["pr"] = [[p.ident, round(p.pos[0], 2), round(p.pos[1], 2),
                              round(p.pos[2], 2)] + ([p.kind] if p.kind != "rocket" else [])
                             for p in self.projectiles]
        self.gear.snapshot(payload)
        return payload

    def step_projectiles(self, dt: float) -> None:
        if not self.projectiles:
            return
        alive: List[Projectile] = []
        batch = self.projectiles
        # anything launched while these move (bomblets, splits, a volley's
        # next round) lands in a fresh list and flies from the next tick
        self.projectiles = []
        for proj in batch:
            steer = self.gear.steer(proj, dt) if (proj.data or proj.stats.get("homing")
                                                  or proj.stats.get("guided")
                                                  or proj.stats.get("split")) else None
            if steer == "stuck":
                alive.append(proj)
                continue
            if steer == "gone":
                self.broadcast({"t": "fx", "k": "gone", "id": proj.ident})
                continue
            if steer == "boom":
                self._detonate(proj)
                continue
            proj.vel[1] -= GRAVITY * 0.35 * float(proj.stats.get("gravity_scale", 1.0)) * dt
            start = list(proj.pos)
            proj.pos[0] += proj.vel[0] * dt
            proj.pos[1] += proj.vel[1] * dt
            proj.pos[2] += proj.vel[2] * dt
            delta = [proj.pos[0] - start[0], proj.pos[1] - start[1],
                     proj.pos[2] - start[2]]
            travel = vec_len(delta)
            direction = normalise(delta)
            exploded = False
            if travel > 0:
                wall = self.ray_world(start, direction, travel)
                victim, distance, _ = self.nearest_player_hit(
                    self._owner(proj), start, direction, min(wall, travel))
                if victim is not None:
                    point = [start[0] + direction[0] * distance,
                             start[1] + direction[1] * distance,
                             start[2] + direction[2] * distance]
                    proj.pos = point
                    exploded = not self.gear.impact(proj, victim, point, False)
                elif wall < travel:
                    point = [start[0] + direction[0] * wall,
                             start[1] + direction[1] * wall,
                             start[2] + direction[2] * wall]
                    proj.pos = point
                    exploded = not self.gear.impact(proj, None, point, True)
            if proj.pos[1] < self.map.get("kill_y", -60) or \
                    (now() - proj.born > 8.0 and "stuck" not in proj.data):
                exploded = True
            if exploded:
                self._detonate(proj)
            else:
                alive.append(proj)
        self.projectiles = alive + self.projectiles

    def _detonate(self, proj: Projectile) -> None:
        """A projectile going off, with whoever fired it as the one doing
        the damage (so a burning round sets fire to what it hits)."""
        owner = self.players.get(proj.pid_owner)
        if owner is not None:
            with self.gear.using(owner, proj.stats, proj.weapon or "",
                                 proj.data.get("item", "")):
                self.explode(proj)
        else:
            self.explode(proj)
        self.gear.exploded(proj)

    def _owner(self, proj: Projectile) -> Player:
        owner = self.players.get(proj.pid_owner)
        if owner is not None:
            return owner
        ghost = Player(-1, 0, "", {}, None)
        ghost.team = proj.team
        return ghost

    def explode(self, proj: Projectile) -> None:
        stats = proj.stats
        radius = float(stats.get("splash", 8.0))
        splash = float(stats.get("splash_damage", stats.get("damage", 50)))
        # a projectile that has been bouncing round the room (``bounce_ramp``)
        # hits harder for every wall it has come off
        splash *= float((getattr(proj, "data", None) or {}).get("ramp", 1.0))
        owner = self.players.get(proj.pid_owner)
        weapon_name = proj.weapon or "Blast Launcher"
        self.broadcast({"t": "fx", "k": "explode", "p": proj.pos,
                        "r": radius, "id": proj.ident, "kind": proj.kind})
        self.treat(proj, owner)
        for player in list(self.players.values()):
            if not player.alive:
                continue
            centre = [player.pos[0], player.pos[1] + 2.6, player.pos[2]]
            distance = math.dist(centre, proj.pos)
            if distance > radius:
                continue
            falloff = 1.0 - (distance / radius) ** 1.4
            same_team = owner is not None and player.team == owner.team
            if player is owner:
                damage = splash * falloff * float(stats.get("self_damage", 0.4))
            elif same_team and not self.friendly_fire:
                damage = 0.0
            else:
                damage = splash * falloff
            knock = float(stats.get("knockback", 20)) * falloff
            if stats.get("pull"):
                knock = -abs(knock)          # a magnet: everything comes in
            if player is owner:
                # the owner gets a stronger shove than a bystander, which is
                # what makes a floor-aimed rocket a usable jump
                knock *= float(stats.get("self_knockback", 1.0))
            if knock > 0:
                push = normalise([centre[0] - proj.pos[0],
                                  max(0.4, centre[1] - proj.pos[1]),
                                  centre[2] - proj.pos[2]])
                player.send({"t": "knock",
                             "v": [push[0] * knock, abs(push[1]) * knock * 1.15,
                                   push[2] * knock]})
            if damage > 0.5:
                self.apply_damage(player, owner, damage, weapon_name, False)
        if self.gear.minions:
            self.gear.blast_minions(proj.pos, radius, splash, owner, weapon_name)

    def treat(self, proj: Projectile, owner: Optional[Player]) -> None:
        """The Jack-o'-Launcher's candy: every teammate in the blast -- the
        one who fired it too -- is patched up by ``treat_heal`` (less at the
        edge of the blast, never less than half)."""
        amount = float(proj.stats.get("treat_heal", 0) or 0)
        if amount <= 0:
            return
        radius = float(proj.stats.get("splash", 8.0))
        team = owner.team if owner is not None else proj.team
        healed = 0
        for player in list(self.players.values()):
            if not player.alive or player.extra.get("downed"):
                continue
            if player is not owner and player.team != team:
                continue
            centre = [player.pos[0], player.pos[1] + 2.6, player.pos[2]]
            distance = math.dist(centre, proj.pos)
            if distance > radius:
                continue
            share = max(0.5, 1.0 - distance / radius)
            if self.heal(player, amount * share, owner):
                healed += 1
        if healed and owner is not None:
            owner.send({"t": "hit", "n": 0, "heal": healed})

    def tick(self) -> None:
        """One step of the round.

        Every stage runs on its own guard (``_stage``).  A stage that throws
        -- a world's rule tripping over a player who left mid-step, a bot
        with a bad path -- used to unwind the whole tick before the snapshot
        went out, every tick, so the world froze for everybody in it: you
        could still walk about (movement is predicted locally) but nothing
        else moved until you rejoined.  Now the stage is skipped for that
        tick, the error is logged, and the snapshot always goes out."""
        with self.lock:
            self.tick_count += 1
            moment = now()
            for player in list(self.players.values()):
                if not player.connected:
                    continue
                self._stage("player", self._tick_player, player, moment)
            if self.bots is not None:
                self._stage("bots", self.bots.tick, TICK_DT)
            self._stage("silent", self.drop_silent, moment)
            self._stage("projectiles", self.step_projectiles, TICK_DT)
            self._stage("gear", self.gear.tick, TICK_DT)
            self._stage("world", self.on_tick, TICK_DT)
            self._stage("phase", self._tick_phase, moment)
            self._stage("snapshot", self._send_snapshot)
            if moment - self.last_broadcast_state > 1.0:
                self.last_broadcast_state = moment
                self._stage("state", self._send_state)

    def _tick_player(self, player: Player, moment: float) -> None:
        if not player.alive and moment >= player.respawn_at:
            if self.phase in ("active", "setup"):
                self.spawn_player(player)
        if player.reload_until and moment >= player.reload_until:
            self.finish_reload(player)
        if not player.visit_recorded and \
                (moment - player.joined_at) >= VISIT_SECONDS:
            player.visit_recorded = True
            self.host.report_visit(self, player)

    def _tick_phase(self, moment: float) -> None:
        if self.phase == "ended" and moment >= self.phase_until:
            self.start_vote()
        elif self.phase == "voting" and moment >= self.vote_ends:
            self.resolve_vote()
        elif self.phase == "restarting" and moment >= self.phase_until:
            self.restart_round()

    def _send_snapshot(self) -> None:
        self.broadcast(self.snapshot())

    def _send_state(self) -> None:
        self.broadcast({"t": "state", "s": self.full_state()})
        if self.vote_open:
            self.broadcast_vote()

    def _stage(self, name: str, fn, *args) -> None:
        try:
            fn(*args)
        except Exception:
            # log the first time and then now and again, not twenty times a
            # second for as long as whatever it is lasts
            errors = self.__dict__.setdefault("_stage_errors", {})
            count = errors.get(name, 0) + 1
            errors[name] = count
            if count == 1 or count % 600 == 0:
                print("[game] %s/%s: tick stage %r failed (%d so far)"
                      % (self.world_id, self.instance_id, name, count))
                traceback.print_exc()

    def drop_silent(self, moment: float) -> None:
        """Let go of connections that have stopped saying anything.

        Called from the tick.  The socket is closed as well as forgotten, so
        the reader thread sitting on it unwinds and runs its own clean-up;
        ``remove_player`` is happy to be called twice, and it is the one
        that tells everybody and files the stats.
        """
        for player in list(self.players.values()):
            # any frame from the peer counts, the replies to the host's
            # keep-alive pings included (a background tab sends no messages
            # of its own for minutes, but its browser still answers pings)
            heard = max(player.last_message, getattr(player.ws, "last_frame", 0.0) or 0.0)
            if moment - heard < SILENT_SECONDS:
                continue
            player.connected = False
            try:
                if player.ws is not None:
                    player.ws.close()
            except Exception:
                pass
            self.remove_player(player.pid)

    # ------------------------------------------------------------------ info
    def describe(self) -> Dict[str, Any]:
        return {
            "id": self.instance_id,
            "players": [{"user_id": p.user_id, "name": p.username,
                         "team": p.team, "score": p.score, "kills": p.kills,
                         "bot": p.brain is not None}
                        for p in self.players.values()],
            "count": len(self.players),
            "bots": sum(1 for p in self.players.values() if p.brain is not None),
            "max": self.max_players,
            "phase": self.phase,
            "round": self.round_number,
            "uptime": round(now() - self.created_at, 1),
            "state": self.round_state(),
        }

    def is_full(self) -> bool:
        return len(self.players) >= self.max_players

    def is_empty(self) -> bool:
        return not self.players
