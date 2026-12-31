"""Speech events: things that happen in a round that bots talk about.

A flag stolen from under a team's nose, a capture, the cart reaching a
checkpoint, somebody finishing their restaurant: these are what people in a
round actually talk about, so each one raises the chance that the bots in
that round say something -- and gives the ones that do the context to say it
from where they stand. Losing your flag and grabbing theirs are the same event
seen from opposite teams, and the model is told which side of it the bot is
on.

The game host reports every event from a round a real player is in (the
same channel its chat goes over). This module is the catalogue: which events
exist in which worlds, how each reads from a given bot's point of view, whose
reaction it is most likely to be, and a few canned lines per event for when
the language model is unavailable.

Nothing here decides *whether* anyone speaks -- the chance for each event is
a setting on the Speech Events subtab, and the chat relay rolls it.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

CAPTURES = ("capture_the_flag", "blackout_relay")
RELAY = ("blackout_relay",)
PAYLOAD = ("fortress_team_2",)
TYCOON = ("burger_tycoon",)
SURVIVAL = ("last_light",)
ROUNDS = ("capture_the_flag", "blackout_relay", "fortress_team_2")
ALL = ("capture_the_flag", "blackout_relay", "fortress_team_2", "burger_tycoon",
       "last_light")

# (group id, heading on the Speech Events subtab)
GROUPS = [
    ("all", "Every world"),
    ("rounds", "Rounds: Capture The Flag, Blackout Relay, Fortress Team 2"),
    ("captures", "Capture The Flag and Blackout Relay"),
    ("relay", "Blackout Relay only"),
    ("payload", "Fortress Team 2"),
    ("tycoon", "Burger Tycoon"),
    ("survival", "Last Light"),
]
GROUP_WORLDS = {"all": ALL, "rounds": ROUNDS, "captures": CAPTURES,
                "relay": RELAY, "payload": PAYLOAD, "tycoon": TYCOON,
                "survival": SURVIVAL}

# The event worlds (app/models/event_worlds/): every one has rounds, so the
# round events apply to all of them, and each brings a group of its own.
from ..models import event_worlds as _event_worlds  # noqa: E402

_ARENA = tuple(_event_worlds.ids())
ALL = ALL + _ARENA
ROUNDS = ROUNDS + _ARENA
GROUP_WORLDS["all"] = ALL
GROUP_WORLDS["rounds"] = ROUNDS
GROUPS[1] = ("rounds", "Rounds: Capture The Flag, Blackout Relay, Fortress Team 2"
             + (" and the event worlds" if _ARENA else ""))
for _module in _event_worlds.modules():
    GROUPS.append((_module.WORLD["id"], _module.WORLD["name"]))
    GROUP_WORLDS[_module.WORLD["id"]] = (_module.WORLD["id"],)


class Kind:
    __slots__ = ("id", "label", "group", "chance", "help")

    def __init__(self, kind_id: str, label: str, group: str, chance: int, help: str):
        self.id, self.label, self.group = kind_id, label, group
        self.chance, self.help = chance, help

    @property
    def worlds(self) -> Tuple[str, ...]:
        return GROUP_WORLDS[self.group]


KINDS: List[Kind] = [
    Kind("player_joined", "Someone joins", "all", 30,
         "A real player arrives in the round."),
    Kind("killstreak", "Killing spree", "all", 25,
         "Somebody reaches 3, 5, 8 or 12 kills without dying."),
    Kind("streak_ended", "Spree ended", "all", 30,
         "Somebody on a spree of 3 or more is finally taken down."),
    Kind("round_start", "New round", "rounds", 15,
         "A round begins (and who is attacking, in Fortress Team 2)."),
    Kind("time_low", "Clock running out", "rounds", 30,
         "A minute left in the round."),
    Kind("round_end", "Round over", "rounds", 45,
         "A round is won, lost or drawn."),
    Kind("flag_take", "Flag stolen", "captures", 60,
         "A flag is grabbed from its base."),
    Kind("flag_drop", "Carrier down", "captures", 35,
         "A flag carrier is killed and the flag hits the ground."),
    Kind("flag_return", "Flag returned", "captures", 30,
         "A dropped flag goes back to its base."),
    Kind("flag_capture", "Capture", "captures", 65,
         "A flag is carried home and scored."),
    Kind("lockdown", "Lockdown", "relay", 20,
         "A team whose flag is out falls back to its bunkers."),
    Kind("overtime", "Overtime", "relay", 45,
         "Time is up but a flag is still out."),
    Kind("sudden_death", "Sudden death", "relay", 60,
         "Level at the end: the next capture wins."),
    Kind("relay_area", "New map", "relay", 25,
         "A round is over and the server rolls everybody on to the next map of "
         "Blackout Relay's rotation."),
    Kind("moment", "Map moment", "relay", 22,
         "Something happens on the map itself, to everybody at once: a parade "
         "comes through, the tide turns, the lights go out."),
    Kind("setup_end", "Gates open", "payload", 25,
         "Setup is over and the attackers can push."),
    Kind("checkpoint", "Checkpoint reached", "payload", 45,
         "The cart reaches a checkpoint."),
    Kind("cart_final", "Final stretch", "payload", 40,
         "The cart enters the last part of the track."),
    Kind("tycoon_claim", "Restaurant claimed", "tycoon", 25,
         "Somebody claims an empty plot."),
    Kind("tycoon_build", "Big purchase", "tycoon", 15,
         "An upgrade is bought; dearer ones get talked about more."),
    Kind("tycoon_complete", "Restaurant finished", "tycoon", 55,
         "A restaurant gets its last upgrade."),
    Kind("area", "New area", "survival", 20,
         "A round starts: another go at the same place, or (after three wipes "
         "there) the server shuffles everybody somewhere new."),
    Kind("wave_start", "Wave incoming", "survival", 12,
         "A wave of infected begins (and any twist it comes with)."),
    Kind("wave_clear", "Wave cleared", "survival", 20,
         "The last infected of a wave goes down."),
    Kind("tank", "Tank!", "survival", 55,
         "A Tank arrives, every fifth wave."),
    Kind("tank_down", "Tank down", "survival", 50,
         "The Tank is finally killed."),
    Kind("downed", "Survivor down", "survival", 30,
         "Somebody is downed and needs picking up."),
    Kind("revived", "Revive", "survival", 25,
         "Somebody picks a downed teammate back up."),
    Kind("pinned", "Pinned", "survival", 35,
         "A Leaper pins somebody to the ground."),
    Kind("save", "Shoved off", "survival", 25,
         "Somebody knocks a Leaper off a pinned teammate."),
    Kind("lure", "Lure rung", "survival", 25,
         "Somebody sets off the area's bell, siren or horn."),
    Kind("wipe", "Wiped", "survival", 50,
         "Everybody is dead: the round is over (the third at one place shuffles "
         "the map)."),
    Kind("special", "Special spotted", "survival", 30,
         "Somebody sees a special infected (a Bomber, a Spitter...) and where."),
    Kind("swarmed", "Swarmed", "survival", 30,
         "Eight or more infected are on one survivor."),
    Kind("last_stand", "Last one standing", "survival", 60,
         "Everybody else is down or dead: one survivor left on their feet."),
    Kind("few_left", "Last few infected", "survival", 20,
         "The wave is down to its last three; time to hunt them."),
    Kind("record", "New best wave", "survival", 45,
         "The team clears a wave further than this server has got before."),
    Kind("split", "Going solo", "survival", 15,
         "Somebody wanders off on their own to look round."),
    Kind("regroup", "Regroup", "survival", 20,
         "The team is scattered and somebody calls everyone together."),
    Kind("high_ground", "High ground", "survival", 15,
         "A squad takes a roof, a deck or a tower to hold."),
    Kind("ammo_low", "Out of ammo", "survival", 15,
         "Somebody runs dry mid-wave and goes for a crate."),
    Kind("clutch", "Clutch revive", "survival", 45,
         "A revive under heavy fire, or by one of the last ones standing."),
    Kind("barrel", "Barrel blast", "survival", 30,
         "A fuel barrel takes out a pack of infected at once."),
    Kind("biled", "Covered in bile", "survival", 25,
         "A Bloater bursts on somebody and the horde comes for them."),
    Kind("piece", "Set piece", "survival", 30,
         "A place's own set piece is set off: a flood, a train, an avalanche."),
    Kind("piece_haul", "Set piece pays off", "survival", 35,
         "A set piece takes out a pack of infected."),
]
# each event world's own events, named with its prefix ("rr_brake")
KIND_WORLD: Dict[str, Any] = {}
for _module in _event_worlds.modules():
    for _spec in getattr(_module, "SPEECH", []):
        KINDS.append(Kind(_spec[0], _spec[1], _module.WORLD["id"], _spec[2], _spec[3]))
        KIND_WORLD[_spec[0]] = _module

# and the events the newer maps of Last Light and Blackout Relay bring with
# them, on their cards (app/models/world_areas/)
from ..models import world_areas as _world_areas  # noqa: E402


class _Cards:
    """A world's newer maps, asked what one of their events reads like."""

    def __init__(self, world_id: str) -> None:
        self.world_id = world_id

    def describe(self, kind: str, event: Dict[str, Any], name: str,
                 team: str) -> Optional[Tuple[str, str]]:
        return _world_areas.describe(self.world_id, kind, event, name, team)


