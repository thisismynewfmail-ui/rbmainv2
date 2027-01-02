"""Whodunit: a murder mystery (app/models/event_worlds/whodunit.py).

Everyone arrives as a guest, and at the start of each round the roles are
dealt in secret: one **murderer** (two in a big party) with a knife, one
**detective** (or two) with a revolver, and everybody else **innocent**.
Nobody is told who anybody else is.

**The murderer** wins by leaving nobody else standing.  The knife is kept
out of sight until it is drawn -- a guest holding a knife is a murderer --
and kills with one stab, or thrown (R) from a distance on a cooldown.

**The detective** wins (with every innocent) by shooting the murderer.  The
revolver kills with one shot and takes a while to reload; shoot an innocent
and the detective is disgraced on the spot -- out, the revolver on the floor
for any innocent brave enough to pick it up and finish the job as the
**hero**.

**The innocents** win by surviving the clock (or seeing the murderer shot).
Clues turn up round the place, and every one an innocent or the detective
picks up goes in the shared case file; enough clues and the file gives up a
hint, four in all, each sharper than the last:

1. *seen* -- where the murderer was a moment ago;
2. *trail* -- the murderer's footprints glow for a while;
3. *suspects* -- three names, one of them the murderer's;
4. *glimpse* -- the murderer stands out for a few seconds.

A murderer who picks a clue up burns it.

**The dead** are out until the next round, and talk only to each other.
The kill feed names the detective's shots but never the murderer's.

**Each place has a twist** (``extra["twist"]``): the manor's thunderstorm
puts the lights out, the express goes through tunnels (dark, and anybody
on the roof is swept off), the hotel holds a masquerade (every guest in the
same mask, no names), and the liner sails into fog banks.  The first twelve
are written in here (``_tw_<kind>_<stage>``); a place built since brings its
own as a :class:`~app.game.worlds.whodunit_twists.Twist`, which this holds
as ``self.tw`` and asks wherever a twist can matter.
"""
from __future__ import annotations

import math
import re
import time
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .. import instance as engine
from ...models import catalog
from ..bots.detour import Detour
from ..instance import (EYE_HEIGHT, JUMP_SPEED, MAX_HEALTH, STOW_SLOT, GameInstance, Player, normalise,
                        ray_aabb)
from ..maps.events import whodunit as wd_map
from . import area_rules, whodunit_twists
from .arena import NEVER, ArenaWorld

# the twists of the places that bring files of their own
area_rules.load("whodunit")

KNIFE_REACH = 6.5
KNIFE_ARC = 0.42
KNIFE_COOL = 0.9
THROW_SPEED = 78.0
THROW_GRAVITY = 14.0
THROW_COOL = 7.0
THROW_LIFE = 1.4
REVOLVER_RANGE = 170.0
REVOLVER_RELOAD = 2.6
CLUE_REACH = 3.2
GUN_REACH = 3.6
CLUE_EVERY = (3.5, 6.5)
CLUE_POINTS = 3
SURVIVE_POINTS = 15
MURDER_POINTS = 12
CATCH_POINTS = 40
TRAIL_SECONDS = 14.0
GLIMPSE_SECONDS = 6.0
SIGHT = 70.0
SIGHT_DIM = 24.0
SIGHT_LIT = 120.0          # a guest in the spotlight, seen from across the house
SPOT_R = 8.5               # the follow spot's circle on the boards
SPOT_SPEED = 26.0          # how fast the operator can swing it
TURBULENCE_SHOVE = 30.0    # a lurch out on the catwalks (less in the cabins)
RAID_R = 6.0               # a copper's flashlight on the floor
RAID_SPEED = 15.0          # how fast he swings it
RAID_COLLAR = 0.9          # seconds in the light before he has you
RAID_HOLD = 2.4            # cuffed where you stand, then off to the wagon
QUAKE_LINES = ["get inside the station!", "hold on", "its a quake", "the hull is groaning", "away from the trench"]
SAND_LINES = ["get inside!", "the chergui!", "i cant see a thing", "sand in my eyes", "find a wall"]
STATUE_SPEED = 2.4         # faster than this (a second) is moving, in the statues' hour
STATUE_SHOWN = 1.8         # how long a guest seen moving stays shown after stopping
HINTS = ("seen", "trail", "suspects", "glimpse")
# the twists that put the lights out (or the fog in): nobody sees far
DARK_TWISTS = ("storm", "tunnel", "fog", "overture", "raid", "statues", "sandstorm")
DEFAULTS: Dict[str, Any] = {}
# what a witness says, and what a bot that has worked it out says
SEEN_LINES = ["its {name}!", "{name} has a knife", "{name} is the murderer", "RUN its {name}",
              "{name} did it"]
MURDER_WORDS = ("murder", "killer", "knife", "its ", "it's", "did it", "sus", "stabbed")


def _defaults() -> Dict[str, Any]:
    if not DEFAULTS:
        from ...models.event_worlds import whodunit as meta
        for spec in meta.BOT_FIELDS:
            DEFAULTS[spec[0]] = spec[3]
    return DEFAULTS


def _item(item_id: str, name: str, kind: str, parts: List[Dict[str, Any]],
          **stats: Any) -> Dict[str, Any]:
    body = {"kind": kind, "rpm": stats.pop("rpm", 120), "mag": stats.pop("mag", 99),
            "reserve": 0, "range": stats.pop("range", 60), "custom": True}
    body.update(stats)
    return ArenaWorld.item(item_id, name, body, parts)


KNIFE = _item("wd_knife", "Knife", "wd_knife", [
    {"t": "box", "p": [0, 0, -0.1], "s": [0.22, 0.34, 0.9], "c": "#3a2418"},
    {"t": "box", "p": [0, 0.02, 0.4], "s": [0.5, 0.14, 0.14], "c": "#a8a8a8", "m": "metal"},
    {"t": "box", "p": [0, 0.04, 1.1], "s": [0.08, 0.32, 1.3], "c": "#d8dce4", "m": "metal"},
    {"t": "wedge", "p": [0, 0.04, 1.9], "s": [0.08, 0.32, 0.4], "c": "#d8dce4", "m": "metal"}],
    rpm=70, range=KNIFE_REACH, melee=True, sound="wd_stab")
REVOLVER = _item("wd_revolver", "Revolver", "wd_revolver", [
    {"t": "box", "p": [0, -0.35, -0.2], "s": [0.3, 0.8, 0.45], "c": "#5a3a24"},
    {"t": "cyl", "p": [0, 0.08, 0.15], "s": [0.5, 0.42, 0.5], "c": "#6a6e76", "m": "metal",
     "r": [1.5708, 0, 0]},
    {"t": "cyl", "p": [0, 0.12, 0.85], "s": [0.18, 1.2, 0.18], "c": "#4a4e56", "m": "metal",
     "r": [1.5708, 0, 0]},
    {"t": "box", "p": [0, 0.3, 1.38], "s": [0.06, 0.12, 0.06], "c": "#c8a040"}],
    rpm=40, range=REVOLVER_RANGE, mag=1, sound="wd_bang", tracer="#ffe2a0")


