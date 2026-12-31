p='app/game/worlds/prop_panic.py'
s=open(p).read()
def sub(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:120])
    s = s.replace(old, new)

sub('''``twister``   the Big Red Barn: a tornado crosses the farm along a track everyone
              is shown; a hider in the open it passes over is thrown somewhere
              else and shown up.  One with a roof over it is safe.
"""''','''``twister``   the Big Red Barn: a tornado crosses the farm along a track everyone
              is shown; a hider in the open it passes over is thrown somewhere
              else and shown up.  One with a roof over it is safe.

Every place built since brings its twist in files of its own: a class made
from app/game/worlds/prop_twists.py (``self.plug`` here), kept in
app/game/worlds/area_rules/prop_panic/.
"""''')
sub('''from ..maps.events import prop_panic as pp_map
from .arena import NEVER, ArenaWorld
''','''from ..maps.events import prop_panic as pp_map
from . import area_rules, prop_twists
from .arena import NEVER, ArenaWorld
''')
sub('''    "A twister throws any hider in the open that it passes over -- get under a roof.")


def _defaults()''','''    "A twister throws any hider in the open that it passes over -- get under a roof.")

# the twists of the places that bring files of their own
area_rules.load("prop_panic")
for _kind, _twist in prop_twists.TWISTS.items():
    assert _kind not in CYCLES and _kind not in ("cat", "blackout", "sale", "alarm"), _kind
    TWIST_TEXT[_kind] = (_twist.welcome, _twist.knows)


def _defaults()''')
sub('''class PropPanicWorld(ArenaWorld):
''','''class PropPanicWorld(prop_twists.Handling, ArenaWorld):
''')
sub('''        for kind in CYCLES:
            self.counts[kind] = 0

    def round_setup(self) -> None:''','''        for kind in list(CYCLES) + list(prop_twists.TWISTS):
            self.counts[kind] = 0
        self.plug: Optional[prop_twists.Twist] = None      # the place's own twist, if it brings one
        self.handling_reset()

    def round_setup(self) -> None:''')