_CARD_WORLDS = (("relay", "blackout_relay"), ("survival", "last_light"))
for _group, _world_id in _CARD_WORLDS:
    for _spec in _world_areas.speech(_world_id):
        KINDS.append(Kind(_spec[0], _spec[1], _group, _spec[2], _spec[3]))
        KIND_WORLD[_spec[0]] = _Cards(_world_id)

KINDS_BY_ID: Dict[str, Kind] = {k.id: k for k in KINDS}
DEFAULT_CHANCES: Dict[str, int] = {k.id: k.chance for k in KINDS}


def options() -> List[List[str]]:
    """[id, label, group heading, help] rows for the settings form."""
    headings = dict(GROUPS)
    return [[k.id, k.label, headings[k.group], k.help] for k in KINDS]


def applies(kind: str, world: str) -> bool:
    info = KINDS_BY_ID.get(kind)
    return info is not None and world in info.worlds


# ----------------------------------------------------------- perspectives
# What a bot sees in an event, and how strongly it is likely to want to say
# something about it. Relations: "actor" did it, "ally" is on the team it
# helps, "victim" is on the team it hurts, "neutral" watched it happen.
VOICE = {"actor": 0.7, "ally": 1.0, "victim": 1.15, "neutral": 0.55}


def _score(event: Dict[str, Any], team: str) -> str:
    score = event.get("score") or {}
    if not isinstance(score, dict) or not score:
        return ""
    if team in score:
        other = "blue" if team == "red" else "red"
        return "Score: your team %s %d, %s %d." % (team, int(score.get(team, 0)),
                                                   other, int(score.get(other, 0)))
    return "Score: " + ", ".join("%s %d" % (t, int(v)) for t, v in sorted(score.items())) + "."


