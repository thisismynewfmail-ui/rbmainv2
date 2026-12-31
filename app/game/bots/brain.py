"""One bot in a live round: what it wants, where it walks, what it shoots.

**Behaviour** is a small utility system.  Every few hundred milliseconds the
bot weighs what it could be doing -- its role in the objective, a fight in
front of it, exploring, following somebody, standing about, messing around
-- by its persona and its situation, and commits to one for a while (no
dithering between two goals every frame).  Persona decides the weights, the
settings decide the floor: every bot keeps a small chance of doing
*anything*, so the most objective-minded bot on the server still wanders off
now and then, and the most chaotic one still grabs a flag it trips over.

It reacts to what happens to it.  Die too often in a short while and it
tilts -- goes after whoever keeps killing it, rushes, or gives up on the
objective and wanders.  Get killed and it may want revenge.  A person joining
gets a hello from somebody who likes saying hello.

**Movement** follows the navigation graph (flow fields for objectives, A* for
anything that moves), string-pulled into straight lines, with real jumps:
a ledge above step height is climbed with the same jump speed and gravity the
client uses, so what everybody sees is what a player could have done.

**Aim** is a person's: a reaction delay before the first shot, a turn rate,
an error that tightens the longer it tracks the same target and widens when
it or the target moves, and a trigger finger that does not always fire the
instant the weapon is ready.  Every shot goes through the server's own fire
path, so a bot cannot hit anything a player could not.

**Detail** follows attention.  A bot near a real player (or in view of one)
thinks several times a second and fights with real shots.  One on the far
side of the map thinks about once a second and settles fights with other
far-away bots by the odds of the weapons and skills involved -- the kill feed
is the same, the ray casts are not spent.
"""
from __future__ import annotations

import math
import random
import time
from collections import deque
from typing import Any, Dict, List, Optional, Tuple

from ...bots import arms
from ..gear import GEAR_KINDS
from ..instance import EYE_HEIGHT, GRAVITY, JUMP_SPEED, WALK_SPEED, now
from . import body as body_module
from . import nav as nav_module

G = GRAVITY
STEP = nav_module.STEP_UP

QUICK = {
    "hello": ["hi", "hey", "yo", "hello", "sup", "hii", "heyy", "o/", "hi {name}",
              "yo {name}", "welcome {name}", "hey {name}"],
    "kill": ["ez", "gottem", "lol", "nice", "boom", "got him", "too easy", "sit"],
    "death": ["bruh", "rip", "lag", "how", "wow", "ok", "nooo", "no way", "bro",
              "what was that", "how did that hit"],
    "revenge": ["{name} again??", "who is this {name}", "ok {name} im coming",
                "{name} stop"],
    "capture": ["lets go", "nice cap", "GG", "yesss", "ez cap", "lets gooo", "w"],
    "lost": ["they have our flag", "flag!!", "stop the carrier", "defend",
             "someone get the flag back", "carrier mid"],
    "round": ["gg", "gg wp", "ggs", "good game", "gg all", "gg everyone", "gg ez"],
    "leave": ["gtg", "bye", "cya", "brb", "gn", "bye guys"],
    "vote_yes": ["shuffle", "shuffle pls", "yes shuffle", "scramble", "vote yes", "mix it up"],
    "vote_no": ["no shuffle", "keep teams", "nah dont shuffle", "teams are fine", "vote no"],
    "build": ["nice", "big upgrade", "we're rich", "lets go", "one more"],
    "tilt": ["this is so unfair", "im done", "ok im trying now", "sweats everywhere",
             "cant win this"],
    # Last Light
    "tank": ["TANK", "tank!!", "big one incoming", "everyone shoot the tank", "oh no tank"],
    "downed": ["im down", "help", "pick me up", "down!!", "need a revive", "help me"],
    "revived": ["ty", "thanks", "thx", "ty {name}", "saved", "<3"],
    "wave": ["here they come", "get ready", "stick together", "reload now", "lets go"],
    "cleared": ["nice", "wave clear", "ez", "get ammo", "heal up", "gg wave"],
    "wipe": ["gg", "so close", "rip", "next time", "that tank tho", "gg all"],
    "pinned": ["HELP", "get it off", "its on me", "help!!", "leaper!"],
}


def styled(text: str, traits: Dict[str, float], rng: random.Random) -> str:
    """A line in a bot's own typing habits."""
    if traits.get("caps", 0) > 0.4 and rng.random() < 0.5:
        text = text.upper()
    elif traits.get("grammar", 0) > 0.55:
        text = text[:1].upper() + text[1:]
        if text[-1:].isalpha() and rng.random() < 0.6:
            text += rng.choice([".", "!"])
    elif traits.get("lower", 0) > 0.45:
        text = text.lower()
    if traits.get("emoji", 0) > 0.45 and rng.random() < 0.5:
        text += " " + rng.choice([":D", "xD", ":P", ":)", "<3", ":(" if "rip" in text else ":)"])
    return text


def feet(player) -> List[float]:
    """Where a player is standing: for one in mid-jump, the floor they left.

    Chasing someone's position while they hop would send a bot at a point in
    the air -- or, through the nav graph, at the roof they happened to be
    level with at the top of the jump."""
    brain = getattr(player, "brain", None)
    if brain is not None:
        return list(brain.ground) if brain.airborne else list(player.pos)
    if not getattr(player, "grounded", True):
        ground = getattr(player, "last_ground_pos", None)
        if ground:
            return [player.pos[0], ground[1], player.pos[2]]
    return list(player.pos)


def _angle_to(dx: float, dy: float, dz: float) -> Tuple[float, float]:
    yaw = math.atan2(dx, dz)
    pitch = math.atan2(dy, math.hypot(dx, dz))
    return yaw, pitch


def _wrap(angle: float) -> float:
    while angle > math.pi:
        angle -= 2 * math.pi
    while angle < -math.pi:
        angle += 2 * math.pi
    return angle