sub('''            self.decor.append({"i": i, "k": d["k"], "p": list(d["p"]), "q": int(d.get("q", 0)),
                               "lo": lo, "hi": hi})
''','''            self.decor.append({"i": i, "k": d["k"], "p": list(d["p"]), "q": int(d.get("q", 0)),
                               "lo": lo, "hi": hi})
            if d.get("live"):
                self.decor[-1]["live"] = True
''')
sub('''        if self.twist in CYCLES:
            self._tw_call("setup", [], moment)
        for player in self.players.values():
            self._clear(player)
''','''        if self.twist in CYCLES:
            self._tw_call("setup", [], moment)
        for player in self.players.values():
            self._clear(player)
        self.handling_reset()
        self.plug = prop_twists.make(self, self.twist)
        if self.plug is not None:
            self.plug._setup(area)
''')
sub('''                    "sniff_at", "glitter", "pp_mind", "pp_hp", "last_pos", "last_at",
                    "moved_at", "role"):
''','''                    "sniff_at", "glitter", "pp_mind", "pp_hp", "last_pos", "last_at",
                    "moved_at", "still_at", "role", "pp_size", "pp_hop", "pp_push"):
''')
sub('''            player.extra.pop("dis", None)
            self.set_loadout(player, _kit("hunter"), quiet=True)
            self.broadcast({"t": "ppd", "id": player.pid, "k": "", "q": 0})
''','''            player.extra.pop("dis", None)
            self.set_loadout(player, _kit("hunter"), quiet=True)
            self.broadcast({"t": "ppd", "id": player.pid, "k": "", "q": 0})
        if self.plug is not None:
            self.plug.spawned(player)
''')
sub('''    def on_player_ready(self, player: Player) -> None:
        super().on_player_ready(player)
        player.send({"t": "ppall", "d": self._disguises(), "decoys": self._decoy_list()})
''','''    def on_player_ready(self, player: Player) -> None:
        super().on_player_ready(player)
        news = {"t": "ppall", "d": self._disguises(), "decoys": self._decoy_list()}
        if self.live:
            news["props"] = self.live_moved()
        player.send(news)
        if self.plug is not None and self.phase == "active":
            self.plug.join(player)

    def on_player_leave(self, player: Player) -> None:
        super().on_player_leave(player)
        self._forget_handled(player.pid)
        if self.plug is not None:
            self.plug.left(player)
''')
sub('''        player.health = max(1.0, round(hp * frac, 1))
        player.extra["pp_hp"] = hp
        self.broadcast({"t": "ppd", "id": player.pid, "k": key, "q": player.extra["q"]})
''','''        player.health = max(1.0, round(hp * frac, 1))
        player.extra["pp_hp"] = hp
        self.broadcast(self._dressed(player, key))
''')
sub('''                player.send({"t": "ppx", "k": "became", "what": self.kinds[key]["name"]})
        self._send_me(player, force=True)
        return True

    def _hull(self, player: Player) -> Tuple[List[float], List[float]]:
        key = player.extra.get("dis") or self.starter
        return hull_box(player.pos, hull_size(self.kinds, key, int(player.extra.get("q", 0))))
''','''                player.send({"t": "ppx", "k": "became", "what": self.kinds[key]["name"]})
        if self.plug is not None and not first and old != key:
            self.plug.changed(player, key, old or "")
        self._send_me(player, force=True)
        return True

    def _dressed(self, player: Player, key: str) -> Dict[str, Any]:
        """What everybody is told a hider looks like."""
        news = {"t": "ppd", "id": player.pid, "k": key, "q": int(player.extra.get("q", 0))}
        if player.extra.get("pp_size"):
            news["s"] = player.extra["pp_size"]
        return news

    def hull_of(self, player: Player) -> Tuple[float, float, float]:
        """A hider's hull as it stands: its thing's size, the way it is turned
        and as big as a twist has made it."""
        w, h, d = hull_size(self.kinds, player.extra.get("dis") or self.starter,
                            int(player.extra.get("q", 0)))
        k = player.extra.get("pp_size")
        return (w * k, h * k, d * k) if k else (w, h, d)

    def hull_at(self, pos: Sequence[float], key: str, quarter: int) -> Tuple[List[float], List[float]]:
        return hull_box(pos, hull_size(self.kinds, key, quarter))

    def _hull(self, player: Player) -> Tuple[List[float], List[float]]:
        return hull_box(player.pos, self.hull_of(player))
''')
sub('''            entry = self.decor[index]
            centre = [(entry["lo"][i] + entry["hi"][i]) / 2.0 for i in range(3)]
''','''            entry = self.decor[index]
            if entry.get("held"):
                return None
            centre = [(entry["lo"][i] + entry["hi"][i]) / 2.0 for i in range(3)]
''')
sub('''    def use(self, player: Player, message: Dict[str, Any]) -> None:
        if not self.is_prop(player):
            return
''','''    def use(self, player: Player, message: Dict[str, Any]) -> None:
        if self.plug is not None and self.phase == "active" and self.plug._act(player, message):
            return
        if not self.is_prop(player):
            return
''')
sub('''        if kind == "disguise":
            self.use(player, message)
        elif kind == "spin":
            self.spin(player)
''','''        if kind == "disguise":
            self.use(player, message)
        elif kind == "spin":
            self.spin(player)
        elif kind == "twist":
            # (E, when the client was told it is the twist's: if it is not any
            # more, it does nothing rather than change a hider's disguise)
            if self.plug is not None and self.phase == "active":
                self.plug._act(player, message)
        elif self.plug is not None and self.in_play(player):
            self.plug.action(player, str(kind), message)
''')
sub('''    def spin(self, player: Player) -> None:
        if not self.is_prop(player) or not self.in_play(player):
            return
        key = player.extra.get("dis") or self.starter
        q = (int(player.extra.get("q", 0)) + 1) % 4
        player.extra["q"] = q
        self.broadcast({"t": "ppd", "id": player.pid, "k": key, "q": q})
''','''    def spin(self, player: Player) -> None:
        if not self.is_prop(player) or not self.in_play(player) or self.helpless(player):
            return
        key = player.extra.get("dis") or self.starter
        q = (int(player.extra.get("q", 0)) + 1) % 4
        player.extra["q"] = q
        self.broadcast(self._dressed(player, key))
''')
sub('''        """Eyes shut: the seekers stand stock still in the pen through the
        whole countdown while the hiders find their places."""
        return self.phase == "setup" and self.in_play(player) and not self.is_prop(player) \\
            and player.team in self.TEAMS

    def move_scale(self, player: Player) -> float:
        if not self.is_prop(player):
            return 1.0
        moment = engine.now()
''','''        """Eyes shut: the seekers stand stock still in the pen through the
        whole countdown while the hiders find their places.  (Or somebody a
        twist has turned to stone, or carried off.)"""
        if self.helpless(player):
            return True
        return self.phase == "setup" and self.in_play(player) and not self.is_prop(player) \\
            and player.team in self.TEAMS

    def move_scale(self, player: Player) -> float:
        speed = self._own_speed(player)
        if self.plug is not None:
            scale = self.plug.move_scale(player)
            if scale is not None:
                speed *= max(0.0, scale)
        return speed

    def _own_speed(self, player: Player) -> float:
        if not self.is_prop(player):
            return 1.0
        moment = engine.now()
''')
sub('''    def can_fire(self, player: Player) -> bool:
        return self.phase == "active" and self.in_play(player)
''','''    def can_fire(self, player: Player) -> bool:
        return self.phase == "active" and self.in_play(player) and not self.helpless(player)
''')
sub('''        last = len(self.props_alive()) == 1 and self.started_hiders >= 3
        worth = (2 + min(4, len(near))) * (3 if last else 1)
''','''        last = len(self.props_alive()) == 1 and self.started_hiders >= 3
        worth = (2 + min(4, len(near))) * (3 if last else 1)
        if self.plug is not None:
            worth = int(self.plug.taunted(prop, worth))
''')
sub('''        key = prop.extra.get("dis") or self.starter
        q = int(prop.extra.get("q", 0))
        size = hull_size(self.kinds, key, q)
        lo, hi = hull_box(prop.pos, size)
        prop.extra["decoys"] = left - 1
''','''        key = prop.extra.get("dis") or self.starter
        q = int(prop.extra.get("q", 0))
        lo, hi = self._hull(prop)
        prop.extra["decoys"] = left - 1
''')
sub('''                 "lo": lo, "hi": hi, "owner": prop.pid}
        self.decoys.append(decoy)
''','''                 "lo": lo, "hi": hi, "owner": prop.pid}
        if prop.extra.get("pp_size"):
            decoy["s"] = prop.extra["pp_size"]
        self.decoys.append(decoy)
''')
sub('''        return [decoy["id"], decoy["k"], decoy["p"][0], decoy["p"][1], decoy["p"][2], decoy["q"]]
''','''        entry = [decoy["id"], decoy["k"], decoy["p"][0], decoy["p"][1], decoy["p"][2], decoy["q"]]
        return entry + [decoy["s"]] if decoy.get("s") else entry
''')
sub('''        # a found hider is out of this round, watching the rest
        victim.respawn_at = NEVER
        victim.extra["out"] = True
        self.counts["found"] += 1
''','''        # a found hider is out of this round, watching the rest
        victim.respawn_at = NEVER
        victim.extra["out"] = True
        self._forget_handled(victim.pid)
        self.counts["found"] += 1
''')
sub('''                if stat is None and reveal["why"] in CYCLES:
                    stat = "pp_" + reveal["why"]
                if stat:
                    self.badge(killer, stat)
                    self._stat(killer, reveal["why"])
''','''                if stat is None and reveal["why"] in CYCLES:
                    stat = "pp_" + reveal["why"]
                if stat:
                    self.badge(killer, stat)
                    self._stat(killer, reveal["why"])
                elif reveal.get("tw") and self.plug is not None:
                    self._plug_credit(killer)
''')
sub('''                self.badge(killer, "pp_" + self.twist)
                self._stat(killer, self.twist)
            if self.dark.get("on")''','''                self.badge(killer, "pp_" + self.twist)
                self._stat(killer, self.twist)
            elif self.plug is not None and self.plug.credit(victim, moment):
                self._plug_credit(killer)
            if self.dark.get("on")''')