def describe(event: Dict[str, Any], name: str, team: str) -> Tuple[str, str]:
    """(what happened, from this bot's side; its relation to it)."""
    kind = event.get("kind", "")
    by = str(event.get("by") or "")
    by_team = str(event.get("by_team") or "")
    flag = str(event.get("team") or "")
    me = by and by == name
    mine = bool(team) and by_team == team
    # an event world reads its own events first (and may read the round
    # events its own way: a free-for-all is won by a person, not a team)
    module = KIND_WORLD.get(kind) or (_event_worlds.by_id(str(event.get("world") or ""))
                                      if event.get("world") else None)
    if module is not None and hasattr(module, "describe"):
        told = module.describe(kind, event, name, team)
        if told:
            return told

    if kind == "flag_take":
        if flag and flag == team:
            return ("An enemy, %s, just grabbed YOUR team's flag from your base." % by, "victim")
        if me:
            return ("You just grabbed the %s team's flag. Now run it home." % flag, "actor")
        if mine:
            return ("Your teammate %s just grabbed the enemy flag." % by, "ally")
        return ("%s just took the %s flag." % (by, flag), "neutral")
    if kind == "flag_drop":
        carrier = by or "the carrier"
        if flag and flag == team:
            return ("%s, the enemy carrying your flag, went down. Your flag is on "
                    "the ground; touching it sends it home." % carrier, "ally")
        if me:
            return ("You got killed carrying the %s flag and dropped it." % flag, "actor")
        if team and by_team == team:
            return ("Your teammate %s was killed carrying the enemy flag and dropped it."
                    % carrier, "victim")
        return ("%s dropped the %s flag." % (carrier, flag), "neutral")
    if kind == "flag_return":
        if flag and flag == team:
            if me:
                return ("You just returned your team's flag to base.", "actor")
            if by:
                return ("%s returned your team's flag to base." % by, "ally")
            return ("Your team's flag went back to base on its own.", "ally")
        if flag:
            return ("The %s team got their flag back to base." % flag, "victim")
        return ("A flag went back to base.", "neutral")
    if kind == "flag_capture":
        score = _score(event, team)
        if me:
            return ("You just captured the flag! %s" % score, "actor")
        if mine:
            return ("Your teammate %s just captured the flag! %s" % (by, score), "ally")
        if team:
            return ("The other team scored: %s captured your flag. %s" % (by, score), "victim")
        return ("%s captured a flag. %s" % (by, score), "neutral")
    if kind == "time_low":
        left = int(event.get("left", 60) or 60)
        return ("About %d seconds left in the round. %s" % (left, _score(event, team)), "neutral")
    if kind == "round_end":
        winner = str(event.get("winner") or "")
        reason = str(event.get("reason") or "")
        tail = (" (%s)" % reason) if reason else ""
        if not winner:
            return ("The round just ended in a draw%s." % tail, "neutral")
        if team and winner == team:
            return ("Your team just won the round%s." % tail, "ally")
        if team:
            return ("Your team just lost the round%s." % tail, "victim")
        return ("%s won the round%s." % (winner, tail), "neutral")
    if kind == "round_start":
        attackers = str(event.get("attackers") or "")
        if attackers and team:
            side = "attacking" if attackers == team else "defending"
            return ("A new round is starting; your team is %s." % side, "neutral")
        return ("A new round is starting.", "neutral")
    if kind == "lockdown":
        if not event.get("on"):
            if flag == team:
                return ("Your flag is home, so your team is out of lockdown.", "ally")
            return ("The %s team's lockdown lifted." % flag, "neutral")
        if flag == team:
            return ("Your flag is out, so your team is locked back into its bunkers "
                    "until it comes home.", "victim")
        return ("The %s team lost their flag and is locked into their bunkers." % flag, "ally")
    if kind == "overtime":
        return ("Overtime: the round will not end while a flag is out. %s"
                % _score(event, team), "neutral")
    if kind == "sudden_death":
        return ("Sudden death: the next capture wins the round.", "neutral")
    if kind == "relay_area":
        where = str(event.get("what") or "a new map")
        return ("The server just rolled the next map and moved everybody there: %s. "
                "New flags, new relay, new routes." % where, "neutral")
    if kind == "moment":
        line = str(event.get("line") or "").strip()
        return ("Something is happening on the map right now, for everybody to see: %s.%s"
                % (str(event.get("what") or "a show"), (" " + line) if line else ""), "neutral")
    if kind == "setup_end":
        attackers = str(event.get("attackers") or "")
        if team and attackers == team:
            return ("The gates just opened: your team is attacking, push the cart.", "ally")
        return ("The gates just opened: the attackers are coming, defend.", "victim")
    if kind in ("checkpoint", "cart_final"):
        attackers = str(event.get("attackers") or "")
        where = ("checkpoint %s of %s" % (event.get("n", "?"), event.get("of", "?"))
                 if kind == "checkpoint" else "the final stretch of the track")
        if team and attackers == team:
            return ("Your team just pushed the cart to %s." % where, "ally")
        return ("The attackers just got the cart to %s." % where, "victim")
    if kind in ("tycoon_claim", "tycoon_build", "tycoon_complete"):
        plot = str(event.get("plot") or "a plot")
        mine_plot = bool(team) and str(event.get("plot_id") or "") == team
        if kind == "tycoon_claim":
            if me:
                return ("You just claimed %s." % plot, "actor")
            return ("%s just claimed %s." % (by, plot), "neutral")
        if kind == "tycoon_complete":
            if me or mine_plot:
                return ("Your restaurant, %s, just got its very last upgrade." % plot, "actor")
            return ("%s just finished every upgrade at %s." % (by, plot), "neutral")
        upgrade = str(event.get("upgrade") or "an upgrade")
        progress = "%s of %s upgrades done" % (event.get("built", "?"), event.get("total", "?"))
        if me:
            return ("You just bought %s for %s (%s)." % (upgrade, plot, progress), "actor")
        if mine_plot:
            return ("Your crewmate %s just bought %s for your restaurant (%s)."
                    % (by, upgrade, progress), "ally")
        return ("%s just bought %s for %s (%s)." % (by, upgrade, plot, progress), "neutral")
    if kind in SURVIVAL_KINDS:
        return _survival(kind, event, name, me)
    if kind == "killstreak":
        count = int(event.get("n", 3) or 3)
        if me:
            return ("You are on a %d-kill streak." % count, "actor")
        if mine:
            return ("Your teammate %s is on a %d-kill streak." % (by, count), "ally")
        if team:
            return ("%s on the other team is on a %d-kill streak." % (by, count), "victim")
        return ("%s is on a %d-kill streak." % (by, count), "neutral")
    if kind == "streak_ended":
        victim = str(event.get("victim") or "")
        count = int(event.get("n", 3) or 3)
        if me:
            return ("You just ended %s's %d-kill streak." % (victim, count), "actor")
        if victim and victim == name:
            return ("%s just ended your %d-kill streak." % (by, count), "victim")
        if mine:
            return ("Your teammate %s just ended %s's %d-kill streak." % (by, victim, count), "ally")
        return ("%s just ended %s's %d-kill streak." % (by, victim, count), "neutral")
    if kind == "player_joined":
        if team and by_team:
            side = "your team" if by_team == team else "the other team"
            return ("%s just joined the round, on %s." % (by, side), "neutral")
        return ("%s just joined." % by, "neutral")
    return ("", "neutral")