class Brain:
    def __init__(self, runner, player, spec: Dict[str, Any]):
        self.runner = runner
        self.p = player
        self.uid = int(spec.get("uid", 0))
        self.name = spec.get("name") or player.username
        self.tags = list(spec.get("tags") or [])
        self.traits: Dict[str, float] = {k: float(v) for k, v in
                                         (spec.get("traits") or {}).items()
                                         if isinstance(v, (int, float))}
        bias = spec.get("bias") or {}
        self.skill = float(bias.get("skill", self.traits.get("skill", 0.5)))
        self.reaction = max(0.06, float(bias.get("reaction", 450)) / 1000.0)
        self.aim_error = math.radians(max(0.2, float(bias.get("aim", 4.0))))
        self.objective = float(bias.get("objective", 0.6))
        self.rng = random.Random(self.uid * 7919 + int(time.time()))
        stats = spec.get("stats") or [0, 0, 0]
        self.base = (int(stats[0]), int(stats[1]), int(stats[2]))
        # movement
        self.waypoints: List[List[float]] = []
        self.dest: Optional[List[float]] = None
        self.dest_key = ""
        self.repath_at = 0.0
        self.airborne = False
        self.vy = 0.0
        self.speed = WALK_SPEED
        self.strafe = 0.0
        self.strafe_until = 0.0
        self.last_progress = (list(player.pos), now())
        self.ground = list(player.pos)
        self.climb: Optional[List[float]] = None
        self.failed_climbs = 0
        # counters the tests read: void rescues, ledge jumps, ones that fell short
        self.rescues = 0
        self.climbs = 0
        self.short_climbs = 0
        self.edges = 0
        # decisions
        self.goal = "objective"
        self.goal_until = 0.0
        self.goal_data: Dict[str, Any] = {}
        self.role = self._pick_role()
        self.next_think = now() + self.rng.uniform(0.0, 1.0)
        self.near = False
        # combat
        self.target: Optional[int] = None
        self.burst = 0
        self.target_since = 0.0
        self.track = 0.0
        self.next_shot = 0.0
        self.aim_yaw = player.yaw
        self.aim_pitch = 0.0
        # a changed-up hotbar waiting for a quiet moment (runner.rearm)
        self.pending_hotbar = None
        self.last_attacker: Optional[int] = None
        self.last_hit_at = 0.0
        # mood
        self.deaths: deque = deque(maxlen=12)
        self.tilt_until = 0.0
        self.revenge: Optional[int] = None
        self.afk_until = 0.0
        self.typing_until = 0.0
        self.jumpy_until = 0.0
        self.was_alive = player.alive
        self.said: deque = deque(maxlen=8)
        # where it is looking when it has nothing to aim at (turned to
        # smoothly, as a person turns the view), and the survival mind
        self.look_yaw: Optional[float] = None
        self.look_until = 0.0
        self.mind = None

    # =============================================================== basics
    def t(self, key: str, default: float = 0.5) -> float:
        return self.traits.get(key, default)

    @property
    def instance(self):
        return self.runner.instance

    def _pick_role(self) -> str:
        mode = self.runner.mode
        if getattr(self.runner, "arena", False):
            # an event world hands out its own jobs (app/game/worlds/arena.py)
            return str(self.instance.bot_role(self) or "player")
        roll = self.rng.random()
        if mode == "captures":
            # persona first, then the team: a side with five people on its
            # own flag and nobody going for theirs is not a game anyone plays
            weights = {"attack": 0.12 + self.objective * 0.6,
                       "defend": 0.1 + self.t("support", 0.2) * 0.45,
                       "roam": 0.3 + self.t("explore", 0.2) * 0.2}
            counts = self.runner.role_counts(self.p.team, self)
            size = sum(counts.values()) + 1
            if counts.get("defend", 0) >= max(1, round(size * 0.3)):
                weights["defend"] *= 0.08
            if counts.get("attack", 0) < max(1, round(size * 0.3)):
                weights["attack"] *= 2.0
            pick = roll * sum(weights.values())
            for role, weight in weights.items():
                pick -= weight
                if pick <= 0:
                    return role
            return "roam"
        if mode == "payload":
            return "cart" if roll < 0.35 + self.objective * 0.55 else "roam"
        if mode == "survival":
            return "survivor"
        return "tycoon" if roll < 0.25 + self.objective * 0.7 else "wander"

    def say(self, kind: str, name: str = "", chance: float = 1.0, delay: float = 0.0) -> None:
        cfg = self.runner.cfg
        if not cfg.get("messages_quick_reactions", True) or not cfg.get("messages_ingame_chat", True):
            return
        if not self.runner.humans:
            return
        chatty = self.t("chatty", 0.4)
        if self.rng.random() > chance * (0.3 + chatty):
            return
        options = QUICK.get(kind) or []
        if not options:
            return
        line = self.rng.choice(options)
        if "{name}" in line:
            if not name:
                line = line.replace(" {name}", "").replace("{name} ", "").replace("{name}", "")
            else:
                line = line.replace("{name}", name.lower() if self.t("lower", 0) > 0.45 else name)
        line = styled(line.strip(), self.traits, self.rng)
        if line in self.said:
            return
        self.said.append(line)
        self.runner.queue_chat(self, line, delay + self.rng.uniform(0.5, 2.2), quick=True)

    # ============================================================== events
    def on_spawn(self) -> None:
        if self.pending_hotbar is not None:
            self._swap_hotbar()
        self.ground = list(self.p.pos)
        self.waypoints = []
        self.dest = None
        # let the body settle onto whatever is under the spawn point
        self.airborne = True
        self.vy = 0.0
        self.target = None
        self.goal_until = 0.0
        if self.rng.random() < 0.1:
            self.role = self._pick_role()

    def on_death(self, killer) -> None:
        moment = now()
        self.deaths.append(moment)
        self.target = None
        recent = sum(1 for t in self.deaths if moment - t < 120)
        tilt_after = int(self.runner.cfg.get("tilt_deaths", 4) or 4)
        if killer is not None and killer is not self.p:
            self.last_attacker = killer.pid
            revenge = float(self.runner.cfg.get("revenge", 40)) / 100.0 \
                * (0.6 + self.t("aggression", 0.5))
            if self.runner.mode == "endless":
                revenge *= 0.35
            elif self.runner.mode == "survival":
                revenge = 0.0
            elif getattr(self.runner, "arena", False):
                revenge *= float(getattr(self.instance, "BOT_REVENGE", 1.0))
            if self.rng.random() < revenge:
                self.revenge = killer.pid
        if recent >= tilt_after and moment > self.tilt_until:
            self.tilt_until = moment + self.rng.uniform(40, 120)
            self.say("tilt", chance=0.2 + self.t("toxicity", 0.1) * 0.6)
        elif killer is not None and killer is not self.p:
            if self.revenge == killer.pid and self.rng.random() < 0.4:
                self.say("revenge", killer.username, 0.18 + self.t("toxicity", 0.1) * 0.5)
            else:
                self.say("death", chance=0.08 + self.t("toxicity", 0.1) * 0.5)

    def hurt_by(self, attacker) -> None:
        """Somebody shot us: we know where they are now."""
        self.last_attacker = attacker.pid
        self.last_hit_at = now()
        if self.target is None and attacker.alive:
            self.target = attacker.pid
            self.target_since = now()
            self.track = 0.0
            self.next_shot = max(self.next_shot,
                                 now() + self.reaction * self.rng.uniform(0.9, 1.5))

    def on_kill(self, victim) -> None:
        if victim is not None and victim.pid == self.revenge:
            self.revenge = None
        self.say("kill", chance=0.04 + self.t("toxicity", 0.1) * 0.6)

    # ============================================================ movement
    def step(self, dt: float) -> None:
        p = self.p
        moment = now()
        p.last_message = moment
        p.last_input = moment
        if not p.alive:
            if self.was_alive:
                self.was_alive = False
            p.anim = "idle"
            return
        if not self.was_alive:
            self.was_alive = True
            self.on_spawn()
        # a world can have the body in hand itself (a zipline, a geyser:
        # app/game/worlds/relay_rides.py); it is not walked anywhere meanwhile
        carried = getattr(self.instance, "bot_carried", None)
        if carried is not None and carried(self):
            return
        vx = vz = 0.0
        moving = False
        still = moment < self.afk_until or moment < self.typing_until
        if p.extra.get("pinned_by"):
            # held down: nothing moves but the struggle (runner._survival)
            self.waypoints = []
            p.anim = "idle"
            return
        crawl = 0.27 if p.extra.get("downed") else 1.0
        # slowed, rooted, frozen, a toad (app/game/gear.py): the body obeys
        gear = self.instance.gear
        crawl *= gear.move_scale(p)
        can_jump = gear.can_jump(p)
        if getattr(self.runner, "arena", False):
            # and so does whatever an event world says (a heavy chest, a
            # frozen statue, paint underfoot)
            crawl *= self.instance.move_scale(p)
            can_jump = can_jump and self.instance.can_jump(p)
            if self.instance.held_still(p):
                # frozen, disguised, waiting at a start gate: the body stays
                # put (gravity still applies) and nothing is planned
                still = True
                self.waypoints = []
        if not still and self.waypoints:
            target = self.waypoints[0]
            dx, dz = target[0] - p.pos[0], target[2] - p.pos[2]
            dist = math.hypot(dx, dz)
            if dist < 0.6:
                self.waypoints.pop(0)
                self.climb = None
                self.failed_climbs = 0
            else:
                ux, uz = dx / dist, dz / dist
                rise = target[1] - p.pos[1]
                if not self.airborne and rise > STEP + 0.1 and dist < 7.0 and can_jump:
                    # a ledge: jump for it, the way a player would; the body
                    # meets the ledge's side until it has risen above it
                    self.airborne = True
                    self.vy = JUMP_SPEED
                    self.climb = target
                    self.climbs += 1
                speed = min(self.speed * crawl, dist / max(dt, 1e-3))
                vx, vz = ux * speed, uz * speed
                moving = True
        # strafing in a fight, never off an edge
        if self.target is not None and moment < self.strafe_until and not still:
            side = self.strafe * self.speed * 0.55 * crawl
            sx, sz = math.cos(self.aim_yaw) * side, -math.sin(self.aim_yaw) * side
            if self._walkable(p.pos[0] + sx * dt, p.pos[1], p.pos[2] + sz * dt):
                vx += sx
                vz += sz
                moving = True
        if getattr(self.runner, "arena", False):
            # a gale or a flood's current carries the body the way a knock
            # carries a person's
            push = self.instance.bot_push(p)
            if push:
                vx += push[0]
                vz += push[1]
                moving = True
        if not moving and not self.airborne and moment < self.jumpy_until \
                and can_jump and self.rng.random() < dt * 1.6:
            self.airborne = True
            self.vy = JUMP_SPEED
        # the body: gravity, walls, ledges, floors and ceilings
        if moving or self.airborne or self.vy:
            pull = self.instance.bot_gravity(p) if getattr(self.runner, "arena", False) else 1.0
            self.vy -= G * pull * dt
            vel = [vx, self.vy, vz]
            boxes = body_module.nearby(self.instance, p.pos, vel, dt)
            if moving and not self.airborne:
                vel[0], vel[2] = self._edge_guard(boxes, vel[0], vel[2], dt)
            result = body_module.move(boxes, p.pos, vel, dt)
            vx, vz = vel[0], vel[2]
            if result.grounded and vel[1] <= 0:
                if self.airborne and self.climb is not None:
                    self._after_climb()
                self.airborne = False
                self.vy = 0.0
                self.ground = list(p.pos)
            else:
                self.airborne = True
                self.vy = vel[1]
        p.vel = [vx, self.vy if self.airborne else 0.0, vz]
        p.grounded = not self.airborne
        # where it is looking
        horizontal_now = math.hypot(vx, vz)
        scanning = self.look_yaw is not None and (not moving or horizontal_now < 12.0)
        if self.target is not None:
            p.yaw, p.pitch = self.aim_yaw, self.aim_pitch
        elif scanning and not still:
            # looking round: a person turns the view, it does not snap
            turn = _wrap(self.look_yaw - p.yaw)
            rate = dt * (2.0 + self.skill * 1.6)
            p.yaw = _wrap(p.yaw + max(-rate, min(rate, turn)))
            p.pitch *= max(0.0, 1.0 - dt * 3.0)
            self.aim_yaw, self.aim_pitch = p.yaw, p.pitch
        elif moving and (vx or vz):
            want = math.atan2(vx, vz)
            p.yaw = p.yaw + _wrap(want - p.yaw) * min(1.0, dt * 8.0)
            p.pitch *= max(0.0, 1.0 - dt * 4.0)
            self.aim_yaw, self.aim_pitch = p.yaw, p.pitch
        elif still and self.rng.random() < dt * 0.4:
            p.yaw = _wrap(p.yaw + self.rng.uniform(-1.2, 1.2))
            self.aim_yaw = p.yaw
        horizontal = math.hypot(vx, vz)
        if self.airborne:
            p.anim = "jump" if self.vy > 1 else "fall"
        elif horizontal > self.speed * 0.65:
            p.anim = "run"
        elif horizontal > 1.5:
            p.anim = "walk"
        else:
            p.anim = "idle"
        # a world that sends fallers back to a checkpoint itself (an obby)
        # catches them on the way down; the rest only ever lose a bot that
        # left the paths
        caught = getattr(self.runner, "arena", False) and \
            getattr(self.instance, "CATCHES_FALLS", False)
        if self.airborne and ((not caught and p.pos[1] < self.ground[1] - nav_module.DROP_MAX - 6)
                              or p.pos[1] < self.runner.kill_y + 4):
            # fell somewhere no path goes: back to solid ground, the way the
            # server snaps back a player it thinks has left the map
            p.pos = list(self.ground)
            self.airborne = False
            self.vy = 0.0
            self.waypoints = []
            self.repath_at = 0.0
            self.rescues += 1

    def _edge_guard(self, boxes, vx: float, vz: float, dt: float) -> Tuple[float, float]:
        """Do not walk off an edge the path does not mean to drop from.

        Paths are string-pulled and wobbled a little, the way people walk, so
        now and then a line brushes the rim of a shaft; a person steps round
        it, and so does a bot: along the edge if it can, otherwise it stops
        and plans again.
        """
        p = self.p
        if self.waypoints and self.waypoints[0][1] < p.pos[1] - STEP - 0.2:
            return vx, vz                    # this path drops down here
        x, y, z = p.pos
        if body_module.supported(boxes, x + vx * dt, y, z + vz * dt):
            return vx, vz
        if vx and body_module.supported(boxes, x + vx * dt, y, z):
            return vx, 0.0
        if vz and body_module.supported(boxes, x, y, z + vz * dt):
            return 0.0, vz
        self.edges += 1
        self.dest_key = ""
        self.repath_at = 0.0
        return 0.0, 0.0

    def _after_climb(self) -> None:
        """Landed after jumping for a ledge: did it work?"""
        target, self.climb = self.climb, None
        if target[1] - self.p.pos[1] <= STEP + 0.1:
            self.failed_climbs = 0
            return
        if not self.waypoints or self.waypoints[0] != target:
            return          # it changed its mind mid-air: not a failed climb
        self.short_climbs += 1
        self.failed_climbs += 1
        if self.failed_climbs >= 2:
            # twice short of it: give up on that way round, as a person would,
            # rather than hopping at the same wall all round
            self.failed_climbs = 0
            self.waypoints = []
            self.dest_key = ""
            self.repath_at = 0.0
            self.goal_until = 0.0

    def _walkable(self, x: float, y: float, z: float) -> bool:
        grid = self.runner.nav
        if grid is None or not grid.ready:
            return False
        ix, iz = grid.column(x, z)
        ids = grid.cols.get(ix * grid.nz + iz)
        return bool(ids) and any(abs(grid.py[n] - y) <= STEP for n in ids)

    def go(self, point: List[float], key: str = "", field: str = "",
           precise: bool = False) -> None:
        """Head for ``point``: a flow field if one is named, else A*."""
        moment = now()
        if key and key == self.dest_key and self.waypoints and moment < self.repath_at:
            return
        grid = self.runner.nav
        self.dest = list(point)
        self.dest_key = key
        self.repath_at = moment + (6.0 if field else 2.5)
        p = self.p
        if grid is None or not grid.ready:
            self._beeline(point, moment)
            return
        feet_now = self.ground if self.airborne else p.pos
        start = grid.nearest(feet_now, 2, standing=True)
        if start < 0:
            self._beeline(point, moment)
            return
        nodes: Optional[List[int]] = None
        if field:
            dist = grid.field(field, point)
            if dist is not None and dist[start] < 1e29:
                nodes = grid.follow(start, dist, 120)
        if nodes is None:
            goal = grid.nearest(point, 3)
            if goal < 0:
                self._beeline(point, moment)
                return
            budget = self.runner.path_budget()
            nodes = grid.astar(start, goal, budget) or []
        los = None
        inst = self.instance
        # a shortcut must be open, not just floored on both sides: the camps'
        # tents, and the event worlds' rooms, have walls thinner than the grid
        if self.runner.mode == "survival" or getattr(inst, "engine", "") == "arena":
            los = lambda a, b: inst.line_of_sight([a[0], a[1] + 1.2, a[2]],  # noqa: E731
                                                  [b[0], b[1] + 1.2, b[2]])
        points = grid.smooth(p.pos, nodes, 12, los=los)
        if not points:
            # no route found this time (a cheap search ran out of budget):
            # walk straight at it only if it is on this level, otherwise
            # wait and try a full search on the next think
            self._beeline(point, moment)
            return
        if precise:
            points.append(list(point))
        # a little of the player in the line: nobody walks the exact centre
        wobble = 1.2 * (1.0 - self.skill * 0.5)
        for pt in points[:-1]:
            pt[0] += self.rng.uniform(-wobble, wobble)
            pt[2] += self.rng.uniform(-wobble, wobble)
        self.waypoints = points

    def _beeline(self, point: List[float], moment: float) -> None:
        """Straight at ``point`` if it is on this level; never at a floor above
        or below, which is how a bot ends up hopping at a wall."""
        # mid-hop, "this level" is the floor it jumped from
        level = self.ground[1] if self.airborne else self.p.pos[1]
        if abs(point[1] - level) <= STEP:
            self.waypoints = [[point[0], level, point[2]]]
            return
        self.waypoints = []
        self.dest_key = ""
        self.repath_at = moment + 0.3

    def near_point(self, point: List[float], radius: float) -> bool:
        return math.dist(self.p.pos, point) <= radius

    # ============================================================= thinking
    def think(self, moment: float, near: bool) -> None:
        p = self.p
        if not p.alive:
            return
        self.near = near
        if self.pending_hotbar is not None and self.target is None:
            self._swap_hotbar()
        cfg = self.runner.cfg
        interval = 1.0 / max(0.1, float(cfg.get("think_hz" if near else "far_think_hz", 4)))
        self.next_think = moment + interval * self.rng.uniform(0.8, 1.2)
        self._stuck_check(moment)
        self._perceive(moment, near)
        if moment >= self.goal_until or self._goal_invalid():
            self._choose_goal(moment, interval)
        self._pursue(moment)
        if self.target is not None:
            self._fight(moment, near, interval)
        else:
            self._housekeeping()

    def _stuck_check(self, moment: float) -> None:
        pos, at = self.last_progress
        if moment - at < 2.5:
            return
        moved = math.dist(pos, self.p.pos)
        self.last_progress = (list(self.p.pos), moment)
        if self.waypoints and moved < 1.0 and moment >= self.afk_until and \
                moment >= self.typing_until:
            # unstick: hop, and plan again from scratch
            if not self.airborne:
                self.airborne = True
                self.vy = JUMP_SPEED
            self.repath_at = 0.0
            self.dest_key = ""
            if self.rng.random() < 0.5:
                self.waypoints = []

    # -------------------------------------------------------- perception
    def _enemies(self):
        inst = self.instance
        hostiles = getattr(inst, "hostiles_for", None)
        if hostiles is not None:
            # a world with enemies of its own (the infected): those, not people
            yield from hostiles(self.p)
            return
        mine = self.p.team
        for other in inst.players.values():
            if other is self.p or not other.alive:
                continue
            if other.team == mine and not inst.friendly_fire:
                continue
            yield other

    def _perceive(self, moment: float, near: bool) -> None:
        inst = self.instance
        p = self.p
        if self.runner.mode == "survival":
            self._perceive_horde(moment, near)
            return
        if self.target is not None:
            tgt = inst.entity(self.target)
            if tgt is None or not tgt.alive or math.dist(tgt.pos, p.pos) > 260:
                self.target = None
            elif near and not self._sees(tgt):
                if moment - self.target_since > 1.5:
                    self.target = None
        if self.target is not None:
            return
        if self.runner.mode == "endless":
            # a tycoon is not a battlefield: people build, and only start
            # shooting when they are in that mood or somebody started it
            provoked = (self.last_attacker is not None and moment - self.last_hit_at < 6) \
                or self.revenge is not None
            if self.goal != "fight" and not provoked:
                return
        best, best_d = None, 1e9
        checks = 2 if near else 0
        aggression = self.t("aggression", 0.5)
        reach = 70 + aggression * 80
        if self.runner.mode == "endless":
            reach = min(45.0, reach * (0.25 + self.t("aggression", 0.5) * 0.3))
        for other in self._enemies():
            d = math.dist(other.pos, p.pos)
            if d > reach and other.pid != self.revenge:
                continue
            # a view cone, unless they are close or just shot us
            dx, dz = other.pos[0] - p.pos[0], other.pos[2] - p.pos[2]
            off = abs(_wrap(math.atan2(dx, dz) - p.yaw))
            aware = off < 1.35 + self.skill * 0.35 or d < 18 or \
                other.pid == self.last_attacker and moment - self.last_hit_at < 3
            if not aware:
                continue
            if d < best_d:
                best, best_d = other, d
        if best is None:
            return
        if near and checks:
            if not self._sees(best):
                return
        self.target = best.pid
        self.target_since = moment
        self.track = 0.0
        # a person needs a moment to react to somebody appearing
        self.next_shot = max(self.next_shot, moment + self.reaction * self.rng.uniform(0.8, 1.35))

    def _perceive_horde(self, moment: float, near: bool) -> None:
        """Survival: all-round awareness, and the worst threat first.

        Whatever is on a teammate comes before anything else, then whatever
        is about to blow up or knock somebody over, then whatever is
        closest; a target far off is dropped the moment something closes in.
        """
        inst = self.instance
        p = self.p
        current = inst.entity(self.target) if self.target is not None else None
        if current is not None and (not current.alive or getattr(current, "hidden", False)
                                    or math.dist(current.pos, p.pos) > 220):
            current = None
        best, best_score = None, 1e9
        for other in self._enemies():
            d = math.dist(other.pos, p.pos)
            if d > 150:
                continue
            kind = getattr(other, "kind", "")
            score = d
            if getattr(other, "state", "") == "pin":
                score -= 120
            elif kind in ("bomber", "brute", "leaper", "ronin"):
                score -= 25
            elif kind == "tank":
                score -= 15 if d < 60 else 0
            elif kind in ("screamer", "captain", "spitter"):
                score -= 12
            if score < best_score:
                best, best_score = other, score
        if best is None:
            self.target = None
            return
        if current is not None and current is not best:
            keep = math.dist(current.pos, p.pos)
            if keep < 30 and best_score > keep - 20:
                return
        if best is current:
            return
        if near and not self._sees(best):
            if current is None or not self._sees(current):
                self.target = None
            return
        self.target = best.pid
        self.target_since = moment
        self.track = 0.0
        self.next_shot = max(self.next_shot,
                             moment + self.reaction * self.rng.uniform(0.6, 1.1))

    def _sees(self, other) -> bool:
        p = self.p
        eye = [p.pos[0], p.pos[1] + EYE_HEIGHT, p.pos[2]]
        chest = [other.pos[0], other.pos[1] + 3.2, other.pos[2]]
        try:
            return self.instance.line_of_sight(eye, chest)
        except Exception:
            return False

    # -------------------------------------------------------------- goals
    def _goal_invalid(self) -> bool:
        if self.goal == "revenge":
            tgt = self.instance.players.get(self.revenge or 0)
            return tgt is None or not tgt.alive
        if self.goal == "follow":
            tgt = self.instance.players.get(self.goal_data.get("pid", 0))
            return tgt is None or not tgt.alive
        return False

    def _choose_goal(self, moment: float, interval: float) -> None:
        if self.runner.mode == "survival":
            # squads, tangents, AFK moments and the rest are the survival
            # mind's (bots/survival.py), weighed by the same persona
            self.goal = "objective"
            self.goal_data = {}
            self.goal_until = moment + self.rng.uniform(20, 40)
            return
        cfg = self.runner.cfg
        floor = float(cfg.get("anything_floor", 3)) / 100.0
        tangent = float(cfg.get("tangent_per_minute", 9)) / 100.0
        afk_rate = float(cfg.get("afk_per_minute", 3)) / 100.0
        tilted = moment < self.tilt_until
        weights = {
            "objective": max(floor, self.objective * (0.35 if tilted else 1.0)),
            "fight": max(floor, self.t("aggression", 0.5) * 0.45 + (0.4 if tilted else 0.0)),
            "explore": max(floor, tangent * (0.5 + self.t("explore", 0.2) * 2.5)),
            "afk": max(floor * 0.5, afk_rate * (0.5 + self.t("afk", 0.08) * 6)),
            "jumpy": max(floor * 0.5, tangent * self.t("jumpy", 0.2) * 1.5
                         + self.t("chaos", 0.08) * 0.2),
            "follow": max(floor * 0.5, tangent * (0.2 + self.t("social", 0.5)) * 0.8
                          if self.runner.humans else floor * 0.2),
            "revenge": 0.0,
        }
        if self.revenge is not None:
            weights["revenge"] = 0.6 + (1.0 if tilted else 0.0)
        if self.runner.mode == "endless":
            weights["fight"] *= 0.12
            weights["revenge"] *= 0.3
        if getattr(self.runner, "arena", False):
            # an event world weighs the same moods its own way: nobody goes
            # AFK on a dodgeball court, everybody explores a museum
            weights = self.instance.bot_goal_weights(self, dict(weights)) or weights
            if self.runner.humans == [] and "follow" in weights:
                weights["follow"] = 0.0
        goal = self.rng.choices(list(weights), list(weights.values()))[0]
        self.goal = goal
        self.goal_data = {}
        span = {"objective": (12, 40), "fight": (8, 20), "explore": (15, 45),
                "afk": (5, 35), "jumpy": (4, 12), "follow": (15, 50),
                "revenge": (20, 45)}[goal]
        self.goal_until = moment + self.rng.uniform(*span)
        self.speed = WALK_SPEED
        if goal == "afk":
            self.afk_until = self.goal_until
            self.waypoints = []
        elif goal == "jumpy":
            self.jumpy_until = self.goal_until
        elif goal == "follow" and self.runner.humans:
            self.goal_data["pid"] = self.rng.choice(self.runner.humans).pid
        elif goal == "explore":
            grid = self.runner.nav
            node = grid.random_node(self.rng, self.p.pos, 140) if grid and grid.ready else -1
            self.goal_data["point"] = grid.point(node) if node >= 0 else None

    def _pursue(self, moment: float) -> None:
        if self.runner.mode == "survival":
            self.runner.objective(self)
            return
        if self.runner.urgent(self):
            # carrying the flag: every other plan waits
            self.afk_until = 0.0
            self.typing_until = min(self.typing_until, moment)
            self.runner.objective(self)
            return
        goal = self.goal
        if goal == "afk" or moment < self.afk_until:
            return
        if goal == "objective":
            self.runner.objective(self)
        elif goal == "fight":
            tgt = self.instance.entity(self.target or 0)
            if tgt is None:
                # go where the fighting is: the objective, or a nearby enemy
                enemy = self._closest_enemy()
                if enemy is not None:
                    self.go(feet(enemy), "enemy%d" % enemy.pid)
                else:
                    self.runner.objective(self)
            elif self._prefers_close():
                self.go(feet(tgt), "enemy%d" % tgt.pid)
        elif goal == "explore":
            point = self.goal_data.get("point")
            if point:
                self.go(point, "explore")
                if self.near_point(point, 6):
                    self.goal_until = 0
            else:
                self.runner.objective(self)
        elif goal == "follow":
            tgt = self.instance.players.get(self.goal_data.get("pid", 0))
            if tgt is not None and math.dist(tgt.pos, self.p.pos) > 12:
                self.go(feet(tgt), "follow%d" % tgt.pid)
            else:
                self.waypoints = []
        elif goal == "revenge":
            tgt = self.instance.players.get(self.revenge or 0)
            if tgt is not None:
                self.go(feet(tgt), "revenge%d" % tgt.pid)
        elif goal == "jumpy":
            if self.rng.random() < 0.3:
                grid = self.runner.nav
                node = grid.random_node(self.rng, self.p.pos, 12) if grid and grid.ready else -1
                if node >= 0:
                    self.go(grid.point(node), "hop")

    def _closest_enemy(self):
        best, best_d = None, 1e9
        for other in self._enemies():
            d = math.dist(other.pos, self.p.pos)
            if d < best_d:
                best, best_d = other, d
        return best if best_d < 220 else None

    def _swap_hotbar(self) -> None:
        """Put the changed-up hotbar on (the Bots Zone's "Hotbar changes";
        the items are ones the bot owns -- the director laid it out from its
        inventory).  Everyone in the round is told, so they see the new
        weapons; while a world's own kit is in its hands (an arena round's
        dodgeball, say) only its own hotbar behind the kit changes."""
        hotbar, self.pending_hotbar = self.pending_hotbar, None
        p, inst = self.p, self.instance
        avatar = dict(p.avatar)
        avatar["hotbar"] = hotbar
        p.avatar = avatar
        kit = p.extra.get("admin_kit") is not None or p.extra.get("loadout") is not None
        inst.broadcast({"t": "hotbar", "id": p.pid, "hotbar": hotbar, "kit": kit},
                       exclude=p.pid)
        if kit:
            return
        p.reset_ammo()
        first = next((i for i in range(len(hotbar)) if hotbar[i]), 0)
        p.stowed = True          # so drawing slot ``first`` always tells everyone
        inst.handle_slot(p, {"i": first})

    # -------------------------------------------------------------- combat
    def _weapons(self) -> List[Tuple[int, Dict[str, Any]]]:
        out = []
        for slot in range(5):
            item = self.p.weapon(slot)
            if not item:
                continue
            out.append((slot, self.p.weapon_stats(slot), item.get("item_id", "")))
        return out

    def _prefers_close(self) -> bool:
        stats = self.p.weapon_stats()
        return stats.get("kind") == "melee" or int(stats.get("pellets", 1) or 1) > 1 \
            or float(stats.get("range", 200)) < 80

    def _choose_weapon(self, distance: float) -> None:
        """The weapon for this distance: the one that suits the range, by how
        much this bot likes that kind of weapon -- and, like anybody, a
        weapon it bought (a rifle, an event blaster) over the free one that
        does the same job.  The free pistol and shotgun are what it falls
        back on, not what it reaches for."""
        best_slot, best_score = self.p.slot, -1.0
        for slot, stats, item_id in self._weapons():
            kind = stats.get("kind")
            reach = float(stats.get("range", 200))
            if kind == "support" or stats.get("held_item") or \
                    (kind in GEAR_KINDS and kind not in ("beam", "cone")):
                continue           # held items and abilities: see _use_gear
            if distance > reach * 0.9:
                continue
            if kind == "melee":
                fit = 1.0 if distance < reach else 0.0
                if self.runner.mode == "survival":
                    # against a horde a stick is the last resort, not the
                    # first: the guns stay out while they have anything in
                    fit *= 0.15
            elif int(stats.get("pellets", 1) or 1) > 1:
                fit = max(0.0, 1.0 - distance / 40.0)
            elif kind == "projectile":
                fit = 0.7 if 18 < distance < 90 else 0.15
            elif kind == "cone":
                fit = 0.85 if distance < reach * 0.85 else 0.0
            elif kind == "beam":
                fit = 0.75 if distance < reach * 0.8 else 0.1
            elif reach >= 600:
                fit = 0.9 if distance > 60 else 0.2
            else:
                fit = 0.65
            ammo = self.p.ammo[slot] + self.p.reserve[slot]
            if kind not in ("melee", "beam") and ammo <= 0:
                continue
            if arms.free(item_id):
                key = {"use_shotgun": "wp_shotgun", "use_stick": "wp_melee"}.get(item_id, "")
            else:
                key = arms.preference(item_id)
            liking = (0.6 + self.t(key, 0.3)) if key else 0.9
            score = fit * liking * (1.0 if arms.free(item_id) else 1.35)
            if score > best_score:
                best_slot, best_score = slot, score
        if best_slot != self.p.slot or self.p.stowed:
            self.instance.handle_slot(self.p, {"i": best_slot})

    def _fight(self, moment: float, near: bool, interval: float) -> None:
        inst = self.instance
        tgt = inst.entity(self.target or 0)
        if tgt is None or not tgt.alive:
            self.target = None
            return
        p = self.p
        distance = math.dist(tgt.pos, p.pos)
        self._choose_weapon(distance)
        stats = p.weapon_stats()
        kind = stats.get("kind", "hitscan")
        # keep moving in a fight: strafe, close in or back off by weapon
        if moment >= self.strafe_until:
            self.strafe = self.rng.choice((-1.0, 1.0)) if self.rng.random() < 0.3 + self.skill * 0.6 else 0.0
            self.strafe_until = moment + self.rng.uniform(0.4, 1.4)
        chase = self._prefers_close() and distance > float(stats.get("range", 10)) * 0.6 \
            and not self.runner.urgent(self) and self.runner.mode != "survival"
        if chase and self.goal == "objective" and self.role in ("attack", "cart"):
            # on the way somewhere: shoot on the move, only turn for someone
            # right on top of us (or the one running off with our flag)
            chase = distance < 22 or self.runner.carries_our_flag(self, tgt)
        if chase:
            self.go(feet(tgt), "enemy%d" % tgt.pid)
        if near and self._use_gear(moment, tgt, distance):
            return
        if near:
            self._aim_and_fire(moment, tgt, distance, stats, kind, interval)
        else:
            self._abstract_fire(moment, tgt, distance, stats, interval)

    def _use_gear(self, moment: float, tgt, distance: float) -> bool:
        """Now and then, the held items and abilities a person would use in
        a fight: eat when hurt, summon or plant a turret when it starts,
        call a strike on somebody standing still.  True when it used one
        (the weapon comes back out on the next think)."""
        p = self.p
        if moment < getattr(self, "gear_at", 0.0):
            return False
        self.gear_at = moment + self.rng.uniform(1.5, 4.0)
        gear = self.instance.gear
        if not gear.can_fire(p) or gear.has(p, "silence"):
            return False
        for slot, stats, item_id in self._weapons():
            kind = stats.get("kind")
            if kind not in ("consume", "ability", "deploy", "summon", "strike"):
                continue
            if gear.cooldown_left(p, item_id) > 0:
                continue
            want = False
            if kind == "consume":
                want = p.health < 55
            elif kind == "summon":
                want = distance < 60 and self.rng.random() < 0.5 + self.skill * 0.3
            elif kind == "deploy":
                want = distance < 30 and self.rng.random() < 0.4
            elif kind == "strike":
                want = distance < float(stats.get("range", 120)) * 0.8 and \
                    math.hypot(tgt.vel[0], tgt.vel[2]) < 8.0
            elif kind == "ability":
                ability = stats.get("ability") or {}
                want = ("rally" in ability or "shield" in ability or "cloak" in ability
                        or "radar" in ability) and self.rng.random() < 0.35
            if not want:
                continue
            if p.slot != slot or p.stowed:
                self.instance.handle_slot(p, {"i": slot})
            p.next_fire = 0.0
            eye = [p.pos[0], p.pos[1] + EYE_HEIGHT, p.pos[2]]
            aim = [tgt.pos[0], tgt.pos[1] + 1.0, tgt.pos[2]]
            yaw, pitch = _angle_to(aim[0] - eye[0], aim[1] - eye[1], aim[2] - eye[2])
            cos_p = math.cos(pitch)
            self.instance.handle_fire(p, {"d": [math.sin(yaw) * cos_p, math.sin(pitch),
                                                math.cos(yaw) * cos_p]})
            return True
        return False

    def _aim_and_fire(self, moment, tgt, distance, stats, kind, interval) -> None:
        p = self.p
        eye = [p.pos[0], p.pos[1] + EYE_HEIGHT, p.pos[2]]
        # lead a moving target a little, badly
        lead = 0.0 if kind != "projectile" else distance / float(stats.get("speed", 70) or 70)
        # a world whose bodies are not all people-shaped (a hider disguised
        # as a teapot) says where on them to aim
        hook = getattr(self.instance, "aim_heights", None)
        body_y, head_y = (hook(tgt) if hook is not None else None) or \
            getattr(tgt, "aim_heights", (3.0, 4.6))
        head = self.rng.random() < 0.12 + self.skill * 0.18
        if getattr(tgt, "kind", "") == "bomber":
            head = self.rng.random() < 0.35 + self.skill * 0.4   # defuse it
        chest = [tgt.pos[0] + tgt.vel[0] * lead * 0.7,
                 tgt.pos[1] + (head_y if head else body_y),
                 tgt.pos[2] + tgt.vel[2] * lead * 0.7]
        if kind == "projectile" and self.rng.random() < 0.5:
            chest[1] = tgt.pos[1] + 0.6            # rockets at the feet
        want_yaw, want_pitch = _angle_to(chest[0] - eye[0], chest[1] - eye[1], chest[2] - eye[2])
        turn = math.radians(260 + self.skill * 520) * interval
        dyaw = _wrap(want_yaw - self.aim_yaw)
        self.aim_yaw = _wrap(self.aim_yaw + max(-turn, min(turn, dyaw)))
        self.aim_pitch += max(-turn, min(turn, want_pitch - self.aim_pitch))
        self.track += interval
        if moment < self.next_shot:
            return
        if abs(_wrap(want_yaw - self.aim_yaw)) > 0.35:
            return
        reach = float(stats.get("range", 200))
        if distance > reach:
            return
        ammo = p.ammo[p.slot]
        if kind not in ("melee", "beam") and ammo <= 0:
            self.instance.handle_reload(p)
            return
        # the error shrinks while tracking and grows with how fast the target
        # crosses the view: somebody strafing at arm's length is hard to hit
        # for anyone, somebody walking straight at you from afar is not
        err = self.aim_error * (0.6 + 0.8 * math.exp(-self.track / 1.2))
        dx, dz = tgt.pos[0] - p.pos[0], tgt.pos[2] - p.pos[2]
        flat = math.hypot(dx, dz) or 1.0
        across = abs(tgt.vel[0] * dz - tgt.vel[2] * dx) / flat
        lag = 0.07 + (1.0 - self.skill) * 0.16
        err += across / max(6.0, distance) * lag
        if self.airborne:
            err *= 1.8
        yaw = self.aim_yaw + self.rng.gauss(0, err)
        pitch = self.aim_pitch + self.rng.gauss(0, err * 0.7)
        cos_p = math.cos(pitch)
        direction = [math.sin(yaw) * cos_p, math.sin(pitch), math.cos(yaw) * cos_p]
        self.instance.handle_fire(p, {"d": direction})
        rpm = float(stats.get("rpm", 240) or 240)
        cadence = 60.0 / rpm
        if not stats.get("auto"):
            cadence *= 1.0 + (1.0 - self.skill) * self.rng.uniform(0.2, 1.1)
        elif distance > 35:
            # people fire bursts at range, not the whole magazine in one go
            self.burst += 1
            if self.burst >= 3 + int(self.skill * 4):
                self.burst = 0
                cadence += self.rng.uniform(0.25, 0.7)
        self.next_shot = moment + cadence
        if not self.airborne and self.rng.random() < 0.06 + self.t("jumpy", 0.2) * 0.12:
            # a hop while shooting -- from the ground only, nobody jumps off air
            self.airborne = True
            self.vy = JUMP_SPEED

    def _abstract_fire(self, moment, tgt, distance, stats, interval) -> None:
        """A fight nobody real can see, settled by the odds."""
        npc = bool(getattr(tgt, "npc", False))
        if not npc and (tgt.brain is None or tgt.brain.near):
            return      # a person, or a bot somebody is watching: no dice
        reach = float(stats.get("range", 200))
        if distance > min(reach, 120):
            return
        if moment < self.next_shot:
            return
        kind = stats.get("kind", "hitscan")
        dps = float(stats.get("damage", 20)) * int(stats.get("pellets", 1) or 1) \
            * float(stats.get("rpm", 240) or 240) / 60.0
        if kind == "melee" and distance > reach:
            return
        falloff = max(0.25, 1.0 - distance / (reach * 1.3))
        accuracy = (0.12 + self.skill * 0.42) * falloff
        damage = dps * interval * accuracy * self.rng.uniform(0.4, 1.4)
        slot = self.p.slot
        if kind == "beam":
            pass
        elif kind not in ("melee",) and self.p.ammo[slot] > 0:
            shots = max(1, int(float(stats.get("rpm", 240)) / 60.0 * interval))
            self.p.ammo[slot] = max(0, self.p.ammo[slot] - shots)
        elif kind not in ("melee",):
            self.instance.handle_reload(self.p)
            return
        if damage > 0.5:
            name = (self.p.weapon() or {}).get("name", "Unknown")
            self.instance.apply_damage(tgt, self.p, damage, name, False)
            if not npc:
                tgt.brain.last_attacker = self.p.pid
                tgt.brain.last_hit_at = moment
                if tgt.brain.target is None:
                    tgt.brain.target = self.p.pid
        self.next_shot = moment + 0.35

    def _housekeeping(self) -> None:
        p = self.p
        stats = p.weapon_stats()
        mag = int(stats.get("mag", 0) or 0)
        if mag and p.ammo[p.slot] < mag * 0.4 and p.reserve[p.slot] > 0 \
                and p.reload_until <= now():
            self.instance.handle_reload(p)

    # ============================================================ reporting
    def stats_delta(self) -> Tuple[int, int, int]:
        p = self.p
        return (max(0, p.kills - self.base[0]), max(0, p.deaths - self.base[1]),
                max(0, p.score - self.base[2]))
