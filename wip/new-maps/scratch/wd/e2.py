edits = [
# ---- somebody comes in, somebody goes
('''    def on_player_ready(self, player: Player) -> None:
        super().on_player_ready(player)
        if self.is_murderer(player):
            return
''',
'''    def on_player_ready(self, player: Player) -> None:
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
'''),
('''    def welcome_lines(self, player: Player) -> List[str]:
        lines = super().welcome_lines(player)
        lines.append("Somebody here is a murderer. Your role is dealt in secret each round.")
''',
'''    def on_player_leave(self, player: Player) -> None:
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
'''),
# ---- how fast, how still, and being put somewhere else
('''    def move_scale(self, player: Player) -> float:
        if self.twist["on"]:
            own = self._twist_hook("move", player)
            if own is not None:
                return float(own)
        return 1.0
''',
'''    def move_scale(self, player: Player) -> float:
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
'''),
('''    def teleport(self, player: Player, pos: Sequence[float], yaw: Optional[float] = None) -> None:
        """Put ``player`` somewhere else at once (a fox fire's doing, the
        coppers' wagon)."""
        player.pos = [float(pos[0]), float(pos[1]), float(pos[2])]
        player.vel = [0.0, 0.0, 0.0]
        if yaw is not None:
            player.yaw = float(yaw)
        player.extra["launch_until"] = engine.now() + 1.5
        if player.brain is not None:
            brain = player.brain
            brain.waypoints = []
            brain.airborne = False
            brain.vy = 0.0
            brain.ground = list(player.pos)
            mind = self._mind(player)
            for key in ("spot", "via", "flee_to", "clue", "view", "view_at", "sweep"):
                mind.pop(key, None)
        else:
            self.correct(player)
''',
'''    def teleport(self, player: Player, pos: Sequence[float], yaw: Optional[float] = None,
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
                here = math.hypot(float(pos[0]) - to[0], float(pos[2]) - to[2]) < 7.0 and \\
                    abs(float(pos[1]) - to[1]) < 9.0
            except (TypeError, ValueError, IndexError):
                here = False
            if not here and moment < until:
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

    def _look(self, player: Player, message: Dict[str, Any]) -> None:
        """The part of a person's input that is not where they are."""
        with self.lock:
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
        """The floor has gone from under ``player``.  A person falls by
        themselves (their browser has heard); a bot's body has to be told."""
        moment = engine.now()
        player.extra["launch_until"] = max(player.extra.get("launch_until", 0.0), moment + 3.0)
        brain = player.brain
        if brain is None or not player.alive:
            return
        brain.waypoints = []
        self._replan(brain)
        brain.airborne = True
        brain.vy = min(brain.vy, -1.0)
        # (where it is about to land counts as its floor, or a long fall is
        # taken for falling out of the world)
        brain.ground = self._ground([player.pos[0], player.pos[1] - 2.2, player.pos[2]])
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
'''),
# ---- the blade and the bullet
('''            if not self.line_of_sight(origin, target):
                continue
            best, best_d = other, d
        self.broadcast({"t": "wdx", "k": "swing", "id": player.pid}, exclude=player.pid)
        if best is None:
            return False
        self._murder(player, best, "Knife")
        return True
''',
'''            if not self.line_of_sight(origin, target):
                continue
            best, best_d = other, d
        self.broadcast({"t": "wdx", "k": "swing", "id": player.pid}, exclude=player.pid)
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
            if d >= reach or sum(to[i] / span * direction[i] for i in range(3)) < 1.0 - KNIFE_ARC \\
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
'''),
('''            end = [p[i] + unit[i] * hit_t for i in range(3)]
            if hit is not None:
''',
'''            end = [p[i] + unit[i] * hit_t for i in range(3)]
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
'''),
('''        end = [origin[i] + direction[i] * best_t for i in range(3)]
        self.broadcast({"t": "wdx", "k": "shot", "id": player.pid,
                        "a": [round(v, 2) for v in origin], "b": [round(v, 2) for v in end]})
        player.send({"t": "wdx", "k": "cool", "reload": REVOLVER_RELOAD})
        self._bot_saw_shot(player, origin, end)
        if best is None:
            return False
''',
'''        thing = self._thing_on_line(player, origin, direction, best_t)
        if thing is not None:
            best_t = thing[1]
        end = [origin[i] + direction[i] * best_t for i in range(3)]
        self.broadcast({"t": "wdx", "k": "shot", "id": player.pid,
                        "a": [round(v, 2) for v in origin], "b": [round(v, 2) for v in end]})
        player.send({"t": "wdx", "k": "cool", "reload": REVOLVER_RELOAD})
        self._bot_saw_shot(player, origin, end)
        if thing is not None:
            if self.tw.struck(player, thing[0], "shot", end):
                player.reload_until = 0.0
                self._send_me(player, force=True)
            return True
        if best is None or self._spared(player, best, "shot"):
            return False
'''),
# ---- deaths
('''        if self.twist["on"]:
            self.badge(murderer, "wd_shadow")
            self._twist_hook("murder", murderer, victim)
        self._bot_witness(murderer, victim, witnesses, moment)
        self._event("wd_body", None, "", victim=victim.username, where=self._place(victim.pos))
''',
'''        if self.twist["on"]:
            if self.tw is None or self.tw.shadows:
                self.badge(murderer, "wd_shadow")
            self._twist_hook("murder", murderer, victim)
        self._bot_witness(murderer, victim, witnesses, moment)
        self._event("wd_body", None, "", victim=self.bodies[-1]["name"] if self.bodies else victim.username,
                    where=self._place(victim.pos))
'''),
('''        """The detective shot an innocent: the innocent dies, and so does the
        detective's career -- and the revolver goes on the floor."""
        self.apply_damage(victim, shooter, MAX_HEALTH * 3, "Revolver")
        self.counts["misfires"] += 1
        self._stat(shooter, "misfires")
        self.badge(shooter, "wd_wrong_man")
        shooter.send({"t": "wdx", "k": "misfire", "who": victim.username})
        self.broadcast({"t": "wdx", "k": "disgraced", "who": shooter.username,
                        "victim": victim.username}, exclude=shooter.pid)
        self._event("wd_misfire", shooter, "", victim=victim.username)
        self.apply_damage(shooter, None, MAX_HEALTH * 3, "Disgrace")
''',
'''        """The detective shot an innocent: the innocent dies, and so does the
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
'''),
('''        pos = list(victim.pos)
        super().kill(victim, killer, weapon_name, headshot)
        if victim.alive:
            return
        if self.phase in ("active", "setup"):
            bid = self.next_id
            self.next_id += 1
            body = {"id": bid, "p": [round(pos[0], 2), round(pos[1], 2), round(pos[2], 2)],
                    "yaw": round(victim.yaw, 2), "name": victim.username, "at": engine.now()}
            self.bodies.append(body)
            self.broadcast({"t": "wdx", "k": "body", "id": bid, "p": body["p"], "yaw": body["yaw"],
                            "name": victim.username, "pid": victim.pid,
                            "w": weapon_name if weapon_name not in ("Knife", "Thrown Knife") else "knife"})
''',
'''        pos = list(victim.pos)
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
'''),
('''        moment = engine.now()
        witnesses = self._witnesses(murderer, victim)
        self.apply_damage(victim, None, MAX_HEALTH * 3, weapon)
        if victim.alive:
            return
        self.counts["murders"] += 1
''',
'''        moment = engine.now()
        witnesses = self._witnesses(murderer, victim)
        self.knifed_by = murderer
        self.apply_damage(victim, None, MAX_HEALTH * 3, weapon)
        self.knifed_by = None
        if victim.alive:
            return
        self.counts["murders"] += 1
'''),
('''    tw: Optional[whodunit_twists.Twist] = None
    faces: Dict[int, int] = {}
''',
'''    tw: Optional[whodunit_twists.Twist] = None
    faces: Dict[int, int] = {}
    # whose knife the death being dealt with is (for the twist, never told)
    knifed_by: Optional[Player] = None
'''),
]