sub('''                        what=self.kinds.get(key, {}).get("name", "a prop"),
                        where=self._place(victim.pos))
        left = self.props_alive()
''','''                        what=self.kinds.get(key, {}).get("name", "a prop"),
                        where=self._place(victim.pos))
        if self.plug is not None:
            self.plug.found(victim, killer)
        left = self.props_alive()
''')
sub('''            last.send({"t": "ppx", "k": "last"})
            self._event("pp_last", last, last.team)
        self._broadcast_state()
''','''            last.send({"t": "ppx", "k": "last"})
            self._event("pp_last", last, last.team)
        self._broadcast_state()

    def _plug_credit(self, seeker: Player) -> None:
        """A find the place's own twist gave away: its badge, its award."""
        self.badge(seeker, self.plug.stat or "pp_" + self.plug.kind)
        self._stat(seeker, self.plug.kind)
        self.plug.count("credited")
''')
sub('''            self.tw["next"] = moment + self.rng.uniform(*CYCLES[self.twist][0]) * 0.55
        self.broadcast({"t": "ppx", "k": "release"})
''','''            self.tw["next"] = moment + self.rng.uniform(*CYCLES[self.twist][0]) * 0.55
        elif self.plug is not None:
            self.plug._live(moment)
        self.broadcast({"t": "ppx", "k": "release"})
''')
sub('''        last = prop.extra.get("last_pos") or list(prop.pos)
        moved = math.hypot(prop.pos[0] - last[0], prop.pos[2] - last[2])
        if moved > MOVING * 0.5 or abs(prop.pos[1] - last[1]) > 0.8:
            prop.extra["moved_at"] = moment
        prop.extra["last_pos"] = list(prop.pos)
        prop.extra["last_at"] = moment
''','''        last = prop.extra.get("last_pos") or list(prop.pos)
        moved = math.hypot(prop.pos[0] - last[0], prop.pos[2] - last[2])
        went = moved > MOVING * 0.5 or abs(prop.pos[1] - last[1]) > 0.8
        if went:
            prop.extra["moved_at"] = moment
        if went or "still_at" not in prop.extra:
            prop.extra["still_at"] = moment
        prop.extra["last_pos"] = list(prop.pos)
        prop.extra["last_at"] = moment
        if self.plug is not None and self.phase == "active":
            if went:
                self.plug.moved(prop, moved, moment)
            else:
                self.plug.stayed(prop, moment - prop.extra["still_at"], moment)
''')
sub('''        elif self.twist in CYCLES:
            self._cycle_tick(props, dt, moment)
''','''        elif self.twist in CYCLES:
            self._cycle_tick(props, dt, moment)
        elif self.plug is not None:
            self._carry_tick(moment)
            self.plug._tick(props, dt, moment)
''')
sub('''    def _room_for(self, prop: Player, key: str) -> Optional[Tuple[float, float, int]]:
        """Where (and which way round) a hider can be ``key``: where it
        stands, turned if need be, or a short step aside."""
        q0 = int(prop.extra.get("q", 0))
''','''    def _room_for(self, prop: Player, key: str, scale: float = 1.0
                  ) -> Optional[Tuple[float, float, int]]:
        """Where (and which way round) a hider can be ``key`` (``scale``
        times its size): where it stands, turned if need be, or a short step
        aside."""
        q0 = int(prop.extra.get("q", 0))
''')
sub('''                for q in (q0, (q0 + 1) % 4):
                    if self.hull_fits(px, y, pz, hull_size(self.kinds, key, q)) and \\
''','''                for q in (q0, (q0 + 1) % 4):
                    w, h, d = hull_size(self.kinds, key, q)
                    if self.hull_fits(px, y, pz, (w * scale, h * scale, d * scale)) and \\
''')
sub('''        """Held in a shape by a twist (the transfiguration): no changing."""
        return self.tw_on() and float(player.extra.get("dis_at", 0.0)) > engine.now()

    def tw_on(self) -> bool:
        return self.twist in CYCLES and self.tw.get("phase") == "on"

    def tw_warning(self) -> bool:
        return self.twist in CYCLES and self.tw.get("phase") == "warn"
''','''        """Held in a shape by a twist (the transfiguration): no changing."""
        if self.helpless(player):
            return True
        return self.twist in CYCLES and self.tw_on() and \\
            float(player.extra.get("dis_at", 0.0)) > engine.now()

    def tw_on(self) -> bool:
        return (self.twist in CYCLES or self.plug is not None) and self.tw.get("phase") == "on"

    def tw_warning(self) -> bool:
        return (self.twist in CYCLES or self.plug is not None) and self.tw.get("phase") == "warn"
''')
sub('''    def bot_gravity(self, player: Player) -> float:
        return self.gravity_for(player)
''','''    def bot_gravity(self, player: Player) -> float:
        if self.plug is not None:
            return self.plug.gravity(player)
        return self.gravity_for(player)
''')
sub('''        for p in self.players.values():
            if p.team == self.hiders and self.in_play(p):
                out[str(p.pid)] = [p.extra.get("dis") or self.starter, int(p.extra.get("q", 0))]
        return out
''','''        for p in self.players.values():
            if p.team == self.hiders and self.in_play(p):
                out[str(p.pid)] = [p.extra.get("dis") or self.starter, int(p.extra.get("q", 0))]
                if p.extra.get("pp_size"):
                    out[str(p.pid)].append(p.extra["pp_size"])
        return out
''')
sub('''        self.decoys = []
        self.reveals = {}

    def results_rows(self)''','''        self.decoys = []
        self.reveals = {}
        for player in list(self.players.values()):
            if player.pid in self.carried and self.in_play(player):
                self.put_player(player, self.carried[player.pid]["path"][-1])
            self.thaw(player)

    def results_rows(self)''')
