edits = [
# ---- faces: only the ones that changed go back
('''        old, since = self.faces, self.faces_since
        names = {b: self.players[b].username if b in self.players else self.face_names.get(b, "")
                 for b in new.values()}
        self.faces, self.face_names, self.faces_what = new, names, what
        self.faces_since = engine.now()
        if old:
            self._unmasked(old, since)
        self.broadcast(self._faces_msg())
''',
'''        gone = {a: b for a, b in self.faces.items() if new.get(a) != b}
        since = self.faces_since
        names = {b: self.players[b].username if b in self.players else self.face_names.get(b, "")
                 for b in new.values()}
        if len(gone) == len(self.faces):
            self.faces_since = engine.now()
        self.faces, self.face_names, self.faces_what = new, names, what
        if gone:
            self._unmasked(gone, since)
        self.broadcast(self._faces_msg())
'''),
('''        nav = self._nav()
        x, y, z = player.pos
        best, best_d = None, 1e9
''',
'''        nav = self._nav()
        x, y, z = player.pos
        shut = nav.closed if nav is not None and nav is self.detour else ()
        best, best_d = None, 1e9
'''),
('''                        d = math.hypot(q[0] - x, q[2] - z) + abs(q[1] - y) * 2.0
                        if d < best_d and abs(q[1] - y) < 4.0 and not self._inside(q, boxes) and \\
''',
'''                        d = math.hypot(q[0] - x, q[2] - z) + abs(q[1] - y) * 2.0
                        if d < best_d and abs(q[1] - y) < 4.0 and node not in shut and \\
                                not self._inside(q, boxes) and \\
'''),
('''        if self.tw is not None:
            self._interact(playing, dt, moment)
            self.tw.tick(playing, dt, moment)
            self._find_bodies(moment)
''',
'''        if self.tw is not None:
            self._interact(playing, dt, moment)
            self.tw.tick(self.playing(), dt, moment)
            self._find_bodies(moment)
'''),
('''            if self.tw is not None:
                self.tw.run(playing, dt, moment)
''',
'''            if self.tw is not None:
                self.tw.run(self.playing(), dt, moment)
'''),
# ---- chat
('''                    if shown is not None:
                        other.send(shown)
            return
        super().handle_chat(player, message)
        if self.phase == "active" and player.brain is None and player.alive:
            self._heard(player, message.get("m"))
''',
'''                    if shown is not None:
                        other.send(shown)
            return
        if self.tw is not None and self.phase == "active" and self.in_play(player):
            # the twist has a say in who may say what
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
'''),
('''        for other in self.playing():
            if other is speaker or len(other.username) < 3:
                continue
            if re.search(r"\\b%s\\b" % re.escape(other.username.lower()), low):
                for bot in self.players.values():
                    if bot.brain is not None and bot is not other:
                        self._suspect(bot, other, 0.45, engine.now())
''',
'''        for other in self.playing():
            # (whoever goes by that name just now)
            name = self.name_of(other)
            if other is speaker or len(name) < 3:
                continue
            if re.search(r"\\b%s\\b" % re.escape(name.lower()), low):
                for bot in self.players.values():
                    if bot.brain is not None and bot is not other:
                        self._suspect(bot, other, 0.45, engine.now(), how="heard")
'''),
# ---- what the clients are told
('''        tw = self.twist
        return {"wd": {"case": self.case, "goal": goal, "prev": prev, "hints": list(self.hints),
                       "alive": alive, "guests": len(self.roles),
                       "twist": tw["kind"], "on": bool(tw["on"]),
                       "left": round(max(0.0, tw["until"] - engine.now()), 1) if tw["on"] else 0,
                       "gun": bool(self.gun)}}
''',
'''        tw = self.twist
        state = {"case": self.case, "goal": goal, "prev": prev, "hints": list(self.hints),
                 "alive": alive, "guests": len(self.roles),
                 "twist": tw["kind"], "on": bool(tw["on"]),
                 "left": round(max(0.0, tw["until"] - engine.now()), 1) if tw["on"] else 0,
                 "gun": bool(self.gun)}
        own = self.tw.hud() if self.tw is not None else None
        if own:
            state["tw"] = own
        return {"wd": state}
'''),
('''        if self.masked():
            out["mk"] = 1
        self._twist_hook("snap", out)
        return out
''',
'''        if self.masked():
            out["mk"] = 1
        if self.tw is not None:
            own = self.tw.snapshot()
            if own is not None:
                out["tw"] = own
        self._twist_hook("snap", out)
        return out
'''),
('''        elif role in ("detective", "hero"):
            out["reload"] = round(max(0.0, player.reload_until - moment), 1)
        return out
''',
'''        elif role in ("detective", "hero"):
            out["reload"] = round(max(0.0, player.reload_until - moment), 1)
        if self.tw is not None and self.phase == "active" and self.in_play(player):
            act = player.extra.get("act")
            here = None if act or self.held_still(player) else self.tw.what_here(player, moment)
            if act:
                out["act"] = {"p": round(min(1.0, act["t"] / max(0.01, act["need"])), 2), "l": act["label"]}
            elif here is not None and here[3]:
                out["here"] = here[3]
            pace = self.move_scale(player)
            if pace != 1.0:
                out["pace"] = round(pace, 2)
            if not self.tw.can_jump(player):
                out["nojump"] = 1
            own = self.tw.me(player)
            if own:
                out["tw"] = own
        return out
'''),
# ---- what the bots make of things
('''    def _suspect(self, bot: Player, who: Player, amount: float, moment: float,
                 sure: bool = False) -> None:
        if bot is who or self.is_murderer(bot) and self.is_murderer(who):
            return
        sus = self._mind(bot)["sus"]
''',
'''    def _suspect(self, bot: Player, who: Player, amount: float, moment: float,
                 sure: bool = False, how: str = "") -> None:
        if bot is who or self.is_murderer(bot) and self.is_murderer(who):
            return
        if self.tw is not None:
            made = self.tw.believe(bot, who, 1.0 if sure else amount, how)
            if made <= 0.0:
                return
            sure, amount = sure and made >= 1.0, made
        sus = self._mind(bot)["sus"]
'''),
('''            mind = self._mind(w)
            mind["fled_from"] = list(murderer.pos)
            mind["scared"] = moment
            if masked:
                # somebody in a mask: no telling who, only that it happened
                self.callout(w.brain, ["someone in a mask did it", "a MASK stabbed them",
                                       "RUN its a mask", "murder!! cant see who"], "masked",
                             chance=0.7, every=40.0)
                continue
            self._suspect(w, murderer, 1.0, moment, sure=True)
            if not self.armed(w):
                lines = [line.format(name=murderer.username) for line in SEEN_LINES]
                if self.callout(w.brain, lines, "seen%d" % murderer.pid, chance=0.9, every=60.0):
                    # everybody heard it: the other bots believe it, mostly
                    # (hearsay alone is not quite enough for a careful
                    # detective to shoot on)
                    for other in self.players.values():
                        if other.brain is not None and other is not w and other is not murderer:
                            self._suspect(other, murderer, 0.4 + 0.3 * self.pct("trust"), moment)
''',
'''            mind = self._mind(w)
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
'''),
('''                    if math.dist(k.pos, bot.pos) < 60.0:
                        self._suspect(bot, k, 0.45, moment)
''',
'''                    if math.dist(k.pos, bot.pos) < 60.0:
                        self._suspect(bot, k, 0.45, moment, how="hint")
'''),
('''                    if other is not None and other is not bot:
                        self._suspect(bot, other, 0.26, moment)
            elif kind == "glimpse":
                for k in killers:
                    self._suspect(bot, k, 1.0, moment, sure=True)
''',
'''                    if other is not None and other is not bot:
                        self._suspect(bot, other, 0.26, moment, how="hint")
            elif kind == "glimpse":
                for k in killers:
                    self._suspect(bot, k, 1.0, moment, sure=True, how="hint")
'''),
('''                if self.line_of_sight([bot.pos[0], bot.pos[1] + EYE_HEIGHT, bot.pos[2]], eye_m):
                    self._suspect(bot, m, 0.9, moment)
''',
'''                if self.line_of_sight([bot.pos[0], bot.pos[1] + EYE_HEIGHT, bot.pos[2]], eye_m):
                    self._suspect(bot, m, 0.9, moment, how="knife")
'''),
('''        role = self.role(p)
        if self._twist_hook("bot", brain, role):
            return                          # the twist has this bot's turn
        if role == "murderer":
''',
'''        role = self.role(p)
        if self._twist_hook("bot", brain, role):
            return                          # the twist has this bot's turn
        if self.tw is not None and self._bot_twist(brain, role):
            return                          # keeping clear of it, or an errand of its
        if role == "murderer":
'''),
('''    # ---- shared
    def _go(self, brain, point: Sequence[float], key: str) -> None:
''',
'''    def _bot_twist(self, brain, role: str) -> bool:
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
        there = math.hypot(at[0] - p.pos[0], at[2] - p.pos[2]) <= float(job.get("r", 2.5)) and \\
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
        return bool(mind.get("for_gun")) or engine.now() - mind.get("scared", -99.0) < 6.0 or \\
            (threat is not None and sure >= 0.7 and math.dist(threat.pos, p.pos) < 45.0)

    # ---- shared
    def _go(self, brain, point: Sequence[float], key: str) -> None:
'''),
# ---- the graph as this case has it
('''        nav = getattr(self.host, "nav", None)
        if nav is None or not nav.ready:
            return True
        cache = getattr(self, "_reach_for", None)
''',
'''        nav = self._nav()
        if nav is None or not nav.ready:
            return True
        cache = getattr(self, "_reach_for", None)
'''),
('''            node = nav.nearest(q, 2)
            found = node >= 0 and abs(nav.py[node] - q[1]) < 2.5 and \\
                math.hypot(nav.px[node] - q[0], nav.pz[node] - q[2]) < 4.5
            cache[1][key] = found
''',
'''            node = nav.nearest(q, 2)
            found = node >= 0 and abs(nav.py[node] - q[1]) < 2.5 and \\
                math.hypot(nav.px[node] - q[0], nav.pz[node] - q[2]) < 4.5
            if found and self.walk_now is not None and self.walk_all[node] and not self.walk_now[node]:
                found = False               # a switched solid is in the way of it
            cache[1][key] = found
'''),
('''        nav = getattr(self.host, "nav", None)
        if nav is None or not getattr(nav, "ready", False):
            return None
        ix, iz = nav.column(pos[0], pos[2])
''',
'''        nav = self._nav()
        if nav is None or not getattr(nav, "ready", False):
            return None
        ix, iz = nav.column(pos[0], pos[2])
'''),
('''        nav = getattr(self.host, "nav", None)
        if nav is None or not nav.ready:
            return list(point)
''',
'''        nav = self._nav()
        if nav is None or not nav.ready:
            return list(point)
'''),
('''            step = [p.pos[0] + math.sin(a) * r, p.pos[1], p.pos[2] + math.cos(a) * r]
            nav = getattr(self.host, "nav", None)
''',
'''            step = [p.pos[0] + math.sin(a) * r, p.pos[1], p.pos[2] + math.cos(a) * r]
            nav = self._nav()
'''),
('''                 target.pos[2] + math.cos(a) * standoff]
            nav = getattr(self.host, "nav", None)
''',
'''                 target.pos[2] + math.cos(a) * standoff]
            nav = self._nav()
'''),
('''        spot = [friend.pos[0] + math.sin(a) * 5.5, friend.pos[1], friend.pos[2] + math.cos(a) * 5.5]
        nav = getattr(self.host, "nav", None)
''',
'''        spot = [friend.pos[0] + math.sin(a) * 5.5, friend.pos[1], friend.pos[2] + math.cos(a) * 5.5]
        nav = self._nav()
'''),
# ---- names in the bots' mouths
('''            self.callout(brain, ["im watching you %s" % threat.username, "%s is sus" % threat.username,
                                 "why is %s following people" % threat.username], "watch%d" % threat.pid,
                         chance=0.3, every=60.0)
''',
'''            who = self.name_of(threat)
            self.callout(brain, ["im watching you %s" % who, "%s is sus" % who,
                                 "why is %s following people" % who], "watch%d" % threat.pid,
                         chance=0.3, every=60.0)
'''),
('''                self.callout(brain, ["dont move %s" % target.username, "its you", "i know it was you",
''',
'''                self.callout(brain, ["dont move %s" % self.name_of(target), "its you", "i know it was you",
'''),
# ---- the language model's picture, and the tests
('''        lines.append("Case file: %d clues, hints so far: %s." % (self.case, ", ".join(self.hints) or "none"))
        return lines
''',
'''        lines.append("Case file: %d clues, hints so far: %s." % (self.case, ", ".join(self.hints) or "none"))
        if self.tw is not None:
            if self.tw.title and self.twist["on"]:
                lines.append("Right now: %s." % self.tw.title)
            lines.extend(self.tw.context())
        return lines
'''),
('''    def observe(self) -> Dict[str, Any]:
        return {"roles": dict(self.roles), "case": self.case}

    def selftest(self, result: Dict[str, Any]) -> List[Tuple[str, bool, Any]]:
        c = self.counts
        return [
            ("murders happen", c["murders"] >= 2, dict(c)),
            ("murderers get caught", c["caught"] >= 1, c["caught"]),
            ("clues fill the case file", c["clues"] >= 6, c["clues"]),
            ("the case file gives hints", c["hints"] >= 1, c["hints"]),
        ]
''',
'''    def observe(self) -> Dict[str, Any]:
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
'''),
]