class WhodunitWorld(ArenaWorld):
    MAP = wd_map
    FFA = True
    ROUNDS_PER_AREA = 2
    SETUP_SECONDS = 12.0
    ROUND_SECONDS = 180.0
    RESULTS_SECONDS = 16.0
    ELIMINATION = True
    LOGO = "Whodunit"
    FREEZE_COUNTDOWN = True
    CUSTOM_KINDS = ("wd_knife", "wd_revolver")
    respawn_seconds = 6.0
    BOT_CHATTER = ["who is it", "sus", "stick together", "where is everyone", "gg", "not me",
                   "i saw nothing", "trust no one", "where's the detective", "lol"]
    # the twist of a place that brings its own (whodunit_twists.Twist), and
    # who is being taken for whom because of it: {pid: pid}
    tw: Optional[whodunit_twists.Twist] = None
    faces: Dict[int, int] = {}
    # whose knife the death being dealt with is (for the twist, never told)
    knifed_by: Optional[Player] = None

    # ------------------------------------------------------------ settings
    def setting(self, key: str) -> Any:
        cfg = getattr(self.bots, "cfg", None) if self.bots is not None else None
        value = (cfg or {}).get("whodunit_" + key)
        return _defaults().get(key) if value is None else value

    def pct(self, key: str) -> float:
        try:
            return max(0.0, min(1.0, float(self.setting(key)) / 100.0))
        except (TypeError, ValueError):
            return 0.5

    # ================================================================ setup
    def world_setup(self) -> None:
        self.roles: Dict[int, str] = {}
        self.clues: Dict[int, Dict[str, Any]] = {}
        self.bodies: List[Dict[str, Any]] = []
        self.knives: Dict[int, Dict[str, Any]] = {}
        self.gun: Optional[Dict[str, Any]] = None
        self.case = 0
        self.hints: List[str] = []
        self.hint_at: List[int] = []
        self.trail_until = 0.0
        self.glimpse_until = 0.0
        self.suspects: List[str] = []
        self.twist: Dict[str, Any] = {"kind": "", "on": False, "until": 0.0, "next": NEVER,
                                      "warn": 0.0}
        self.tws: Dict[str, Any] = {}
        self.next_clue = NEVER
        self.live_at = NEVER
        self.next_id = 1
        self.round_stats: Dict[int, Dict[str, float]] = {}
        self.counts: Dict[str, int] = {"murders": 0, "caught": 0, "misfires": 0, "clues": 0,
                                       "burned": 0, "hints": 0, "throws": 0, "rounds": 0,
                                       "gun_drops": 0, "heroes": 0, "twists": 0, "falls": 0}
        self.events_said: Dict[str, float] = {}
        self.landmarks: List[Tuple[List[float], str]] = []
        self.marks: Dict[str, List[Dict[str, Any]]] = {}
        self.caught_by = ""
        self.step_at: Dict[int, float] = {}
        self.tw = None
        self.faces = {}
        self.face_names: Dict[int, str] = {}
        self.faces_what = "both"
        self.faces_since = 0.0
        # the bots' graph with the switched solids' spots left out, once a
        # place has switched one (app/game/bots/detour.py)
        self.detour: Optional[Detour] = None
        self.solid_nodes: Dict[Tuple[str, str], Tuple[set, set]] = {}
        self.walk_all: Optional[bytearray] = None
        self.walk_now: Optional[bytearray] = None
        self.cut_rooms: Dict[str, set] = {}      # place -> rooms its solids have cut off
        self.twists_seen: Dict[str, int] = {}    # kind -> how many times it has come round
        self.look_for_bodies = 0.0

    def round_setup(self) -> None:
        area = self.area
        extra = area.get("extra") or {}
        self.marks = {k: list(v) for k, v in (area.get("points") or {}).items()}
        self.landmarks = [(list(m["p"]), m["name"]) for m in area.get("landmarks") or []]
        self.ROUND_SECONDS = float(extra.get("round_seconds") or WhodunitWorld.ROUND_SECONDS)
        self.roles = {}
        self.clues = {}
        self.bodies = []
        self.knives = {}
        self.gun = None
        self.case = 0
        self.hints = []
        self.trail_until = 0.0
        self.glimpse_until = 0.0
        self.suspects = []
        self.round_stats = {}
        self.events_said = {}
        self.caught_by = ""
        self.step_at = {}
        if self.twist.get("on"):
            # a case that ended with the twist on: undo it (doors, cells)
            self._twist_hook("end", engine.now())
        self.set_faces({})
        self._solids_home()
        kind = str(extra.get("twist") or "")
        self.twist = {"kind": kind, "on": False, "until": 0.0, "next": NEVER, "warn": 0.0}
        self.tws = {}                       # the twist's own state
        self.tw = whodunit_twists.make(self, kind)
        if self.tw is not None:
            self.tw.area, self.tw.extra, self.tw.points = area, extra, self.marks
            self.tw.setup(area, extra, self.marks)
        self._twist_hook("reset")
        self.next_clue = NEVER
        for player in self.players.values():
            self.reset_player(player)
        self._deal()

    def reset_player(self, player: Player) -> None:
        for key in ("wd_mind", "wd_stab_at", "wd_throw_at", "wd_clues", "wd_knife_out", "wd_held",
                    "wd_carried", "act", "act_spent"):
            player.extra.pop(key, None)

    # ============================================================== roles
    def role(self, player: Player) -> str:
        return self.roles.get(player.pid, "innocent")

    def is_murderer(self, player: Player) -> bool:
        return self.roles.get(player.pid) == "murderer"

    def armed(self, player: Player) -> bool:
        return self.roles.get(player.pid) in ("detective", "hero")

    def _deal(self) -> None:
        """Deal the roles in secret, and hand everybody their kit."""
        guests = [p for p in self.players.values() if p.team in self.team_names() or p.team == "ffa"]
        guests = [p for p in guests if not p.extra.get("spectator")]
        self.rng.shuffle(guests)
        n = len(guests)
        killers = 0 if n < 2 else (2 if n >= 10 else 1)
        sleuths = 0 if n < 2 else (2 if n >= 10 else 1)
        for i, player in enumerate(guests):
            if i < killers:
                self.roles[player.pid] = "murderer"
            elif i < killers + sleuths:
                self.roles[player.pid] = "detective"
            else:
                self.roles[player.pid] = "innocent"
        for player in guests:
            self._kit(player)
            self._tell_role(player)

    def _kit(self, player: Player) -> None:
        role = self.role(player)
        if role == "murderer":
            # the knife is a secret until it is drawn: everybody else is
            # told the murderer's hands are empty
            self.set_loadout(player, [KNIFE], public=[], quiet=True)
            self.handle_slot(player, {"i": STOW_SLOT})
        elif role in ("detective", "hero"):
            # the revolver is on show to the guests -- but not to a murderer,
            # who has to work out who carries it (from a shot, say)
            self.set_loadout(player, [REVOLVER], public=[], quiet=True)
            for other in self.players.values():
                if other is not player and not self.is_murderer(other):
                    self._show_revolver(player, other)
        else:
            self.set_loadout(player, [], public=[], quiet=True)

    def _show_revolver(self, armed: Player, viewer: Player) -> None:
        """Tell ``viewer`` (anybody but a murderer) what ``armed`` really
        carries, and which slot is in their hand."""
        viewer.send({"t": "aload", "id": armed.pid, "hotbar": armed.extra.get("loadout")})
        viewer.send({"t": "slot", "id": armed.pid,
                     "i": STOW_SLOT if armed.stowed else armed.slot})

    def _tell_role(self, player: Player) -> None:
        role = self.role(player)
        partners = [p.username for p in self.players.values()
                    if p is not player and self.role(p) == role and role == "murderer"]
        player.send({"t": "wdx", "k": "role", "role": role, "partners": partners})
        self._send_me(player, force=True)

    def handle_slot(self, player: Player, message: Dict[str, Any]) -> None:
        super().handle_slot(player, message)
        # (with the Admin Tools out there is no knife in hand to show)
        if not self.is_murderer(player) or player.extra.get("admin_kit"):
            return
        out = not player.stowed and player.weapon(player.slot) is not None
        if out == bool(player.extra.get("wd_knife_out")):
            return
        player.extra["wd_knife_out"] = out
        # what everybody else sees in the murderer's hand
        shown: List[Any] = [KNIFE] if out else []
        player.extra["public_loadout"] = shown + [None] * (catalog.HOTBAR_SIZE - len(shown))
        self.broadcast({"t": "aload", "id": player.pid, "hotbar": player.extra["public_loadout"]},
                       exclude=player.pid)
        self.broadcast({"t": "slot", "id": player.pid,
                        "i": STOW_SLOT if player.stowed else player.slot}, exclude=player.pid)

    def knife_out(self, player: Player) -> bool:
        return bool(player.extra.get("wd_knife_out")) and self.is_murderer(player)

    # ============================================================ spawning
    def spawn_points(self, team: str) -> List[Dict[str, Any]]:
        spawns = self.area.get("spawns") or {}
        return list(spawns.get("start") or spawns.get(team) or []) or super().spawn_points(team)

    def on_spawned(self, player: Player) -> None:
        if self.phase in ("setup", "active") and player.pid in self.roles:
            self._kit(player)

    def on_player_join(self, player: Player) -> None:
        super().on_player_join(player)
        if self.phase == "setup" and player.pid not in self.roles:
            # in before the lights go down: a guest like everybody else
            self.roles[player.pid] = "innocent"
            self._kit(player)
            self._tell_role(player)
        elif player.pid not in self.roles:
            # watching until the next case: empty-handed, not in their own
            # kit (nobody here carries anything the case did not hand out)
            self.set_loadout(player, [], public=[], quiet=True)

    def on_player_ready(self, player: Player) -> None:
        super().on_player_ready(player)
        if self.faces:
            player.send(self._faces_msg())
        notes = [[b["id"], b["tw"]] for b in self.bodies if b.get("tw")]
        if notes:
            player.send({"t": "wdx", "k": "bodies", "tw": notes})
        if self.tw is not None:
            self.tw.join(player)
        if self.is_murderer(player):
            return
        for other in self.players.values():
            if other is not player and self.armed(other) and other.extra.get("loadout"):
                self._show_revolver(other, player)
        if self.gun is not None:
            player.send({"t": "wdx", "k": "gun", "p": self.gun["p"], "late": 1})

    def on_player_leave(self, player: Player) -> None:
        super().on_player_leave(player)
        if self.faces and player.pid in self.faces:
            self.set_faces({a: b for a, b in self.faces.items() if a != player.pid}, self.faces_what)
        if self.tw is not None:
            self.tw.left(player)

    def decorate_payload(self, payload: Dict[str, Any]) -> None:
        # the words a twist brings with its rules, under any the place has
        cls = whodunit_twists.KINDS.get(str((payload["markers"].get("extra") or {}).get("twist") or ""))
        if cls is not None and cls.text:
            extra = dict(payload["markers"]["extra"])
            extra["twist_text"] = dict(cls.text, **(extra.get("twist_text") or {}))
            payload["markers"]["extra"] = extra

    def welcome_lines(self, player: Player) -> List[str]:
        lines = super().welcome_lines(player)
        lines.append("Somebody here is a murderer. Your role is dealt in secret each round.")
        lines.append("Innocents: pick up clues for the case file and stay alive. Detective: "
                     "shoot the murderer -- and only the murderer.")
        return lines

    def can_fire(self, player: Player) -> bool:
        return self.phase == "active" and self.in_play(player)

    def can_hurt(self, attacker: Player, victim: Player) -> bool:
        return attacker is not victim

    # a twist can carry a body (a lurch, a gale), slow it, or hold it fast
    # (collared by the coppers): the bots' bodies obey these too
    def bot_push(self, player: Player) -> Optional[Tuple[float, float]]:
        push = player.extra.get("wd_push")
        if push and push[2] >= engine.now():
            return push[0], push[1]
        return None

    def push(self, player: Player, vx: float, vz: float, vy: float = 0.0,
             hold: float = 0.35) -> None:
        """Shove ``player`` (a person feels it as a knock; a bot's body
        drifts for ``hold`` seconds)."""
        if not player.alive:
            return
        moment = engine.now()
        player.extra["launch_until"] = moment + 1.2
        if player.brain is not None:
            player.extra["wd_push"] = (vx, vz, moment + hold)
            if vy > 4.0 and not player.brain.airborne:
                player.brain.airborne = True
                player.brain.vy = vy
            return
        player.send({"t": "knock", "v": [round(vx, 2), round(vy, 2), round(vz, 2)]})

    def move_scale(self, player: Player) -> float:
        if self.tw is not None:
            own = self.tw.move_scale(player)
            return 1.0 if own is None else max(0.0, float(own))
        if self.twist["on"]:
            own = self._twist_hook("move", player)
            if own is not None:
                return float(own)
        return 1.0

    def can_jump(self, player: Player) -> bool:
        return super().can_jump(player) and (self.tw is None or self.tw.can_jump(player))

    def held_still(self, player: Player) -> bool:
        if super().held_still(player):
            return True
        return bool(player.extra.get("wd_held", 0.0) > engine.now() and self.in_play(player))

    def teleport(self, player: Player, pos: Sequence[float], yaw: Optional[float] = None,
                 fx: str = "") -> None:
        """Put ``player`` somewhere else at once (a fox fire's doing, the
        coppers' wagon, a vanishing cabinet).  What a person's browser sent
        before it heard is still on its way, from where they were: it is let
        go by until they answer from where they are (``handle_input``), so
        nobody is dragged back.  Everybody else's screen is told, so that they
        are seen to vanish rather than streak across the house."""
        moment = engine.now()
        was = list(player.pos)
        player.pos = [float(pos[0]), float(pos[1]), float(pos[2])]
        player.vel = [0.0, 0.0, 0.0]
        if yaw is not None:
            player.yaw = float(yaw)
        player.extra["launch_until"] = moment + 1.5
        if player.brain is not None:
            brain = player.brain
            brain.waypoints = []
            brain.airborne = False
            brain.vy = 0.0
            brain.ground = list(player.pos)
            self._replan(brain)
            mind = self._mind(player)
            for key in ("spot", "via", "flee_to", "clue", "view", "view_at", "sweep"):
                mind.pop(key, None)
        else:
            player.airborne_since = 0.0
            player.last_ground_pos = list(player.pos)
            player.corrections = 0
            player.extra["wd_tp"] = [list(player.pos), moment + 3.0, moment]
            self.correct(player)
        msg = {"t": "wdx", "k": "tp", "id": player.pid, "a": [round(v, 2) for v in was],
               "b": [round(v, 2) for v in player.pos]}
        if yaw is not None:
            msg["yaw"] = round(float(yaw), 3)
        if fx:
            msg["fx"] = fx
        self.broadcast(msg)

    def handle_input(self, player: Player, message: Dict[str, Any]) -> None:
        with self.lock:
            moment = engine.now()
            if player.extra.get("wd_carried", 0.0) > moment:
                # in somebody's arms: they may look about, and that is all
                self._look(player, message)
                return
            put = player.extra.get("wd_tp")
            if put is not None:
                to, until, told = put
                pos = message.get("p")
                try:
                    here = math.hypot(float(pos[0]) - to[0], float(pos[2]) - to[2]) < 7.0 and \
                        abs(float(pos[1]) - to[1]) < 9.0
                except (TypeError, ValueError, IndexError):
                    here = False
                if player.alive and not here and moment < until:
                    # sent from where they were: only the look counts
                    self._look(player, message)
                    if moment - told > 0.7:
                        put[2] = moment
                        self.correct(player)
                    return
                player.extra.pop("wd_tp", None)
                if here:
                    player.extra["tp_grace"] = moment + 0.2
            super().handle_input(player, message)

    @staticmethod
    def _look(player: Player, message: Dict[str, Any]) -> None:
        """The part of a person's input that is not where they are."""
        player.last_input = player.last_pos_time = engine.now()
        try:
            player.yaw = float(message.get("y", player.yaw))
            player.pitch = max(-1.55, min(1.55, float(message.get("pi", player.pitch))))
        except (TypeError, ValueError):
            pass

    @staticmethod
    def _replan(brain) -> None:
        """Whatever way a bot had worked out no longer holds."""
        brain.dest_key = ""
        brain.repath_at = 0.0
        brain.climb = None
        brain.failed_climbs = 0

    def standing(self, player: Player) -> List[float]:
        """Where ``player`` is standing -- where they last did, in mid-jump."""
        if player.brain is not None:
            return list(player.brain.ground) if player.brain.airborne else list(player.pos)
        return list(player.pos) if player.grounded else list(player.last_ground_pos)

    def drop(self, player: Player) -> None:
        """The floor has gone from under ``player``: straight down with them.
        (Nobody steers for the first of it: a body steps up onto a rim it has
        fallen less than a step below, and would be back on the edge.)  A
        person's own browser does the falling; a bot's body has to be told."""
        moment = engine.now()
        player.extra["launch_until"] = max(player.extra.get("launch_until", 0.0), moment + 3.0)
        brain = player.brain
        if not player.alive:
            return
        if brain is None:
            player.send({"t": "wdx", "k": "fall", "for": 0.45})
            return
        player.extra["wd_held"] = max(player.extra.get("wd_held", 0.0), moment + 0.4)
        brain.waypoints = []
        self._replan(brain)
        brain.airborne = True
        brain.vy = min(brain.vy, -1.0)
        # (where it is about to land counts as its floor, or a long fall is
        # taken for falling out of the world)
        down = [player.pos[0], player.pos[1] - 0.2, player.pos[2]]
        brain.ground = [down[0], down[1] - self.ray_world(down, [0.0, -1.0, 0.0], 260.0), down[2]]
        mind = self._mind(player)
        for key in ("spot", "via", "flee_to", "clue", "view", "view_at", "sweep"):
            mind.pop(key, None)

    def hold_fast(self, player: Player, seconds: float) -> None:
        """Hold ``player`` where they stand for a while (0 lets go)."""
        if seconds > 0:
            player.extra["wd_held"] = engine.now() + seconds
        else:
            player.extra.pop("wd_held", None)
        self._send_me(player)

    def carry(self, player: Player, pos: Sequence[float]) -> None:
        """Somebody carried bodily: called every tick with where they are."""
        if not player.alive:
            return
        until = engine.now() + 0.5
        fresh = player.extra.get("wd_carried", 0.0) < engine.now()
        player.extra["wd_carried"] = until
        player.extra["wd_held"] = until
        player.pos = [float(v) for v in pos]
        player.vel = [0.0, 0.0, 0.0]
        player.airborne_since = 0.0
        if player.brain is not None:
            brain = player.brain
            brain.waypoints = []
            brain.airborne = False
            brain.vy = 0.0
            brain.ground = list(player.pos)
        else:
            player.send({"t": "wdx", "k": "carry", "p": [round(v, 2) for v in player.pos]})
            if fresh:
                self._send_me(player)

    def let_go(self, player: Player, pos: Optional[Sequence[float]] = None) -> None:
        """Put down whoever was carried, at ``pos`` or where they are."""
        for key in ("wd_carried", "wd_held"):
            player.extra.pop(key, None)
        if player.brain is None:
            player.send({"t": "wdx", "k": "carry", "p": None})
        if not player.alive:
            return
        if pos is not None or player.brain is None:
            self.teleport(player, player.pos if pos is None else pos)
        self.drop(player)
        self._send_me(player)

    # ============================================================ weapons
    def custom_fire(self, player: Player, stats: Dict[str, Any], direction: List[float],
                    origin: List[float]) -> None:
        kind = stats.get("kind")
        if kind == "wd_knife" and self.is_murderer(player):
            self.stab(player, direction)
        elif kind == "wd_revolver" and self.armed(player):
            self.shoot(player, direction, origin)

    def world_action(self, player: Player, kind: str, message: Dict[str, Any]) -> None:
        if kind == "throw":
            direction = message.get("d")
            if isinstance(direction, list) and len(direction) == 3:
                try:
                    self.throw(player, normalise([float(v) for v in direction]))
                except (TypeError, ValueError):
                    return

    def stab(self, player: Player, direction: Sequence[float]) -> bool:
        moment = engine.now()
        if not self.knife_out(player) or moment < player.extra.get("wd_stab_at", 0.0):
            return False
        player.extra["wd_stab_at"] = moment + KNIFE_COOL
        origin = [player.pos[0], player.pos[1] + 3.4, player.pos[2]]
        best, best_d = None, KNIFE_REACH
        for other in self.playing():
            if other is player or self.is_murderer(other):
                continue
            target = [other.pos[0], other.pos[1] + 2.6, other.pos[2]]
            delta = [target[i] - origin[i] for i in range(3)]
            d = math.sqrt(sum(v * v for v in delta))
            if d > best_d or d < 1e-6:
                continue
            unit = [v / d for v in delta]
            if sum(unit[i] * direction[i] for i in range(3)) < 1.0 - KNIFE_ARC:
                continue
            if not self.line_of_sight(origin, target):
                continue
            best, best_d = other, d
        self.broadcast({"t": "wdx", "k": "swing", "id": player.pid}, exclude=player.pid)
        if self.tw is not None:
            self.tw.noise(player, "stab")
        thing = self._thing_in_reach(player, origin, direction, best_d)
        if thing is not None:
            if self.tw.struck(player, thing[0], "stab", thing[1]):
                player.extra["wd_stab_at"] = 0.0
            return True
        if best is None or self._spared(player, best, "stab"):
            return False
        self._murder(player, best, "Knife")
        return True

    def _spared(self, attacker: Player, victim: Player, how: str) -> bool:
        """Does the place's twist see to it that nothing comes of this?"""
        return self.tw is not None and bool(self.tw.spare(attacker, victim, how))

    def _things(self, player: Player) -> List[Tuple[Any, Sequence[float], Sequence[float]]]:
        """What the twist has about that a blade or a bullet could find."""
        return list(self.tw.targets(player)) if self.tw is not None else []

    def _thing_in_reach(self, player: Player, origin: Sequence[float], direction: Sequence[float],
                        reach: float) -> Optional[Tuple[Any, List[float]]]:
        """The nearest of them a stab finds, nearer than ``reach``."""
        best = None
        for key, lo, hi in self._things(player):
            at = [max(lo[i], min(hi[i], origin[i])) for i in range(3)]
            mid = [(lo[0] + hi[0]) / 2.0, max(lo[1], min(hi[1], origin[1])), (lo[2] + hi[2]) / 2.0]
            d = math.dist(at, origin)
            to = [mid[i] - origin[i] for i in range(3)]
            span = math.sqrt(sum(v * v for v in to)) or 1e-6
            if d >= reach or sum(to[i] / span * direction[i] for i in range(3)) < 1.0 - KNIFE_ARC \
                    or not self.line_of_sight(origin, at):
                continue
            best, reach = (key, at), d
        return best

    def _thing_on_line(self, player: Player, origin: Sequence[float], direction: Sequence[float],
                       reach: float) -> Optional[Tuple[Any, float]]:
        """The first of them a shot (or a knife in the air) meets before
        ``reach``, and how far along."""
        best = None
        for key, lo, hi in self._things(player):
            t = ray_aabb(origin, direction, lo, hi)
            if t is not None and 0.0 <= t < reach:
                best, reach = (key, t), t
        return best

    def throw(self, player: Player, direction: Sequence[float]) -> bool:
        moment = engine.now()
        if not self.knife_out(player) or not self.in_play(player) or self.phase != "active":
            return False
        if moment < player.extra.get("wd_throw_at", 0.0):
            return False
        player.extra["wd_throw_at"] = moment + THROW_COOL
        kid = self.next_id
        self.next_id += 1
        origin = [player.pos[0] + direction[0] * 1.2, player.pos[1] + EYE_HEIGHT - 0.4,
                  player.pos[2] + direction[2] * 1.2]
        self.knives[kid] = {"id": kid, "p": origin, "v": [d * THROW_SPEED for d in direction],
                            "by": player.pid, "until": moment + THROW_LIFE}
        self.counts["throws"] += 1
        self.broadcast({"t": "wdx", "k": "throw", "id": kid, "p": [round(v, 2) for v in origin],
                        "v": [round(d * THROW_SPEED, 2) for d in direction], "by": player.pid})
        player.send({"t": "wdx", "k": "cool", "throw": THROW_COOL})
        if self.tw is not None:
            self.tw.noise(player, "throw")
        return True

    def _step_knives(self, dt: float, moment: float) -> None:
        for kid, knife in list(self.knives.items()):
            thrower = self.players.get(knife["by"])
            p, v = knife["p"], knife["v"]
            v[1] -= THROW_GRAVITY * dt
            step = [v[i] * dt for i in range(3)]
            length = math.sqrt(sum(s * s for s in step)) or 1e-6
            unit = [s / length for s in step]
            wall = self.ray_world(p, unit, length)
            hit, hit_t = None, min(wall, length)
            for other in self.playing():
                if thrower is not None and (other is thrower or self.is_murderer(other)):
                    continue
                lo, hi = other.hitbox()
                t = ray_aabb(p, unit, lo, hi)
                if t is not None and 0.0 <= t <= hit_t:
                    hit, hit_t = other, t
            end = [p[i] + unit[i] * hit_t for i in range(3)]
            thing = self._thing_on_line(thrower, p, unit, hit_t) if thrower is not None else None
            if thing is not None:
                end = [p[i] + unit[i] * thing[1] for i in range(3)]
            if thing is not None or (hit is not None and thrower is not None and
                                     self._spared(thrower, hit, "throw")):
                self.knives.pop(kid)
                self.broadcast({"t": "wdx", "k": "stick", "id": kid, "p": [round(c, 2) for c in end]})
                if thing is not None and self.tw.struck(thrower, thing[0], "throw", end):
                    thrower.extra["wd_throw_at"] = 0.0
                continue
            if hit is not None:
                self.knives.pop(kid)
                self.broadcast({"t": "wdx", "k": "stick", "id": kid, "p": [round(c, 2) for c in end],
                                "hit": hit.pid})
                if thrower is not None and self.in_play(thrower):
                    self._stat(thrower, "throw_kills")
                    self.badge(thrower, "wd_throws")
                    self._murder(thrower, hit, "Thrown Knife")
                continue
            if wall < length or moment >= knife["until"]:
                self.knives.pop(kid)
                self.broadcast({"t": "wdx", "k": "stick", "id": kid, "p": [round(c, 2) for c in end]})
                continue
            knife["p"] = end

    def shoot(self, player: Player, direction: Sequence[float], origin: Sequence[float]) -> bool:
        moment = engine.now()
        if moment < player.reload_until or not self.in_play(player):
            return False
        player.reload_until = moment + REVOLVER_RELOAD
        wall = self.ray_world(origin, direction, REVOLVER_RANGE)
        best, best_t = None, wall
        for other in self.playing():
            if other is player:
                continue
            lo, hi = other.hitbox()
            t = ray_aabb(origin, direction, lo, hi)
            if t is not None and 0.0 <= t < best_t:
                best, best_t = other, t
        thing = self._thing_on_line(player, origin, direction, best_t)
        if thing is not None:
            best_t = thing[1]
        end = [origin[i] + direction[i] * best_t for i in range(3)]
        self.broadcast({"t": "wdx", "k": "shot", "id": player.pid,
                        "a": [round(v, 2) for v in origin], "b": [round(v, 2) for v in end]})
        player.send({"t": "wdx", "k": "cool", "reload": REVOLVER_RELOAD})
        self._bot_saw_shot(player, origin, end)
        if self.tw is not None:
            self.tw.noise(player, "shot")
        if thing is not None:
            if self.tw.struck(player, thing[0], "shot", end):
                player.reload_until = 0.0
                self._send_me(player, force=True)
            return True
        if best is None or self._spared(player, best, "shot"):
            return False
        if self.is_murderer(best):
            self._caught(player, best)
        else:
            self._misfire(player, best)
        return True

    # ============================================================== deaths
    def _murder(self, murderer: Player, victim: Player, weapon: str) -> None:
        moment = engine.now()
        witnesses = self._witnesses(murderer, victim)
        self.knifed_by = murderer
        self.apply_damage(victim, None, MAX_HEALTH * 3, weapon)
        self.knifed_by = None
        if victim.alive:
            return
        self.counts["murders"] += 1
        # the murderer's kills and points are booked at the end of the round:
        # a score that jumped would give them away
        self._stat(murderer, "kills")
        self.badge(murderer, "wd_kills")
        if self.twist["on"]:
            if self.tw is None or self.tw.shadows:
                self.badge(murderer, "wd_shadow")
            self._twist_hook("murder", murderer, victim)
        self._bot_witness(murderer, victim, witnesses, moment)
        self._event("wd_body", None, "", victim=self.bodies[-1]["name"] if self.bodies else victim.username,
                    where=self._place(victim.pos))

    def _witnesses(self, murderer: Player, victim: Player) -> List[Player]:
        """Who saw it: anybody close enough with a clear view of the
        murderer -- not in the dark, the fog or behind a mask."""
        out = []
        eye_m = [murderer.pos[0], murderer.pos[1] + 4.0, murderer.pos[2]]
        for other in self.playing():
            if other is murderer or other is victim or self.is_murderer(other):
                continue
            if math.dist(other.pos, murderer.pos) > self.sight_between(other.pos, murderer.pos):
                continue
            if self.line_of_sight([other.pos[0], other.pos[1] + EYE_HEIGHT, other.pos[2]], eye_m):
                out.append(other)
        return out

    def _caught(self, shooter: Player, murderer: Player) -> None:
        self.caught_by = shooter.username
        self.apply_damage(murderer, shooter, MAX_HEALTH * 3, "Revolver")
        if murderer.alive:
            return
        self.counts["caught"] += 1
        shooter.score += CATCH_POINTS
        self._stat(shooter, "caught")
        self.badge(shooter, "wd_solved")
        if self.role(shooter) == "hero":
            self.counts["heroes"] += 1
            self.badge(shooter, "wd_hero")
        if self.round_ends and self.round_ends - engine.now() < 10.0:
            self.badge(shooter, "wd_close")
        if self.twist["on"]:
            if self.tw is not None and self.tw.badge:
                self.badge(shooter, self.tw.badge)
            self._twist_hook("caught", shooter, murderer)
        self.broadcast({"t": "wdx", "k": "caught", "by": shooter.username, "who": murderer.username,
                        "hero": self.role(shooter) == "hero"})
        self._event("wd_caught", shooter, "", who=murderer.username)
        for brain_player in self.players.values():
            mind = brain_player.extra.get("wd_mind")
            if mind is not None:
                mind.get("sus", {}).pop(murderer.pid, None)

    def _misfire(self, shooter: Player, victim: Player) -> None:
        """The detective shot an innocent: the innocent dies, and so does the
        detective's career -- and the revolver goes on the floor."""
        who, name = self.name_of(shooter), self.name_of(victim)
        self.apply_damage(victim, shooter, MAX_HEALTH * 3, "Revolver")
        self.counts["misfires"] += 1
        self._stat(shooter, "misfires")
        self.badge(shooter, "wd_wrong_man")
        shooter.send({"t": "wdx", "k": "misfire", "who": name})
        self.broadcast({"t": "wdx", "k": "disgraced", "who": who,
                        "victim": name}, exclude=shooter.pid)
        self._event("wd_misfire", shooter, "", victim=name)
        if self.twist["on"]:
            self._twist_hook("misfire", shooter, victim)
        self.apply_damage(shooter, None, MAX_HEALTH * 3, "Disgrace")

    def kill(self, victim, killer, weapon_name: str, headshot: bool = False) -> None:
        if not isinstance(victim, Player) or not victim.alive:
            return
        pos = list(victim.pos)
        name = self.name_of(victim)
        by, self.knifed_by = self.knifed_by, None
        super().kill(victim, killer, weapon_name, headshot)
        if victim.alive:
            return
        if self.phase in ("active", "setup"):
            bid = self.next_id
            self.next_id += 1
            body = {"id": bid, "p": [round(pos[0], 2), round(pos[1], 2), round(pos[2], 2)],
                    "yaw": round(victim.yaw, 2), "name": name, "at": engine.now(),
                    "by": by.pid if by is not None else 0, "pid": victim.pid}
            self.bodies.append(body)
            msg = {"t": "wdx", "k": "body", "id": bid, "p": body["p"], "yaw": body["yaw"],
                   "name": name, "pid": victim.pid,
                   "w": weapon_name if weapon_name not in ("Knife", "Thrown Knife") else "knife"}
            if self.tw is not None:
                own = self.tw.body(body, victim, by)
                if own:
                    body["tw"] = msg["tw"] = own
            self.broadcast(msg)
        if self.tw is not None:
            self.tw.killed(victim, killer, weapon_name)
        # the detective's revolver goes on the floor where they fell
        if self.armed(victim) and self.phase == "active":
            self.gun = {"p": self._ground([pos[0], pos[1] + 1.0, pos[2]]), "at": engine.now()}
            self.counts["gun_drops"] += 1
            # where it lies is for the guests' eyes: a murderer hears it
            # clatter down, and no more
            for other in self.players.values():
                other.send({"t": "wdx", "k": "gun"} if self.is_murderer(other) else
                           {"t": "wdx", "k": "gun", "p": self.gun["p"]})
            self._event("wd_gun", None, "", where=self._place(pos), dropped=True)
        self._check_end()

    def after_kill(self, killer: Optional[Player], victim: Player, weapon: str) -> None:
        if victim.brain is not None:
            victim.brain.target = None

    def _ground(self, pos: Sequence[float]) -> List[float]:
        top = [pos[0], pos[1] + 2.0, pos[2]]
        d = self.ray_world(top, [0.0, -1.0, 0.0], 60.0)
        return [round(pos[0], 2), round(top[1] - d, 2), round(pos[2], 2)]

    # ======================================================== the round
    def on_live(self) -> None:
        moment = engine.now()
        self.live_at = moment
        self.next_clue = moment + 2.0
        for _ in range(min(3, len(self.marks.get("clue", [])))):
            self._spawn_clue()
        kind = self.twist["kind"]
        if kind:
            lo, hi = self._twist_times()[0]
            self.twist["next"] = moment + self.rng.uniform(lo, hi) * 0.7
        if self.tw is not None:
            self.tw.live(moment)
        self.counts["rounds"] += 1
        self._broadcast_state()

    def round_tick(self, dt: float, moment: float) -> None:
        if self.phase != "active":
            return
        playing = self.playing()
        self._step_knives(dt, moment)
        self._pickups(playing, moment)
        if self.tw is not None:
            self._interact(playing, dt, moment)
            self.tw.tick(self.playing(), dt, moment)
            self._find_bodies(moment)
        self._twist_tick(playing, moment, dt)
        if moment >= self.next_clue:
            self.next_clue = moment + self.rng.uniform(*CLUE_EVERY) * (1.3 if len(playing) < 5 else 1.0)
            self._spawn_clue()
        fall = (self.area.get("extra") or {}).get("fall_y")
        if fall is not None:
            for player in playing:
                if player.pos[1] < float(fall):
                    self.counts["falls"] += 1
                    self.apply_damage(player, None, MAX_HEALTH * 3,
                                      str((self.area.get("extra") or {}).get("fall_what") or "a fall"))
        if moment < self.trail_until:
            for m in [p for p in playing if self.is_murderer(p)]:
                if moment - self.step_at.get(m.pid, 0.0) > 0.55 and \
                        math.hypot(m.vel[0], m.vel[2]) > 2.0:
                    self.step_at[m.pid] = moment
                    step = {"t": "wdx", "k": "step", "p": [round(m.pos[0], 2), round(m.pos[1], 2),
                                                           round(m.pos[2], 2)],
                            "yaw": round(m.yaw, 2)}
                    for other in self.players.values():
                        if not self.is_murderer(other):
                            other.send(step)
        self._check_end()

    def _check_end(self) -> None:
        if self.phase != "active":
            return
        alive = self.playing()
        killers = [p for p in alive if self.is_murderer(p)]
        others = [p for p in alive if not self.is_murderer(p)]
        had_killer = any(r == "murderer" for r in self.roles.values())
        if had_killer and not killers:
            self.finish_round("innocents", "caught")
        elif had_killer and not others:
            self.finish_round("murderer", "everyone")

    def finish_round(self, winner: str, reason: str = "", headline: str = "",
                     winner_name: str = "") -> None:
        if self.phase != "active":
            return
        if self.twist.get("on"):
            # the case is over: the lights up, the doors open, the cells
            # unlocked before the results
            self._twist_stop(engine.now())
        for player in self.players.values():
            murders = int(self.round_stats.get(player.pid, {}).get("kills", 0))
            if murders and self.is_murderer(player):
                player.kills += murders
                player.score += murders * MURDER_POINTS
        super().finish_round(winner, reason, headline, winner_name)

    def time_up(self) -> None:
        for player in self.playing():
            if not self.is_murderer(player):
                player.score += SURVIVE_POINTS
                self._stat(player, "survived")
                self.badge(player, "wd_survived")
        self.finish_round("innocents", "time")

    def leader(self) -> str:
        return ""

    def player_won(self, player: Player, winner: str) -> bool:
        if player.pid not in self.roles:
            return False
        if winner == "murderer":
            return self.is_murderer(player)
        if winner == "innocents":
            return not self.is_murderer(player)
        return False

    def headline(self, winner: str, reason: str) -> str:
        killers = [p.username for p in self.players.values() if self.is_murderer(p)]
        who = " and ".join(killers) or "the murderer"
        if winner == "murderer":
            return "%s got away with it" % who
        if reason == "caught":
            return "%s caught %s" % (self.caught_by or "the detective", who)
        return "the guests survived the night -- it was %s" % who

    def on_round_over(self, winner: str, reason: str, winners: List[Player]) -> None:
        for player in winners:
            self.badge(player, "wd_wins")
            self.badge(player, "wd_area_" + self.area_id, 1, "max")
        if winner == "murderer":
            for player in winners:
                if self.round_stats.get(player.pid, {}).get("kills", 0) >= 4:
                    self.badge(player, "wd_spotless")
        self.broadcast({"t": "wdx", "k": "reveal",
                        "roles": {str(pid): role for pid, role in self.roles.items()}})
        if winner == "murderer":
            self._event("wd_escape", None, "", who=" and ".join(
                p.username for p in self.players.values() if self.is_murderer(p)))

    def result_columns(self) -> List[List[str]]:
        return [["role", "Role"], ["score", "Points"], ["clues", "Clues"], ["kills", "Kills"]]

    def results_rows(self) -> List[Dict[str, Any]]:
        names = {"murderer": "Murderer", "detective": "Detective", "hero": "Hero",
                 "innocent": "Innocent"}
        rows = []
        for p in self.players.values():
            if p.pid not in self.roles:
                continue
            stats = self.round_stats.get(p.pid, {})
            rows.append({"id": p.pid, "name": p.username, "team": "ffa", "score": p.score,
                         "role": names.get(self.role(p), "Guest"),
                         "clues": int(stats.get("clues", 0)),
                         "kills": int(stats.get("kills", 0) + stats.get("caught", 0))})
        rows.sort(key=lambda r: (-r["score"], r["name"]))
        return rows

    def awards(self, winner: str) -> List[str]:
        out = []
        best = max(self.players.values(), default=None,
                   key=lambda p: self.round_stats.get(p.pid, {}).get("clues", 0))
        if best is not None and self.round_stats.get(best.pid, {}).get("clues", 0) >= 3:
            out.append("Sharpest eyes: %s (%d clues)" % (best.username,
                                                         self.round_stats[best.pid]["clues"]))
        if self.caught_by:
            out.append("Case closed by %s" % self.caught_by)
        return out

    def result_extra(self, winner: str) -> Dict[str, Any]:
        return {"roles": {str(pid): role for pid, role in self.roles.items()},
                "side": winner}

    # ======================================================== clues & hints
    def _spawn_clue(self) -> None:
        spots = self.marks.get("clue", [])
        if not spots:
            return
        live = 3 + len(self.playing()) // 2
        if len(self.clues) >= live:
            return
        taken = [c["p"] for c in self.clues.values()]
        options = [m for m in spots if all(math.dist(m["p"], t) > 10.0 for t in taken)]
        if not options:
            return
        mark = self.rng.choice(options)
        cid = self.next_id
        self.next_id += 1
        self.clues[cid] = {"id": cid, "p": list(mark["p"]), "kind": self.rng.randrange(5)}

    def _pickups(self, playing: List[Player], moment: float) -> None:
        for cid, clue in list(self.clues.items()):
            for player in playing:
                if math.dist(player.pos, clue["p"]) < CLUE_REACH:
                    self.clues.pop(cid)
                    self._take_clue(player, clue)
                    break
        if self.gun is not None and moment - self.gun["at"] > 1.0:
            for player in playing:
                if self.is_murderer(player) or self.armed(player):
                    continue
                if math.dist(player.pos, self.gun["p"]) < GUN_REACH:
                    self.gun = None
                    self.roles[player.pid] = "hero"
                    self._kit(player)
                    player.send({"t": "wdx", "k": "armed"})
                    self.broadcast({"t": "wdx", "k": "gun_taken"}, exclude=player.pid)
                    self._event("wd_gun", player, "", dropped=False)
                    self._send_me(player, force=True)
                    break

    def _take_clue(self, player: Player, clue: Dict[str, Any]) -> None:
        if player.brain is not None:
            mind = self._mind(player)
            mind.pop("clue", None)
            mind["pause_until"] = engine.now() + player.brain.rng.uniform(0.3, 2.2)
        if self.is_murderer(player):
            self.counts["burned"] += 1
            self._stat(player, "burned")
            player.send({"t": "wdx", "k": "burned"})
            self.broadcast({"t": "wdx", "k": "clue", "id": clue["id"], "burn": 1}, exclude=player.pid)
            return
        self.case += 1
        self.counts["clues"] += 1
        player.score += CLUE_POINTS
        self._stat(player, "clues")
        self.badge(player, "wd_clues")
        msg = {"t": "wdx", "k": "clue", "id": clue["id"], "by": player.pid, "case": self.case}
        line = self.tw.clue(player, clue) if self.tw is not None else None
        if line:
            msg["line"] = line
        self.broadcast(msg)
        if len(self.hints) < len(HINTS) and self.case >= self._hint_goal(len(self.hints)):
            self._hint(HINTS[len(self.hints)])
        self._broadcast_state()

    def _hint_goal(self, n: int) -> int:
        per = 3 + len(self.roles) // 5
        return per * (n + 1)

    def _hint(self, kind: str) -> None:
        moment = engine.now()
        self.hints.append(kind)
        self.counts["hints"] += 1
        killers = [p for p in self.playing() if self.is_murderer(p)]
        if not killers:
            return
        msg: Dict[str, Any] = {"t": "wdx", "k": "hint", "hint": kind}
        if kind == "seen":
            where = self._place(killers[0].pos) or "somewhere in the house"
            msg["where"] = where
            msg["p"] = [round(v, 1) for v in killers[0].pos]
        elif kind == "trail":
            self.trail_until = moment + TRAIL_SECONDS
            msg["for"] = TRAIL_SECONDS
        elif kind == "suspects":
            others = [p for p in self.playing() if not self.is_murderer(p) and not self.armed(p)]
            self.rng.shuffle(others)
            names = [k.username for k in killers] + [p.username for p in others[:2]]
            self.rng.shuffle(names)
            self.suspects = names
            msg["names"] = names
        elif kind == "glimpse":
            self.glimpse_until = moment + GLIMPSE_SECONDS
            msg["ids"] = [k.pid for k in killers]
            msg["for"] = GLIMPSE_SECONDS
        if self.tw is not None:
            self.tw.hint(kind, msg, killers)
        for player in self.players.values():
            if self.is_murderer(player):
                player.send({"t": "wdx", "k": "hint_m", "hint": kind})
            else:
                player.send(msg)
        self._bot_hint(kind, killers)
        self._event("wd_hint", None, "", hint=kind)

    # ============================================================== twists
    # A twist comes and goes through the case: a warning (``twist_warn``
    # seconds, if the place gives one), the twist itself (``twist_for``) and
    # a quiet spell (``twist_every``) before the next.  What a kind *does*
    # is in its own methods, found by name -- ``_tw_<kind>_<stage>``:
    #
    #   warn(moment)                 the warning goes out
    #   start(moment)                it begins
    #   tick(playing, moment, dt)    every tick while it is on
    #   end(moment)                  it is over (and at the end of a case)
    #   snap(out)                    what the clients draw of it (snapshots)
    #   sight(a, b) -> float | None  how far ``a`` sees ``b`` while it is on
    #   bot(brain, role) -> bool     a bot's whole turn, when it takes it
    #
    # so a new place's twist is a handful of methods (and the client's half
    # in static/js/worlds/whodunit_twists.js), nothing in the loop below.
    # The places that bring files of their own have theirs in a class
    # (whodunit_twists.Twist, ``self.tw``), which gets the same stages under
    # its own hooks' names.
    def _twist_hook(self, stage: str, *args: Any) -> Any:
        kind = self.twist.get("kind") or ""
        if not kind:
            return None
        if self.tw is not None:
            hook = self.TWIST_STAGES.get(stage)
            return getattr(self.tw, hook)(*args) if hook else None
        fn = getattr(self, "_tw_%s_%s" % (kind, stage), None)
        return fn(*args) if fn is not None else None

    TWIST_STAGES = {"warn": "warn", "start": "on", "end": "off", "murder": "murder", "caught": "caught",
                    "misfire": "misfire", "sight": "sight", "bot": "bot"}

    def _twist_times(self) -> Tuple[Sequence[float], float, float]:
        """How long between two of the place's twists (at least, at most),
        how long one lasts, and how long before it the warning goes out."""
        extra = self.area.get("extra") or {}
        tw = self.tw
        every = extra.get("twist_every") or (tw.every if tw is not None else [35.0, 50.0])
        lasts = float(extra.get("twist_for") or (tw.lasts if tw is not None else 6.0))
        warns = extra.get("twist_warn")
        if warns is None:
            warns = tw.warns if tw is not None else 0.0
        return every, lasts, float(warns or 0.0)

    def _twist_tick(self, playing: List[Player], moment: float, dt: float = 0.05) -> None:
        tw = self.twist
        kind = tw["kind"]
        if not kind:
            return
        _every, length, warn = self._twist_times()
        if not tw["on"]:
            if warn and not tw["warn"] and moment >= tw["next"] - warn:
                tw["warn"] = moment
                self.broadcast({"t": "wdx", "k": "twist_warn", "twist": kind, "in": warn})
                self._twist_hook("warn", moment)
            if moment >= tw["next"]:
                tw.update({"on": True, "until": moment + length, "warn": 0.0, "since": moment})
                self.counts["twists"] += 1
                self.twists_seen[kind] = self.twists_seen.get(kind, 0) + 1
                self._twist_hook("start", moment)
                self.broadcast({"t": "wdx", "k": "twist", "twist": kind, "on": True, "for": length})
                self._broadcast_state()
        else:
            if self.tw is not None:
                self.tw.run(self.playing(), dt, moment)
            else:
                self._twist_hook("tick", playing, moment, dt)
            if moment >= tw["until"] and tw["on"]:
                self._twist_stop(moment)

    def _twist_stop(self, moment: float) -> None:
        """The twist is over: undo whatever it did, and the quiet spell
        until the next one."""
        tw = self.twist
        if not tw.get("on"):
            return
        lo, hi = self._twist_times()[0]
        tw.update({"on": False, "next": moment + self.rng.uniform(lo, hi)})
        self._twist_hook("end", moment)
        self.broadcast({"t": "wdx", "k": "twist", "twist": tw["kind"], "on": False})
        self._broadcast_state()

    # ---------------------------------------------------------- the overture
    # The Paragon Opera House.  The house lights go down and the follow spot
    # comes up: dark everywhere (nobody makes anybody out past a few steps,
    # and no name shows), but whoever the spot is on is lit for the whole
    # house to see -- a guest in the light is safe as houses, and a murder
    # done in it is seen by everyone with a view of the stage.  The spot is
    # worked from the gods: it picks a guest out and follows them, then
    # another, and sweeps the boards between.  ``spot_area`` [x0, x1, z0,
    # z1] (world) and ``spot_y`` [lo, hi] are where it can reach (the house:
    # the stalls, the boards, the boxes, the circle, the gods), ``spot_from``
    # the lamp, ``spot_floors`` where it rests between guests (the first).
    # When the overture is called, plenty of guests go in and take a seat.
    def _tw_overture_reset(self) -> None:
        self.tws = {"spot": None, "lit": set(), "lit_seen": {}}

    def _tw_overture_start(self, moment: float) -> None:
        for player in self.players.values():
            if player.brain is not None:
                self._mind(player).pop("to_light", None)
        ex = self.area.get("extra") or {}
        x0, x1, z0, z1 = ex.get("spot_area") or [-20.0, 20.0, -20.0, 20.0]
        floors = ex.get("spot_floors") or [0.0]
        self.tws.update({"spot": {"p": [(x0 + x1) / 2.0, floors[0], (z0 + z1) / 2.0],
                                  "target": 0, "next": moment, "wander": 0.0},
                         "lit": set()})

    def _spot_inside(self, pos: Sequence[float]) -> bool:
        """In the house: where the follow spot can reach (``spot_area``, and
        between the heights ``spot_y``)."""
        ex = self.area.get("extra") or {}
        x0, x1, z0, z1 = ex.get("spot_area") or [-20.0, 20.0, -20.0, 20.0]
        if not (x0 <= pos[0] <= x1 and z0 <= pos[2] <= z1):
            return False
        lo, hi = ex.get("spot_y") or [-1e9, 1e9]
        return lo <= pos[1] <= hi

    def _tw_overture_tick(self, playing: List[Player], moment: float, dt: float) -> None:
        spot = self.tws.get("spot")
        if spot is None:
            return
        ex = self.area.get("extra") or {}
        x0, x1, z0, z1 = ex.get("spot_area") or [-20.0, 20.0, -20.0, 20.0]
        floors = ex.get("spot_floors") or [0.0]
        if moment >= spot["next"]:
            # the operator picks somebody out -- seldom the same one twice
            # running -- or sweeps the boards for a moment
            options = [p for p in playing if self._spot_inside(p.pos) and p.pid != spot["target"]]
            if options and self.rng.random() < 0.8:
                spot["target"] = self.rng.choice(options).pid
                spot["next"] = moment + self.rng.uniform(3.0, 5.0)
            else:
                spot["target"] = 0
                spot["wander"] = self.rng.uniform(0.0, 6.28)
                spot["next"] = moment + self.rng.uniform(1.5, 2.5)
        target = self.players.get(spot["target"]) if spot["target"] else None
        if target is not None and self.in_play(target) and self._spot_inside(target.pos):
            goal = list(target.pos)
        else:
            spot["target"] = 0
            a = spot["wander"] + moment * 0.4
            goal = [(x0 + x1) / 2.0 + math.sin(a) * (x1 - x0) * 0.38, floors[0],
                    (z0 + z1) / 2.0 + math.sin(a * 1.7) * (z1 - z0) * 0.38]
        p = spot["p"]
        dx, dz = goal[0] - p[0], goal[2] - p[2]
        d = math.hypot(dx, dz)
        step = min(d, SPOT_SPEED * dt)
        if d > 1e-6:
            p[0] += dx / d * step
            p[2] += dz / d * step
        p[1] = goal[1]
        lit = set()
        for player in playing:
            if math.hypot(player.pos[0] - p[0], player.pos[2] - p[2]) < SPOT_R and \
                    abs(player.pos[1] - p[1]) < 4.0:
                lit.add(player.pid)
        self.tws["lit"] = lit

    def _tw_overture_end(self, moment: float) -> None:
        self.tws.update({"spot": None, "lit": set()})

    def _tw_overture_murder(self, murderer: Player, victim: Player) -> None:
        if murderer.pid in self.tws.get("lit", ()) or victim.pid in self.tws.get("lit", ()):
            # the whole house saw that -- whoever had a view of it says who
            self.broadcast({"t": "wdx", "k": "tw", "what": "spotlit",
                            "where": self._place(victim.pos)})

    def _tw_overture_caught(self, shooter: Player, murderer: Player) -> None:
        self.badge(shooter, "wd_curtain")

    def _tw_overture_snap(self, out: Dict[str, Any]) -> None:
        spot = self.tws.get("spot")
        if spot is None or not self.twist["on"]:
            return
        out["sp"] = [round(spot["p"][0], 2), round(spot["p"][1], 2), round(spot["p"][2], 2),
                     SPOT_R, spot["target"]]

    def _lit_pos(self, pos: Sequence[float]) -> bool:
        spot = self.tws.get("spot")
        return spot is not None and math.hypot(pos[0] - spot["p"][0], pos[2] - spot["p"][2]) < SPOT_R \
            and abs(pos[1] - spot["p"][1]) < 4.0

    def _tw_overture_sight(self, a: Sequence[float], b: Sequence[float]) -> float:
        # the house is dark; the one in the light is seen from the gods
        return SIGHT_LIT if self._lit_pos(b) else SIGHT_DIM

    def _tw_overture_warn(self, moment: float) -> None:
        for player in self.players.values():
            if player.brain is not None:
                mind = self._mind(player)
                mind.pop("to_light", None)
                mind.pop("to_house", None)

    def _tw_overture_bot(self, brain, role: str) -> bool:
        """The overture is called: plenty of guests go in and take a seat
        (the murderer among them); in the dark house the timid make for the
        light -- nobody is murdered in the spotlight -- and say so."""
        p = brain.p
        mind = self._mind(p)
        if not self.twist["on"] and not self.twist_warning():
            return False
        if not self._spot_inside(p.pos) and role != "detective":
            if "to_house" not in mind:
                keen = 0.55 if role != "murderer" else 0.35
                mind["to_house"] = None
                if brain.rng.random() < keen:
                    seats = [m["p"] for m in self.marks.get("roam") or () if self._spot_inside(m["p"])
                             and self._reachable(m["p"])]
                    if seats:
                        mind["to_house"] = list(brain.rng.choice(seats))
            seat = mind.get("to_house")
            if seat is not None and (self.twist["on"] or self.twist_warning()):
                self._go(brain, seat, "house")
                self.doing(brain, "taking a seat for the overture")
                self.callout(brain, ["overture's starting", "take your seats", "shh its starting"],
                             "seats", chance=0.15, every=90.0)
                return True
        if not self.twist["on"] or role == "murderer":
            return False
        spot = self.tws.get("spot")
        if spot is None:
            return False
        if "to_light" not in mind:
            keen = {"wallflower": 0.75, "buddy": 0.55, "collector": 0.35, "sleuth": 0.15,
                    "wanderer": 0.3, "detective": 0.0}.get(mind.get("style", ""), 0.3)
            mind["to_light"] = brain.rng.random() < keen * (1.2 - self.pct("bravery") * 0.6)
        if not mind["to_light"] or not self._spot_inside(p.pos):
            return False
        sp = spot["p"]
        if math.hypot(sp[0] - p.pos[0], sp[2] - p.pos[2]) > 70.0:
            return False
        threat, sure = self.prime_suspect(p)
        if threat is not None and sure >= 0.7:
            return False                    # running comes first
        self._go(brain, [sp[0], p.pos[1], sp[2]], "light")
        self.doing(brain, "keeping to the spotlight")
        self.callout(brain, ["get in the light", "stay in the spotlight", "nobody kills in the light",
                             "its so dark"], "light", chance=0.25, every=60.0)
        return True

    # -------------------------------------------------------- the turbulence
    # The LZ Aurelia.  The captain warns of rough air; then the ship lurches,
    # again and again: every guest is thrown sideways -- hard out on the
    # catwalks and the top of the hull, where a lurch can put you over the
    # rail, less in the cabins (``shelter``: [x0, x1, z0, z1, y0, y1] boxes,
    # world).  ``roll`` is the axis the ship rolls about ("x": the shove is
    # across the ship, along z).  Bots brace in the cabins and come in off
    # the catwalks when the warning goes.
    def _sheltered(self, pos: Sequence[float]) -> bool:
        for box in (self.area.get("extra") or {}).get("shelter") or ():
            x0, x1, z0, z1 = box[:4]
            y0, y1 = (box[4], box[5]) if len(box) > 5 else (-1e9, 1e9)
            if x0 <= pos[0] <= x1 and z0 <= pos[2] <= z1 and y0 <= pos[1] <= y1:
                return True
        return False

    def _tw_turbulence_start(self, moment: float) -> None:
        self.tws.update({"next": moment + 0.8, "lurches": 0, "dir": self.rng.choice((-1.0, 1.0))})

    def _tw_turbulence_tick(self, playing: List[Player], moment: float, dt: float) -> None:
        if moment < self.tws.get("next", NEVER):
            return
        self.tws["next"] = moment + self.rng.uniform(1.5, 2.6)
        self.tws["lurches"] = self.tws.get("lurches", 0) + 1
        # mostly a roll from side to side, now and then a pitch fore and aft
        pitch = self.rng.random() < 0.25
        sign = -self.tws.get("dir", 1.0) if self.rng.random() < 0.7 else self.tws.get("dir", 1.0)
        self.tws["dir"] = sign
        power = self.rng.uniform(0.8, 1.15)
        ax, az = (sign, 0.0) if pitch else (0.0, sign)
        for player in playing:
            hard = 1.0 if not self._sheltered(player.pos) else 0.45
            v = TURBULENCE_SHOVE * power * hard
            # a person is thrown off their feet; a bot's body slides (and
            # keeps its feet at the rail's edge, the way a bot does)
            self.push(player, ax * v, az * v, vy=(6.0 * hard if player.brain is None else 0.0), hold=0.3)
        self.broadcast({"t": "wdx", "k": "tw", "what": "lurch", "x": ax, "z": az,
                        "p": round(power, 2)})

    def _tw_turbulence_caught(self, shooter: Player, murderer: Player) -> None:
        self.badge(shooter, "wd_steady")

    # ------------------------------------------------------------- the quake
    # Thalassa Deep.  A seaquake: the station lurches the way the airship
    # does in rough air (the same shoves, softened in the modules -- the
    # ``shelter`` boxes), and out on the seabed the current takes you,
    # towards the trench.  Bots get inside; the station's lights flicker.
    def _tw_quake_start(self, moment: float) -> None:
        self._tw_turbulence_start(moment)

    def _tw_quake_tick(self, playing: List[Player], moment: float, dt: float) -> None:
        self._tw_turbulence_tick(playing, moment, dt)

    def _tw_quake_caught(self, shooter: Player, murderer: Player) -> None:
        self.badge(shooter, "wd_quake")

    def _tw_quake_bot(self, brain, role: str) -> bool:
        return self._tw_turbulence_bot(brain, role)

    # --------------------------------------------------------- the sandstorm
    # Dar Zellij.  The chergui blows a wall of sand in off the desert: the
    # medina goes brown and blind (a dark twist -- nobody sees far), and out
    # in the open the gusts drive everyone before them down the lanes, over
    # the roofs, across the square.  Indoors (the ``shelter`` boxes) you are
    # out of it.  Bots get indoors; the nervous keep their heads down.
    def _tw_sandstorm_start(self, moment: float) -> None:
        self.tws.update({"next": moment + 0.8, "wind": self.rng.uniform(0.0, math.tau)})

    def _tw_sandstorm_tick(self, playing: List[Player], moment: float, dt: float) -> None:
        if moment < self.tws.get("next", NEVER):
            return
        self.tws["next"] = moment + self.rng.uniform(1.2, 2.2)
        wind = self.tws.get("wind", 0.0) + self.rng.uniform(-0.45, 0.45)
        ax, az = math.cos(wind), math.sin(wind)
        power = self.rng.uniform(0.7, 1.1)
        for player in playing:
            if self._sheltered(player.pos):
                continue
            v = TURBULENCE_SHOVE * 0.8 * power
            self.push(player, ax * v, az * v, vy=(3.0 if player.brain is None else 0.0), hold=0.3)
        self.broadcast({"t": "wdx", "k": "tw", "what": "lurch", "x": round(ax, 2), "z": round(az, 2),
                        "p": round(power, 2)})

    def _tw_sandstorm_caught(self, shooter: Player, murderer: Player) -> None:
        self.badge(shooter, "wd_sandstorm")

    def _tw_sandstorm_bot(self, brain, role: str) -> bool:
        return self._tw_turbulence_bot(brain, role)

    def _tw_turbulence_bot(self, brain, role: str) -> bool:
        """Rough air: whoever is out on the catwalks or the top of the hull
        comes in (a murderer might stay out there with somebody...), and
        the nervous hold on where they are."""
        if not self.twist["on"] and not self.twist_warning():
            return False
        p = brain.p
        mind = self._mind(p)
        if not self._sheltered(p.pos):
            if role == "murderer" and mind.get("victim") and brain.rng.random() < 0.6:
                return False                # out here with somebody: an opportunity
            inside = [m["p"] for m in self.marks.get("roam") or () if self._sheltered(m["p"]) and
                      self._reachable(m["p"])]
            if inside:
                if "in_from" not in mind or mind["in_from"][1] != self.counts["twists"]:
                    q = min(inside, key=lambda q: math.dist(q, p.pos) + abs(q[1] - p.pos[1]) * 2.0)
                    mind["in_from"] = (list(q), self.counts["twists"])
                self._go(brain, mind["in_from"][0], "inside")
                self.doing(brain, "getting in out of the rough air")
                kind = self.twist["kind"]
                self.callout(brain, QUAKE_LINES if kind == "quake" else SAND_LINES if kind == "sandstorm" else
                             ["get inside!", "hold on to something", "whoa", "this ship is shaking"],
                             "rough", chance=0.3, every=60.0)
                return True
            return False
        if self.twist["on"] and role != "murderer" and \
                (brain.t("jumpy", 0.2) > 0.45 or mind.get("style") == "wallflower"):
            brain.waypoints = []
            self.doing(brain, "holding on through the turbulence")
            return True
        return False

    # -------------------------------------------------------------- the raid
    # The Blue Parrot.  A whistle from the lookout, and the cops come in:
    # the lights go, and flashlights (``raid_area``: [x0, x1, z0, z1, y]
    # rooms, world) sweep the rooms, making for whoever they find.  Stand in
    # one too long and you are collared -- held where you stand, then put in
    # the paddy wagon (``wagon``: [x, y, z]) until the raid is over (and
    # let out at ``wagon_out``).  A murder in a flashlight is seen by all.
    # Bots hide (``hide`` marks) and keep out of the light.
    def _raid_areas(self) -> List[Sequence[float]]:
        return list((self.area.get("extra") or {}).get("raid_area") or ())

    def _in_beam(self, pos: Sequence[float]) -> bool:
        for bm in self.tws.get("beams") or ():
            if math.hypot(pos[0] - bm["p"][0], pos[2] - bm["p"][2]) < RAID_R and \
                    -1.0 < pos[1] - bm["p"][1] < 4.0:
                return True
        return False

    def _tw_raid_reset(self) -> None:
        self.tws.update({"beams": [], "jail": {}, "expo": {}})

    def _tw_raid_start(self, moment: float) -> None:
        areas = self._raid_areas()
        beams = []
        for i in range(int((self.area.get("extra") or {}).get("raid_beams", 3))):
            if not areas:
                break
            k = i % len(areas)
            r = areas[k]
            x, z = self.rng.uniform(r[0], r[1]), self.rng.uniform(r[2], r[3])
            beams.append({"p": [x, float(r[4]), z], "to": [x, float(r[4]), z], "area": k, "next": moment})
        self.tws.update({"beams": beams, "jail": {}, "expo": {}})

    def _wagon_spot(self, n: int) -> List[float]:
        w = (self.area.get("extra") or {}).get("wagon") or self.area["centre"]
        return [w[0] + ((n % 3) - 1) * 2.2, w[1], w[2] + ((n // 3) % 3 - 1) * 2.0]

    def _tw_raid_tick(self, playing: List[Player], moment: float, dt: float) -> None:
        areas = self._raid_areas()
        jail = self.tws.setdefault("jail", {})
        expo = self.tws.setdefault("expo", {})
        for bm in self.tws.get("beams") or ():
            r = areas[bm["area"]]
            if moment >= bm["next"]:
                bm["next"] = moment + self.rng.uniform(1.4, 3.2)
                inside = [p for p in playing if p.pid not in jail and r[0] <= p.pos[0] <= r[1]
                          and r[2] <= p.pos[2] <= r[3] and abs(p.pos[1] - r[4]) < 3.0]
                if inside and self.rng.random() < 0.55:
                    q = self.rng.choice(inside).pos
                    bm["to"] = [q[0], float(r[4]), q[2]]
                else:
                    bm["to"] = [self.rng.uniform(r[0], r[1]), float(r[4]), self.rng.uniform(r[2], r[3])]
            dx, dz = bm["to"][0] - bm["p"][0], bm["to"][2] - bm["p"][2]
            d = math.hypot(dx, dz)
            if d > 1e-6:
                step = min(d, RAID_SPEED * dt)
                bm["p"][0] += dx / d * step
                bm["p"][2] += dz / d * step
        for player in playing:
            rec = jail.get(player.pid)
            if rec is not None:
                if not rec["in"] and moment >= rec["at"]:
                    rec["in"] = True
                    spot = self._wagon_spot(sum(1 for v in jail.values() if v["in"]) - 1)
                    self.teleport(player, spot)
                    if player.brain is None:
                        player.send({"t": "wdx", "k": "tw", "what": "wagon"})
                continue
            e = expo.get(player.pid, 0.0)
            e = e + dt if self._in_beam(player.pos) else max(0.0, e - dt * 0.6)
            expo[player.pid] = e
            if e >= RAID_COLLAR:
                jail[player.pid] = {"at": moment + RAID_HOLD, "in": False}
                player.extra["wd_held"] = moment + RAID_HOLD
                self.broadcast({"t": "wdx", "k": "tw", "what": "collar", "id": player.pid,
                                "where": self._place(player.pos)})

    def _tw_raid_end(self, moment: float) -> None:
        out = (self.area.get("extra") or {}).get("wagon_out")
        n = 0
        for pid, rec in (self.tws.get("jail") or {}).items():
            player = self.players.get(pid)
            if player is None or not player.alive:
                continue
            player.extra.pop("wd_held", None)
            if rec.get("in") and out:
                self.teleport(player, [out[0] + (n % 4) * 2.4 - 3.6, out[1], out[2] + (n // 4) * 2.4])
                n += 1
        self.tws.update({"beams": [], "jail": {}, "expo": {}})

    def _tw_raid_snap(self, out: Dict[str, Any]) -> None:
        if not self.twist["on"]:
            return
        out["rb"] = [[round(bm["p"][0], 2), round(bm["p"][1], 2), round(bm["p"][2], 2)]
                     for bm in self.tws.get("beams") or ()]
        jail = self.tws.get("jail") or {}
        if jail:
            out["rj"] = sorted(jail)

    def _tw_raid_sight(self, a: Sequence[float], b: Sequence[float]) -> float:
        # the lights are out; whoever is in a flashlight is seen across the room
        return SIGHT_LIT if self._in_beam(b) else SIGHT_DIM

    def _tw_raid_murder(self, murderer: Player, victim: Player) -> None:
        if self._in_beam(murderer.pos) or self._in_beam(victim.pos):
            self.broadcast({"t": "wdx", "k": "tw", "what": "seen", "where": self._place(victim.pos)})

    def _tw_raid_caught(self, shooter: Player, murderer: Player) -> None:
        self.badge(shooter, "wd_raid")

    def _tw_raid_bot(self, brain, role: str) -> bool:
        """The whistle goes: a bot makes for a hiding place (or anywhere out
        of the raided rooms) and stays put; in the raid it steps out of any
        flashlight coming its way; in the wagon it waits."""
        if not self.twist["on"] and not self.twist_warning():
            return False
        p = brain.p
        mind = self._mind(p)
        if p.pid in (self.tws.get("jail") or {}):
            brain.waypoints = []
            self.doing(brain, "sitting in the paddy wagon")
            return True
        if self.twist["on"]:
            for bm in self.tws.get("beams") or ():
                d = math.hypot(p.pos[0] - bm["p"][0], p.pos[2] - bm["p"][2])
                if d < RAID_R + 5.0 and abs(p.pos[1] - bm["p"][1]) < 4.0:
                    ax, az = (p.pos[0] - bm["p"][0]) / max(d, 0.1), (p.pos[2] - bm["p"][2]) / max(d, 0.1)
                    away = [p.pos[0] + ax * 8.0, p.pos[1], p.pos[2] + az * 8.0]
                    if getattr(self.host, "nav", None) is not None and self._reachable(away):
                        brain.waypoints = [away]
                        self.doing(brain, "keeping out of the flashlight")
                        return True
        if role == "murderer" and brain.rng.random() < 0.5:
            return False
        key = ("hide_to", self.counts["twists"])
        if mind.get("hide_key") != key:
            mind["hide_key"] = key
            spots = [m["p"] for m in self.marks.get("hide") or () if self._reachable(m["p"])]
            mind["hide_to"] = min(spots, key=lambda q: math.dist(q, p.pos) + abs(q[1] - p.pos[1]) * 2.0) \
                if spots and brain.rng.random() < 0.8 else None
        to = mind.get("hide_to")
        if to is None:
            return False
        if math.dist(to, p.pos) < 3.0:
            brain.waypoints = []
            self.doing(brain, "hiding from the cops")
        else:
            self._go(brain, to, "hide")
            self.doing(brain, "running from the cops")
            self.callout(brain, ["cops!", "its a raid", "hide the hooch", "run for it", "this way"],
                         "raid", chance=0.3, every=60.0)
        return True

    # ---------------------------------------------------------- the statues
    # Villa Luminosa.  The tower bell tolls the statues' hour: the lights in
    # the villa and the lanterns in the garden go out, and in the dark the
    # guests must stand as still as the marble in the gallery -- whoever
    # moves (walks, runs, jumps) shows up, a glow on them and their name over
    # their head, seen from anywhere in the villa while they keep moving and
    # for a moment after.  A murder done on the move is seen by everybody; a
    # murderer who keeps stock still is one more statue among the statues.
    # The bots freeze where they stand (the jumpy ones can't help a step or
    # two); the murderer, now and then, chances it.
    def _tw_statues_reset(self) -> None:
        self.tws = {"shown": {}, "was": {}, "moving": set()}

    def _tw_statues_start(self, moment: float) -> None:
        self.tws.update({"shown": {}, "moving": set(),
                         "was": {pl.pid: (moment, list(pl.pos)) for pl in self.players.values()}})

    def _tw_statues_tick(self, playing: List[Player], moment: float, dt: float) -> None:
        was, shown = self.tws.setdefault("was", {}), self.tws.setdefault("shown", {})
        moving = set()
        for player in playing:
            then = was.get(player.pid)
            if then is None:
                was[player.pid] = (moment, list(player.pos))
                continue
            span = moment - then[0]
            if span < 0.25:
                if shown.get(player.pid, 0.0) > moment and player.pid in self.tws.get("moving", ()):
                    moving.add(player.pid)
                continue
            q = then[1]
            speed = math.hypot(player.pos[0] - q[0], player.pos[2] - q[2]) / span
            climb = abs(player.pos[1] - q[1]) / span
            was[player.pid] = (moment, list(player.pos))
            if speed > STATUE_SPEED or climb > 5.0:
                if shown.get(player.pid, 0.0) < moment:
                    self.broadcast({"t": "wdx", "k": "tw", "what": "moved", "id": player.pid})
                shown[player.pid] = moment + STATUE_SHOWN
                moving.add(player.pid)
        for pid in [k for k, v in shown.items() if v < moment]:
            del shown[pid]
        self.tws["moving"] = moving

    def _tw_statues_end(self, moment: float) -> None:
        self.tws.update({"shown": {}, "moving": set(), "was": {}})

    def _statue_shown(self, pos: Sequence[float]) -> bool:
        shown = self.tws.get("shown") or {}
        for pid in shown:
            pl = self.players.get(pid)
            if pl is not None and math.dist(pl.pos, pos) < 1.5:
                return True
        return False

    def _tw_statues_sight(self, a: Sequence[float], b: Sequence[float]) -> float:
        return SIGHT_LIT if self._statue_shown(b) else SIGHT_DIM

    def _tw_statues_murder(self, murderer: Player, victim: Player) -> None:
        if murderer.pid in (self.tws.get("shown") or {}):
            self.broadcast({"t": "wdx", "k": "tw", "what": "seen", "where": self._place(victim.pos)})

    def _tw_statues_caught(self, shooter: Player, murderer: Player) -> None:
        self.badge(shooter, "wd_statues")

    def _tw_statues_snap(self, out: Dict[str, Any]) -> None:
        if self.twist["on"]:
            out["sv"] = sorted(self.tws.get("shown") or {})

    def _tw_statues_bot(self, brain, role: str) -> bool:
        """The bell: a bot freezes where it stands for the hour.  The jumpy
        ones fidget a step or two; the murderer, if somebody is near enough
        to be worth it, sometimes goes for them."""
        if not self.twist["on"]:
            return False
        p = brain.p
        mind = self._mind(p)
        key = ("statue", self.counts["twists"])
        if mind.get("statue_key") != key:
            mind["statue_key"] = key
            chance = {"murderer": 0.45, "detective": 0.1}.get(role, 0.12)
            if brain.t("jumpy", 0.2) > 0.45:
                chance += 0.3
            mind["statue_bold"] = brain.rng.random() < chance
        if mind.get("statue_bold"):
            if role == "murderer":
                near = [q for q in self.players.values() if q is not p and self.in_play(q)
                        and math.dist(q.pos, p.pos) < 10.0]
                if near:
                    return False
            elif brain.rng.random() < 0.02:
                mind["statue_bold"] = False
            else:
                return False
        brain.waypoints = []
        self.doing(brain, "standing stock still")
        self.callout(brain, ["dont move", "shh", "statues", "nobody move"], "statues", chance=0.15, every=60.0)
        return True

    def _tw_tunnel_tick(self, playing: List[Player], moment: float, dt: float) -> None:
        roof = float((self.area.get("extra") or {}).get("roof_y", 99.0))
        for player in playing:
            if player.pos[1] > roof:
                self.apply_damage(player, None, MAX_HEALTH * 3, "a tunnel")

    def twist_on(self, *kinds: str) -> bool:
        return bool(self.twist["on"]) and (not kinds or self.twist["kind"] in kinds)

    def twist_warning(self) -> bool:
        """A twist is on its way (its warning has gone out)."""
        return not self.twist["on"] and bool(self.twist.get("warn"))

    def sight(self) -> float:
        """How far anybody can see right now (the lights, the fog)."""
        if self.twist["on"] and (self.twist["kind"] in DARK_TWISTS or
                                 (self.tw is not None and self.tw.dark)):
            return SIGHT_DIM
        return SIGHT

    def sight_between(self, a: Sequence[float], b: Sequence[float]) -> float:
        """How far somebody at ``a`` can make out somebody at ``b`` right now:
        the place's own sight, or what its twist says (a spotlight, a
        sandstorm outside but not in)."""
        if self.twist["on"]:
            own = self._twist_hook("sight", a, b)
            if own is not None:
                return float(own)
        return self.sight()

    def masked(self) -> bool:
        """Nobody can tell who anybody is."""
        return self.twist["on"] and (self.twist["kind"] == "masks" or
                                     (self.tw is not None and self.tw.faceless))

    # ---- holding E: whatever the twist has where somebody stands
    def use(self, player: Player, message: Dict[str, Any]) -> None:
        player.extra.pop("act_spent", None)

    def unuse(self, player: Player) -> None:
        player.extra.pop("act", None)

    def _interact(self, playing: List[Player], dt: float, moment: float) -> None:
        """Everybody holding E gets a share of their time at whatever is
        there; one press, one thing done."""
        for player in playing:
            if player.brain is not None or not player.extra.get("using") or \
                    player.extra.get("act_spent") or self.held_still(player):
                continue
            act = self.tw.what_here(player, moment)
            if act is None:
                player.extra.pop("act", None)
                continue
            kind, key, need, label = act
            now = player.extra.get("act") or {}
            if now.get("k") != kind or now.get("key") != key:
                now = {"k": kind, "key": key, "t": 0.0, "need": need, "label": label}
            now["t"] += dt
            player.extra["act"] = now
            if now["t"] >= need:
                player.extra.pop("act", None)
                player.extra["act_spent"] = True
                self.tw.do(player, kind, key, moment)

    def _find_bodies(self, moment: float) -> None:
        """Tell the twist when somebody first comes upon a body."""
        if moment < self.look_for_bodies:
            return
        self.look_for_bodies = moment + 0.25
        for body in self.bodies:
            if body.get("found") or moment - body["at"] < 0.5:
                continue
            for player in self.playing():
                if player.pid != body["by"] and math.dist(player.pos, body["p"]) < 13.0 and \
                        self.line_of_sight([player.pos[0], player.pos[1] + EYE_HEIGHT, player.pos[2]],
                                           [body["p"][0], body["p"][1] + 1.2, body["p"][2]]):
                    body["found"] = player.pid
                    self.tw.found(player, body, moment)
                    break

    # ---- who is being taken for whom
    def set_faces(self, faces: Dict[int, int], what: str = "both") -> None:
        """Have guests taken for one another ({pid: the pid they are seen
        as}): their names, their looks, or both.  {} and everybody is
        themselves again."""
        new = {int(a): int(b) for a, b in (faces or {}).items()
               if a != b and a in self.players and (b in self.players or b in self.faces.values())}
        if new == self.faces and (not new or what == self.faces_what):
            return
        gone = {a: b for a, b in self.faces.items() if new.get(a) != b}
        since = self.faces_since
        names = {b: self.players[b].username if b in self.players else self.face_names.get(b, "")
                 for b in new.values()}
        if len(gone) == len(self.faces):
            self.faces_since = engine.now()
        self.faces, self.face_names, self.faces_what = new, names, what
        if gone:
            self._unmasked(gone, since)
        self.broadcast(self._faces_msg())

    def _faces_msg(self) -> Dict[str, Any]:
        return {"t": "wdx", "k": "faces", "map": {str(a): b for a, b in self.faces.items()},
                "what": self.faces_what}

    def _unmasked(self, faces: Dict[int, int], since: float) -> None:
        """The faces go back to their owners, and with them whatever a bot
        saw done while they were being worn: it puts that down to the one
        whose face it was -- half believing it, since it knows what went
        on."""
        moment = engine.now()
        for bot in self.players.values():
            if bot.brain is None or self.is_murderer(bot):
                continue
            sus = self._mind(bot)["sus"]
            moved = {}
            for pid, (score, at) in list(sus.items()):
                if at >= since and pid in faces:
                    del sus[pid]
                    if faces[pid] != bot.pid:
                        moved[faces[pid]] = max(moved.get(faces[pid], 0.0), score * 0.55)
            for pid, score in moved.items():
                sus[pid] = (max(score, sus.get(pid, (0.0, 0.0))[0]), moment)

    def name_of(self, player: Player) -> str:
        """The name everybody reads over ``player``'s head just now."""
        if self.faces and self.faces_what != "look" and not player.extra.get("out"):
            return self.face_names.get(self.faces.get(player.pid, 0)) or player.username
        return player.username

    def broadcast(self, payload: Dict[str, Any], exclude: Optional[int] = None,
                  team: Optional[str] = None) -> None:
        if self.faces and payload.get("t") == "kill":
            # the feed can only say who it looked like
            payload = dict(payload)
            for field, pid in (("k", payload.get("kid")), ("v", payload.get("vid"))):
                who = self.players.get(pid or 0)
                if who is not None:
                    payload[field] = self.name_of(who)
        super().broadcast(payload, exclude, team)

    def chat_for(self, recipient: Player, entry: Dict[str, Any], cache: Dict[str, Any]
                 ) -> Optional[Dict[str, Any]]:
        shown = super().chat_for(recipient, entry, cache)
        if shown is None or not self.faces or shown.get("kind") == "system":
            return shown
        speaker = self.players.get(shown.get("id") or 0)
        name = self.name_of(speaker) if speaker is not None else shown.get("from")
        return dict(shown, **{"from": name}) if name != shown.get("from") else shown

    # ---- the solids that come and go, and the way round them
    def _nav(self):
        """The bots' graph as this case has it."""
        return self.detour if self.detour is not None else getattr(self.host, "nav", None)

    def _solids_home(self) -> None:
        """Every switchable solid the way the map has it, at the start of a
        case, and the bots' graph with it."""
        dynamics = self.area.get("dynamic") or {}
        for want in (False, True):
            self.set_dynamic_keys([k for k, d in dynamics.items() if bool(d.get("on")) is want], want)
        self.detour = self.walk_all = self.walk_now = None
        self._reach_for = None
        if self.bots is not None:
            self.bots.nav = getattr(self.host, "nav", None)

    def switch_solids(self, names: Sequence[str], on: bool) -> List[str]:
        """Switch some of the place's solids (ArenaArea.dynamic), by key or by
        group, all at once: whoever is in the way of one is put beside it,
        whoever stood on one that goes falls, and the bots' graph has its
        spots taken out (or put back)."""
        dynamics = self.area.get("dynamic") or {}
        keys = [k for k in self.solid_names(names) if self.dyn_on.get(k) != bool(on)]
        if not keys:
            return []
        boxes = [box for k in keys for box in dynamics[k].get("boxes") or []]
        self._reroute(keys, on)
        if on:
            for player in self.players.values():
                if player.alive and self._inside(player.pos, boxes):
                    self._step_aside(player, boxes)
            self.set_dynamic_keys(keys, True)
        else:
            stood = [p for p in self.players.values() if p.alive and self._on_top(p.pos, boxes)]
            self.set_dynamic_keys(keys, False)
            for player in stood:
                if self._ground(player.pos)[1] < player.pos[1] - 1.0:
                    self.drop(player)
            # what lay on it goes with it
            for body in self.bodies:
                if self._on_top(body["p"], boxes):
                    body["p"] = self._ground(body["p"])
            if self.gun is not None and self._on_top(self.gun["p"], boxes):
                self.gun["p"] = self._ground(self.gun["p"])
                for other in self.players.values():
                    if not self.is_murderer(other):
                        other.send({"t": "wdx", "k": "gun", "p": self.gun["p"], "late": 1})
        return keys

    @staticmethod
    def _inside(pos: Sequence[float], boxes) -> bool:
        """Would a body at ``pos`` be in one of ``boxes`` (further in than it
        could step up onto)?"""
        return any(hi[0] > pos[0] - 1.2 and lo[0] < pos[0] + 1.2 and hi[2] > pos[2] - 0.9 and
                   lo[2] < pos[2] + 0.9 and hi[1] > pos[1] + 2.1 and lo[1] < pos[1] + 5.4
                   for lo, hi in boxes)

    @staticmethod
    def _on_top(pos: Sequence[float], boxes) -> bool:
        """Is somebody (or something) at ``pos`` on one of ``boxes``?"""
        return any(hi[0] > pos[0] - 1.2 and lo[0] < pos[0] + 1.2 and hi[2] > pos[2] - 0.9 and
                   lo[2] < pos[2] + 0.9 and -0.6 < pos[1] - hi[1] < 1.2 for lo, hi in boxes)

    def _step_aside(self, player: Player, boxes) -> None:
        """Put somebody a solid is about to come down on beside it: the
        nearest floor that is clear of it."""
        nav = self._nav()
        x, y, z = player.pos
        shut = nav.closed if nav is not None and nav is self.detour else ()
        best, best_d = None, 1e9
        if nav is not None and nav.ready:
            ix, iz = nav.column(x, z)
            for dx in range(-6, 7):
                for dz in range(-6, 7):
                    for node in nav.cols.get((ix + dx) * nav.nz + (iz + dz)) or ():
                        q = nav.point(node)
                        d = math.hypot(q[0] - x, q[2] - z) + abs(q[1] - y) * 2.0
                        if d < best_d and abs(q[1] - y) < 4.0 and node not in shut and \
                                not self._inside(q, boxes) and \
                                self.line_of_sight([x, y + 2.6, z], [q[0], q[1] + 2.6, q[2]]):
                            best, best_d = q, d
        if best is None:
            # no floor of the bots' to go by: straight out of the nearest side
            lo, hi = next(b for b in boxes if self._inside(player.pos, [b]))
            sides = [(x - lo[0], [lo[0] - 1.3, y, z]), (hi[0] - x, [hi[0] + 1.3, y, z]),
                     (z - lo[2], [x, y, lo[2] - 1.0]), (hi[2] - z, [x, y, hi[2] + 1.0])]
            best = min(sides, key=lambda s: s[0])[1]
        self.teleport(player, best)

    def solid_names(self, names: Sequence[str]) -> List[str]:
        """The keys of the place's switchable solids among ``names`` (keys, or
        groups of them)."""
        return [k for k, d in (self.area.get("dynamic") or {}).items()
                if k in names or (d.get("group") or None) in names]

    def _detoured(self) -> Optional[Detour]:
        """The bots' graph, ready to have spots shut in it (None while the
        host is still building it)."""
        base = getattr(self.host, "nav", None)
        if base is None or not base.ready:
            return None
        if self.detour is None:
            self.detour = Detour(base, self.line_of_sight)
            self.walk_all = self.detour.reach(self._front_door())
        if self.bots is not None:
            self.bots.nav = self.detour
        return self.detour

    def _solid_spots(self, key: str) -> Tuple[set, set]:
        """The spots of the graph a solid takes out by being there, and the
        ones it takes out by going (worked out once a place)."""
        nodes = self.solid_nodes.get((self.area_id, key))
        if nodes is None:
            boxes = ((self.area.get("dynamic") or {}).get(key) or {}).get("boxes") or []
            nodes = (self.detour.barred(boxes), self.detour.unfloored(boxes, self._held_up))
            self.solid_nodes[(self.area_id, key)] = nodes
        return nodes

    def _reroute(self, keys: Sequence[str], on: bool) -> None:
        """Have the bots' graph follow ``keys`` going on (or off)."""
        if self._detoured() is None:
            return
        for key in keys:
            self.detour.shut(key, self._solid_spots(key)[0 if on else 1])
            self.detour.open("off:" + key)
        cut = self._rewalk()
        if cut:
            self.cut_rooms.setdefault(self.area_id, set()).update(cut)

    def _rewalk(self) -> List[str]:
        """The graph has changed: what can be walked to now, and every bot's
        way there afresh.  Says which rooms that cuts off."""
        self.walk_now = self.detour.reach(self._front_door())
        self._reach_for = None
        for player in self.players.values():
            if player.brain is not None:
                player.brain.waypoints = []
                self._replan(player.brain)
        return self.cut_off()

    def keep_off(self, names: Sequence[str], on: bool = True) -> None:
        """Have the bots' ways leave out the tops of some solids that are
        still there (a hatch about to open), or take them in again."""
        if self._detoured() is None:
            return
        for key in self.solid_names(names):
            if on:
                self.detour.shut("off:" + key, self._solid_spots(key)[1])
            else:
                self.detour.open("off:" + key)
        self._rewalk()

    def cut_by(self, names: Sequence[str], on: bool = True) -> List[str]:
        """The rooms that switching these solids would cut off, as things
        stand.  Nothing is switched.  (Some milliseconds: not every tick.)"""
        if self._detoured() is None:
            return []
        keys = [k for k in self.solid_names(names) if self.dyn_on.get(k) != bool(on)]
        for key in keys:
            self.detour.shut("?" + key, self._solid_spots(key)[0 if on else 1])
        walk = self.detour.reach(self._front_door())
        out = self.cut_off(walk)
        for key in keys:
            self.detour.open("?" + key)
        return out

    def pick_solids(self, names: Sequence[str], n: int, on: bool = True) -> List[str]:
        """Up to ``n`` of these solids, at random, that can all be switched
        without cutting a room off.  None at all until the host has built
        the bots' graph (a server's first seconds)."""
        if self._detoured() is None:
            return []
        keys = [k for k in self.solid_names(names) if self.dyn_on.get(k) != bool(on)]
        self.rng.shuffle(keys)
        out: List[str] = []
        for key in keys:
            if len(out) >= n:
                break
            if not self.cut_by(out + [key], on):
                out.append(key)
        return out

    def _front_door(self) -> int:
        """A spot of the graph where the guests come in."""
        nav = self._nav()
        for spawn in (self.area.get("spawns") or {}).get("start") or ():
            node = nav.nearest(spawn["p"], 2)
            if node >= 0:
                return node
        return -1

    def _held_up(self, q: Sequence[float]) -> bool:
        """Is there floor of the map's own (not a switched solid's) under the
        middle of a body standing at ``q``?"""
        lo, hi = [q[0] - 0.6, q[1] - 0.3, q[2] - 0.45], [q[0] + 0.6, q[1] + 0.1, q[2] + 0.45]
        return any(b[1][0] > lo[0] and b[0][0] < hi[0] and b[1][2] > lo[2] and b[0][2] < hi[2] and
                   lo[1] <= b[1][1] <= hi[1] for b in GameInstance._colliders_near(self, lo, hi))

    def cut_off(self, walk: Optional[bytearray] = None) -> List[str]:
        """The rooms nobody could walk to from the front door as the solids
        stand, that they could with none of them switched."""
        walk = self.walk_now if walk is None else walk
        if walk is None or self.walk_all is None or self.detour is None:
            return []
        out = []
        for m in self.marks.get("roam") or ():
            node = self.detour.grid.nearest(m["p"], 2)
            if node >= 0 and self.walk_all[node] and not walk[node] and node not in self.detour.closed:
                name = self._place(m["p"])
                if name not in out:
                    out.append(name)
        return out

    # ================================================================ chat
    def handle_chat(self, player: Player, message: Dict[str, Any]) -> None:
        if self.phase == "active" and (player.extra.get("out") or not player.alive) and \
                player.team in ("ffa",) and player.pid in self.roles:
            # the dead talk only to the dead
            text = message.get("m")
            if not isinstance(text, str):
                return
            text = " ".join(text.split())[:200]
            if not text:
                return
            text = self.family_gate(player, text)
            if text is None:
                return
            entry = {"t": "chat", "from": player.username, "id": player.pid,
                     "uid": player.user_id, "team": player.team, "m": "[dead] " + text,
                     "kind": "team", "at": time.time(), "admin": player.admin}
            cache: Dict[str, Any] = {}
            for other in self.players.values():
                if other.extra.get("out") or not other.alive or other.pid not in self.roles:
                    shown = self.chat_for(other, entry, cache)
                    if shown is not None:
                        other.send(shown)
            return
        if self.tw is not None and self.phase == "active":
            # the twist has a say in what the living hear
            if self.tw.mute and self.twist["on"]:
                player.send({"t": "wdx", "k": "hush", "m": self.tw.mute})
                return
            text = message.get("m")
            if isinstance(text, str) and text.strip():
                said = self.tw.chat(player, text)
                if not said:
                    return
                if said != text:
                    message = dict(message, m=str(said))
        super().handle_chat(player, message)
        if self.phase == "active" and player.brain is None and player.alive:
            self._heard(player, message.get("m"))

    def _heard(self, speaker: Player, text: Any) -> None:
        """A real player named somebody: the bots take it into account."""
        if not isinstance(text, str):
            return
        low = text.lower()
        if not any(w in low for w in MURDER_WORDS):
            return
        for other in self.playing():
            # (whoever goes by that name just now)
            name = self.name_of(other)
            if other is speaker or len(name) < 3:
                continue
            if re.search(r"\b%s\b" % re.escape(name.lower()), low):
                for bot in self.players.values():
                    if bot.brain is not None and bot is not other:
                        self._suspect(bot, other, 0.45, engine.now(), how="heard")

    # ============================================================== helpers
    def _stat(self, player: Player, key: str, amount: float = 1.0) -> None:
        stats = self.round_stats.setdefault(player.pid, {})
        stats[key] = stats.get(key, 0.0) + amount

    def _place(self, pos: Sequence[float]) -> str:
        best, best_d = "", 1e9
        for p, name in self.landmarks:
            d = math.hypot(p[0] - pos[0], p[2] - pos[2]) + abs(p[1] - pos[1]) * 2.0
            if d < best_d:
                best, best_d = name, d
        return best if best_d < 70 else ""

    def _event(self, kind: str, player: Optional[Player], team: str, **extra: Any) -> None:
        moment = engine.now()
        if moment - self.events_said.get(kind, -99.0) < 5.0:
            return
        self.events_said[kind] = moment
        data = {"world": "whodunit", "by": player.username if player else "",
                "by_team": "", "team": team}
        data.update(extra)
        if self.bots is not None:
            self.bots.on_game_event(kind, data)

    def _broadcast_state(self) -> None:
        self.broadcast({"t": "wds", "s": self.hud_state()})

    # ============================================================== state
    def hud_state(self) -> Dict[str, Any]:
        alive = len([p for p in self.playing()])
        goal = self._hint_goal(len(self.hints)) if len(self.hints) < len(HINTS) else self.case
        prev = self._hint_goal(len(self.hints) - 1) if self.hints else 0
        tw = self.twist
        state = {"case": self.case, "goal": goal, "prev": prev, "hints": list(self.hints),
                 "alive": alive, "guests": len(self.roles),
                 "twist": tw["kind"], "on": bool(tw["on"]),
                 "left": round(max(0.0, tw["until"] - engine.now()), 1) if tw["on"] else 0,
                 "gun": bool(self.gun)}
        own = self.tw.hud() if self.tw is not None else None
        if own:
            state["tw"] = own
        return {"wd": state}

    def snapshot_extra(self) -> Any:
        if self.phase not in ("active", "setup"):
            return None
        out: Dict[str, Any] = {}
        if self.clues:
            out["cl"] = [[c["id"], c["p"][0], c["p"][1], c["p"][2], c["kind"]]
                         for c in self.clues.values()]
        if self.bodies:
            out["bd"] = [[b["id"], b["p"][0], b["p"][1], b["p"][2], b["yaw"]] for b in self.bodies]
        if self.knives:
            out["kn"] = [[k["id"], round(k["p"][0], 2), round(k["p"][1], 2), round(k["p"][2], 2)]
                         for k in self.knives.values()]
        if self.masked():
            out["mk"] = 1
        if self.tw is not None:
            own = self.tw.snapshot()
            if own is not None:
                out["tw"] = own
        self._twist_hook("snap", out)
        return out

    def me_state(self, player: Player) -> Dict[str, Any]:
        moment = engine.now()
        role = self.roles.get(player.pid, "")
        out = {"role": role, "clues": int(self.round_stats.get(player.pid, {}).get("clues", 0))}
        if role == "murderer":
            out["throw"] = round(max(0.0, player.extra.get("wd_throw_at", 0.0) - moment), 1)
            # (not "out": the arena client reads that as out of the round)
            out["drawn"] = bool(player.extra.get("wd_knife_out"))
            out["partners"] = [p.username for p in self.players.values()
                               if p is not player and self.is_murderer(p)]
        elif role in ("detective", "hero"):
            out["reload"] = round(max(0.0, player.reload_until - moment), 1)
        if self.tw is not None and self.phase == "active" and self.in_play(player):
            act = player.extra.get("act")
            here = None if act or self.held_still(player) else self.tw.what_here(player, moment)
            if act:
                out["act"] = {"p": round(min(1.0, act["t"] / max(0.01, act["need"])), 2), "l": act["label"]}
            elif here is not None and here[3]:
                out["here"] = [here[3], 1 if here[2] > 0.15 else 0]
            pace = self.move_scale(player)
            if pace != 1.0:
                out["pace"] = round(pace, 2)
            if not self.tw.can_jump(player):
                out["nojump"] = 1
            own = self.tw.me(player)
            if own:
                out["tw"] = own
        return out

    def score_row(self, player: Player, row: Dict[str, Any]) -> None:
        # nothing on the board may give a murderer away while the round is on
        row["role"] = ""
        row["clues"] = int(self.round_stats.get(player.pid, {}).get("clues", 0))
        if self.phase == "active":
            row["kills"] = 0
            row["score"] = 0
            row["deaths"] = 0

    def describe(self) -> Dict[str, Any]:
        info = super().describe()
        info.update({"case": self.case, "hints": list(self.hints)})
        return info

    def sleep_extra(self) -> Dict[str, Any]:
        return {}

    def resume_progress(self, progress: float, state: Dict[str, Any]) -> None:
        """Woken mid-round: the roles are dealt afresh for whoever is here."""

    # ================================================================ bots
    def _mind(self, player: Player) -> Dict[str, Any]:
        return player.extra.setdefault("wd_mind", {"sus": {}})

    def _suspect(self, bot: Player, who: Player, amount: float, moment: float,
                 sure: bool = False, how: str = "") -> None:
        if bot is who or self.is_murderer(bot) and self.is_murderer(who):
            return
        if self.tw is not None:
            made = self.tw.believe(bot, who, 1.0 if sure else amount, how)
            if made <= 0.0:
                return
            sure, amount = sure and made >= 1.0, made
        sus = self._mind(bot)["sus"]
        old = sus.get(who.pid, (0.0, moment))[0]
        sus[who.pid] = (1.0 if sure else min(0.95, old + amount), moment)

    def suspicion(self, bot: Player, who: Player) -> float:
        entry = self._mind(bot)["sus"].get(who.pid)
        if entry is None:
            return 0.0
        score, at = entry
        # an old hunch fades
        return max(0.0, score - max(0.0, engine.now() - at - 30.0) * 0.01)

    def prime_suspect(self, bot: Player) -> Tuple[Optional[Player], float]:
        best, best_s = None, 0.0
        for pid in list(self._mind(bot)["sus"].keys()):
            other = self.players.get(pid)
            if other is None or not self.in_play(other):
                continue
            s = self.suspicion(bot, other)
            if s > best_s:
                best, best_s = other, s
        return best, best_s

    def _bot_witness(self, murderer: Player, victim: Player, witnesses: List[Player],
                     moment: float) -> None:
        masked = self.masked()
        keen = 0.4 + 0.6 * self.pct("eyes")
        for w in witnesses:
            if w.brain is None or \
                    math.dist(w.pos, murderer.pos) > self.sight_between(w.pos, murderer.pos) * keen:
                continue
            mind = self._mind(w)
            mind["fled_from"] = list(murderer.pos)
            mind["scared"] = moment
            seen = murderer
            if self.tw is not None and self.twist["on"]:
                # (or whoever it takes them for)
                seen = self.tw.witness(w, murderer)
                if seen is None:
                    self.callout(w.brain, ["murder!!", "someone just got stabbed", "couldnt see who it was",
                                           "RUN"], "unseen", chance=0.7, every=40.0)
                    continue
            elif masked:
                # somebody in a mask: no telling who, only that it happened
                self.callout(w.brain, ["someone in a mask did it", "a MASK stabbed them",
                                       "RUN its a mask", "murder!! cant see who"], "masked",
                             chance=0.7, every=40.0)
                continue
            self._suspect(w, seen, 1.0, moment, sure=True, how="saw")
            if not self.armed(w):
                lines = [line.format(name=self.name_of(seen)) for line in SEEN_LINES]
                if self.callout(w.brain, lines, "seen%d" % seen.pid, chance=0.9, every=60.0):
                    # everybody heard it: the other bots believe it, mostly
                    # (hearsay alone is not quite enough for a careful
                    # detective to shoot on)
                    for other in self.players.values():
                        if other.brain is not None and other is not w and other is not seen:
                            self._suspect(other, seen, 0.4 + 0.3 * self.pct("trust"), moment, how="heard")

    def _bot_hint(self, kind: str, killers: List[Player]) -> None:
        moment = engine.now()
        for bot in self.players.values():
            if bot.brain is None or self.is_murderer(bot) or not self.in_play(bot):
                continue
            mind = self._mind(bot)
            if kind == "seen":
                mind["lead"] = (list(killers[0].pos), moment)
            elif kind == "trail":
                for k in killers:
                    if math.dist(k.pos, bot.pos) < 60.0:
                        self._suspect(bot, k, 0.45, moment, how="hint")
                mind["trail"] = moment + TRAIL_SECONDS
            elif kind == "suspects":
                for name in self.suspects:
                    other = next((p for p in self.players.values() if p.username == name), None)
                    if other is not None and other is not bot:
                        self._suspect(bot, other, 0.26, moment, how="hint")
            elif kind == "glimpse":
                for k in killers:
                    self._suspect(bot, k, 1.0, moment, sure=True, how="hint")

    def _bot_saw_shot(self, shooter: Player, origin: Sequence[float], end: Sequence[float]) -> None:
        """A murderer is never shown the revolver: a bot one learns who carries
        it the way a player would -- by seeing the flash (and feeling a round
        go past)."""
        moment = engine.now()
        for m in self.playing():
            if m.brain is None or not self.is_murderer(m):
                continue
            mind = self._mind(m)
            eye = [m.pos[0], m.pos[1] + EYE_HEIGHT, m.pos[2]]
            if math.dist(m.pos, shooter.pos) < self.sight_between(m.pos, shooter.pos) and \
                    self.line_of_sight(eye, origin):
                mind.setdefault("armed_seen", {})[shooter.pid] = moment
            # the shot's path past them: close enough to feel it
            ab = [end[i] - origin[i] for i in range(3)]
            span = sum(v * v for v in ab) or 1e-6
            t = max(0.0, min(1.0, sum((eye[i] - origin[i]) * ab[i] for i in range(3)) / span))
            if math.dist(eye, [origin[i] + ab[i] * t for i in range(3)]) < 6.0:
                mind["shot_at"] = (list(shooter.pos), moment)

    def _known_armed(self, murderer: Player, other: Player) -> bool:
        """Whether a murderer bot knows ``other`` carries the revolver: it has
        seen them fire it (the dead keep no secrets: a misfire disgraces the
        detective in front of everybody)."""
        return self.armed(other) and other.pid in self._mind(murderer).get("armed_seen", {})

    def bot_tick(self, moment: float) -> None:
        for player in self.players.values():
            if player.brain is not None:
                player.brain.target = None
        if self.phase != "active":
            return
        for player in self.playing():
            mind = player.extra.get("wd_mind") or {}
            if mind.get("stow_at") and moment >= mind["stow_at"]:
                mind.pop("stow_at", None)
                self._stow(player)
        # a guest seen holding a knife is a murderer
        if moment < getattr(self, "_look_at", 0.0):
            return
        self._look_at = moment + 0.5
        keen = 0.4 + 0.6 * self.pct("eyes")
        for m in self.playing():
            if not self.knife_out(m) or self.masked():
                continue
            eye_m = [m.pos[0], m.pos[1] + 4.0, m.pos[2]]
            for bot in self.playing():
                if bot.brain is None or bot is m or self.is_murderer(bot):
                    continue
                if math.dist(bot.pos, m.pos) > self.sight_between(bot.pos, m.pos) * keen:
                    continue
                if self.line_of_sight([bot.pos[0], bot.pos[1] + EYE_HEIGHT, bot.pos[2]], eye_m):
                    self._suspect(bot, m, 0.9, moment, how="knife")

    def bot_role(self, brain) -> str:
        return "guest"

    def hostiles_for(self, player: Player):
        """Nobody here is an enemy on sight: the knife and the revolver are
        used by the role brains below, never by the generic fight (which would
        draw a murderer's knife at the first guest it saw)."""
        yield from ()

    def bot_goal_weights(self, brain, weights: Dict[str, float]) -> Dict[str, float]:
        weights = dict(weights)
        weights["objective"] = weights.get("objective", 1.0) * 6.0
        weights["fight"] = 0.0
        return weights

    def bot_urgent(self, brain) -> bool:
        return self.phase == "active" and bool(self.setting("enabled"))

    def bot_objective(self, brain) -> None:
        if not self.setting("enabled") or self.phase != "active":
            return
        p = brain.p
        if not self.in_play(p):
            return
        if self._unperch(brain):
            return
        role = self.role(p)
        if self._twist_hook("bot", brain, role):
            return                          # the twist has this bot's turn
        if self.tw is not None and self._bot_twist(brain, role):
            return                          # keeping clear of it, or an errand of its
        if role == "murderer":
            self._bot_murderer(brain)
        elif role in ("detective", "hero"):
            self._bot_detective(brain)
        else:
            self._bot_innocent(brain)

    def _bot_twist(self, brain, role: str) -> bool:
        """What the place's twist would have a bot do before its own
        business: get out of the way of it, or run an errand for it."""
        p = brain.p
        clear = self.tw.flee(brain, role)
        if clear is not None:
            say = ""
            if len(clear) == 2:
                clear, say = clear                      # type: ignore[assignment, misc]
            self._go(brain, clear, "twflee%d_%d" % (int(clear[0] // 3), int(clear[2] // 3)))
            self.doing(brain, say or "keeping clear of %s" % (self.tw.title or "trouble"))
            return True
        job = self.tw.job(brain, role)
        mind = self._mind(p)
        if not job or not (job.get("urgent") or not self._pressing(brain, role)):
            mind.pop("act_since", None)
            return False
        at = job["at"]
        there = math.hypot(at[0] - p.pos[0], at[2] - p.pos[2]) <= float(job.get("r", 2.5)) and \
            abs(at[1] - p.pos[1]) < 4.0
        if not there:
            mind.pop("act_since", None)
            self._go(brain, at, str(job.get("key") or "twjob%d_%d" % (int(at[0] * 2), int(at[2] * 2))))
        elif job.get("act"):
            brain.waypoints = []
            moment = engine.now()
            act = self.tw.what_here(p, moment)
            if act is None:
                mind.pop("act_since", None)
            elif moment - mind.setdefault("act_since", moment) >= act[2]:
                mind.pop("act_since", None)
                self.tw.do(p, act[0], act[1], moment)
        elif job.get("into"):
            brain.waypoints = [[at[0], p.pos[1], at[2]]]
        else:
            brain.waypoints = []
            self._look_round(brain, mind, engine.now())
        self.doing(brain, str(job.get("say") or "up to something"))
        return True

    def _pressing(self, brain, role: str) -> bool:
        """Something a bot will not leave for an errand: whoever it saw with
        a knife is close, it is going for the gun, it has a victim picked out,
        it is sure enough to shoot."""
        p = brain.p
        mind = self._mind(p)
        if role == "murderer":
            return bool(mind.get("victim"))
        threat, sure = self.prime_suspect(p)
        if role in ("detective", "hero"):
            return threat is not None and sure >= 0.85 - self.pct("trigger") * 0.45
        return bool(mind.get("for_gun")) or engine.now() - mind.get("scared", -99.0) < 6.0 or \
            (threat is not None and sure >= 0.7 and math.dist(threat.pos, p.pos) < 45.0)

    # ---- shared
    def _go(self, brain, point: Sequence[float], key: str) -> None:
        if math.hypot(brain.p.pos[0] - point[0], brain.p.pos[2] - point[2]) < 2.0 and \
                abs(brain.p.pos[1] - point[1]) < 2.5:
            brain.waypoints = []
            return
        hop = self._via(brain.p, point)
        if hop is not None:
            point, key = hop, "via%d_%d" % (int(hop[0] * 3), int(hop[2] * 3))
        brain.go(list(point), key)

    def _levels(self) -> List[float]:
        """The heights of the place's floors: wherever a room, a clue, a
        staircase's end or a spawn is."""
        cached = getattr(self, "_levels_for", None)
        if cached is not None and cached[0] == self.area_id:
            return cached[1]
        ys = set()
        for kind in ("roam", "clue", "stair"):
            for m in self.marks.get(kind) or ():
                ys.add(round(m["p"][1], 1))
        for spawn in (self.area.get("spawns") or {}).get("start") or ():
            ys.add(round(spawn["p"][1], 1))
        levels = sorted(ys)
        self._levels_for = (self.area_id, levels)
        return levels

    def _reachable(self, q: Sequence[float]) -> bool:
        """Can the bots find floor at ``q`` -- a clue, a room, a staircase's
        end?  A corner or two of a house has none on their map (the strip of
        the crypt between its wall and the tombs, the bottom of the crypt
        stair): a bot sent there walks to the spot over it and stands."""
        nav = self._nav()
        if nav is None or not nav.ready:
            return True
        cache = getattr(self, "_reach_for", None)
        if cache is None or cache[0] != self.area_id:
            cache = (self.area_id, {})
            self._reach_for = cache
        key = (round(q[0], 1), round(q[1], 1), round(q[2], 1))
        found = cache[1].get(key)
        if found is None:
            node = nav.nearest(q, 2)
            found = node >= 0 and abs(nav.py[node] - q[1]) < 2.5 and \
                math.hypot(nav.px[node] - q[0], nav.pz[node] - q[2]) < 4.5
            if found and self.walk_now is not None and self.walk_all[node] and not self.walk_now[node]:
                found = False               # a switched solid is in the way of it
            cache[1][key] = found
        return found

    def _unperch(self, brain) -> bool:
        """A bot that has jumped up onto something with no way on from it in
        its graph -- a rail, a lifeboat, a roof -- and stalled there: walk it
        off the edge, towards the nearest room below."""
        p = brain.p
        mind = self._mind(p)
        moment = engine.now()
        if mind.get("unperch_until", 0.0) > moment:
            if p.pos[1] < mind.get("perch_y", 1e9) - 1.0:
                mind.pop("unperch_until", None)
                mind.pop("perch_since", None)
                return False
            brain.waypoints = [list(mind["perch_to"])]
            return True
        if getattr(brain, "airborne", False) or brain.waypoints:
            mind.pop("perch_since", None)
            return False
        levels = self._levels()
        if not levels or min(abs(y - p.pos[1]) for y in levels) <= 2.5:
            mind.pop("perch_since", None)
            return False
        since = mind.setdefault("perch_since", moment)
        if moment - since < 2.0:
            return False
        # the floor right beside the perch, if the graph has one: step off
        # towards it (a waypoint below is what lets a body walk off an edge)
        to = self._floor_beside(p.pos)
        if to is None:
            below = [m["p"] for kind in ("roam", "stair") for m in self.marks.get(kind) or ()
                     if m["p"][1] < p.pos[1] - 2.5 and
                     math.hypot(m["p"][0] - p.pos[0], m["p"][2] - p.pos[2]) > 6.0]
            if not below:
                return False
            q = min(below, key=lambda q: math.hypot(q[0] - p.pos[0], q[2] - p.pos[2]) +
                    abs(q[1] - p.pos[1]))
            to = [q[0], p.pos[1], q[2]]
        mind.update({"unperch_until": moment + 3.0, "perch_y": p.pos[1], "perch_to": to})
        brain.waypoints = [to]
        self.doing(brain, "climbing down")
        return True

    def _floor_beside(self, pos: Sequence[float]) -> Optional[List[float]]:
        """The nearest standing spot in the bots' graph a short drop below
        ``pos`` and a few strides from it (the floor beside a rail, a
        counter, a bunk), or None."""
        nav = self._nav()
        if nav is None or not getattr(nav, "ready", False):
            return None
        ix, iz = nav.column(pos[0], pos[2])
        best, best_d = None, 1e9
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                for node in nav.cols.get((ix + dx) * nav.nz + (iz + dz)) or ():
                    drop = pos[1] - nav.py[node]
                    if 2.5 < drop < 24.0:
                        across = math.hypot(nav.px[node] - pos[0], nav.pz[node] - pos[2])
                        # far enough off that the whole body clears the edge
                        # (a spot right under the perch's corner leaves it
                        # standing there with a foot still on top)
                        if across < 2.0:
                            continue
                        d = across + drop * 0.2
                        if d < best_d:
                            best, best_d = node, d
        return nav.point(best) if best is not None else None

    def _via(self, p: Player, point: Sequence[float]) -> Optional[List[float]]:
        """Bound for another floor: the staircase to take first (the maps
        mark both ends of every one).  A long search across four decks runs
        out of budget, and a search that runs out leaves a bot on the spot
        right over where it was going -- on a lifeboat, say."""
        mind = self._mind(p)
        moment = engine.now()
        held = mind.get("via")
        if held is not None:
            # on a staircase: see it through to the other end
            to, until = held
            # (a step's height off counts: coming down, a body stops on the
            # lip of the bottom step right over the mark at its foot)
            there = abs(to[1] - p.pos[1]) <= 3.0 and math.hypot(to[0] - p.pos[0], to[2] - p.pos[2]) < 3.0
            if moment < until and not there:
                return list(to)
            mind.pop("via", None)
        if abs(point[1] - p.pos[1]) < 4.0:
            return None
        best, best_s = None, 1e9
        for st in self.marks.get("stair") or ():
            a, to = st["p"], st.get("to")
            if to is None or abs(a[1] - p.pos[1]) > 1.5:
                continue                    # not on this floor (or half way up it)
            if not self._reachable(to):
                continue                    # a way down the bots cannot see the end of
            if abs(to[1] - point[1]) >= abs(a[1] - point[1]):
                continue                    # it goes the wrong way
            near = math.hypot(a[0] - p.pos[0], a[2] - p.pos[2])
            if near < 4.0:
                mind["via"] = (list(to), moment + 14.0)
                return list(to)             # at its foot (or its head): take it
            s = near + math.hypot(to[0] - point[0], to[2] - point[2]) + abs(to[1] - point[1]) * 3.0
            if s < best_s:
                best, best_s = list(a), s
        return best

    def _face(self, brain, target: Sequence[float]) -> List[float]:
        p = brain.p
        dx, dy, dz = target[0] - p.pos[0], target[1] - (p.pos[1] + EYE_HEIGHT), target[2] - p.pos[2]
        flat = math.hypot(dx, dz) or 1e-6
        p.yaw = math.atan2(dx, dz)
        p.pitch = math.atan2(dy, flat)
        brain.aim_yaw = p.yaw
        return normalise([dx, dy, dz])

    @staticmethod
    def _looking_at(a: Player, b: Player, cone: float = 0.6) -> bool:
        """``a`` faces ``b`` (within about 35 degrees either way)."""
        dx, dz = b.pos[0] - a.pos[0], b.pos[2] - a.pos[2]
        off = math.atan2(dx, dz) - a.yaw
        return abs(math.atan2(math.sin(off), math.cos(off))) < cone

    def _sees(self, a: Player, b: Player, reach: Optional[float] = None) -> bool:
        if math.dist(a.pos, b.pos) > (reach or self.sight_between(a.pos, b.pos)):
            return False
        return self.line_of_sight([a.pos[0], a.pos[1] + EYE_HEIGHT, a.pos[2]],
                                  [b.pos[0], b.pos[1] + 3.0, b.pos[2]])

    # ---- getting about the way a guest does
    def _style(self, brain, mind: Dict[str, Any]) -> str:
        """How this guest spends a case when nothing is chasing it, from its
        persona: a sleuth after every clue in the house, a collector, a buddy
        who sticks with somebody, a wallflower who keeps to a corner, a
        wanderer who cannot keep still.  Dealt afresh each case."""
        style = mind.get("style")
        if style is None:
            weights = {
                "sleuth": 0.3 + brain.t("explore", 0.2) * 1.4 + brain.t("aggression", 0.5) * 0.5,
                "collector": 0.75,
                "buddy": 0.2 + brain.t("support", 0.2) * 1.2 + brain.t("social", 0.5) * 0.5,
                "wallflower": 0.15 + (1.0 - brain.t("aggression", 0.5)) * 0.4 +
                (1.0 - brain.t("social", 0.5)) * 0.3,
                "wanderer": 0.12 + brain.t("chaos", 0.08) * 1.5 + brain.t("jumpy", 0.2) * 0.7,
            }
            style = brain.rng.choices(list(weights), list(weights.values()))[0]
            mind["style"] = style
        return style

    def _offset(self, point: Sequence[float], p: Player, radius: float) -> List[float]:
        """Somewhere by ``point`` of this bot's own, so two of them sent to the
        same place do not stand on the same spot (and never through a wall)."""
        nav = self._nav()
        if nav is None or not nav.ready:
            return list(point)
        eye = [point[0], point[1] + 1.5, point[2]]
        base = (p.pid * 2.399) % (2.0 * math.pi)
        for r in (radius, radius * 0.6):
            for turn in (0.0, 1.9, -1.9, 3.1, 0.9, -0.9):
                a = base + turn
                x, z = point[0] + math.sin(a) * r, point[2] + math.cos(a) * r
                if nav.walkable(x, point[1], z) and self.line_of_sight(eye, [x, point[1] + 1.5, z]):
                    return [x, point[1], z]
        # a corridor, say: short of it, on the way in
        d = math.hypot(p.pos[0] - point[0], p.pos[2] - point[2])
        if d > radius:
            x = point[0] + (p.pos[0] - point[0]) / d * radius
            z = point[2] + (p.pos[2] - point[2]) / d * radius
            if nav.walkable(x, point[1], z):
                return [x, point[1], z]
        return list(point)

    def _look_round(self, brain, mind: Dict[str, Any], moment: float, at: Optional[Player] = None) -> None:
        """Standing about: turn the view the way a person does at a party --
        to the faces in the room (the one it has a hunch about, most of all),
        a doorway, back again."""
        p = brain.p
        if at is not None:
            brain.look_yaw = math.atan2(at.pos[0] - p.pos[0], at.pos[2] - p.pos[2])
            return
        if moment < mind.get("glance_at", 0.0):
            return
        mind["glance_at"] = moment + brain.rng.uniform(0.7, 2.2)
        faces = [o for o in self.playing() if o is not p and math.dist(o.pos, p.pos) < 32.0 and
                 abs(o.pos[1] - p.pos[1]) < 6.0]
        if faces and brain.rng.random() < 0.6:
            hunch, sure = self.prime_suspect(p)
            face = hunch if hunch in faces and sure > 0.25 else brain.rng.choice(faces)
            brain.look_yaw = math.atan2(face.pos[0] - p.pos[0], face.pos[2] - p.pos[2])
        else:
            brain.look_yaw = p.yaw + brain.rng.uniform(-1.7, 1.7)

    def _fidget(self, brain, mind: Dict[str, Any], moment: float) -> None:
        """Nobody stands stock still: a hop now and then (the restless more),
        and a few steps up and down the room."""
        p = brain.p
        restless = brain.t("jumpy", 0.2) + brain.t("chaos", 0.08) + \
            (0.35 if mind.get("style") == "wanderer" else 0.0)
        if not brain.airborne and brain.rng.random() < 0.012 * restless:
            brain.airborne = True
            brain.vy = JUMP_SPEED
        if brain.waypoints or moment < mind.get("pace_at", 0.0):
            return
        mind["pace_at"] = moment + brain.rng.uniform(2.5, 7.0) / (0.6 + restless)
        if brain.rng.random() < 0.45:
            a = brain.rng.uniform(0.0, 2.0 * math.pi)
            r = brain.rng.uniform(1.5, 4.5)
            step = [p.pos[0] + math.sin(a) * r, p.pos[1], p.pos[2] + math.cos(a) * r]
            nav = self._nav()
            if nav is not None and nav.ready and nav.walkable(step[0], step[1], step[2]) and \
                    self.line_of_sight([p.pos[0], p.pos[1] + 1.5, p.pos[2]], [step[0], step[1] + 1.5, step[2]]):
                brain.waypoints = [step]

    def _roam(self, brain, mind: Dict[str, Any], key: str = "wander") -> Tuple[str, str]:
        """Room to room the way a guest goes about a house: somewhere it has
        not been lately and everybody else is not, and a while there looking
        round before moving on.  Says whether it is on its way or there, and
        where."""
        p = brain.p
        moment = engine.now()
        spot = mind.get("spot")
        if spot is not None:
            here = math.hypot(p.pos[0] - spot[0], p.pos[2] - spot[2]) < 3.2 and abs(p.pos[1] - spot[1]) < 3.0
            if here:
                if "linger_until" not in mind:
                    mind["linger_until"] = moment + self._linger(brain, mind)
                if moment < mind["linger_until"]:
                    if not mind.get("pacing"):
                        brain.waypoints = []
                    self._look_round(brain, mind, moment)
                    self._fidget(brain, mind, moment)
                    return "here", self._place(spot)
                spot = None
            elif moment > mind.get("spot_until", 0.0):
                spot = None                 # a long way round: somewhere else, then
        if spot is None:
            spot = self._next_spot(brain, mind)
            if spot is None:
                super().bot_objective(brain)
                return "going", ""
            mind["spot"] = spot
            mind.pop("linger_until", None)
            mind["spot_until"] = moment + 40.0
        self._go(brain, spot, key + "%d" % int(spot[0] * 3 + spot[2]))
        return "going", self._place(spot)

    def _linger(self, brain, mind: Dict[str, Any]) -> float:
        lo, hi = {"sleuth": (2.0, 6.0), "collector": (3.0, 9.0), "buddy": (3.0, 7.0),
                  "wallflower": (9.0, 22.0), "wanderer": (1.0, 4.0),
                  "detective": (3.0, 8.0), "murderer": (3.0, 10.0)}.get(mind.get("style", ""), (3.0, 8.0))
        return brain.rng.uniform(lo, hi)

    def _next_spot(self, brain, mind: Dict[str, Any]) -> Optional[List[float]]:
        p = brain.p
        moment = engine.now()
        options = self.marks.get("roam") or [{"p": q} for q, _ in self.landmarks]
        if not options:
            return None
        style = mind.get("style", "")
        reach = {"sleuth": 150.0, "wanderer": 190.0, "wallflower": 60.0, "detective": 130.0}.get(style, 100.0)
        seen = mind.setdefault("seen", {})
        others = [o for o in self.playing() if o is not p]
        heading = [self._mind(o).get("spot") for o in others if o.brain is not None]
        fresh = [b["p"] for b in self.bodies if moment - b["at"] < 45.0]
        best, best_s, best_key = None, -1e9, ""
        for m in options:
            q = m["p"]
            d = math.dist(q, p.pos)
            if d < 8.0 or not self._reachable(q):
                continue                    # here already (or nowhere a bot can stand)
            key = "%d_%d_%d" % (int(q[0]), int(q[1]), int(q[2]))
            s = -abs(d - reach * 0.5) * 0.25 - max(0.0, d - reach) * 0.6
            s += min(70.0, moment - seen.get(key, -1e9)) * 0.5
            s -= 22.0 * sum(1 for o in others if math.dist(o.pos, q) < 12.0)
            s -= 26.0 * sum(1 for h in heading if h is not None and math.dist(h, q) < 10.0)
            if not self.is_murderer(p):
                # nobody innocent goes back to look at a body for long
                s -= 30.0 * sum(1 for b in fresh if math.dist(b, q) < 18.0)
            if abs(q[1] - p.pos[1]) > 4.0:
                s -= 6.0 if style in ("sleuth", "wanderer", "detective") else 18.0
            s += brain.rng.uniform(0.0, 18.0)
            if s > best_s:
                best, best_s, best_key = q, s, key
        if best is None:
            return None
        seen[best_key] = moment
        return self._offset(best, p, brain.rng.uniform(0.8, 3.2))

    def _pick_clue(self, brain, mind: Dict[str, Any], reach: float,
                   avoid: Optional[Sequence[float]] = None) -> Optional[Dict[str, Any]]:
        """A clue of its own to go for: never one somebody nearer is already
        after (the way a person sees another get there first and turns for the
        next), and one a little out of the way over the one everybody sees."""
        p = brain.p
        claims: Dict[int, Player] = {}
        for other in self.playing():
            if other is not p and other.brain is not None:
                cid = self._mind(other).get("clue")
                if cid is not None:
                    claims[cid] = other
        playing = [o for o in self.playing() if o is not p]
        best, best_s = None, 1e9
        for cid, clue in self.clues.items():
            q = clue["p"]
            d = math.dist(q, p.pos)
            if d > reach or not self._reachable(q):
                continue
            rival = claims.get(cid)
            if rival is not None and math.dist(rival.pos, q) < d + 4.0:
                continue
            s = d + ((cid * 37 + p.pid * 11) % 17)
            if abs(q[1] - p.pos[1]) > 6.0:
                s += 25.0
            if avoid is not None and math.dist(q, avoid) < 25.0:
                s += 200.0
            if any(math.dist(o.pos, q) < min(d - 3.0, 12.0) for o in playing):
                s += 60.0                   # somebody is standing right by it
            if s < best_s:
                best, best_s = clue, s
        if best is None:
            mind.pop("clue", None)
            return None
        mind["clue"] = best["id"]
        return best

    def _tail(self, brain, target: Player, standoff: float, key: str) -> None:
        """Keep ``target`` in view from across the room -- not at its elbow."""
        p = brain.p
        d = math.dist(target.pos, p.pos)
        if d > standoff + 5.0 or not self._sees(p, target, standoff + 25.0):
            # from its own side: two of them on one guest do not end up
            # shoulder to shoulder
            a = math.atan2(p.pos[0] - target.pos[0], p.pos[2] - target.pos[2]) + \
                ((p.pid * 0.618) % 1.0 - 0.5) * 1.2
            q = [target.pos[0] + math.sin(a) * standoff, target.pos[1],
                 target.pos[2] + math.cos(a) * standoff]
            nav = self._nav()
            if nav is None or not nav.ready or not nav.walkable(q[0], q[1], q[2]) or \
                    not self.line_of_sight([target.pos[0], target.pos[1] + 1.5, target.pos[2]],
                                           [q[0], q[1] + 1.5, q[2]]):
                q = self._offset(target.pos, p, standoff * 0.7)
            self._go(brain, q, key + "%d" % target.pid)
        elif d < standoff - 6.0:
            away = math.atan2(p.pos[0] - target.pos[0], p.pos[2] - target.pos[2])
            self._go(brain, [p.pos[0] + math.sin(away) * 4.0, p.pos[1], p.pos[2] + math.cos(away) * 4.0],
                     key + "back%d" % target.pid)
        else:
            brain.waypoints = []
            self._fidget(brain, self._mind(p), engine.now())
        self._look_round(brain, self._mind(p), engine.now(), at=target)

    def _buddy(self, brain, mind: Dict[str, Any], moment: float) -> Optional[Player]:
        """Somebody to stick with for a while: one guest each (two to a pair,
        not a crowd), never a follower itself, and never one it has a hunch
        about."""
        p = brain.p
        friend = self.players.get(mind.get("buddy", 0))
        if friend is not None and self.in_play(friend) and moment < mind.get("buddy_until", 0.0) and \
                self.suspicion(p, friend) < 0.4:
            return friend
        mind.pop("buddy", None)
        if moment < mind.get("buddy_next", 0.0):
            return None
        mind["buddy_next"] = moment + brain.rng.uniform(6.0, 16.0)
        taken = {self._mind(o).get("buddy") for o in self.playing() if o is not p and o.brain is not None}
        best, best_s = None, -1e9
        for other in self.playing():
            if other is p or other.pid in taken or self.suspicion(p, other) >= 0.3:
                continue
            if other.brain is not None and self._mind(other).get("buddy"):
                continue                    # no trains of followers
            d = math.dist(other.pos, p.pos)
            if d > 70.0:
                continue
            s = -d + (20.0 if other.brain is None else 0.0) + (15.0 if self.armed(other) else 0.0)
            s += brain.rng.uniform(0.0, 15.0)
            if s > best_s:
                best, best_s = other, s
        if best is not None:
            mind["buddy"] = best.pid
            mind["buddy_until"] = moment + brain.rng.uniform(20.0, 50.0)
            mind["side"] = brain.rng.choice((-1.0, 1.0))
        return best

    def _keep_with(self, brain, mind: Dict[str, Any], friend: Player, moment: float) -> None:
        """At a friend's shoulder -- a step behind and to one side -- watching
        the room while they do whatever they are doing."""
        p = brain.p
        a = friend.yaw + math.pi + mind.get("side", 1.0) * 0.8
        spot = [friend.pos[0] + math.sin(a) * 5.5, friend.pos[1], friend.pos[2] + math.cos(a) * 5.5]
        nav = self._nav()
        if nav is None or not nav.ready or not nav.walkable(spot[0], spot[1], spot[2]):
            spot = self._offset(friend.pos, p, 5.5)
        d = math.dist(friend.pos, p.pos)
        busy = sum(1 for o in self.playing() if o is not p and o is not friend and
                   math.dist(o.pos, friend.pos) < 8.0)
        if busy >= 1:
            # company enough round them already: keep them in sight from
            # across the room instead
            self._tail(brain, friend, 11.0, "buddy")
        elif d > 10.0 or d < 3.0:
            self._go(brain, spot, "buddy%d" % friend.pid)
        else:
            brain.waypoints = []
            self._look_round(brain, mind, moment)
            self._fidget(brain, mind, moment)

    def _bot_view_body(self, brain, mind: Dict[str, Any], style: str, moment: float) -> bool:
        """A fresh body: the curious go and look -- from a few steps off, two
        at most, a few seconds -- and then want to be anywhere else."""
        if not self.bodies:
            return False
        p = brain.p
        body = self.bodies[-1]
        if moment - body["at"] > 22.0 or math.dist(body["p"], p.pos) > 80.0:
            mind.pop("view", None)
            return False
        bid = body["id"]
        rolls = mind.setdefault("body_roll", {})
        if bid not in rolls:
            chance = {"sleuth": 0.7, "collector": 0.3, "buddy": 0.2, "wallflower": 0.05,
                      "wanderer": 0.45}.get(style, 0.3) * (0.6 + self.pct("bravery") * 0.8)
            viewers = sum(1 for o in self.playing() if o is not p and o.brain is not None and
                          self._mind(o).get("view") == bid)
            rolls[bid] = viewers < 2 and brain.rng.random() < chance
        if not rolls[bid]:
            return False
        mind["view"] = bid
        spot = mind.get("view_at")
        if spot is None or mind.get("view_id") != bid:
            spot = self._offset(body["p"], p, brain.rng.uniform(4.5, 7.0))
            if not self._reachable(spot):
                rolls[bid] = False
                mind.pop("view", None)
                return False
            mind.update({"view_at": spot, "view_id": bid, "view_until": None})
        if math.hypot(p.pos[0] - spot[0], p.pos[2] - spot[2]) > 2.5:
            self._go(brain, spot, "body%d" % bid)
            self.doing(brain, "going to see the body")
            return True
        if mind.get("view_until") is None:
            mind["view_until"] = moment + brain.rng.uniform(2.5, 5.0)
            where = self._place(body["p"])
            self.callout(brain, ["rip %s" % body["name"], "who did this", "%s is dead" % body["name"],
                                 "omg" + (" in the " + where if where and not where.startswith("the ")
                                          else (" in " + where if where else "")),
                                 "anyone see who did it?"], "viewbody", chance=0.4, every=40.0)
        if moment < mind["view_until"]:
            brain.waypoints = []
            brain.look_yaw = math.atan2(body["p"][0] - p.pos[0], body["p"][2] - p.pos[2])
            self.doing(brain, "looking at the body of %s" % body["name"])
            return True
        rolls[bid] = False
        mind.pop("view", None)
        mind.pop("spot", None)              # and then away from it
        return False

    # ---- innocents
    def _bot_innocent(self, brain) -> None:
        p = brain.p
        moment = engine.now()
        mind = self._mind(p)
        style = self._style(brain, mind)
        threat, sure = self.prime_suspect(p)
        if threat is not None and sure >= 0.7 and math.dist(threat.pos, p.pos) < 45.0:
            self._flee(brain, threat.pos, "from %s" % threat.username)
            return
        scared = mind.get("scared", -99.0)
        if moment - scared < 6.0 and mind.get("fled_from"):
            self._flee(brain, mind["fled_from"], "from a body")
            where = self._place(mind["fled_from"])
            self.callout(brain, ["RUN", "body!!", "someones dead" + (" in " + where if where else ""),
                                 "get out of " + (where or "here")], "body", chance=0.5, every=40.0)
            return
        mind.pop("flee_to", None)
        # the revolver on the floor: the brave go for it (one at a time --
        # whoever is nearest; the rest leave it to them)
        if self.gun is not None and not mind.get("for_gun") and self._reachable(self.gun["p"]) and \
                brain.rng.random() < 0.15 + self.pct("bravery") * 0.5:
            d = math.dist(self.gun["p"], p.pos)
            if d < 90.0 and mind.get("gun_try", 0.0) < moment:
                mind["gun_try"] = moment + 20.0
                mind["for_gun"] = True
        if mind.get("for_gun") and self.gun is not None:
            d = math.dist(self.gun["p"], p.pos)
            if any(o is not p and o.brain is not None and self._mind(o).get("for_gun") and
                   math.dist(o.pos, self.gun["p"]) < d for o in self.playing()):
                mind["for_gun"] = False     # somebody nearer is on their way to it
        if mind.get("for_gun") and self.gun is not None:
            self._go(brain, self.gun["p"], "gun")
            self.doing(brain, "going for the detective's revolver")
            self.callout(brain, ["getting the gun", "ill get the gun", "gun's here"], "gun",
                         chance=0.4, every=60.0)
            return
        mind.pop("for_gun", None)
        if moment < mind.get("pause_until", 0.0):
            # just picked something up: a look at it, and round the room
            brain.waypoints = []
            self._look_round(brain, mind, moment)
            return
        if self._bot_view_body(brain, mind, style, moment):
            return
        # a hunch about somebody: the bold keep an eye on them from across
        # the room, and say so
        watched = threat is not None and any(
            o is not p and o.brain is not None and not self.armed(o) and
            self._mind(o).get("watching") == threat.pid for o in self.playing())
        if threat is not None and 0.45 <= sure < 0.7 and style in ("sleuth", "buddy") and \
                not watched and brain.t("aggression", 0.5) > 0.35 and math.dist(threat.pos, p.pos) < 50.0:
            mind["watching"] = threat.pid
            self._tail(brain, threat, 14.0, "watch")
            self.doing(brain, "keeping an eye on %s" % threat.username)
            who = self.name_of(threat)
            self.callout(brain, ["im watching you %s" % who, "%s is sus" % who,
                                 "why is %s following people" % who], "watch%d" % threat.pid,
                         chance=0.3, every=60.0)
            return
        mind.pop("watching", None)
        # in the mood for clues, or for a look round (each guest its own way)
        if moment >= mind.get("mood_until", 0.0):
            keen = {"sleuth": 0.85, "collector": 0.7, "buddy": 0.3, "wallflower": 0.25,
                    "wanderer": 0.35}.get(style, 0.6)
            mind["mood"] = "clues" if brain.rng.random() < keen else "roam"
            mind["mood_until"] = moment + brain.rng.uniform(15.0, 35.0)
        reach = {"sleuth": 240.0, "collector": 150.0}.get(style, 60.0) if mind["mood"] == "clues" else 16.0
        clue = self._pick_clue(brain, mind, reach, avoid=threat.pos if threat is not None else None)
        if clue is not None:
            self._go(brain, clue["p"], "clue%d" % clue["id"])
            self.doing(brain, "picking up a clue%s" % (
                " near " + self._place(clue["p"]) if self._place(clue["p"]) else ""))
            return
        # safety in numbers: a buddy sticks with somebody, and anybody may
        # once there is a body
        if style == "buddy" or (self.bodies and style != "wallflower" and brain.t("social", 0.5) > 0.5):
            friend = self._buddy(brain, mind, moment)
            if friend is not None:
                self._keep_with(brain, mind, friend, moment)
                self.doing(brain, "keeping with %s" % friend.username)
                if self.bodies:
                    self.callout(brain, ["stick together", "stay with me", "dont go off alone",
                                         "wait for me " + friend.username], "crowd",
                                 chance=0.2, every=90.0)
                return
        state, where = self._roam(brain, mind)
        if state == "here":
            self.doing(brain, "hanging about %s" % where if where else "looking round the place")
        else:
            self.doing(brain, "heading to %s" % where if where else "looking round the place")

    def _flee(self, brain, danger: Sequence[float], why: str) -> None:
        """Away from ``danger`` -- never past it -- to somewhere the others are
        not all running too."""
        p = brain.p
        mind = self._mind(p)
        moment = engine.now()
        held = mind.get("flee_to")
        if held is not None and moment < held[1] and math.dist(held[0], danger) > 25.0 and \
                math.dist(held[0], p.pos) > 3.0:
            self._go(brain, held[0], "flee")
            self.doing(brain, "running %s" % why)
            return
        options = self.marks.get("roam") or [{"p": pt} for pt, _ in self.landmarks]
        others = [o for o in self.playing() if o is not p]
        runs = [self._mind(o).get("flee_to") for o in others if o.brain is not None]
        away = [p.pos[0] - danger[0], p.pos[2] - danger[2]]
        away_len = math.hypot(away[0], away[1]) or 1e-6
        best, best_s = None, -1e9
        for m in options:
            q = m["p"]
            if not self._reachable(q):
                continue
            # far enough is far enough: a long way off is a long way to run
            s = min(math.dist(q, danger), 70.0) - math.dist(q, p.pos) * 0.5
            to = [q[0] - p.pos[0], q[2] - p.pos[2]]
            to_len = math.hypot(to[0], to[1]) or 1e-6
            if (to[0] * away[0] + to[1] * away[1]) / (to_len * away_len) < -0.3 and \
                    math.dist(q, danger) < to_len + 10.0:
                s -= 40.0                   # that way is past whoever it is
            s -= 16.0 * sum(1 for r in runs if r is not None and math.dist(r[0], q) < 10.0)
            for other in others:
                if self.is_murderer(p):
                    # a murderer runs from the gun it knows of, not towards one
                    if self._known_armed(p, other):
                        s -= max(0.0, 40.0 - math.dist(other.pos, q)) * 0.8
                elif self.armed(other):
                    s += max(0.0, 30.0 - math.dist(other.pos, q)) * 0.8
            s += brain.rng.uniform(0.0, 12.0)
            if s > best_s:
                best, best_s = q, s
        if best is not None:
            to = self._offset(best, p, brain.rng.uniform(1.0, 3.5))
            mind["flee_to"] = (to, moment + 5.0)
            mind.pop("spot", None)
            self._go(brain, to, "flee")
        self.doing(brain, "running %s" % why)

    # ---- the detective (and the hero)
    def _bot_detective(self, brain) -> None:
        p = brain.p
        moment = engine.now()
        mind = self._mind(p)
        mind["style"] = "detective"
        trigger = self.pct("trigger")
        need = 0.85 - trigger * 0.45
        target, sure = self.prime_suspect(p)
        if target is not None and sure >= need:
            d = math.dist(target.pos, p.pos)
            if self._sees(p, target) and d < 60.0:
                blocked = self._in_the_way(p, target)
                if blocked or (d > 14.0 and brain.rng.random() < 0.3):
                    # somebody is in the line of fire: get round them
                    self._go(brain, target.pos, "chase")
                else:
                    brain.waypoints = []
                if moment >= p.reload_until and not blocked:
                    self._bot_fire(brain, target)
                self.callout(brain, ["dont move %s" % self.name_of(target), "its you", "i know it was you",
                                     "hands where i can see them"], "aim%d" % target.pid,
                             chance=0.35, every=60.0)
                self.doing(brain, "taking aim at %s" % target.username)
                return
            self._go(brain, target.pos, "chase")
            self.doing(brain, "after %s" % target.username)
            return
        if target is not None and sure >= 0.35 and math.dist(target.pos, p.pos) < 70.0:
            # not sure enough to shoot: shadow them, and wait for them to slip
            self._tail(brain, target, 16.0, "shadow")
            self.doing(brain, "shadowing %s" % target.username)
            return
        lead = mind.get("lead")
        if lead is not None and moment - lead[1] < 25.0 and self._reachable(lead[0]):
            if math.dist(lead[0], p.pos) > 6.0:
                self._go(brain, lead[0], "lead")
                self.doing(brain, "checking %s" % (self._place(lead[0]) or "a lead"))
                return
            mind.pop("lead", None)
        # the scene of the crime: a look at the body, then the rooms round it
        if self.bodies:
            body = self.bodies[-1]
            if moment - body["at"] < 14.0 and math.dist(body["p"], p.pos) < 120.0 and \
                    mind.get("examined") != body["id"]:
                spot = self._offset(body["p"], p, 3.5)
                if not self._reachable(spot):
                    mind["examined"] = body["id"]       # nowhere to stand by it
                elif math.hypot(spot[0] - p.pos[0], spot[2] - p.pos[2]) > 2.5:
                    self._go(brain, spot, "body%d" % body["id"])
                    self.doing(brain, "going to the body")
                    return
                else:
                    until = mind.setdefault("examine_until", moment + brain.rng.uniform(2.0, 4.0))
                    if moment < until:
                        brain.waypoints = []
                        brain.look_yaw = math.atan2(body["p"][0] - p.pos[0], body["p"][2] - p.pos[2])
                        self.doing(brain, "examining the body")
                        return
                    mind.pop("examine_until", None)
                    mind["examined"] = body["id"]
                    near = sorted((m["p"] for m in self.marks.get("roam") or ()
                                   if 10.0 < math.dist(m["p"], body["p"]) < 60.0 and self._reachable(m["p"])),
                                  key=lambda q: math.dist(q, body["p"]))
                    mind["sweep"] = [list(q) for q in near[:3]]
                    brain.rng.shuffle(mind["sweep"])
        sweep = mind.get("sweep")
        if sweep:
            q = sweep[0]
            if math.hypot(q[0] - p.pos[0], q[2] - p.pos[2]) > 4.0:
                self._go(brain, q, "sweep%d" % int(q[0] * 3 + q[2]))
                self.doing(brain, "searching %s" % (self._place(q) or "round the body"))
                return
            sweep.pop(0)
        clue = self._pick_clue(brain, mind, 40.0)
        if clue is not None:
            self._go(brain, clue["p"], "clue%d" % clue["id"])
            self.doing(brain, "picking up a clue")
            return
        state, where = self._roam(brain, mind, "patrol")
        self.doing(brain, ("watching %s" % where if state == "here" else "on patrol to %s" % where)
                   if where else "on patrol")

    def _in_the_way(self, p: Player, target: Player, margin: float = 2.6) -> Optional[Player]:
        """Somebody standing between ``p`` and ``target``, near enough the line
        that a shot (or a thrown knife) could find them instead."""
        a = [p.pos[0], p.pos[1] + EYE_HEIGHT, p.pos[2]]
        b = [target.pos[0], target.pos[1] + 2.8, target.pos[2]]
        ab = [b[i] - a[i] for i in range(3)]
        length = math.sqrt(sum(v * v for v in ab)) or 1e-6
        for other in self.playing():
            if other is p or other is target:
                continue
            c = [other.pos[0], other.pos[1] + 2.8, other.pos[2]]
            t = sum((c[i] - a[i]) * ab[i] for i in range(3)) / (length * length)
            if t <= 0.0 or t >= 1.0:
                continue
            closest = [a[i] + ab[i] * t for i in range(3)]
            if math.dist(closest, c) < margin:
                return other
        return None

    def _bot_fire(self, brain, target: Player) -> None:
        p = brain.p
        aim = [target.pos[0], target.pos[1] + 2.8, target.pos[2]]
        direction = self._face(brain, aim)
        # a steady hand, by skill
        wobble = (1.0 - brain.skill) * 0.06 + 0.012
        direction = normalise([direction[0] + brain.rng.gauss(0, wobble),
                               direction[1] + brain.rng.gauss(0, wobble * 0.6),
                               direction[2] + brain.rng.gauss(0, wobble)])
        if p.stowed or p.slot != 0:
            self.handle_slot(p, {"i": 0})
        origin = [p.pos[0], p.pos[1] + EYE_HEIGHT, p.pos[2]]
        self.shoot(p, direction, origin)

    # ---- the murderer
    def _bot_murderer(self, brain) -> None:
        p = brain.p
        moment = engine.now()
        mind = self._mind(p)
        stealth = self.pct("stealth")
        # hunted: shot at lately, or a known gun close by and looking this way
        shot_at = mind.get("shot_at")
        sleuth = next((o for o in self.playing() if o is not p and self._known_armed(p, o) and
                       self._sees(o, p, 40.0) and self._looking_at(o, p)), None)
        hunted = sleuth is not None or (shot_at is not None and moment - shot_at[1] < 10.0)
        victim = self.players.get(mind.get("victim", 0))
        # named in front of everybody: deny it (a murderer who says nothing
        # looks guilty)
        accused = sum(1 for o in self.playing()
                      if o.brain is not None and o is not p and self.suspicion(o, p) >= 0.6)
        if accused >= 2:
            self.callout(brain, ["not me", "it wasnt me", "why me??", "theyre lying",
                                 "i was with you the whole time"], "notme", chance=0.6, every=45.0)
        if victim is not None and (not self.in_play(victim) or moment > mind.get("victim_until", 0)):
            victim = None
            mind.pop("victim", None)
        if victim is None and moment >= mind.get("next_hunt", 0.0):
            victim = self._pick_victim(brain, hunted)
            if victim is not None:
                mind["victim"] = victim.pid
                mind["victim_until"] = moment + 25.0
                # whether this one is worth doing with somebody watching is
                # decided once, when the victim is picked -- not every think
                # (and bolder the longer the night goes on: the murderer has
                # to leave nobody standing before the clock runs out)
                late = max(0.0, min(1.0, (moment - self.live_at) / max(1.0, self.ROUND_SECONDS)))
                mind["bold"] = brain.rng.random() < \
                    brain.t("aggression", 0.5) * (1.2 - stealth) * 0.35 + late * 0.55
            mind["next_hunt"] = moment + brain.rng.uniform(3.0, 9.0) * (0.5 + stealth)
        if victim is not None:
            d = math.dist(victim.pos, p.pos)
            onlookers = self._onlookers(p, victim)
            # the party's first minutes nobody strikes in front of anybody; a
            # bold murderer goes ahead with a witness or two about after
            # that, and with the clock running out anybody does
            calm = moment < self.live_at + 15.0 + 25.0 * stealth
            desperate = self.round_ends - moment < 25.0
            if onlookers and (calm or not mind.get("bold")) and not hunted and not desperate:
                # people about: hang back, the knife away, and wait for the
                # victim to wander off on its own
                self._stow(p)
                self._tail(brain, victim, 9.0 + 5.0 * stealth, "stalk")
                self.doing(brain, "keeping close to %s" % victim.username)
                return
            if d < KNIFE_REACH - 0.6:
                self._draw(p)
                direction = self._face(brain, [victim.pos[0], victim.pos[1] + 2.6, victim.pos[2]])
                brain.waypoints = []
                if self.stab(p, direction):
                    mind.pop("victim", None)
                    mind["next_hunt"] = moment + brain.rng.uniform(4.0, 10.0) * (0.6 + stealth)
                    mind["fled_from"] = list(p.pos)
                    self._stow_later(p)
                return
            if 12.0 < d < 42.0 and moment >= p.extra.get("wd_throw_at", 0.0) and \
                    brain.rng.random() < self.pct("throw") * 0.08 * (0.4 + brain.skill) and \
                    self._sees(p, victim, 45.0) and not self._in_the_way(p, victim):
                self._draw(p)
                aim = [victim.pos[0] + victim.vel[0] * d / THROW_SPEED,
                       victim.pos[1] + 2.6 + THROW_GRAVITY * (d / THROW_SPEED) ** 2 * 0.5,
                       victim.pos[2] + victim.vel[2] * d / THROW_SPEED]
                direction = self._face(brain, aim)
                self.throw(p, direction)
                return
            # the knife comes out only for the last step, and only with
            # nobody to see it
            if d < KNIFE_REACH + 3.0 and not onlookers:
                self._draw(p)
            else:
                self._stow(p)
            self._go(brain, victim.pos, "hunt%d" % victim.pid)
            self.doing(brain, "following %s" % victim.username)
            return
        self._stow(p)
        if hunted:
            self._flee(brain, sleuth.pos if sleuth is not None else shot_at[0],
                       "from the detective" if sleuth is not None else "from the gunfire")
            return
        # blend in: pick clues up (and burn them), drift round the rooms the
        # way a guest does
        mind["style"] = "murderer"
        if moment >= mind.get("mood_until", 0.0):
            mind["mood"] = "clues" if brain.rng.random() < 0.55 else "roam"
            mind["mood_until"] = moment + brain.rng.uniform(10.0, 25.0)
        clue = self._pick_clue(brain, mind, 120.0 if mind["mood"] == "clues" else 18.0)
        if clue is not None:
            self._go(brain, clue["p"], "clue%d" % clue["id"])
            self.doing(brain, "picking up a clue")
            return
        state, where = self._roam(brain, mind)
        self.doing(brain, "mingling%s" % (" in " + where if where and state == "here" else ""))

    def _pick_victim(self, brain, hunted: bool) -> Optional[Player]:
        p = brain.p
        best, best_s = None, -1e9
        near = sorted((math.dist(other.pos, p.pos), other.pid, other) for other in self.playing()
                      if other is not p and not self.is_murderer(other))
        for rank, (d, _pid, other) in enumerate(near):
            if d > 140.0:
                break
            # only the nearest few are worth looking round for witnesses
            alone = 1.0 if rank < 6 and self._alone(other, p) else 0.0
            s = -d + alone * 60.0 * (0.5 + self.pct("stealth"))
            if self._known_armed(p, other):
                # the revolver is the one thing that can stop a murderer: take
                # it out of the game while it is not pointed this way (or when
                # it is coming for us anyway); otherwise keep clear of it
                watching = self._looking_at(other, p) and self._sees(other, p, 50.0)
                s += 40.0 if hunted else (35.0 if alone and not watching else -30.0)
            s += brain.rng.uniform(0.0, 20.0)
            if s > best_s:
                best, best_s = other, s
        return best

    def _alone(self, victim: Player, murderer: Player, reach: float = 40.0) -> bool:
        """Nobody but the murderer within sight of ``victim`` (on its floor,
        in the room with it): somebody to follow."""
        for other in self.playing():
            if other is murderer or other is victim or self.is_murderer(other):
                continue
            if abs(other.pos[1] - victim.pos[1]) < 8.0 and \
                    math.dist(other.pos, victim.pos) < reach and self._sees(other, victim, reach):
                return False
        return True

    def _onlookers(self, murderer: Player, victim: Player) -> List[Player]:
        """Who would see it done: anybody with an eye on the murderer from
        about as far as a witness could tell who it was."""
        out = []
        for other in self.playing():
            if other is murderer or other is victim or self.is_murderer(other):
                continue
            reach = min(58.0, self.sight_between(other.pos, murderer.pos))
            if math.dist(other.pos, murderer.pos) < reach and self._sees(other, murderer, reach):
                out.append(other)
        return out

    def _draw(self, p: Player) -> None:
        if p.stowed or p.slot != 0:
            self.handle_slot(p, {"i": 0})

    def _stow(self, p: Player) -> None:
        if not p.stowed:
            self.handle_slot(p, {"i": STOW_SLOT})

    def _stow_later(self, p: Player) -> None:
        p.extra.setdefault("wd_mind", {"sus": {}})["stow_at"] = engine.now() + 0.8

    def bot_context(self) -> List[str]:
        lines = ["You are playing Whodunit, a murder mystery: one guest is secretly the murderer, "
                 "one the detective; innocents pick up clues and try to survive."]
        lines.append("Case file: %d clues, hints so far: %s." % (self.case, ", ".join(self.hints) or "none"))
        if self.tw is not None:
            if self.tw.title and self.twist["on"]:
                lines.append("Right now: %s." % self.tw.title)
            lines.extend(self.tw.context())
        return lines

    def bot_me(self, brain) -> Dict[str, Any]:
        p = brain.p
        target, sure = self.prime_suspect(p)
        return {"role": self.role(p), "suspect": target.username if target and sure > 0.5 else "",
                "doing": p.extra.get("bot_doing", "")}

    def bot_spread(self, players: List[Player]) -> None:
        """The roles are dealt by the rules, not the bots."""

    def observe(self) -> Dict[str, Any]:
        out = {"roles": dict(self.roles), "case": self.case}
        own = self.tw.observe() if self.tw is not None else None
        if own:
            out["tw"] = own
        return out

    def selftest(self, result: Dict[str, Any]) -> List[Tuple[str, bool, Any]]:
        c = self.counts
        rows = [
            ("murders happen", c["murders"] >= 2, dict(c)),
            ("murderers get caught", c["caught"] >= 1, c["caught"]),
            ("clues fill the case file", c["clues"] >= 6, c["clues"]),
            ("the case file gives hints", c["hints"] >= 1, c["hints"]),
        ]
        # the twists of the places that bring their own: one place played by
        # itself has to see its twist, and what it does; a run through many
        # only checks the ones that came round often enough to have shown it
        alone = len(self.area_order) == 1
        if alone and self.tw is not None:
            rows.append(("the twist comes round", self.twists_seen.get(self.tw.kind, 0) >= 1, c["twists"]))
        for kind, times in sorted(self.twists_seen.items()):
            tw = self.tw if self.tw is not None and self.tw.kind == kind else whodunit_twists.make(self, kind)
            if tw is not None and (alone or times >= 3):
                rows.extend(tw.selftest(result))
        for area_id, area in self.areas.items():
            if area.get("dynamic") and (alone or area_id in self.cut_rooms):
                cut = sorted(self.cut_rooms.get(area_id) or ())
                rows.append(("%s's solids never cut a room off" % area["name"], not cut, ", ".join(cut)))
        return rows


WORLD_CLASS = WhodunitWorld
