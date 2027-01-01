"""The rules the White Glove Club brings: the Great Shuffle, the vanishing
cabinets, and the card every guest carries.

**The cards.**  When the case starts every guest is dealt a playing card,
pinned to them for as long as it lasts and read by anybody who comes close.
It is the one thing about them the shuffle does not touch.  Now and then a
clue says something about the murderer's -- red or black, high or low, its
suit -- and that goes on the case file too.

**The Great Shuffle.**  The cymbal, a cloud of cards, and every guest wears
the next one's face and answers to their name; half way through the pack is
cut, and everybody changes again.  What a witness saw is somebody's face,
not somebody -- unless they were near enough to read the card.

**The cabinets** always work: in at one and out of its twin, the way it
faces, in a puff of smoke.  There are four pairs (the ``cabinet`` marks, each
with its ``suit``).  A cabinet will not take the same guest straight back.
Bots run for one with a murderer behind them, take one as a short cut, and
the murderer finds them as handy as anybody.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional

from .... import instance as engine
from ...whodunit_twists import Twist, flat, register

SUITS = ("spade", "heart", "diamond", "club")
RANKS = ("A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K")
SIGNS = "\u2660\u2665\u2666\u2663"
IN_REACH = 2.6             # this near the middle of a cabinet is in it
REST = 3.0                 # seconds before the cabinets take the same guest again
PIN = 14.0                 # how near a card can be read from
CUT = 14.0                 # seconds into the shuffle the pack is cut
TELLS = (3, 7, 12)         # the clues that say something about the murderer's card


def sign(card: int) -> str:
    """A card's number (0..51: spades, hearts, diamonds, clubs) as it is
    printed: "7" and its suit."""
    return RANKS[card % 13] + SIGNS[card // 13]


def red(card: int) -> bool:
    return card // 13 in (1, 2)


def high(card: int) -> bool:
    return card % 13 >= 7      # an eight or better


@register
class Shuffle(Twist):
    kind = "shuffle"
    title = "the Great Shuffle"
    every, lasts, warns = (34.0, 46.0), 28.0, 5.0
    badge = "wd_shuffle"
    tests = (
        ("every guest is dealt a card of their own", lambda c: c.get("cab_dealt", 0) >= 8, lambda c: c.get("cab_dealt", 0)),
        ("the pack is shuffled, and cut", lambda c: c.get("cab_shuffles", 0) >= 1 and c.get("cab_cuts", 0) >= 1,
         lambda c: (c.get("cab_shuffles", 0), c.get("cab_cuts", 0))),
        ("nobody is themselves in the shuffle", lambda c: c.get("cab_own_face", 0) == 0, lambda c: c.get("cab_own_face", 0)),
        ("guests go in at one cabinet and out of its twin", lambda c: c.get("cab_vanished", 0) >= 3,
         lambda c: c.get("cab_vanished", 0)),
        ("a clue says something of the murderer's card", lambda c: c.get("cab_tells", 0) >= 1,
         lambda c: c.get("cab_tells", 0)),
    )

    # =============================================================== the case
    def setup(self, area, extra, points):
        self.cabs: List[Dict[str, Any]] = [dict(m) for m in points.get("cabinet") or []]
        for cab in self.cabs:
            cab["twin"] = next((o for o in self.cabs if o is not cab and o.get("suit") == cab.get("suit")), None)
        self.cards: Dict[int, int] = {}            # pid -> 0..51
        self.known: List[str] = []                 # what the clues have said of the murderer's
        self.found_clues = 0
        self.rest: Dict[int, float] = {}
        self.cut_at = 0.0
        self.read: Dict[int, Dict[int, float]] = {}    # bot pid -> whose card it has read, and when
        self.knew: Dict[int, int] = {}             # bot pid -> the murderer it saw by their card
        self.next_look = 0.0
        # what keeps the bots off the banisters is there for their map only
        if self.solid_keys("vault"):
            self.solids("vault", False)

    def live(self, moment):
        pack = list(range(52))
        self.rng.shuffle(pack)
        for p in self.guests():
            self.cards[p.pid] = pack.pop()
        self.count("cab_dealt", len(self.cards))
        self.refresh()

    # ============================================================ the shuffle
    def warn(self, moment):
        self.say("roll")

    def on(self, moment):
        self.cut_at = moment + CUT
        self.count("cab_shuffles")
        self._deal_faces()
        self.say("shuffle")
        self.event("wd_cabinet_shuffled")

    def run(self, playing, dt, moment):
        if self.cut_at and moment >= self.cut_at:
            self.cut_at = 0.0
            self.count("cab_cuts")
            self._deal_faces()
            self.say("cut")

    def off(self, moment):
        self.faces({})
        self.say("back")
        # who read the card on the one with the knife knows who that was,
        # whatever face they had on
        for pid, killer in self.knew.items():
            bot, who = self.player(pid), self.player(killer)
            if bot is not None and who is not None:
                self.suspect(bot, who, 0.85)
        self.knew = {}

    def _deal_faces(self) -> None:
        """Everybody still in it takes the face of the next, round the table."""
        ids = [p.pid for p in self.guests()]
        if len(ids) < 2:
            return
        self.rng.shuffle(ids)
        seen_as = dict(zip(ids, ids[1:] + ids[:1]))
        self.count("cab_own_face", sum(1 for a, b in seen_as.items() if a == b))
        self.faces(seen_as)

    # =========================================================== the cabinets
    def tick(self, playing, dt, moment):
        for p in playing:
            if moment < self.rest.get(p.pid, 0.0):
                continue
            for cab in self.cabs:
                if cab["twin"] is not None and flat(p.pos, cab["p"]) < IN_REACH and -1.0 < p.pos[1] - cab["p"][1] < 4.0:
                    self._vanish(p, cab, moment)
                    break
        if moment >= self.next_look:
            self.next_look = moment + 0.7
            self._read_cards(playing, moment)

    def _vanish(self, player, cab, moment) -> None:
        twin = cab["twin"]
        self.rest[player.pid] = moment + REST
        self.teleport(player, list(twin["out"]), yaw=float(twin.get("yaw", 0.0)), fx="cabinet")
        self.count("cab_vanished")
        self.score(player, stat="vanished", badge="wd_vanish")
        self.say("vanish", a=cab.get("key"), b=twin.get("key"), id=player.pid)
        if player.brain is not None:
            mind = self.w._mind(player)
            mind.pop("cab_to", None)
            mind.pop("flee_to", None)
        # whoever was close enough to see them go talks about it
        self.event("wd_cabinet_vanished", player)

    # ============================================================== the cards
    def _read_cards(self, playing, moment) -> None:
        """Which cards each bot has been near enough to read."""
        for bot in playing:
            if bot.brain is None or self.is_murderer(bot):
                continue
            seen = self.read.setdefault(bot.pid, {})
            for other in playing:
                if other is not bot and other.pid not in seen and other.pid in self.cards and \
                        math.dist(other.pos, bot.pos) < PIN * (0.5 + 0.5 * bot.brain.skill) and self.sees(bot.pos, other.pos):
                    seen[other.pid] = moment
                    if self.known and self._fits(self.cards[other.pid]):
                        self.suspect(bot, other, self._weight())

    def _fits(self, card: int) -> bool:
        """Could ``card`` be the murderer's, by what the clues have said?"""
        for fact in self.known:
            if fact in ("red", "black") and red(card) != (fact == "red"):
                return False
            if fact in ("high", "low") and high(card) != (fact == "high"):
                return False
            if fact in SUITS and SUITS[card // 13] != fact:
                return False
        return True

    def _weight(self) -> float:
        return (0.0, 0.04, 0.12, 0.3)[min(3, len(self.known))]

    def clue(self, player, clue) -> Optional[str]:
        self.found_clues += 1
        killers = self.killers()
        if self.found_clues not in TELLS or not killers or killers[0].pid not in self.cards:
            return None
        card = self.cards[killers[0].pid]
        n = len(self.known)
        if n == 0:
            fact, words = ("red", "a red one") if red(card) else ("black", "a black one")
        elif n == 1:
            fact, words = ("high", "an eight or better") if high(card) else ("low", "a seven or under")
        else:
            fact = SUITS[card // 13]
            words = "a %s" % SUITS[card // 13]
        self.known.append(fact)
        self.count("cab_tells")
        self.refresh()
        self.event("wd_cabinet_card", what=words)
        # the bots go back over the cards they have read
        for bot in self.guests():
            if bot.brain is None or self.is_murderer(bot):
                continue
            for pid in self.read.get(bot.pid, ()):
                other = self.player(pid)
                if other is not None and pid in self.cards and self._fits(self.cards[pid]):
                    self.suspect(bot, other, self._weight())
        return "A torn corner of a playing card: the murderer's is %s" % words

    def hint(self, kind, msg, killers) -> None:
        # what the file knows in the shuffle, it knows by the names people
        # have on just now; but it has seen their cards as well
        if kind == "suspects" and self.on_now:
            real = {p.username: p for p in self.guests()}
            names = []
            for name in msg.get("names") or []:
                p = real.get(name)
                if p is not None:
                    name = self.name(p)
                    if p.pid in self.cards:
                        name += " " + sign(self.cards[p.pid])
                names.append(name)
            msg["names"] = names
            msg["sub"] = "By the names they have on just now: %s" % ", ".join(names)

    def body(self, body, victim, murderer):
        """The card they carried lies on them, face up."""
        return {"c": self.cards[victim.pid]} if victim.pid in self.cards else None

    # ============================================================ the screens
    def hud(self) -> Dict[str, Any]:
        return {"c": {str(pid): card for pid, card in self.cards.items()}, "known": list(self.known)}

    def context(self) -> List[str]:
        lines = ["Every guest has a playing card pinned to them that never changes; vanishing cabinets in four pairs "
                 "carry you across the club."]
        if self.known:
            lines.append("The murderer's card, so far: %s." % ", ".join(self.known))
        if self.on_now:
            lines.append("It is the Great Shuffle: every face and name is somebody else's.")
        return lines

    # =============================================================== the bots
    def witness(self, bot, murderer):
        """A face is what they saw; near enough, the card as well."""
        if self.on_now and murderer.pid in self.cards and math.dist(bot.pos, murderer.pos) < PIN and \
                bot.brain is not None and bot.brain.rng.random() < 0.35 + 0.5 * bot.brain.skill:
            self.knew[bot.pid] = murderer.pid
        return murderer

    def _handy(self, pos, reach: float) -> List[Dict[str, Any]]:
        return [c for c in self.cabs if c["twin"] is not None and flat(c["p"], pos) < reach and abs(c["p"][1] - pos[1]) < 3.0]

    def flee(self, brain, role):
        """A murderer at their heels: the nearest cabinet that is not past them."""
        p = brain.p
        if role == "murderer" or engine.now() < self.rest.get(p.pid, 0.0):
            return None
        who, sure = self.w.prime_suspect(p)
        if who is None or sure < 0.7 or math.dist(who.pos, p.pos) > 34.0:
            return None
        best, best_d = None, 1e9
        for cab in self._handy(p.pos, 40.0):
            d = flat(cab["p"], p.pos)
            if d < flat(cab["p"], who.pos) - 4.0 and d < best_d:
                best, best_d = cab, d
        if best is None:
            return None
        self._walk_in(brain, best, best_d)
        return list(best["p"]), "making for a vanishing cabinet"

    def job(self, brain, role):
        """A short cut: when where they are going is a long way round, and a
        cabinet's twin is close to it."""
        p = brain.p
        mind = self.w._mind(p)
        spot = mind.get("spot")
        if spot is None or engine.now() < self.rest.get(p.pid, 0.0):
            mind.pop("cab_to", None)
            return None
        key = (round(spot[0]), round(spot[1]), round(spot[2]))
        choice = mind.get("cab_to")
        if choice is None or choice[0] != key:
            cab = None
            direct = flat(p.pos, spot) + 4.0 * abs(p.pos[1] - spot[1])
            for c in self._handy(p.pos, 46.0):
                out = c["twin"]["out"]
                way = flat(p.pos, c["p"]) + flat(out, spot) + 4.0 * abs(out[1] - spot[1])
                if way + 14.0 < direct:
                    direct, cab = way + 14.0, c
            # (some would sooner take the stairs)
            if cab is not None and brain.rng.random() > 0.55 + 0.4 * brain.t("chaos", 0.08):
                cab = None
            choice = mind["cab_to"] = (key, cab)
        cab = choice[1]
        if cab is None or abs(cab["p"][1] - p.pos[1]) > 3.0:
            return None
        self._walk_in(brain, cab, flat(cab["p"], p.pos))
        return {"at": list(cab["p"]), "into": True, "r": 5.0, "key": "cab%s" % cab.get("key"), "say": "stepping into a cabinet"}

    def _walk_in(self, brain, cab, d: float) -> None:
        if d < 9.0:
            self.callout(brain, ["watch this", "in here", "back in a second", "does this thing work"], "cabinet", chance=0.12, every=90.0)