sub('''        for key in ("found", "close", "taunts", "decoy_hits", "disguises", "wrong"):
            if key not in best:
                continue
''','''        order = ("found", "close", "taunts", "decoy_hits", "disguises", "wrong")
        if self.plug is not None and self.plug.award:
            # what the place's own twist gave away, for the seeker who made
            # the most of it
            kind = self.plug.kind
            order = ("found", kind) + order[1:]
            labels[kind] = self.plug.award
            for pid, st in self.round_stats.items():
                if st.get(kind, 0) > best.get(kind, (0, 0.0))[1]:
                    best[kind] = (pid, st[kind])
        for key in order:
            if key not in best:
                continue
''')
sub('''        elif self.twist in CYCLES:
            phase = self.tw.get("phase", "idle")
''','''        elif self.twist in CYCLES or self.plug is not None:
            phase = self.tw.get("phase", "idle")
''')
sub('''            twist.update(self.tw.get("data") or {})
        reveals = {''','''            twist.update(self.tw.get("data") or {})
            if self.plug is not None:
                twist.update(self.plug.hud() or {})
        reveals = {''')
sub('''            more = self._tw_call("snap", [], engine.now())
            if more:
                out.update(more)
        return out or None
''','''            more = self._tw_call("snap", [], engine.now())
            if more:
                out.update(more)
        elif self.plug is not None and self.phase == "active":
            more = self.plug.snapshot()
            if more:
                out["tw"] = more
        return out or None
''')
sub('''            out.update({"sniff": round(max(0.0, float(player.extra.get("sniff_at", 0)) - moment), 1),
                        "glitter": int(player.extra.get("glitter", 0))})
        return out
''','''            out.update({"sniff": round(max(0.0, float(player.extra.get("sniff_at", 0)) - moment), 1),
                        "glitter": int(player.extra.get("glitter", 0))})
        if self.plug is not None:
            out.update(self.plug._me(player))
        return out
''')
# ---- the bots
sub('''        if self.phase == "setup":
            return True               # counting in the pen, not wandering into its door
        return self.phase == "active" and bool(mind.get("lead"))
''','''        if self.phase == "setup":
            return True               # counting in the pen, not wandering into its door
        if self.phase == "active" and self.plug is not None and self.plug.bot_urgent(brain):
            return True
        return self.phase == "active" and bool(mind.get("lead"))
''')
sub('''        if self.phase not in ("setup", "active"):
            return
        spot = mind.get("spot")
''','''        if self.phase not in ("setup", "active") or self.helpless(p):
            return
        if self.plug is not None and self.phase == "active" and self.plug._hider(brain, mind, moment):
            return
        spot = mind.get("spot")
''')
sub('''            if self.twist in CYCLES:
                score += self._tw_call("spot", [], moment, h) or 0.0
''','''            if self.twist in CYCLES:
                score += self._tw_call("spot", [], moment, h) or 0.0
            elif self.plug is not None:
                score += self.plug.bot_spot(h)
''')
sub('''            if brain.role == "taunter" or brain.t("chaos", 0.1) > 0.6:
                score += brain.rng.random() * 0.8
            options.append((score, entry))
''','''            if brain.role == "taunter" or brain.t("chaos", 0.1) > 0.6:
                score += brain.rng.random() * 0.8
            if self.plug is not None:
                score += self.plug.bot_dress(brain, entry["k"])
            options.append((score, entry))
''')
sub('''        if self.phase != "active":
            return
        if moment - self.live_since < 6.0:
''','''        if self.phase != "active" or self.helpless(p):
            return
        if moment - self.live_since < 6.0:
''')
sub('''        self._bot_perceive(brain, mind, moment)
        self._bot_fidget(brain, moment)
        if self._bot_suspect(brain, mind, moment):
            return
''','''        self._bot_perceive(brain, mind, moment)
        self._bot_fidget(brain, moment)
        if self.plug is not None and self.plug._seeker(brain, mind, moment):
            return
        if self._bot_suspect(brain, mind, moment):
            return
''')
sub('''                brain.go(spot, "lead%d" % int(lead["at"] * 10))
                self.callout(brain, LEAD_LINES.get(lead["why"], LEAD_LINES["taunt"]),
                             "lead" + lead["why"], chance=0.45, every=30.0, team=True)
''','''                brain.go(spot, "lead%d" % int(lead["at"] * 10))
                lines = (self.plug.leads if self.plug is not None else {}).get(lead["why"])
                self.callout(brain, lines or LEAD_LINES.get(lead["why"], LEAD_LINES["taunt"]),
                             "lead" + lead["why"], chance=0.45, every=30.0, team=True)
''')
sub('''                     "prints": "glowing trail", "twister": "thrown prop"}.get(
                         lead["why"], "noise"), self._place(lead["p"]) or "here"))
''','''                     "prints": "glowing trail", "twister": "thrown prop"}.get(
                         lead["why"], (self.plug.lead_names if self.plug is not None else {}).get(
                             lead["why"], "noise")), self._place(lead["p"]) or "here"))
''')
sub('''        for i, (point, _) in enumerate(self.searches):
            age = moment - self.searched.get(i, -300.0)
            d = math.dist(point, p.pos)
            score = min(age, 240.0) - d * (0.45 - roam) + brain.rng.uniform(0.0, 45.0)
''','''        for i, (point, name) in enumerate(self.searches):
            age = moment - self.searched.get(i, -300.0)
            d = math.dist(point, p.pos)
            score = min(age, 240.0) - d * (0.45 - roam) + brain.rng.uniform(0.0, 45.0)
            if self.plug is not None:
                score += self.plug.bot_look(brain, point, name)
''')
sub('''            if self.twist in CYCLES:
                chance += float(self._tw_call("sus", [], moment, prop) or 0.0)
''','''            if self.twist in CYCLES:
                chance += float(self._tw_call("sus", [], moment, prop) or 0.0)
            elif self.plug is not None:
                chance += float(self.plug.bot_suspect(prop) or 0.0)
''')
sub('''        elif self.tw_on():
            lines.append("The place's twist is happening right now.")
        return lines
''','''        elif self.tw_on():
            lines.append("The place's twist is happening right now.")
        if self.plug is not None and self.phase == "active":
            lines.extend(self.plug.context())
        return lines
''')
sub('''            info["context"].append("you are seeking this round: find the hiders")
            info["found"] = int(self.round_stats.get(p.pid, {}).get("found", 0))
        return info
''','''            info["context"].append("you are seeking this round: find the hiders")
            info["found"] = int(self.round_stats.get(p.pid, {}).get("found", 0))
        if self.plug is not None and self.phase == "active":
            info["context"].extend(self.plug.context(p))
        return info
''')
# ---- the tests
sub('''        twists = {k: counts.get(k, 0) for k in ("cat", "dark", "sale", "alarm") + tuple(CYCLES)}
''','''        twists = {k: counts.get(k, 0) for k in ("cat", "dark", "sale", "alarm") + tuple(CYCLES)
                  + tuple(prop_twists.TWISTS)}
''')
sub('''        from ...models.event_worlds import prop_panic as meta
        from ..maps.events.prop_panic import catalogue
        return [
''','''        from ...models import areas
        from ...models.event_worlds import prop_panic as meta
        from ..maps.events.prop_panic import catalogue
        # the places that bring files of their own: what each says it adds to
        # the world page's count, and how its twist went (once it was played
        # long enough to come round)
        more = []
        for area_id, module in areas.modules("prop_panic"):
            if area_id not in self.areas:
                continue
            listed, there = int(getattr(module, "DISGUISES", 0)), len(catalogue.BROUGHT.get(area_id, ()))
            more.append(("%s counts the kinds it brings" % area_id, listed == there,
                         "%d listed, %d in the catalogue" % (listed, there)))
            unused = [k for k in catalogue.BROUGHT.get(area_id, ()) if k not in
                      (self.areas[area_id].get("extra") or {}).get("props", {})]
            more.append(("every kind %s brings stands somewhere in it" % area_id, not unused, unused))
            twist = str((self.areas[area_id].get("extra") or {}).get("twist") or "")
            brought = getattr(module, "TWIST", {}).get("kind")
            more.append(("%s's twist is the one it says, and is there" % area_id,
                         twist == brought and twist in prop_twists.TWISTS, "%s / %s" % (twist, brought)))
            played = sum(1 for o in live if o["area"] == area_id) * 0.5
            if twist in prop_twists.TWISTS and played >= 240.0:
                more.extend(prop_twists.TWISTS[twist](self)._rows())
        whole = set(areas.ORDER.get("prop_panic", [])) & {a for a, _ in areas.modules("prop_panic")} \\
            <= set(self.areas)
        return [
''')
sub('''            ("the areas' twists happen", sum(twists.values()) > 0 or not twisted, twists),
            ("the world page counts every disguise", meta.DISGUISES == len(catalogue.KINDS),
             "%d listed, %d in the catalogue" % (meta.DISGUISES, len(catalogue.KINDS))),
        ]
''','''            ("the areas' twists happen", sum(twists.values()) > 0 or not twisted, twists),
            # (one place on its own has only its own kinds in the catalogue)
            ("the world page counts every disguise", meta.DISGUISES == len(catalogue.KINDS) or not whole,
             "%d listed, %d in the catalogue" % (meta.DISGUISES, len(catalogue.KINDS))),
        ] + more
''')
open(p,'w').write(s)
