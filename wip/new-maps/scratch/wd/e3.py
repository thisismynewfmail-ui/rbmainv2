edits = [
('''    def handle_input(self, player: Player, message: Dict[str, Any]) -> None:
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
''',
'''    def handle_input(self, player: Player, message: Dict[str, Any]) -> None:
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
                    here = math.hypot(float(pos[0]) - to[0], float(pos[2]) - to[2]) < 7.0 and \\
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
'''),
# ---- the case starts, ticks, ends
('''        kind = self.twist["kind"]
        if kind:
            lo, hi = (self.area.get("extra") or {}).get("twist_every") or [35.0, 50.0]
            self.twist["next"] = moment + self.rng.uniform(lo, hi) * 0.7
        self.counts["rounds"] += 1
''',
'''        kind = self.twist["kind"]
        if kind:
            lo, hi = self._twist_times()[0]
            self.twist["next"] = moment + self.rng.uniform(lo, hi) * 0.7
        if self.tw is not None:
            self.tw.live(moment)
        self.counts["rounds"] += 1
'''),
('''        self._step_knives(dt, moment)
        self._pickups(playing, moment)
        self._twist_tick(playing, moment, dt)
''',
'''        self._step_knives(dt, moment)
        self._pickups(playing, moment)
        if self.tw is not None:
            self._interact(playing, dt, moment)
            self.tw.tick(playing, dt, moment)
            self._find_bodies(moment)
        self._twist_tick(playing, moment, dt)
'''),
# ---- clues and hints
('''        self.broadcast({"t": "wdx", "k": "clue", "id": clue["id"], "by": player.pid,
                        "case": self.case})
''',
'''        msg = {"t": "wdx", "k": "clue", "id": clue["id"], "by": player.pid, "case": self.case}
        line = self.tw.clue(player, clue) if self.tw is not None else None
        if line:
            msg["line"] = line
        self.broadcast(msg)
'''),
('''            msg["ids"] = [k.pid for k in killers]
            msg["for"] = GLIMPSE_SECONDS
        for player in self.players.values():
''',
'''            msg["ids"] = [k.pid for k in killers]
            msg["for"] = GLIMPSE_SECONDS
        if self.tw is not None:
            self.tw.hint(kind, msg, killers)
        for player in self.players.values():
'''),
# ---- the twist's comings and goings
('''    # so a new place's twist is a handful of methods (and the client's half
    # in static/js/worlds/whodunit_twists.js), nothing in the loop below.
    def _twist_hook(self, stage: str, *args: Any) -> Any:
        kind = self.twist.get("kind") or ""
        if not kind:
            return None
        fn = getattr(self, "_tw_%s_%s" % (kind, stage), None)
        return fn(*args) if fn is not None else None
''',
'''    # so a new place's twist is a handful of methods (and the client's half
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
'''),
('''        kind = tw["kind"]
        if not kind:
            return
        extra = self.area.get("extra") or {}
        if not tw["on"]:
            warn = float(extra.get("twist_warn", 0.0) or 0.0)
            if warn and not tw["warn"] and moment >= tw["next"] - warn:
''',
'''        kind = tw["kind"]
        if not kind:
            return
        _every, length, warn = self._twist_times()
        if not tw["on"]:
            if warn and not tw["warn"] and moment >= tw["next"] - warn:
'''),
('''            if moment >= tw["next"]:
                length = float(extra.get("twist_for") or 6.0)
                tw.update({"on": True, "until": moment + length, "warn": 0.0, "since": moment})
                self.counts["twists"] += 1
''',
'''            if moment >= tw["next"]:
                tw.update({"on": True, "until": moment + length, "warn": 0.0, "since": moment})
                self.counts["twists"] += 1
                self.twists_seen[kind] = self.twists_seen.get(kind, 0) + 1
'''),
('''        else:
            self._twist_hook("tick", playing, moment, dt)
            if moment >= tw["until"] and tw["on"]:
                self._twist_stop(moment)
''',
'''        else:
            if self.tw is not None:
                self.tw.run(playing, dt, moment)
            else:
                self._twist_hook("tick", playing, moment, dt)
            if moment >= tw["until"] and tw["on"]:
                self._twist_stop(moment)
'''),
('''        tw = self.twist
        if not tw.get("on"):
            return
        extra = self.area.get("extra") or {}
        lo, hi = extra.get("twist_every") or [35.0, 50.0]
        tw.update({"on": False, "next": moment + self.rng.uniform(lo, hi)})
''',
'''        tw = self.twist
        if not tw.get("on"):
            return
        lo, hi = self._twist_times()[0]
        tw.update({"on": False, "next": moment + self.rng.uniform(lo, hi)})
'''),
('''        """How far anybody can see right now (the lights, the fog)."""
        if self.twist["on"] and self.twist["kind"] in DARK_TWISTS:
            return SIGHT_DIM
        return SIGHT
''',
'''        """How far anybody can see right now (the lights, the fog)."""
        if self.twist["on"] and (self.twist["kind"] in DARK_TWISTS or
                                 (self.tw is not None and self.tw.dark)):
            return SIGHT_DIM
        return SIGHT
'''),
('''    def masked(self) -> bool:
        return self.twist["on"] and self.twist["kind"] == "masks"

    # ================================================================ chat
    def handle_chat(self, player: Player, message: Dict[str, Any]) -> None:
''',
'''    def masked(self) -> bool:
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
            if player.brain is not None or not player.extra.get("using") or \\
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
                if player.pid != body["by"] and math.dist(player.pos, body["p"]) < 13.0 and \\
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
        old, since = self.faces, self.faces_since
        names = {b: self.players[b].username if b in self.players else self.face_names.get(b, "")
                 for b in new.values()}
        self.faces, self.face_names, self.faces_what = new, names, what
        self.faces_since = engine.now()
        if old:
            self._unmasked(old, since)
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
        keys = [k for k, d in dynamics.items() if k in names or (d.get("group") or None) in names]
        keys = [k for k in keys if self.dyn_on.get(k) != bool(on)]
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
        best, best_d = None, 1e9
        if nav is not None and nav.ready:
            ix, iz = nav.column(x, z)
            for dx in range(-6, 7):
                for dz in range(-6, 7):
                    for node in nav.cols.get((ix + dx) * nav.nz + (iz + dz)) or ():
                        q = nav.point(node)
                        d = math.hypot(q[0] - x, q[2] - z) + abs(q[1] - y) * 2.0
                        if d < best_d and abs(q[1] - y) < 4.0 and not self._inside(q, boxes) and \\
                                self.line_of_sight([x, y + 2.6, z], [q[0], q[1] + 2.6, q[2]]):
                            best, best_d = q, d
        if best is None:
            # no floor of the bots' to go by: straight out of the nearest side
            lo, hi = next(b for b in boxes if self._inside(player.pos, [b]))
            sides = [(x - lo[0], [lo[0] - 1.3, y, z]), (hi[0] - x, [hi[0] + 1.3, y, z]),
                     (z - lo[2], [x, y, lo[2] - 1.0]), (hi[2] - z, [x, y, hi[2] + 1.0])]
            best = min(sides, key=lambda s: s[0])[1]
        self.teleport(player, best)

    def _reroute(self, keys: Sequence[str], on: bool) -> None:
        """Have the bots' graph follow ``keys`` going on (or off)."""
        base = getattr(self.host, "nav", None)
        if base is None or not base.ready:
            return
        dynamics = self.area.get("dynamic") or {}
        if self.detour is None:
            self.detour = Detour(base, self.line_of_sight)
            self.walk_all = self.detour.reach(self._front_door())
        if self.bots is not None:
            self.bots.nav = self.detour
        for key in keys:
            nodes = self.solid_nodes.get((self.area_id, key))
            if nodes is None:
                boxes = dynamics[key].get("boxes") or []
                nodes = (self.detour.barred(boxes), self.detour.unfloored(boxes, self._held_up))
                self.solid_nodes[(self.area_id, key)] = nodes
            self.detour.shut(key, nodes[0] if on else nodes[1])
        self.walk_now = self.detour.reach(self._front_door())
        self._reach_for = None
        cut = self.cut_off()
        if cut:
            self.cut_rooms.setdefault(self.area_id, set()).update(cut)
        for player in self.players.values():
            if player.brain is not None:
                player.brain.waypoints = []
                self._replan(player.brain)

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

    def cut_off(self) -> List[str]:
        """The rooms nobody could walk to from the front door as the solids
        stand, that they could with none of them switched."""
        nav = self._nav()
        if self.walk_now is None or self.walk_all is None or nav is None:
            return []
        out = []
        for m in self.marks.get("roam") or ():
            node = getattr(self.host, "nav").nearest(m["p"], 2)
            if node >= 0 and self.walk_all[node] and not self.walk_now[node] and \\
                    node not in nav.closed:
                name = self._place(m["p"])
                if name not in out:
                    out.append(name)
        return out

    # ================================================================ chat
    def handle_chat(self, player: Player, message: Dict[str, Any]) -> None:
'''),
]