SURVIVAL_KINDS = ("area", "wave_start", "wave_clear", "tank", "tank_down",
                  "downed", "revived", "pinned", "save", "lure", "wipe",
                  "special", "swarmed", "last_stand", "few_left", "record", "split",
                  "regroup", "high_ground", "ammo_low", "clutch", "barrel", "biled",
                  "piece", "piece_haul")

# what each special does, so a bot can say something that makes sense
SPECIAL_HINTS = {
    "Bloater": "it bursts into bile that draws the horde, so shoot it from range",
    "Bomber": "it wears a dynamite vest; a clean headshot defuses it",
    "Leaper": "it pounces on people and pins them",
    "Brute": "it charges and knocks people over",
    "Spitter": "it spits acid pools you must not stand in",
    "Screamer": "it calls in more infected and enrages the rest",
    "Riot": "it is armoured from the front, shoot it from behind",
    "Plague Captain": "it fires poison bolts and raises the dead",
    "Hive": "it bursts into a swarm of mites",
    "Burrower": "it digs under you and comes up beneath",
    "Ronin": "it deflects bullets with a blade, then dashes in",
}


def _survival(kind: str, event: Dict[str, Any], name: str, me: bool) -> Tuple[str, str]:
    """Last Light: one team against the horde, so everything is "us"."""
    by = str(event.get("by") or "")
    what = str(event.get("what") or "")
    n = int(event.get("n", 0) or 0)
    if kind == "area":
        if event.get("retry"):
            return ("Your team is running %s back: attempt %d of 3 there, from wave "
                    "one." % (what or "the area", max(2, n)), "ally")
        return ("The server just shuffled everybody to %s; the waves start again "
                "from one." % (what or "a new area"), "neutral")
    if kind == "wave_start":
        twist = (" It is a %s." % what) if what else ""
        if event.get("tank"):
            return ("Wave %d is starting, and it is a Tank wave.%s" % (n, twist), "ally")
        return ("Wave %d of infected is starting.%s" % (n, twist), "ally")
    if kind == "wave_clear":
        return ("Your team just cleared wave %d. Time to restock and heal." % n, "ally")
    if kind == "tank":
        return ("A Tank -- a huge boss infected -- just showed up on wave %d." % n, "victim")
    if kind == "tank_down":
        if me:
            return ("You landed the killing shot on the Tank.", "actor")
        return ("The Tank is dead%s." % ((", %s finished it" % by) if by else ""), "ally")
    if kind == "downed":
        if me:
            return ("You just got downed%s and need a teammate to pick you up."
                    % ((" by a " + what) if what else ""), "victim")
        return ("Your teammate %s is down and needs reviving." % by, "victim")
    if kind == "revived":
        if me:
            return ("You just picked %s back up." % what, "actor")
        if what == name:
            return ("%s just revived you." % by, "ally")
        return ("%s picked %s back up." % (by, what), "ally")
    if kind == "pinned":
        if me:
            return ("A %s just pinned you to the ground; you need help." % (what or "Leaper"),
                    "victim")
        return ("%s is pinned by a %s." % (by, what or "Leaper"), "victim")
    if kind == "save":
        if me:
            return ("You shoved a Leaper off a teammate.", "actor")
        return ("%s shoved a Leaper off a teammate." % by, "ally")
    if kind == "lure":
        if me:
            return ("You rang %s to draw the horde away." % what, "actor")
        return ("%s rang %s and the horde is heading for it." % (by, what), "ally")
    if kind == "wipe":
        held = "Everybody died: your team held %s for %d waves." % (what or "the area", n)
        left = int(event.get("left", 0) or 0)
        if left > 0:
            return ("%s You get %d more %s there before the server shuffles the map."
                    % (held, left, "try" if left == 1 else "tries"), "victim")
        nxt = str(event.get("next") or "")
        return ("%s That was the third wipe there, so the server shuffles to %s."
                % (held, nxt or "a new area"), "victim")
    where = str(event.get("where") or "")
    near = (" near %s" % where) if where else ""
    place = (" near %s" % what) if what else ""
    if kind == "special":
        hint = SPECIAL_HINTS.get(what, "")
        hint = (" (%s)" % hint) if hint else ""
        if me:
            return ("You just spotted a %s%s%s." % (what or "special infected", near, hint),
                    "actor")
        return ("%s just called out a %s%s%s." % (by, what or "special infected", near, hint),
                "victim")
    if kind == "swarmed":
        if me:
            return ("You are getting swarmed by the horde%s." % place, "victim")
        return ("Your teammate %s is getting swarmed by the horde%s." % (by, place), "victim")
    if kind == "last_stand":
        if me:
            return ("Everybody else is down or dead: you are the LAST one standing%s." % place,
                    "victim")
        return ("%s is the last survivor still standing%s; everyone else is down or dead."
                % (by, place), "victim")
    if kind == "few_left":
        return ("Only %d infected left in this wave; time to hunt the stragglers." % max(1, n),
                "ally")
    if kind == "record":
        return ("Your team just cleared wave %d, the furthest anyone has got on this server."
                % n, "ally")
    if kind == "split":
        towards = (" towards %s" % what) if what else ""
        if me:
            return ("You just went off on your own to look round%s." % towards, "actor")
        return ("%s just wandered off on their own%s." % (by, towards), "neutral")
    if kind == "regroup":
        if me:
            return ("You told everyone to regroup with you%s." % place, "actor")
        return ("%s is calling everyone to regroup%s." % (by, place), "ally")
    if kind == "high_ground":
        if me:
            return ("Your squad just took the high ground: %s." % (what or "a roof"), "actor")
        return ("%s's squad is holding the high ground: %s." % (by, what or "a roof"), "ally")
    if kind == "ammo_low":
        if me:
            return ("You are nearly out of ammo mid-wave and heading for a crate%s." % place,
                    "victim")
        return ("%s is out of ammo mid-wave%s." % (by, place), "neutral")
    if kind == "clutch":
        if me:
            return ("You just clutch-revived %s with the horde all over you." % what, "actor")
        if what == name:
            return ("%s just clutch-revived you under heavy fire." % by, "ally")
        return ("%s just pulled off a clutch revive on %s under heavy fire." % (by, what), "ally")
    if kind == "barrel":
        if me:
            return ("You blew up a fuel barrel and took out %d infected at once." % n, "actor")
        return ("A fuel barrel%s just blew up %d infected at once."
                % ((" shot by %s" % by) if by else "", n), "ally")
    if kind == "biled":
        if me:
            return ("You just got covered in Bloater bile: every infected is coming for you.",
                    "victim")
        return ("%s just got covered in bile and the horde is going for them." % by, "victim")
    if kind == "piece":
        if me:
            return ("You just set off %s: everybody has to get clear of it." % (what or "the trap"),
                    "actor")
        if by:
            return ("%s just set off %s: get clear of it." % (by, what or "the trap"), "ally")
        return ("%s is coming: get clear of it." % (what[:1].upper() + what[1:]
                                                    if what else "Something"), "ally")
    if kind == "piece_haul":
        took = "%s took out %d infected at once" % (what or "the trap", max(1, n))
        if me:
            return ("You set it off, and %s." % took, "actor")
        return ("%s%s." % (took[:1].upper() + took[1:], (", set off by %s" % by) if by else ""),
                "ally")
    return ("", "neutral")


