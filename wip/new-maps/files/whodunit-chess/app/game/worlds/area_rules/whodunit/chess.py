"""Chateau d'Echecs: castling.

The great clock over the gate has two dials, and while it is struck the rules
of the game are everybody's: every few seconds two guests, wherever they are,
change places -- each stands exactly where the other stood, and only those two
are told, a breath before it happens.  The murderer is in it more often than
chance would have it.  Who changed with whom is no secret: everybody hears of
it, and a good detective keeps count.

Out on the Board the count's last game plays itself out at the same time, one
half-move to a castling: the queen goes to b8 with check, the knight takes her
(she turns up in the Box under the house), the rook comes down the d file, and
the black king falls over.  The great pieces are solid where they stand and
shove whoever is in their way.

Anybody may strike the clock themselves, at the plungers in the chamber over
the gate -- and the Automaton knows how long it will be until the next time."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from .... import instance as engine
from ...whodunit_twists import Twist, flat, r2, register

GAP = 5.0                                  # seconds from one pair to the next
NOTICE = 1.5                               # ...and how long before it the two are told
FRESH = 8.0                                # a castling is this fresh: the badge
OFTEN = 0.45                               # how many of the pairs have a murderer in them
APART = 26.0                               # no point in changing places with a neighbour
SHOVE = 7.0                                # a great piece clears this much round itself
FALLS = 0.9                                # the king, after the last move
REST = 16.0                                # how long after a castling the clock is stiff
STRIKE = ("strike", 0, 1.2, "strike the great clock")
CHALLENGE = ("play", 0, 0.5, "make a move against the Automaton")
REPLIES = ("Knight to f6", "Bishop takes h7", "Castles, naturally", "Pawn to e4", "Queen takes f7", "Rook to d8",
           "En passant", "It offers a draw", "It sighs, in brass")


@register
class Castling(Twist):
    kind = "castling"
    title = "the castling"
    every, lasts, warns = (30.0, 38.0), 22.0, 5.0
    shadows = False
    tests = (("pairs of guests are castled", lambda c: c.get("chess_swaps", 0) >= 6, lambda c: c.get("chess_swaps", 0)),
             ("each stands where the other stood", lambda c: not c.get("chess_astray", 0), lambda c: c.get("chess_astray", 0)),
             ("the count's game plays itself on", lambda c: c.get("chess_moves", 0) >= 3, lambda c: c.get("chess_moves", 0)))

    # ============================================================ the case
    def setup(self, area: Dict[str, Any], extra: Dict[str, Any], points: Dict[str, List[Dict[str, Any]]]) -> None:
        self.moves: List[Dict[str, Any]] = list(extra.get("moves") or [])
        self.clocks, self.machines, self.plain = self.marks("clock"), self.marks("automaton"), self.marks("plain")
        self.done = 0                                  # half-moves of the count's game played
        self.glide: Optional[Tuple[Dict[str, Any], float]] = None
        self.king_falls = 0.0
        self.calls = 0                                 # castlings called so far
        self.next_pair = 0.0
        self.pair: Optional[Tuple[int, int, float]] = None
        self.last: Set[int] = set()
        self.log: List[int] = []                       # the last two, in order
        self.fresh: Dict[int, float] = {}              # pid -> when they were last castled
        self.ready = float("inf")                      # when the clock can be struck (again)
        self.card = 0.0                                # ...and the Automaton be asked
        self.hand, self.hand_at = 0, float("inf")      # the bot that cannot leave a big button alone

    def live(self, moment: float) -> None:
        self.ready = moment + 6.0
        self._next_hand(moment + self.rng.uniform(12.0, 50.0))

    def _next_hand(self, at: float) -> None:
        bots = [brain.p.pid for brain in self.bots()]
        self.hand, self.hand_at = (self.rng.choice(bots), at) if bots else (0, float("inf"))

    def warn(self, moment: float) -> None:
        self.calls += 1

    def on(self, moment: float) -> None:
        self.next_pair = moment + 1.0
        self.pair = None
        self._play(moment)

    def run(self, playing: List[Any], dt: float, moment: float) -> None:
        if self.pair is None and moment >= self.next_pair and self.left_of_it > NOTICE + 0.3:
            self._pick(playing, moment)

    def off(self, moment: float) -> None:
        self.pair = None
        self.ready = moment + REST
        if self.glide is not None:
            self._land(moment)
        if self.hand_at < moment + REST:
            self._next_hand(moment + REST + self.rng.uniform(0.0, 20.0))

    def tick(self, playing: List[Any], dt: float, moment: float) -> None:
        if self.pair is not None and moment >= self.pair[2]:
            a, b = self.player(self.pair[0]), self.player(self.pair[1])
            self.pair = None
            if a is not None and b is not None and self.on_now and self._fit(a) and self._fit(b):
                self._castle(a, b, moment)
        if self.glide is not None:
            move, since = self.glide
            k = (moment - since) / move["secs"]
            if k >= 1.0:
                self._land(moment)
            else:
                k = k * k * (3.0 - 2.0 * k)
                self._shove(playing, [move["a"][i] + (move["b"][i] - move["a"][i]) * k for i in range(3)], move["hop"])
        if self.king_falls and moment >= self.king_falls:
            self.king_falls = 0.0
            self.solids("bk_e8", False)
            self.solids("bk_down", True)
            self.count("chess_mates")
            self.say("mate")
            self.event("wd_mate")

    # ============================================================ castling
    def _fit(self, player: Any) -> bool:
        return player.alive and not self.w.held_still(player)

    def _pick(self, playing: Sequence[Any], moment: float) -> None:
        """The next two, and a word in the ear of each."""
        ready = [p for p in playing if self._fit(p)]
        killers = [p for p in ready if self.is_murderer(p)]
        others = [p for p in ready if not self.is_murderer(p)]
        pool = killers if killers and self.rng.random() < OFTEN else (others or ready)
        if not pool or len(ready) < 2:
            return
        a = self.rng.choice(pool)
        rest = [p for p in ready if p is not a and {p.pid, a.pid} != self.last] or [p for p in ready if p is not a]
        far = [p for p in rest if flat(p.pos, a.pos) > APART or abs(p.pos[1] - a.pos[1]) > 6.0]
        b = self.rng.choice(far or rest)
        self.pair = (a.pid, b.pid, moment + NOTICE)
        self.next_pair = moment + GAP
        for p in (a, b):
            self.tell(p, "castle", secs=NOTICE)

    def _castle(self, a: Any, b: Any, moment: float) -> None:
        there, here = self.w.standing(b), self.w.standing(a)
        faced = a.yaw
        self.teleport(a, there, b.yaw, "castle")
        self.teleport(b, here, faced, "castle")
        self.count("chess_swaps")
        if flat(a.pos, there) > 0.5 or flat(b.pos, here) > 0.5:
            self.count("chess_astray")
        self.last, self.log = {a.pid, b.pid}, [a.pid, b.pid]
        self.fresh[a.pid] = self.fresh[b.pid] = moment
        self.say("castled", a=a.pid, b=b.pid, p=r2(here), q=r2(there))
        self.event("wd_castle", a, other=self.name(b))
        for p in (a, b):
            if p.brain is not None:
                self.callout(p.brain, CASTLED, "chess_castled", 0.3, 30.0)
        # whoever was standing there sees it done: somebody else, all at once
        for p in self.onlookers(there, but=(a, b))[:2]:
            if p.brain is not None:
                self.callout(p.brain, SEEN, "chess_seen", 0.25, 45.0)

    def killed(self, victim: Any, killer: Optional[Any], weapon: str) -> None:
        if killer is None or self.is_murderer(killer):
            if killer is not None and killer.brain is not None and self.rng.random() < 0.3:
                # blood on its hands, and a way to be somewhere else
                self.hand, self.hand_at = killer.pid, 0.0
            return
        if self.is_murderer(victim):
            moment = max(self.fresh.get(victim.pid, -99.0), self.fresh.get(killer.pid, -99.0))
            if self._now() - moment <= FRESH:
                self.count("chess_castled_out")
                self.score(killer, 0, "castled_out", "wd_castle")

    # ====================================================== the great pieces
    def _play(self, moment: float) -> None:
        """One more half-move of the count's last game."""
        if self.glide is not None or self.done >= len(self.moves):
            return
        move = self.moves[self.done]
        self.glide = (move, moment)
        self.solids(move["from"], False)
        self.say("move", n=self.done)
        self.done += 1
        self.count("chess_moves")

    def _land(self, moment: float) -> None:
        move = self.glide[0]
        self.glide = None
        if self.done == 2:                             # the knight takes the queen
            self.solids("wq_b8", False)
            self.solids("wq_box", True)
        self.solids(move["to"], True)
        self.say("landed", n=self.done - 1)
        if self.done == len(self.moves):
            self.king_falls = moment + FALLS

    def _shove(self, playing: Sequence[Any], at: Sequence[float], hop: float) -> None:
        """Nobody stands in the way of a piece that is moving."""
        for p in playing:
            dx, dz = p.pos[0] - at[0], p.pos[2] - at[2]
            d = (dx * dx + dz * dz) ** 0.5
            if d >= SHOVE or abs(p.pos[1] - at[1]) > 9.0 or hop and self.glide[1] + 1.2 > self._now():
                continue
            if self._now() - p.extra.get("chess_shoved", -9.0) < 0.35:
                continue
            p.extra["chess_shoved"] = self._now()
            d = d or 1.0
            self.push(p, dx / d * 30.0, dz / d * 30.0, 9.0, 0.3)

    @staticmethod
    def _now() -> float:
        return engine.now()

    # ================================================= the clock, by hand
    def _stiff(self, moment: float) -> bool:
        return self.on_now or self.coming or moment < self.ready

    def what_here(self, player: Any, moment: float) -> Optional[Tuple[str, Any, float, str]]:
        for at in self.clocks:
            if self.near(player, at, 6.0):
                return None if self._stiff(moment) else STRIKE
        for at in self.machines:
            if self.near(player, at, 4.0) and moment >= self.card:
                return CHALLENGE
        return None

    def do(self, player: Any, kind: str, key: Any, moment: float) -> None:
        if kind == "strike" and not self._stiff(moment):
            self.ready = moment + REST
            self.w.twist["next"] = moment + float(self.extra_of("twist_warn", self.warns))
            self.count("chess_strikes")
            self.score(player, 0, "struck", "wd_struck")
            self.say("struck", id=player.pid)
            self.event("wd_struck", player)
            if player.pid == self.hand:
                self._next_hand(moment + 70.0)
        elif kind == "play":
            # it loses on purpose now and then, and it can tell the time
            self.card = moment + 6.0
            self.count("chess_cards")
            soon = self.w.twist["next"] - moment
            word = "CASTLING NOW" if self.on_now else ("CASTLING IN %d SECONDS" % max(1, round(soon)) if soon < 999 else "")
            self.say("machine", id=player.pid)
            self.tell(player, "card", reply=self.rng.choice(REPLIES), word=word)

    def extra_of(self, key: str, otherwise: Any) -> Any:
        value = (self.area.get("extra") or {}).get(key)
        return otherwise if value is None else value

    # ====================================================== the case file
    def hint(self, kind: str, msg: Dict[str, Any], killers: List[Any]) -> None:
        if kind == "seen" and (self.on_now or self.coming):
            msg["sub"] = "Seen in %s -- but the great clock is running: for how long?" % (msg.get("where") or "the chateau")

    # ======================================================== the clients
    def hud(self) -> Dict[str, Any]:
        out: Dict[str, Any] = {"d": self.done}
        if self.log and self._now() - max(self.fresh.values()) < 12.0:
            out["l"] = self.log
        return out

    # =========================================================== the bots
    def job(self, brain: Any, role: str) -> Optional[Dict[str, Any]]:
        p, moment = brain.p, self._now()
        if p.pid == self.hand and moment >= self.hand_at and self.clocks and not self._stiff(moment):
            return {"at": self.clocks[0], "r": 3.0, "act": True, "key": "chess_clock", "say": "on the way up to strike the great clock"}
        if role == "murderer" or not self.plain or not (self.on_now or self.coming):
            return None
        # some would rather be out on the Board, in plain view, while it lasts
        mind = self.w._mind(p)
        if mind.get("chess_call") != self.calls:
            mind["chess_call"] = self.calls
            near = min(flat(p.pos, at) for at in self.plain)
            wary = 0.22 + brain.t("jumpy", 0.2) * 0.5
            mind["chess_plain"] = self.rng.choice(self.plain) if near < 70.0 and self.rng.random() < wary else None
        at = mind.get("chess_plain")
        return {"at": at, "r": 5.0, "key": "chess_plain", "say": "standing out on the Board, in plain view"} if at else None

    def context(self) -> List[str]:
        out = []
        if self.on_now:
            out.append("The great clock has been struck: every few seconds two guests change places, and the murderer may be one of them.")
        names = [p.username for p in map(self.player, self.log) if p is not None]
        if len(names) == 2:
            out.append("The last two to be castled were %s and %s." % tuple(names))
        return out

    def observe(self) -> Dict[str, Any]:
        return {"half_moves": self.done, "castlings": self.w.counts.get("chess_swaps", 0)}


CASTLED = ("where am i now", "ok i was somewhere else a second ago", "castled. great.", "who did i swap with", "wrong side of the house now",
           "i was in the middle of something!!", "that clock i swear")
SEEN = ("someone just turned into someone else", "they swapped right in front of me", "ok who is THAT now", "poof. different person.")