def voice_weight(event: Dict[str, Any], relation: str) -> float:
    if event.get("kind") == "player_joined":
        return 1.0
    return VOICE.get(relation, 0.5)


def importance(event: Dict[str, Any]) -> float:
    """How much bigger (or smaller) news this one is than the usual of its kind."""
    kind = event.get("kind", "")
    if kind == "tycoon_build":
        # a milkshake machine is small talk; a drive-through is news
        cost = float(event.get("cost", 0) or 0)
        return max(0.3, min(2.0, 0.4 + cost / 2500.0))
    if kind in ("killstreak", "streak_ended"):
        count = int(event.get("n", 3) or 3)
        return 1.0 if count < 5 else (1.4 if count < 8 else 1.8)
    if kind in ("wave_start", "wave_clear"):
        # the tenth wave is news; the second is not
        return max(0.5, min(2.0, 0.4 + int(event.get("n", 1) or 1) * 0.12))
    if kind == "wipe":
        return max(0.8, min(2.0, 0.6 + int(event.get("n", 1) or 1) * 0.1))
    if kind in ("barrel", "piece_haul"):
        return max(0.8, min(2.0, 0.5 + int(event.get("n", 3) or 3) * 0.12))
    if kind == "record":
        return max(1.0, min(2.0, 0.6 + int(event.get("n", 1) or 1) * 0.08))
    return 1.0


# ------------------------------------------------------ canned fall-backs
# Typed when the language model is unavailable, so a round never goes quiet
# about a stolen flag just because the model is busy or down.
CANNED: Dict[Tuple[str, str], List[str]] = {
    ("flag_take", "victim"): ["they have our flag", "flag!!", "stop the carrier",
                              "someone get the flag back", "carrier coming through mid",
                              "defend!!"],
    ("flag_take", "actor"): ["got it", "i have the flag", "cover me", "going home w flag"],
    ("flag_take", "ally"): ["go go go", "escort him", "nice grab", "cover the carrier"],
    ("flag_drop", "ally"): ["flag down, return it", "get our flag", "nice, touch the flag"],
    ("flag_drop", "victim"): ["noo", "pick it up", "so close", "grab it again"],
    ("flag_return", "ally"): ["flag is back", "nice return", "ty"],
    ("flag_return", "victim"): ["ugh", "so close", "again"],
    ("flag_capture", "actor"): ["lets go", "ez cap", "got it home"],
    ("flag_capture", "ally"): ["lets go", "nice cap", "GG", "yesss", "lets gooo", "w"],
    ("flag_capture", "victim"): ["how did he get through", "defense??", "wow", "ugh",
                                 "who was on d"],
    ("round_end", "ally"): ["gg", "gg wp", "ggs", "ez", "gg all"],
    ("round_end", "victim"): ["gg", "ggs", "close one", "rematch", "gg wp"],
    ("round_end", "neutral"): ["gg", "ggs", "good game"],
    ("time_low", "neutral"): ["1 min left", "hurry", "clock", "last minute"],
    ("sudden_death", "neutral"): ["sudden death lets go", "next cap wins", "this is it"],
    ("overtime", "neutral"): ["overtime!!", "ot", "dont let them cap"],
    ("relay_area", "neutral"): ["new map", "ooh this one", "where is their flag on this one",
                                "i love this map", "lets go", "find the hidden route",
                                "everyone push mid", "first time here lol"],
    ("moment", "neutral"): ["whoa", "look at that", "love this bit", "wait what", "heads up",
                            "ok thats cool", "here it comes"],
    ("setup_end", "ally"): ["push push", "go go go", "on the cart"],
    ("setup_end", "victim"): ["here they come", "hold the line", "defend"],
    ("checkpoint", "ally"): ["checkpoint!", "keep pushing", "nice push"],
    ("checkpoint", "victim"): ["stop the cart", "get on the cart", "hold them"],
    ("cart_final", "ally"): ["almost there", "push!!", "last stretch"],
    ("cart_final", "victim"): ["stop the cart!!", "last chance", "everyone on the cart"],
    ("tycoon_complete", "neutral"): ["nice restaurant", "how", "rich"],
    ("tycoon_complete", "actor"): ["done!!", "finally finished", "lets gooo"],
    ("killstreak", "victim"): ["who is this", "stop him", "someone get him"],
    ("killstreak", "ally"): ["carry", "nice", "go off"],
    ("streak_ended", "actor"): ["got him", "streak over", "ez"],
    ("streak_ended", "victim"): ["bruh", "lag", "was on a roll"],
    ("player_joined", "neutral"): ["hi", "hey", "yo", "welcome", "o/", "sup"],
    ("area", "neutral"): ["new map lets go", "ooh this one", "stick together", "find the ammo",
                          "finally a new map", "ok fresh start"],
    ("area", "ally"): ["run it back", "again", "we got this one", "this time fr",
                       "dont split up this time", "ok focus"],
    ("wave_start", "ally"): ["here they come", "stack up", "reload", "stay together"],
    ("wave_clear", "ally"): ["nice", "wave clear", "get ammo", "heal up", "ez"],
    ("tank", "victim"): ["TANK", "tank!!", "everyone on the tank", "run", "oh no"],
    ("tank_down", "ally"): ["tank down!!", "lets go", "gg tank", "ez tank"],
    ("tank_down", "actor"): ["got the tank", "lets gooo", "ez"],
    ("downed", "victim"): ["help", "pick me up", "im down", "someone get him up", "revive!!"],
    ("revived", "ally"): ["ty", "thanks", "saved", "nice"],
    ("revived", "actor"): ["np", "got you", "up you go"],
    ("pinned", "victim"): ["HELP", "get it off", "shoot it", "leaper!!"],
    ("save", "ally"): ["nice save", "ty", "clutch"],
    ("lure", "ally"): ["nice bell", "go go while theyre distracted", "smart"],
    ("wipe", "victim"): ["gg", "so close", "next time", "gg all", "rip", "one more",
                         "again again"],
    ("special", "actor"): ["special here", "watch out", "got a special"],
    ("special", "victim"): ["where", "on it", "i see it", "focus it"],
    ("swarmed", "victim"): ["theyre all over me", "help", "too many", "need help here"],
    ("last_stand", "victim"): ["its all on me", "clutch time", "dont die", "its up to you"],
    ("few_left", "ally"): ["few left", "hunt them", "where are the last ones"],
    ("record", "ally"): ["new record", "lets gooo", "furthest weve been", "ez"],
    ("split", "actor"): ["brb scouting", "going for a look"],
    ("split", "neutral"): ["where u going", "dont die lol", "lone wolf"],
    ("regroup", "ally"): ["omw", "coming", "on my way"],
    ("high_ground", "ally"): ["nice spot", "omw up", "coming up"],
    ("high_ground", "actor"): ["get up here", "up top"],
    ("ammo_low", "victim"): ["need ammo", "reloading", "cover me"],
    ("clutch", "ally"): ["clutch", "huge", "what a save", "ty"],
    ("clutch", "actor"): ["np", "got you", "that was close"],
    ("barrel", "ally"): ["boom", "nice barrel", "lmao", "big boom"],
    ("barrel", "actor"): ["boom", "lol", "kaboom"],
    ("biled", "victim"): ["run", "get away from him", "cover him", "ew"],
    ("piece", "actor"): ["heads up", "get clear", "doing it", "watch this", "everybody back"],
    ("piece", "ally"): ["get clear", "move move", "oh its going off", "nice", "back up"],
    ("piece_haul", "actor"): ["lets gooo", "got so many", "ez", "worth it", "did you see that"],
    ("piece_haul", "ally"): ["huge", "do that again", "lmao", "nice one", "wiped them out"],
}


for _module in _event_worlds.modules():
    for _key, _lines in (getattr(_module, "CANNED", None) or {}).items():
        CANNED[tuple(_key)] = list(_lines)
for _group, _world_id in _CARD_WORLDS:
    for _key, _lines in _world_areas.canned(_world_id).items():
        CANNED[tuple(_key)] = list(_lines)


def canned(event: Dict[str, Any], relation: str, rng) -> Optional[str]:
    lines = CANNED.get((event.get("kind", ""), relation))
    return rng.choice(lines) if lines else None
