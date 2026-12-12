#!/usr/bin/env python3
"""Tests for the bot system that need no running server.

    python3 tools/bottests.py            # everything
    python3 tools/bottests.py live       # only the in-game simulations
    python3 tools/bottests.py -v live    # ... and say what the bots did

Three groups:

``unit``     personas, usernames, the chat-template renderer, the sleeping
             instance models, prompt culling, trait packing
``live``     each world run headless on a simulated clock with a round of
             bots woken into it, a pretend person watching, and the result
             checked: flags taken and captured, the cart pushed, restaurants
             built, nobody stuck in a wall or lost in the void, and the time a
             tick costs
``chat``     the Dynamic Modifiers (DM momentum and its decay, in-game chat
             heat, bots answering each other within limits), Speech Events
             from each side of the round, the game state the host reports and
             the chat relay end to end with the language model stubbed out
``scale``    the director carrying a large population (``--bots N``,
             default 20000) on a throwaway database, timed per tick

Nothing here touches ``data/``: every database is a temporary file.
"""
from __future__ import annotations

import argparse
import collections
import io
import contextlib
import json
import math
import os
import random
import re
import sys
import tempfile
import time
from typing import Any, Dict, List

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

PASSED: List[str] = []
FAILED: List[str] = []
VERBOSE = False


def check(name: str, ok: bool, detail: Any = "") -> bool:
    (PASSED if ok else FAILED).append(name)
    print("  %s  %s%s" % ("PASS" if ok else "FAIL", name,
                          "" if ok or not detail else "  -- %s" % str(detail)[:240]))
    return ok


def isolate() -> str:
    """Point the platform at a throwaway data directory."""
    from app import config
    tmp = tempfile.mkdtemp(prefix="bh-bottests-")
    config.DATA_DIR = config.Path(tmp)
    config.DB_PATH = config.DATA_DIR / "t.sqlite3"
    from app.bots import storage
    storage.ROOT = config.DATA_DIR / "bots"
    storage.ACCOUNTS = storage.ROOT / "accounts"
    from app.game.bots import nav
    nav.CACHE_DIR = config.DATA_DIR / "navcache"
    return tmp


# ====================================================================== unit
def test_unit() -> None:
    print("\n== unit ==")
    from app.bots import arms
    from app.models import catalog as cat
    check("arms: shelf and event weapons answer to the right preference",
          arms.preference("use_sniper") == "wp_sniper" and arms.preference("use_sword") == "wp_melee"
          and arms.preference("use_ny22_midnight_mallet") == "wp_melee"
          and arms.preference("use_ny22_confetti_cannon") == "wp_shotgun"
          and arms.preference("use_xm22_snowball_gatling") == "wp_rocket"
          and arms.preference("use_jl22_powder_keg") == "")
    owned = [(1, "use_pistol"), (2, "use_shotgun"), (3, "use_stick"), (4, "use_rifle"),
             (5, "use_sniper"), (6, "use_sword"), (7, "use_ny22_confetti_cannon")]
    bar = arms.lay_out(owned, {"wp_rifle": 0.9, "wp_sniper": 0.8}, random.Random(1))
    check("arms: the hotbar keeps the pistol, fills the empty slots and swaps the free ones by job",
          bar[0] == 1 and set(bar[3:]) == {4, 5} and bar[2] == 6 and bar[1] == 7, bar)
    check("arms: with nothing bought it is the free three",
          arms.lay_out(owned[:3], {}, random.Random(2)) == [1, 2, 3, 0, 0])
    check("arms: a hotbar only ever holds what is owned, and only usable things",
          all(i in {o[0] for o in owned} or i == 0 for i in bar) and len(bar) == cat.HOTBAR_SIZE)
    # changing up (the Bots Zone's "Hotbar changes"): only ever what it owns
    r = random.Random(3)
    ups = [arms.change_up(owned, {}, r, bar) for _ in range(80)]
    mine = {o[0] for o in owned}
    check("arms: a change-up only ever carries what the bot owns, the pistol in slot 1",
          all(all(i in mine or i == 0 for i in u) and u[0] == 1 for u in ups))
    check("arms: changing up really changes it (a different pick and order)",
          len({tuple(u) for u in ups}) > 10 and all(u != bar for u in ups))
    check("arms: a bot with only the free three has nothing to change",
          arms.change_up(owned[:3], {}, r, [1, 2, 3, 0, 0]) == [1, 2, 3, 0, 0])
    big = owned + [(8, "use_smg"), (9, "use_rocket")]
    fan = {"wp_sniper": 0.95, "wp_rifle": 0.2, "wp_smg": 0.1, "wp_rocket": 0.1, "wp_melee": 0.1}
    plans = [arms.plan(big, fan, r, [1, 2, 3, 0, 0]) for _ in range(200)]
    mine_big = {o[0] for o in big}
    check("arms: between games a bot plans from what it owns, its favourites first",
          all(all(i in mine_big or i == 0 for i in p) and p[0] == 1 for p in plans)
          and sum(1 for p in plans if 5 in p) > 180, sum(1 for p in plans if 5 in p))
    settled = arms.lay_out(big, fan, random.Random(4))
    calm = sum(1 for _ in range(300) if arms.plan(big, fan, r, settled) != settled)
    rattled = sum(1 for _ in range(300) if arms.plan(big, fan, r, settled, unsettled=True) != settled)
    check("arms: after a rough game a bot is keener to try something different",
          rattled > calm, (calm, rattled))
    check("arms: collectors and chaotic personas change more, the most skilled less",
          arms.change_factor({"collector": 0.9, "chaos": 0.5}) > arms.change_factor({})
          > arms.change_factor({"collector": 0.0, "chaos": 0.0, "skill": 1.0, "explore": 0.0})
          and all(0.25 <= arms.change_factor(t) <= arms.CHANGE_MAX
                  for t in ({}, {"collector": 5, "chaos": 5}, {"skill": 9})))
    from app.bots import names, personas, dormant, template
    rng = random.Random(1)
    made = names.generate_unique(rng, set(), 400)
    check("names: generator makes valid, unique names",
          len(made) == 400 and all(names.acceptable(n) for n in made)
          and len({n.lower() for n in made}) == 400)
    check("names: spaces become an underscore or vanish",
          names.normalise("teto gaming", random.Random(2)) in ("teto_gaming", "tetogaming"))
    check("names: banned fragments are refused",
          not names.acceptable("robotman") and not names.acceptable("xX_admin"))
    check("names: model lists parse from JSON or lines",
          names.parse_model_list('sure! ["a1b", "keigo"]') == ["a1b", "keigo"]
          and names.parse_model_list("1. keigo\n2. banjo53") == ["1. keigo", "2. banjo53"])
    tags = personas.draw_tags(rng, 8)
    groups = [personas.tag_info(t)["group"] for t in tags]
    check("personas: every core group is present",
          all(g in groups for g, _e, core, _c in personas.GROUPS if core), tags)
    check("personas: exclusive groups hold one tag",
          all(groups.count(g) <= 1 for g, excl, _c, _m in personas.GROUPS if excl))
    traits = personas.derive_traits(tags, rng)
    back = personas.unpack_traits(personas.pack_traits(traits))
    check("personas: packed traits round-trip",
          all(abs(back[k] - traits[k]) < 0.006 for k in personas.PACK_ORDER))
    a = personas.mask_of(["night_owl", "ctf_main", "friendly"])
    b = personas.mask_of(["night_owl", "ctf_main", "loner"])
    check("personas: shared-tag count", personas.shared(a, b) == 2)
    chatml = ("{% for m in messages %}{{'<|im_start|>' + m['role'] + '\\n' + m['content']"
              " + '<|im_end|>\\n'}}{% endfor %}{% if add_generation_prompt %}"
              "{{ '<|im_start|>assistant\\n' }}{% endif %}")
    out = template.render_chat(chatml, [{"role": "user", "content": "hi"}])
    check("template: ChatML renders", out == "<|im_start|>user\nhi<|im_end|>\n<|im_start|>assistant\n", out)
    try:
        template.render_chat("{{ raise_exception('nope') }}", [])
        raised = False
    except template.RaisedError:
        raised = True
    check("template: raise_exception surfaces", raised)
    check("template: no attribute escapes",
          template.render_chat("{{ ''.__class__ }}{{ messages.__len__ }}", []) == "")
    from app.models import worlds
    for world in worlds.WORLDS:
        inst = dormant.Dormant(world, 5, 1000.0, random.Random(3))
        for uid in range(1, 13):
            inst.add(uid, 1000.0, rng.random(), rng.random())
        inst.advance(1000.0 + 3600)
        state = inst.wake_state(1000.0 + 3600)
        if inst.mode == "endless":
            moved = sum(len(p["built"]) for p in inst.plots) > 0
        elif inst.mode == "survival":
            moved = inst.round > 1 or inst.wave > 1
        else:
            moved = inst.round > 1
        check("dormant: %s moves on in an hour asleep" % world["id"], moved,
              inst.summary())
        again = dormant.Dormant.load(world, inst.dump())
        check("dormant: %s survives a snapshot" % world["id"],
              again.count == inst.count and again.round == inst.round)
        check("dormant: %s wakes with a state" % world["id"], state.get("mode") == inst.mode)


# ====================================================================== live
class FakeHost:
    """Just enough of app.game.host.GameHost for an instance to run."""

    def __init__(self, world_id: str):
        from app.game.host import load_world_class
        from app.models import worlds
        from app.game.instance import GameInstance
        from app.game.bots import nav
        self.world_id = world_id
        # get_any: the hidden worlds still have their game code, and the
        # bots still have to play it properly for the day they come back
        self.world = worlds.get_any(world_id)
        self.cls = load_world_class(world_id)
        self.map = self.cls.build_map()
        self.nav = nav.NavGrid(world_id, self.map, nav.walkable_colliders(
            self.map, GameInstance._build_colliders(self.map)), spacing=nav.spacing_for(self.map))
        if not self.nav._load_cache():
            self.nav.build()
            self.nav._save_cache()
        self.nav.ready = True
        self.bot_cfg = {"system_enabled": True, "think_hz": 6, "far_think_hz": 1.2,
                        "near_radius": 170, "anything_floor": 3, "tangent_per_minute": 9,
                        "afk_per_minute": 3, "tilt_deaths": 4, "revenge": 40,
                        "greet": 35, "messages_quick_reactions": True,
                        "messages_ingame_chat": True, "messages_chat_per_minute": 8}
        self.reports: List[Dict[str, Any]] = []

    def report_player(self, instance, player, final=False):
        kills, deaths, score = player.kills, player.deaths, player.score
        if player.brain is not None:
            kills, deaths, score = player.brain.stats_delta()
        self.reports.append({"kind": "stats", "uid": player.user_id, "kills": kills})

    def report_round(self, instance, player, won):
        self.reports.append({"kind": "round", "uid": player.user_id, "won": won})

    def report_visit(self, instance, player):
        self.reports.append({"kind": "visit", "uid": player.user_id})

    def wake_heartbeat(self):
        pass


class Clock:
    """A simulated monotonic clock shared by the engine and the bots."""

    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


def _spec(uid: int, rng: random.Random, team: str = "") -> Dict[str, Any]:
    from app.bots import personas
    from app.models import catalog
    tags = personas.draw_tags(rng, 7)
    traits = personas.derive_traits(tags, rng)
    hotbar = []
    for item_id in ("use_pistol", "use_shotgun", "use_stick",
                    rng.choice(["use_smg", "use_rifle", "use_sniper", ""]), ""):
        item = catalog.get(item_id) if item_id else None
        hotbar.append({"inv_id": uid * 10 + len(hotbar), "item_id": item["id"],
                       "name": item["name"], "slot": "usable", "tier": "normal",
                       "data": item["data"]} if item else None)
    return {"uid": uid, "name": "bot%d" % uid, "team": team,
            "avatar": {"user_id": uid, "username": "bot%d" % uid, "colors": {},
                       "items": {}, "hotbar": hotbar},
            "stats": [0, 0, 0], "tags": tags, "traits": traits,
            "bias": {"skill": 0.55, "reaction": 380, "aim": 3.5,
                     "objective": min(1.0, 0.72 * (0.5 + traits["objective"]))}}


def _now_int() -> int:
    return int(time.time())


def run_world(world_id: str, seconds: float, bots: int = 16, watcher: bool = True,
              state: Dict[str, Any] = None, seed: int = 11,
              setup=None) -> Dict[str, Any]:
    import app.game.instance as engine
    import app.game.bots.brain as brain_module
    import app.game.bots.runner as runner_module
    import app.game.worlds.capture_the_flag as ctf_module
    import app.game.worlds.fortress_team2 as payload_module
    import app.game.worlds.burger_tycoon as tycoon_module
    import app.game.worlds.blackout_relay as relay_module
    import app.game.worlds.last_light as survival_module
    import app.game.worlds.infected as infected_module
    import app.game.bots.survival as mind_module
    clock = Clock()
    patched = [engine, brain_module, runner_module, ctf_module, payload_module,
               tycoon_module, relay_module, survival_module, infected_module,
               mind_module]
    originals = [(m, m.now) for m in patched if hasattr(m, "now")]
    for module, _orig in originals:
        module.now = clock
    try:
        host = FakeHost(world_id)
        inst = host.cls(host, host.world, 7, host.map)
        from app.game.bots.runner import BotRunner
        rng = random.Random(seed)
        inst.bots = BotRunner(inst)
        teams = inst.team_names()
        specs = [_spec(100 + i, rng, teams[i % len(teams)] if world_id != "burger_tycoon" else "")
                 for i in range(bots)]
        inst.bots.wake(state or {"mode": inst.mode, "round": 1}, specs)
        # a pretend person standing about, so the bots run at full detail
        person = None
        if watcher:
            person = inst.add_player(1, "watcher", {"hotbar": []}, None)
            person.alive = True
            inst.bots.bot_cfg = host.bot_cfg
            host.bot_cfg["near_radius"] = 5000
        if setup is not None:
            setup(inst)
        start = time.perf_counter()
        ticks = int(seconds / engine.TICK_DT)
        worst = 0.0
        inside = 0
        at_flag = 0
        checked = 0.0
        for n in range(ticks):
            clock.t += engine.TICK_DT
            if person is not None:
                person.last_message = clock.t
            began = time.perf_counter()
            inst.tick()
            worst = max(worst, time.perf_counter() - began)
            check_start = time.perf_counter()
            flags = getattr(inst, "flags", None)
            for brain in inst.bots.brains.values():
                if brain.p.alive and _inside_solid(inst, brain.p.pos):
                    inside += 1
                if flags and brain.p.alive and brain.p.team in flags:
                    enemy = flags["blue" if brain.p.team == "red" else "red"]
                    if math.dist(brain.p.pos, enemy.home) < 20:
                        at_flag += 1
            checked += time.perf_counter() - check_start
        elapsed = time.perf_counter() - start - checked
        stuck = 0
        for brain in inst.bots.brains.values():
            p = brain.p
            if p.alive and brain.waypoints and math.dist(brain.last_progress[0], p.pos) < 0.5 \
                    and clock.t - brain.last_progress[1] > 8:
                stuck += 1
        chat = [e for e in inst.chat_log if e.get("kind") != "system"]
        system = [e.get("m", "") for e in inst.chat_log if e.get("kind") == "system"]
        result = {"inst": inst, "host": host, "ticks": ticks,
                  "ms_per_tick": elapsed / ticks * 1000.0, "worst_ms": worst * 1000.0,
                  "chat": chat, "system": system, "stuck": stuck,
                  "void": sum(1 for m in system if "the void" in m),
                  "inside": inside,
                  "at_flag": at_flag,
                  "rescues": sum(b.rescues for b in inst.bots.brains.values()),
                  "climbs": sum(b.climbs for b in inst.bots.brains.values()),
                  "short_climbs": sum(b.short_climbs for b in inst.bots.brains.values()),
                  "kills": sum(p.kills for p in inst.players.values()),
                  "alive": sum(1 for p in inst.players.values() if p.alive)}
        return result
    finally:
        for module, original in originals:
            module.now = original


def _inside_solid(inst, pos) -> bool:
    """Is a bot's body overlapping the map anywhere (beyond rounding)?"""
    from app.game.bots import body
    inset = 0.05
    x0, x1 = pos[0] - body.HALF_W + inset, pos[0] + body.HALF_W - inset
    z0, z1 = pos[2] - body.HALF_D + inset, pos[2] + body.HALF_D - inset
    y0, y1 = pos[1] + 0.1, pos[1] + body.HEIGHT - inset
    for lo, hi in inst._colliders_near([x0, y0, z0], [x1, y1, z1]):
        if hi[0] > x0 and lo[0] < x1 and hi[1] > y0 and lo[1] < y1 and hi[2] > z0 and lo[2] < z1:
            return True
    return False


def _vote_run() -> Dict[str, Any]:
    """End a round at once and watch the bots vote in the shuffle vote."""
    import app.game.instance as engine
    seen: Dict[str, Any] = {"opened": None, "times": []}

    def end_now(inst):
        inst.end_round("red", "test")
        original = inst.broadcast_vote

        def broadcast_vote():
            votes = sum(1 for p in inst.players.values() if p.brain is not None and p.vote is not None)
            if inst.vote_open and seen["opened"] is None:
                seen["opened"] = engine.now()
            if inst.vote_open and votes > len(seen["times"]):
                seen["times"].extend([engine.now()] * (votes - len(seen["times"])))
            original()
        inst.broadcast_vote = broadcast_vote
    r = run_world("capture_the_flag", 30.0, 12, setup=end_now, seed=5)
    opened = seen["opened"] or 0.0
    seen["delays"] = [round(t - opened, 1) for t in seen["times"]]
    seen["bots"] = sum(1 for p in r["inst"].players.values() if p.brain is not None)
    return seen


def _carrier_run() -> int:
    """One bot on the enemy flag with the road home clear: it must pick the
    flag up and carry it all the way, whatever mood it was in."""
    def put_on_flag(inst):
        bot = next(p for p in inst.players.values() if p.brain is not None)
        if not bot.alive:
            # a round woken mid-game can start a bot on its respawn timer
            inst.spawn_player(bot)
        enemy = inst.flags[inst.enemy_of(bot.team)]
        bot.pos = list(enemy.home)
        bot.brain.ground = list(bot.pos)
        bot.brain.goal = "afk"            # the worst mood to be caught in
        bot.brain.afk_until = 1e12
        bot.brain.goal_until = 1e12
    r = run_world("capture_the_flag", 60.0, 1, setup=put_on_flag, seed=3)
    return sum(r["inst"].captures.values())


def test_live(seconds: float) -> None:
    print("\n== live (headless, %.0f simulated seconds each) ==" % seconds)
    for world_id in ("capture_the_flag", "blackout_relay", "fortress_team_2", "burger_tycoon",
                     "last_light"):
        host = FakeHost(world_id)
        inst = host.cls(host, host.world, 7, host.map)
        points = [sp for team in (inst.team_names() or [""]) for sp in inst.spawn_points(team)]
        for extra in (getattr(inst, "forward_spawns", None) or {}).values():
            points.extend(extra)
        for area in (inst.map.get("markers") or {}).get("areas") or []:
            points.extend(area.get("safe") or [])     # every area's safe room
        stuck = [sp["p"] for sp in points if not inst.body_fits(*sp["p"])]
        check("%s: every spawn point has room for a body (%d points)" % (world_id, len(points)),
              not stuck, stuck)
    # bots fight with what they bought: a bot with a rifle, an SMG or the
    # Longshot fires it for most of its shots (not the free pistol in slot 1)
    import app.game.instance as engine_module
    cls = engine_module.GameInstance
    real_fire, shots = cls.handle_fire, collections.Counter()

    def counting(self, p, msg):
        if getattr(p, "brain", None) is not None:
            owns = any(e and e.get("item_id") not in ("use_pistol", "use_shotgun", "use_stick")
                       for e in (p.avatar.get("hotbar") or []))
            if owns:
                held = (p.weapon() or {}).get("item_id", "")
                shots["own" if held not in ("use_pistol", "use_shotgun", "use_stick") else "free"] += 1
        return real_fire(self, p, msg)
    cls.handle_fire = counting
    try:
        run_world("blackout_relay", min(seconds, 45.0), 12, seed=4)
    finally:
        cls.handle_fire = real_fire
    share = shots["own"] / max(1, shots["own"] + shots["free"])
    check("live: bots fight with the weapons they bought (%.0f%% of their shots)" % (share * 100),
          shots["own"] + shots["free"] > 20 and share > 0.4, dict(shots))
    # "Hotbar changes" in a live round: the director's op reaches the bot,
    # which swaps when it isn't fighting, and the round is told
    told = []

    def stage(inst):
        real_broadcast = inst.broadcast

        def watching(msg, *args, **kwargs):
            if msg.get("t") == "hotbar":
                told.append(msg)
            return real_broadcast(msg, *args, **kwargs)
        inst.broadcast = watching
        from app.models import catalog as cat
        sword = cat.get("use_sword")
        refs = [{"inv_id": 1, "item_id": "use_pistol"}, None, {"inv_id": 2, "item_id": "use_stick"},
                {"inv_id": 3, "item_id": sword["id"]}, None]
        brain = next(iter(inst.bots.brains.values()))
        stage.uid = brain.p.user_id
        stage.ok = inst.bots.rearm(brain.p.user_id, refs)
    r = run_world("blackout_relay", 20.0, 6, seed=8, setup=stage)
    bot = next(p for p in r["inst"].players.values() if p.user_id == stage.uid)
    held = [(e or {}).get("item_id") for e in bot.avatar.get("hotbar") or []]
    check("live: a bot in the round swaps to its changed-up hotbar, and everyone is told",
          stage.ok and held == ["use_pistol", None, "use_stick", "use_sword", None]
          and bot.brain.pending_hotbar is None and any(m.get("id") == bot.pid for m in told),
          held)
    for world_id, bots in (("capture_the_flag", 14), ("blackout_relay", 18),
                           ("fortress_team_2", 16), ("burger_tycoon", 14)):
        r = run_world(world_id, seconds, bots)
        inst = r["inst"]
        label = world_id
        if VERBOSE:
            print("   %s: %.2f ms/tick (worst %.1f), kills %d, chat %d, stuck %d"
                  % (world_id, r["ms_per_tick"], r["worst_ms"], r["kills"],
                     len(r["chat"]), r["stuck"]))
            for line in r["system"][-6:]:
                print("      sys:", line)
            for line in r["chat"][-6:]:
                print("      chat: %s: %s" % (line.get("from"), line.get("m")))
        check("%s: bots fight (kills happen)" % label, r["kills"] > 0, r["kills"])
        check("%s: nobody stuck for long" % label, r["stuck"] <= max(1, bots // 8), r["stuck"])
        check("%s: no bot is ever inside the map's geometry" % label, r["inside"] == 0,
              "%d frames" % r["inside"])
        check("%s: no bot falls through the world and needs rescuing" % label,
              r["rescues"] == 0, r["rescues"])
        check("%s: ledge jumps land on the ledge (%d of %d fell short)"
              % (label, r["short_climbs"], r["climbs"]),
              r["short_climbs"] <= max(3, r["climbs"] // 10), r["short_climbs"])
        check("%s: tick cost stays low" % label, r["ms_per_tick"] < 12.0,
              "%.2f ms" % r["ms_per_tick"])
        if inst.mode == "captures":
            taken = sum(1 for m in r["system"] if "picked up" in m)
            # a round can go a couple of minutes without a grab, as real ones
            # do; bots standing at the enemy flag shows they went for it
            check("%s: bots go for the enemy flag (%d taken, %d bot-seconds at it)"
                  % (label, taken, r["at_flag"] // 20), taken > 0 or r["at_flag"] >= 40,
                  r["system"][-5:])
            if world_id == "capture_the_flag":
                idle = run_world("capture_the_flag", 20.0, 14, watcher=False)
                moved = sum(1 for b in idle["inst"].bots.brains.values() if b.waypoints)
                check("%s: with nobody real in the round the bots hold still (%.2f ms/tick)"
                      % (label, idle["ms_per_tick"]),
                      idle["inst"].bots.idle_ticks > 300 and idle["kills"] == 0 and
                      idle["ms_per_tick"] < r["ms_per_tick"], (idle["kills"], moved))
                votes = _vote_run()
                delays = votes["delays"]
                check("%s: bots vote in the shuffle vote (%d of %d, after %s s)"
                      % (label, len(delays), votes["bots"], delays),
                      len(delays) >= votes["bots"] // 3 and min(delays or [0]) >= 1.5
                      and max(delays or [0]) - min(delays or [0]) >= 2.0, delays)
                caps = _carrier_run()
                check("%s: a bot holding the flag runs it home and scores" % label,
                      caps > 0, "captures %d" % caps)
        elif inst.mode == "payload":
            check("%s: the cart moves" % label,
                  inst.cart_distance > 5 or inst.checkpoints_reached or inst.round_number > 1,
                  "distance %.1f" % inst.cart_distance)
        else:
            built = sum(len(p.built) for p in inst.plots)
            check("%s: restaurants get built" % label, built >= 3, built)
    _survival_run(max(seconds, 280.0))


def _survival_run(seconds: float) -> None:
    """Last Light: the bots play a few waves on their own -- squads, lone
    wolves, places visited -- with the infected spawning where they should."""
    spawned: List[float] = []
    apart: List[float] = []
    looks = {"squads": 0, "own": 0, "samples": 0, "solo": 0, "biggest": 0}
    places: Dict[str, set] = {}
    at_spawn: List[float] = []
    cells: set = set()
    kinds: set = set()

    def watch(inst):
        orig_tick = inst.on_tick
        count = {"n": 0}

        def on_tick(dt):
            orig_tick(dt)
            count["n"] += 1
            if count["n"] % 20 or inst.bots is None or inst.bots.survival is None:
                return
            plan = inst.bots.survival
            for b in inst.bots.brains.values():
                if plan._standing(b.p):
                    cells.add(plan.intel().cell_of(b.p.pos))
            if count["n"] % 100:
                return
            looks["samples"] += 1
            sizes = [len(q.members) for q in plan.squads.values()]
            if any(size >= 2 for size in sizes):
                looks["squads"] += 1
            if any(q.person is None and len(q.members) >= 2 for q in plan.squads.values()):
                looks["own"] += 1
            looks["solo"] += sum(1 for b in inst.bots.brains.values()
                                 if b.mind is not None and b.mind.solo)
            looks["biggest"] = max([looks["biggest"]] + [
                len(q.members) + (1 if q.person is not None else 0)
                for q in plan.squads.values()])
            intel = plan.intel()
            standing = [b for b in inst.bots.brains.values()
                        if plan._standing(b.p)]
            if standing:
                at_spawn.append(sum(1 for b in standing if math.hypot(
                    b.p.pos[0] - intel.safe[0], b.p.pos[2] - intel.safe[2]) < 45)
                    / float(len(standing)))
            for b in inst.bots.brains.values():
                name = intel.name_of(b.p.pos)
                if name:
                    places.setdefault(b.p.username, set()).add(name)
                act = b.mind.act if b.mind is not None and b.mind.squad is None else (
                    b.mind.squad.act if b.mind is not None else None)
                if act is not None:
                    kinds.add(act.kind)
        inst.on_tick = on_tick

    def setup(inst):
        watch(inst)
        horde = inst.horde
        original = horde.spawn

        def spawn(kind, pos, hp, dmg, wave, variant=None, rise=False):
            if kind != "mite" and not rise:
                near = [math.dist(s.pos, pos) for s in inst.survivors()]
                if near:
                    spawned.append(min(near))
            return original(kind, pos, hp, dmg, wave, variant, rise)
        horde.spawn = spawn

    r = run_world("last_light", seconds, 12, setup=setup)
    inst = r["inst"]
    label = "last_light"
    for brain in inst.bots.brains.values():
        p = brain.p
        if not p.alive or p.extra.get("ll_where") != "field":
            continue
        others = [o for o in inst.survivors() if o is not p]
        if others:
            apart.append(min(math.dist(o.pos, p.pos) for o in others))
    if VERBOSE:
        print("   last_light: %.2f ms/tick, wave %d, %d killed, spawns %d (nearest %.0f)"
              % (r["ms_per_tick"], inst.wave, inst.round_kills + inst.wave_kills,
                 len(spawned), min(spawned or [0])))
    check("%s: waves start and the infected die" % label,
          inst.wave >= 1 and (inst.round_kills > 0 or inst.round_number > 1),
          (inst.wave, inst.round_kills))
    check("%s: infected spawn well away from every survivor (%d spawns, nearest %.0f)"
          % (label, len(spawned), min(spawned or [0])),
          spawned and min(spawned) >= 40.0, sorted(spawned)[:5])
    check("%s: bots keep with the team" % label,
          not apart or sorted(apart)[len(apart) // 2] < 45.0, apart)
    check("%s: no bot is ever inside the map's geometry" % label, r["inside"] == 0,
          "%d frames" % r["inside"])
    check("%s: tick cost stays low" % label, r["ms_per_tick"] < 12.0,
          "%.2f ms" % r["ms_per_tick"])
    samples = max(1, looks["samples"])
    check("%s: bots team up into squads (%d of %d looks)" % (label, looks["squads"], samples),
          looks["squads"] >= samples * 0.6, looks)
    check("%s: squads play on their own, not only round the real player" % label,
          looks["own"] >= samples * 0.5, looks)
    visited = sorted(len(v) for v in places.values())
    check("%s: bots get about the area (places per bot %s)" % (label, visited),
          visited and visited[len(visited) // 2] >= 3, visited)
    check("%s: no squad is ever more than three (largest %d)" % (label, looks["biggest"]),
          2 <= looks["biggest"] <= 3, looks["biggest"])
    share = sum(at_spawn) / max(1, len(at_spawn))
    check("%s: nobody hangs about the spawn (%.0f%% of bots by the safe room)"
          % (label, share * 100), share < 0.3, share)
    check("%s: the whole map gets used (%d cells walked)" % (label, len(cells)),
          len(cells) >= 90, len(cells))
    check("%s: bots do all sorts, not just hold and hang out (%d kinds: %s)"
          % (label, len(kinds), ", ".join(sorted(kinds))), len(kinds) >= 8, sorted(kinds))
    check("%s: no bot needs rescuing from the void, nobody stuck" % label,
          r["rescues"] == 0 and r["stuck"] <= 1, (r["rescues"], r["stuck"]))
    _survival_units()


def _survival_units() -> None:
    """The survival mind's parts: personas, attention, settings, the bunker."""
    from app.game.bots import survival
    label = "last_light"
    rng = random.Random(4)

    class FakeBrain:
        def __init__(self, tags, traits):
            self.tags = tags
            self.traits = traits
            self.rng = random.Random(1)
            self.skill = 0.5
            self.objective = 0.6

        def t(self, key, default=0.5):
            return self.traits.get(key, default)
    from app.bots import personas
    loner_tags = ["loner", "explorer", "average", "night_owl", "lowercase_typer"]
    social_tags = ["social_butterfly", "support", "average", "night_owl", "lowercase_typer"]
    loner = survival.Profile(FakeBrain(loner_tags, personas.derive_traits(loner_tags, rng)), {})
    social = survival.Profile(FakeBrain(social_tags, personas.derive_traits(social_tags, rng)), {})
    check("%s: loners go solo more, social bots stick with people and pick them up"
          % label, loner.lone > social.lone * 3 and social.people > loner.people and
          social.reach > loner.reach and loner.roam > social.roam,
          (loner.lone, social.lone, loner.people, social.people))
    off = survival.Profile(FakeBrain(loner_tags, personas.derive_traits(loner_tags, rng)),
                           {"survival_solo": 0})
    check("%s: the Lone wolves setting scales going solo" % label, off.lone <= 0.01, off.lone)
    big = survival.Profile(FakeBrain(social_tags, personas.derive_traits(social_tags, rng)),
                           {"survival_squad_size": [6, 8]})
    from app.bots import config as bot_config
    field = next(f for f in bot_config.FIELDS if f.key == "survival.squad_size")
    check("%s: a squad is never more than three, whatever the setting says" % label,
          big.size <= 3 and bot_config.clean(field, [2, 8]) == [2, 3],
          (big.size, bot_config.clean(field, [2, 8])))

    from app.bots import speech
    missing = []
    for kind in speech.SURVIVAL_KINDS:
        event = {"kind": kind, "by": "Fox", "what": "Bomber", "where": "the diner", "n": 4}
        text, relation = speech.describe(event, "Kit", "survivors")
        own, own_rel = speech.describe(event, "Fox", "survivors")
        canned = [key for key in speech.CANNED if key[0] == kind]
        if not text or not own or not canned or not speech.applies(kind, "last_light"):
            missing.append(kind)
    check("%s: every survival speech event reads from both sides and has stock lines"
          % label, not missing, missing)

    # a dead player's camera: the bots near whoever they watch run at full detail
    seen: Dict[str, Any] = {}

    def spectate(inst):
        orig = inst.on_tick
        count = {"n": 0}

        def on_tick(dt):
            orig(dt)
            count["n"] += 1
            if count["n"] == 60:
                person = next(p for p in inst.players.values() if p.brain is None)
                target = max(inst.bots.brains.values(), key=lambda b: b.p.pid).p
                person.alive = False
                inst.on_action(person, {"k": "watch", "id": target.pid})
                seen["target"] = target
            if count["n"] == 100:
                plan = inst.bots.survival
                seen["attention"] = [list(a) for a in plan.attention]
                seen["at"] = list(seen["target"].pos)
        inst.on_tick = on_tick
    run_world("last_light", 6.0, 6, setup=spectate)
    att = seen.get("attention") or []
    check("%s: a spectator's camera brings the bots they watch to full detail" % label,
          any(math.dist(a, seen.get("at", [1e9] * 3)) < 30 for a in att), att)

    # squads off: everybody plays on their own
    def no_squads(inst):
        inst.host.bot_cfg["survival_squads"] = False
    r = run_world("last_light", 40.0, 8, setup=no_squads)
    check("%s: with Squads off nobody forms one" % label,
          not r["inst"].bots.survival.squads, len(r["inst"].bots.survival.squads))

    # a bot waiting in the holdout puts rounds into the dummies
    shots: List[int] = []

    def holdout(inst):
        orig_fire = inst.handle_fire

        def fire(player, message):
            if player.brain is not None and player.extra.get("ll_where") == "lobby":
                shots.append(player.pid)
            return orig_fire(player, message)
        inst.handle_fire = fire
        for brain in inst.bots.brains.values():
            brain.skill = 0.9
            inst.to_lobby(brain.p)
    run_world("last_light", 20.0, 3, setup=holdout)
    check("%s: bots waiting in the bunker practise on the dummies (%d shots)"
          % (label, len(shots)), len(shots) > 3, len(shots))


# ====================================================================== chat
class _StubDirector:
    """What the chat relay and the chatter engine ask of the director."""

    def __init__(self, names: Dict[int, str]):
        import threading
        self.names = names
        self.lock = threading.RLock()
        self.ops = {w: [] for w in ("burger_tycoon", "capture_the_flag",
                                    "fortress_team_2", "blackout_relay")}
        self.chatter = None

    def enabled(self) -> bool:
        return True

    def card(self, uid: int) -> Dict[str, Any]:
        return {"id": uid, "name": self.names.get(uid, "bot%d" % uid), "tags": ["friendly"],
                "traits": {"chatty": 0.7}, "joined": 1700000000, "blurb": ""}

    def index_of(self, uid: int) -> int:
        return 0 if uid in self.names else -1


class _StubLLM:
    """Answers every chat request at once, and remembers the prompts."""

    def __init__(self, reply: str = "no way", up: bool = True):
        self.prompts: List[Dict[str, Any]] = []
        self.reply = reply
        self.up = up
        self.busy = False        # up, but the queue is full

    def available(self) -> bool:
        return self.up

    def context_limit(self) -> int:
        return 16000

    def estimate_tokens(self, text: str) -> int:
        return len(text or "") // 4 + 1

    def submit(self, kind, priority, build, done, ttl=600.0, bot=0) -> bool:
        if not self.up or self.busy:
            return False
        request = build()
        self.prompts.append({"kind": kind, "bot": bot, "request": request})
        done(self.reply + " %d" % len(self.prompts), None)
        return True


def test_chat() -> None:
    print("\n== chat: dynamic modifiers and speech events ==")
    from app import bootstrap
    with contextlib.redirect_stdout(io.StringIO()):
        bootstrap.seed()
    from app.bots import config as bot_config, gamechat, llm, modifiers, speech
    bot_config.save({"llm.enabled": True})

    # ---- DM momentum
    m = modifiers.Momentum()
    t = 1000.0
    m.heard(7, 1, t)                          # they write
    m.replied(7, 1, t + 40)                   # the bot answers
    m.heard(7, 1, t + 45)                     # they answer back: 1 turn
    check("momentum: one back-and-forth is not enough (needs 2)",
          m.speedup(7, 1, t + 45) == 0.0, m.speedup(7, 1, t + 45))
    m.replied(7, 1, t + 60)
    m.heard(7, 1, t + 60)                     # straight back: 2 turns
    check("momentum: two back-and-forths make the bot 30% quicker",
          abs(m.speedup(7, 1, t + 60) - 0.30) < 1e-6, m.speedup(7, 1, t + 60))
    m.replied(7, 1, t + 70)
    m.heard(7, 1, t + 70)                     # third turn, straight back
    check("momentum: each further turn adds 10%",
          abs(m.speedup(7, 1, t + 70) - 0.40) < 1e-6, m.speedup(7, 1, t + 70))
    m.replied(7, 1, t + 80)
    m.heard(7, 1, t + 110)                    # 30 s to answer: half the boost left
    check("momentum: a 30 s pause leaves half of it (decay 60 s)",
          abs(m.speedup(7, 1, t + 110) - 0.25) < 1e-6, m.speedup(7, 1, t + 110))
    check("momentum: a bot mid-conversation counts as talking", m.talking(7, t + 120))
    m.replied(7, 1, t + 120)
    m.heard(7, 1, t + 190)                    # over a minute: gone, start again
    check("momentum: after the decay time it is gone and the count restarts",
          m.speedup(7, 1, t + 190) == 0.0 and m.pairs[(7, 1)]["turns"] == 0)
    check("momentum: nobody talking once it has faded", not m.talking(7, t + 400))
    for _ in range(12):
        m.replied(9, 2, t)
        m.heard(9, 2, t)
    check("momentum: never more than the ceiling (70%)",
          abs(m.speedup(9, 2, t) - 0.70) < 1e-6, m.speedup(9, 2, t))
    bot_config.save({"modifiers.dm_enabled": False})
    check("momentum: switched off, replies are never quicker", m.speedup(9, 2, t) == 0.0)
    bot_config.save({"modifiers.dm_enabled": True})

    # ---- the chatter engine uses it for the reply delay
    from app.bots import chatter
    stub = _StubDirector({50: "botty"})
    engine = chatter.Engine(stub)
    bot_config.save({"messages.dm_delay_seconds": [100, 100]})
    delays = []
    for turn in range(3):
        before = chatter._now()
        engine.on_dm(50, 3, "someone", "hey %d" % turn)
        delays.append(round(engine.pending_dm[50][3] - before))
        engine._clear_dm(50, 3)
        engine.momentum.replied(50, 3, chatter._now())
    check("momentum: the DM reply delay shrinks once it is a conversation",
          delays[0] >= 99 and delays[2] <= 71, delays)
    bot_config.save({"messages.dm_delay_seconds": [20, 180]})

    # ---- chat heat
    heat = modifiers.Heat()
    check("heat: one line is no boost", heat.multiplier(0.0) == 1.0 or not heat.lines)
    heat.heard(1, 0.0)
    heat.heard(1, 5.0)
    heat.heard(1, 10.0)
    hot = heat.multiplier(10.0, 1)
    check("heat: a player who keeps talking is likelier to get an answer", hot > 1.5, hot)
    check("heat: it fades back to normal once they stop", heat.multiplier(75.0, 1) == 1.0,
          heat.multiplier(75.0, 1))
    heat.answered(1, 99, 10.0)
    partner, warmth = heat.partner_of(1, 40.0)
    check("heat: the bot they were talking with stays their partner, fading",
          partner == 99 and 0.4 < warmth < 0.6, (partner, warmth))

    # ---- speech: every event reads from both sides
    red = speech.describe({"kind": "flag_take", "team": "red", "by": "Fox", "by_team": "blue"}, "ann", "red")
    blue = speech.describe({"kind": "flag_take", "team": "red", "by": "Fox", "by_team": "blue"}, "bob", "blue")
    check("speech: a stolen flag is bad news for its team", red[1] == "victim" and "YOUR team's flag" in red[0], red)
    check("speech: ...and good news for the thief's team", blue[1] == "ally" and "teammate Fox" in blue[0], blue)
    missing = [k.id for k in speech.KINDS
               if not speech.describe(dict(kind=k.id, by="x", by_team="red", team="red", winner="red",
                                           attackers="red", n=3, victim="y", plot="P"), "me", "red")[0]]
    check("speech: every event has something to say", not missing, missing)
    check("speech: events only happen in their own worlds",
          speech.applies("flag_take", "capture_the_flag") and not speech.applies("flag_take", "burger_tycoon")
          and speech.applies("tycoon_build", "burger_tycoon") and speech.applies("killstreak", "fortress_team_2"))

    # ---- the host reports events, the round's state and each bot's view
    def give_flag(inst):
        bot = next(p for p in inst.players.values() if p.brain is not None)
        if not bot.alive:
            inst.spawn_player(bot)
        enemy = inst.flags[inst.enemy_of(bot.team)]
        bot.pos = list(enemy.home)
        bot.brain.ground = list(bot.pos)
    r = run_world("capture_the_flag", 40.0, 1, setup=give_flag, seed=3)
    report = r["inst"].bots.chat_report() or {}
    kinds = [e.get("kind") for e in report.get("speech", [])]
    state = report.get("state") or {}
    me = ((report.get("bots") or [{}])[0]).get("me") or {}
    check("host: taking and capturing the flag are reported as speech events",
          "flag_take" in kinds and "flag_capture" in kinds, kinds)
    check("host: the report carries the score and the flags",
          sum((state.get("score") or {}).values()) >= 1 and set(state.get("flags") or {}) == {"red", "blue"},
          state)
    check("host: and the bot's own view (kills, job)", "kills" in me and "role" in me, me)

    # ---- the host's side of the session
    inst = r["inst"]
    runner = inst.bots
    runner._human_check = 0.0
    runner.tick(0.05)
    runner.wants_report = True
    first = runner.chat_report() or {}
    check("host: a session starts with the first real player",
          bool(first.get("session")) and first.get("session") == runner.session, first)
    got: List[str] = []
    for n in range(300):
        inst.chat_log.append({"t": "chat", "from": "watcher", "id": 1, "uid": 1, "team": "blue",
                              "m": "line %d" % n, "kind": "all", "at": time.time() + n * 1e-4})
        del inst.chat_log[:-120]
        if n % 7 == 0:
            got += [l["text"] for l in (runner.chat_report() or {}).get("lines", [])]
    got += [l["text"] for l in (runner.chat_report() or {}).get("lines", [])]
    check("host: every line reaches the bots, even once the round's log is full",
          got == ["line %d" % n for n in range(300)], len(got))
    for pid in [p.pid for p in inst.players.values() if p.brain is None]:
        inst.remove_player(pid)
    runner._human_check = 0.0
    runner.tick(0.05)
    last = runner.chat_report() or {}
    check("host: the session ends when the last real player leaves",
          last.get("ended") and last.get("session") == first.get("session"), last)

    # ---- the relay, end to end with the model stubbed out
    bots = {11: "ann", 12: "bob", 13: "cara"}
    stub = _StubDirector(bots)
    relay = gamechat.Relay(stub)
    sent: List[Any] = []
    relay._send = lambda room, uid, text, delay, team=False: sent.append((uid, text, delay))
    fake = _StubLLM()
    real_client = llm.client
    llm.client = lambda: fake
    try:
        bot_config.save({"speech.chances": dict(speech.DEFAULT_CHANCES, flag_take=100),
                         "speech.max_voices": 2, "speech.follow_chance": 100,
                         "messages.chat_per_minute": 30})
        roster = [{"uid": 11, "name": "ann", "team": "red", "traits": {"chatty": 0.6},
                   "me": {"alive": True, "kills": 2, "deaths": 1, "role": "defend"}},
                  {"uid": 12, "name": "bob", "team": "blue", "traits": {"chatty": 0.6}, "me": {}},
                  {"uid": 13, "name": "cara", "team": "red", "traits": {"chatty": 0.6}, "me": {}}]
        base = {"inst": 4, "bots": roster, "humans": [{"uid": 1, "name": "Fox", "team": "blue"}],
                "state": {"mode": "captures", "phase": "active", "score": {"red": 0, "blue": 1},
                          "target": 3, "time_left": 200,
                          "flags": {"red": {"state": "carried", "by": "Fox", "by_team": "blue"},
                                    "blue": {"state": "home"}}}}
        relay.on_report("capture_the_flag", dict(base, lines=[], speech=[
            {"kind": "flag_take", "team": "red", "by": "Fox", "by_team": "blue"}]))
        check("relay: a stolen flag gets reactions (chance 100%, two voices)", len(sent) == 2, sent)
        text = " ".join(m["content"] for p in fake.prompts for m in p["request"]["messages"])
        check("relay: the bot is told what happened, from its side",
              "Just now:" in text and ("YOUR team's flag" in text or "teammate Fox" in text), text[-400:])
        check("relay: ...with the round's state as background",
              "Score: your team" in text and "background only" in text)
        sent.clear()
        fake.prompts.clear()
        relay.on_report("capture_the_flag", dict(base, lines=[], speech=[
            {"kind": "flag_take", "team": "red", "by": "Fox", "by_team": "blue"}]))
        check("relay: the same kind of event waits out its cooldown", not sent, sent)

        # chat heat: a player who keeps talking gets answered more often
        bot_config.save({"messages.chat_reply_chance": 20, "speech.enabled": False})

        def answered(lines_said: int, trials: int = 200) -> float:
            hits = 0
            for trial in range(trials):
                relay.rooms.clear()
                sent.clear()
                for n in range(lines_said):
                    relay.on_report("capture_the_flag", dict(base, lines=[
                        {"who": "Fox", "uid": 1, "text": "this map is wild", "team": "blue",
                         "at": time.time(), "bot": False}], speech=[]))
                    got = bool(sent)
                    sent.clear()
                hits += got
            return hits / float(trials)
        cold, warm = answered(1), answered(4)
        check("heat: the fourth line in a row is likelier to get an answer than the first",
              warm > cold * 1.4, "%.2f vs %.2f" % (warm, cold))

        # bots answering bots stops at the limit
        bot_config.save({"modifiers.bot_reply_chance": 100, "modifiers.bot_chain_fade": 0,
                         "modifiers.bot_chain_max": 3, "messages.chat_per_minute": 100})
        relay.rooms.clear()
        sent.clear()
        per_line = []
        for n in range(8):
            before = len(sent)
            relay.on_report("capture_the_flag", dict(base, lines=[
                {"who": "ann", "uid": 11, "text": "anyone on d", "team": "red",
                 "at": time.time(), "bot": True}], speech=[]))
            per_line.append(len(sent) - before)
        check("bots: bots answer each other, but never past the limit (3 lines)",
              1 <= sum(per_line[:3]) <= 3 and sum(per_line[3:]) == 0, per_line)
        relay.on_report("capture_the_flag", dict(base, lines=[
            {"who": "Fox", "uid": 1, "text": "lol", "team": "blue", "at": time.time(), "bot": False}],
            speech=[]))
        check("bots: a real player speaking resets the limit",
              relay.rooms[("capture_the_flag", 4)].chain == 0)

        # ---- one conversation per round: the session
        bot_config.save({"speech.enabled": False, "messages.chat_reply_chance": 100,
                         "modifiers.bots_talk": False, "messages.chat_per_minute": 100})
        relay.rooms.clear()
        sent.clear()
        fake.prompts.clear()
        line = lambda who, uid, text, bot=False, **kw: dict(
            {"who": who, "uid": uid, "text": text, "team": "blue", "at": time.time(), "bot": bot}, **kw)
        for attempt in range(6):            # a named bot answers 92% of the time
            relay.rooms.clear()
            relay.on_report("capture_the_flag", dict(base, session="s1", lines=[
                line("Fox", 1, "ann you there?")], speech=[],
                events=[{"at": time.time() - 1, "text": "Fox joined the server."}]))
            room = relay.rooms[("capture_the_flag", 4)]
            if any(l.get("bot") for l in room.lines):
                break
        kinds = [l.get("kind") for l in room.lines]
        check("session: chat and what the game announced share one transcript, in order",
              kinds[:2] == ["event", "chat"], kinds)
        said = [l for l in room.lines if l.get("bot")]
        check("session: a bot's answer is in the transcript before it has finished typing",
              said and said[0].get("pending"), [dict(l) for l in room.lines])
        count = len(room.lines)
        relay.on_report("capture_the_flag", dict(base, session="s1", lines=[
            line("ann", 11, said[0]["text"], bot=True, team="red")], speech=[]))
        check("session: when the host shows the line it is not added a second time",
              len(room.lines) == count and not room.lines[-1].get("pending"), len(room.lines))
        fake.prompts.clear()
        for attempt in range(6):            # a named bot answers 92% of the time
            relay.on_report("capture_the_flag", dict(base, session="s1", lines=[
                line("Fox", 1, "bob what about you")], speech=[]))
            if fake.prompts:
                break
        text = " ".join(m["content"] for p in fake.prompts for m in p["request"]["messages"])
        check("session: the next bot reads the whole conversation so far",
              "ann you there?" in text and said[0]["text"] in text and "Fox joined" in text,
              text[-900:])
        relay.on_report("capture_the_flag", {"inst": 4, "session": "s1", "ended": True})
        check("session: it ends when the last real player leaves",
              ("capture_the_flag", 4) not in relay.rooms)
        fake.prompts.clear()
        relay.on_report("capture_the_flag", dict(base, session="s2", lines=[
            line("Mia", 2, "hi")], speech=[]))
        text = " ".join(m["content"] for p in fake.prompts for m in p["request"]["messages"])
        check("session: the next group of players starts from nothing",
              "ann you there?" not in text and "hi" in text, text[-200:])

        # team chat: only the team sees it, and it is answered there
        relay.rooms.clear()
        sent_team: List[Any] = []
        relay._send = lambda room, uid, text, delay, team=False: sent_team.append((uid, team))
        relay.on_report("capture_the_flag", dict(base, session="s3", lines=[
            line("Fox", 1, "someone cover me on the left", team_only=True)], speech=[]))
        check("team chat: answered by a teammate, on team chat",
              sent_team and all(uid == 12 and team for uid, team in sent_team), sent_team)
        room = relay.rooms[("capture_the_flag", 4)]
        check("team chat: the other team's bots cannot see it",
              all(l.get("kind") != "team" for l in relay._visible(room, 11)))
        relay._send = lambda room, uid, text, delay, team=False: sent.append((uid, text, delay))

        # bots speak up on their own while people play
        fake.prompts.clear()
        sent.clear()
        room.next_own = time.time() - 1
        room.last_line_at = time.time() - 30
        bot_config.save({"messages.own_lines": True})
        relay.tick(time.time())
        text = " ".join(m["content"] for p in fake.prompts for m in p["request"]["messages"])
        check("session: bots say things nobody asked for, now and then",
              len(sent) == 1 and "Nobody is waiting on you" in text, (sent, text[-200:]))
        bot_config.save({"speech.enabled": True, "modifiers.bots_talk": True})

        # the model down: speech events still get a stock line
        bot_config.save({"speech.enabled": True, "speech.cooldown_seconds": 0})
        fake.up = False
        relay.rooms.clear()
        sent.clear()
        relay.on_report("capture_the_flag", dict(base, lines=[], speech=[
            {"kind": "flag_take", "team": "red", "by": "Fox", "by_team": "blue"}]))
        check("relay: with the model down a stolen flag still gets a stock line",
              sent and all(isinstance(s_[1], str) and s_[1] for s_ in sent), sent)
        # only busy: the moment goes unanswered rather than to a stock line
        fake.up, fake.busy = True, True
        relay.rooms.clear()
        sent.clear()
        relay.on_report("capture_the_flag", dict(base, lines=[], speech=[
            {"kind": "flag_take", "team": "red", "by": "Fox", "by_team": "blue"}]))
        check("relay: a model that is only busy gets no stock lines", not sent, sent)
        fake.busy = False
    finally:
        llm.client = real_client
        bot_config.reset("modifiers")
        bot_config.reset("speech")
        bot_config.save({"messages.chat_reply_chance": 60, "messages.chat_per_minute": 8})


# ===================================================================== scale
def _mock_llm(think: str = "", strict: bool = False, knows=(), efforts=()):
    """The stand-in model server from tools/mockllm.py, on a free port."""
    import threading
    from http.server import ThreadingHTTPServer
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import mockllm
    mockllm.State.latency, mockllm.State.fail = 0.0, 0.0
    mockllm.State.think, mockllm.State.strict = think, strict
    mockllm.State.knows, mockllm.State.efforts = set(knows), set(efforts)
    mockllm.State.bodies = []
    server = ThreadingHTTPServer(("127.0.0.1", 0), mockllm.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def test_llm() -> None:
    print("\n== llm: reasoning models ==")
    from app import bootstrap
    with contextlib.redirect_stdout(io.StringIO()):
        bootstrap.seed()
    from app.bots import config as bot_config, llm, prompts
    split = llm.split_reasoning
    check("reasoning: a closed think block is taken out",
          split("<think>who is this</think>\n\nhey all") == ("\n\nhey all", "<think>who is this</think>"))
    check("reasoning: a block the template opened ends at the closing tag",
          split("so the player said hi</think>hey")[0] == "hey")
    check("reasoning: a block cut off before it closed leaves no answer",
          split("<think>so the player said")[0] == "" and split("so the player", True)[0] == "")
    check("reasoning: gpt-oss channels, finished and unfinished",
          split("<|channel|>analysis<|message|>We need hi<|end|><|start|>assistant<|channel|>final"
                "<|message|>hi all")[0] == "hi all"
          and split("<|channel|>analysis<|message|>We need to")[0] == "")
    check("reasoning: Gemma's thinking channel, closed, cut off and template-opened",
          split("<|channel|>thought\nThey said hi.<channel|>hey all")[0] == "hey all"
          and split("<|channel>thought\nThey said hi.<channel|>hey")[0] == "hey"
          and split("<|channel|>thought\nThey said hi.<|channel|>final\nyo")[0] == "yo"
          and split("<|channel|>thought\nThey said")[0] == ""
          and split("They said hi.<channel|>yo")[0] == "yo"
          and split("They said hi.<channel|>yo", True)[0] == "yo")
    check("reasoning: Gemma's channel tokens never leak into a line",
          llm.SPECIAL_TOKEN_RE.sub("", "<|channel>x<channel|>hi<turn|>") == "xhi")
    check("reasoning: gpt-oss with its tokens dropped by the server",
          split("analysisWe need to greet.assistantfinalhey guys")[0] == "hey guys"
          and split("analysisWe need to greet")[0] == "")
    check("reasoning: an ordinary line is left alone",
          split("analysis of this map: go left")[0] == "analysis of this map: go left"
          and split("lol ok")[0] == "lol ok")

    card = {"name": "Tamu", "tags": [], "traits": {}, "blurb": ""}
    spec = prompts.chat(card, "Capture The Flag", "red",
                        [{"who": "Bob", "text": "hey all", "kind": "chat"}], [], "Bob")
    leaked = re.compile(r"player said|casual player|punctuation|analysis|think>|<\|", re.I)

    def run(think: str, mode: str, strict: bool = False, check_first: bool = True,
            knows=(), efforts=(), **settings):
        server = _mock_llm(think, strict, knows, efforts)
        try:
            bot_config.reset("llm")             # each run starts from the defaults
            bot_config.save(dict({"llm.enabled": True, "llm.mode": mode, "llm.base_url":
                                  "http://127.0.0.1:%d/v1" % server.server_address[1]},
                                 **settings))
            client = llm.Client()
            if check_first:
                client.probe(True)
                for _ in range(100):
                    if client.learned.get("checked") in ("done", ""):
                        break
                    time.sleep(0.05)
            else:
                client.info = client._probe()
                client._learned()["checked"] = "done"
            results = [client.complete(spec["messages"], spec["max_tokens"]) for _ in range(6)]
            return client, results
        finally:
            server.shutdown()
            server.server_close()

    for think in ("", "separate", "inline", "forced", "forced-inline", "harmony", "gemma"):
        for mode in ("chat", "completion"):
            client, results = run(think, mode)
            texts = [r["text"] for r in results]
            check("reasoning: %s model, %s mode: every chat line has an answer and no notes"
                  % (think or "plain", mode),
                  all(texts) and not any(leaked.search(t) for t in texts), texts)
            if think in ("", "separate", "inline", "gemma"):
                check("reasoning: %s model, %s mode: asked not to think, so no allowance"
                      % (think or "plain", mode),
                      all(r["max_tokens"] == spec["max_tokens"] and not r["thought"]
                          for r in results), [r["max_tokens"] for r in results])
    for mode in ("chat", "completion"):
        client, results = run("gemma", mode, **{"llm.reasoning_effort": "medium"})
        texts = [r["text"] for r in results]
        check("reasoning: Gemma thinking in its channel, %s mode: answers, notes kept apart" % mode,
              all(texts) and not any(leaked.search(t) for t in texts)
              and all(r["thought"] for r in results), [(r["text"], r["thought"]) for r in results])
    client, results = run("separate", "chat", strict=True)
    check("reasoning: a strict server is asked again without the switch, and remembers",
          len(client.learned.get("rejected") or ()) == 4 and all(r["text"] for r in results),
          (client.learned, [r["text"] for r in results]))
    client, results = run("separate", "chat", strict=True, knows=["template_vars"])
    check("reasoning: a server that takes one name for the switch keeps getting it",
          client.learned.get("rejected") == ["chat_template_kwargs", "enable_thinking",
                                             "reasoning_effort"]
          and all(r["text"] and not r["thought"] and r["max_tokens"] == spec["max_tokens"]
                  for r in results), (client.learned, [r["max_tokens"] for r in results]))
    client, results = run("separate", "chat", strict=True, **{"llm.model": "qwen3-8b"})
    check("reasoning: Qwen3 is switched off with /no_think where the server cannot",
          all(r["text"] and not r["thought"] for r in results[1:]),
          [(r["text"], r["thought"]) for r in results])
    client, results = run("forced", "chat", check_first=False)
    check("reasoning: a reply that was all notes is asked again with the allowance",
          results[0].get("retried") and results[0]["text"]
          and results[0]["max_tokens"] == spec["max_tokens"] + 1024, results[0])
    check("reasoning: after that every request carries the allowance",
          all(not r.get("retried") and r["max_tokens"] == spec["max_tokens"] + 1024
              for r in results[1:]), [r["max_tokens"] for r in results])
    client, results = run("forced", "chat", check_first=False, **{"llm.reasoning_tokens": 0})
    check("reasoning: with no allowance the request list says why the line is empty",
          not results[0]["text"] and "thinking" in llm.explain("", results[0]),
          llm.explain("", results[0]))
    client = llm.Client()
    client.info["stop"] = ["\n", "</s>"]          # e.g. from Ollama's parameters
    result = {"text": "\nhey there\nsecond line", "finish": "stop"}
    client._settle(result)
    check("stops: a newline stop is applied here, not by the server",
          "\n" not in client.stops("chat") and "\n" not in client.stops("completion")
          and result["text"] == "hey there",
          (client.stops("chat"), result["text"]))
    # The server applies its own reported stops whenever a chat request names
    # none; echoing them back can end a reply before its first word (a model
    # whose turn opens with one of them answers with nothing at all).
    bot_config.reset("llm")
    bot_config.save({"llm.api_key": "sk-local", "llm.reasoning_tokens": 2048})
    saved = bot_config.save_llm_profile("Local box", {"llm.model": "gemma-local",
                                                      "llm.api_key": "\u2022" * 8})
    bot_config.save({"llm.model": "other", "llm.api_key": "", "llm.reasoning_tokens": 64})
    bot_config.load_llm_profile("Local box")
    listed = bot_config.llm_profiles()
    check("profiles: a saved model configuration loads back exactly, key and unsaved edits included",
          bot_config.get("llm.model") == "gemma-local" and bot_config.get("llm.api_key") == "sk-local"
          and bot_config.get("llm.reasoning_tokens") == 2048 and saved["has_key"]
          and listed and "llm.api_key" not in json.dumps(listed) and "sk-local" not in json.dumps(listed),
          (bot_config.get("llm.model"), listed))
    check("profiles: deleted ones are gone", bot_config.delete_llm_profile("Local box")
          and not bot_config.llm_profiles())
    bot_config.reset("llm")
    check("stops: chat requests do not echo the server's own stop strings",
          client.stops("chat") == [] and "</s>" in client.stops("completion"),
          (client.stops("chat"), client.stops("completion")))

    # ---- a server that ends the turn at once
    def empty_server(trigger):
        calls = []

        def http(method, url, body, timeout):
            calls.append(dict(body))
            empty = trigger(body)
            return 200, {"choices": [{"finish_reason": "stop", "message": {
                "role": "assistant", "content": "" if empty else "hey everyone"}}]}
        return http, calls
    bot_config.save({"llm.enabled": True, "llm.base_url": "http://127.0.0.1:9/v1",
                         "llm.reasoning_effort": "none", "llm.stop": []})
    talk = [{"role": "user", "content": "say hi"}]
    client = llm.Client()
    client._http, calls = empty_server(lambda body: "chat_template_kwargs" in body)
    first = client.complete(talk, 40)
    after_first = len(calls)
    second = client.complete(talk, 40)
    check("empty: a reply ended at once is asked again plainly, and answers",
          first["text"] == "hey everyone" and first.get("plain_retry") and after_first == 2,
          (first.get("text"), [sorted(c) for c in calls[:after_first]]))
    check("empty: that model is asked plainly from then on",
          second["text"] == "hey everyone" and len(calls) == 3
          and "chat_template_kwargs" not in calls[-1], len(calls))
    client = llm.Client()
    client._http, calls = empty_server(lambda body: True)
    dead = client.complete(talk, 40)
    check("empty: a model that says nothing either way is explained as such",
          not dead["text"] and "came back empty too" in llm.explain("", dead),
          llm.explain("", dead))
    client = llm.Client()
    client._http = lambda m, u, b, t: (200, {"choices": [{"finish_reason": "stop", "message": {
        "content": [{"type": "thinking", "thinking": "a greeting"},
                    {"type": "text", "text": "hi all"}]}}]})
    parts = client.complete(talk, 40)
    check("empty: content sent as a list of parts is read, notes kept apart",
          parts["text"] == "hi all" and parts["thought"], parts.get("text"))
    bot_config.reset("llm")

    # ---- reasoning effort
    import mockllm
    bot_config.reset("llm")
    for effort, scale in (("minimal", 0.25), ("low", 0.5), ("medium", 1), ("high", 2),
                          ("xhigh", 4)):
        client, results = run("separate", "chat", **{"llm.reasoning_effort": effort})
        body = mockllm.State.bodies[-1]
        wanted = {"enable_thinking": True, "thinking": True, "reasoning_effort": effort}
        check("effort %s: sent as reasoning_effort and to the chat template" % effort,
              body.get("reasoning_effort") == effort and body.get("enable_thinking") is True
              and body.get("chat_template_kwargs") == wanted
              and body.get("template_vars") == wanted,
              {k: v for k, v in body.items() if k != "messages"})
        check("effort %s: the model thinks, answers, and gets %d%% of the allowance"
              % (effort, scale * 100),
              all(r["text"] and r["thought"] for r in results)
              and all(r["max_tokens"] == spec["max_tokens"] + int(1024 * scale)
                      for r in results), [(r["text"], r["max_tokens"]) for r in results])
    client, results = run("separate", "chat")
    body = mockllm.State.bodies[-1]
    check("effort off (the default): the model is asked not to think",
          body.get("reasoning_effort") == "none" and body.get("enable_thinking") is False
          and body["chat_template_kwargs"]["enable_thinking"] is False
          and not any(r["thought"] for r in results),
          ({k: v for k, v in body.items() if k != "messages"}, [r["thought"] for r in results]))
    client, results = run("separate", "chat", **{"llm.reasoning_effort": "default"})
    body = mockllm.State.bodies[-1]
    check("effort model default: none of the fields is sent",
          not any(k in body for k in llm.HINT_FIELDS) and all(r["text"] for r in results),
          sorted(body))
    server = _mock_llm("separate", efforts=("low", "medium", "high"))
    try:
        bot_config.save({"llm.enabled": True, "llm.mode": "chat", "llm.reasoning_effort": "none",
                         "llm.base_url": "http://127.0.0.1:%d/v1" % server.server_address[1]})
        client = llm.Client()
        client.info = client._probe()
        results = [client.complete(spec["messages"], spec["max_tokens"]) for _ in range(4)]
        check("effort off on a server that only knows low/medium/high: only that field "
              "is dropped, and the model still does not think",
              client.learned.get("rejected") == ["reasoning_effort"]
              and "chat_template_kwargs" in mockllm.State.bodies[-1]
              and all(r["text"] and not r["thought"] for r in results),
              (client.learned.get("rejected"), [r["thought"] for r in results]))
        bot_config.save({"llm.reasoning_effort": "high"})
        result = client.complete(spec["messages"], spec["max_tokens"])
        check("effort high on the same server: sent again, and taken",
              mockllm.State.bodies[-1].get("reasoning_effort") == "high"
              and not client.learned.get("rejected") and result["text"] and result["thought"],
              (client.learned.get("rejected"), mockllm.State.bodies[-1].get("reasoning_effort")))
    finally:
        server.shutdown()
        server.server_close()
    client, results = run("separate", "completion", **{"llm.reasoning_effort": "high"})
    check("effort high in completion mode: the template is rendered to think",
          client.template_vars()["reasoning_effort"] == "high"
          and all(r["text"] and r["thought"] for r in results),
          [(r["text"], r["thought"]) for r in results])
    from app import db
    for old, new in (("allow", "default"), ("off", "none")):
        db.set_meta(bot_config.META_KEY, json.dumps({"llm.thinking": old}))
        bot_config.save({})
        check("effort: the old reasoning switch '%s' carries over as '%s'" % (old, new),
              bot_config.get("llm.reasoning_effort") == new, bot_config.get("llm.reasoning_effort"))
    bot_config.reset("llm")


def test_profiles() -> None:
    print("\n== profiles ==")
    from app import bootstrap, db
    with contextlib.redirect_stdout(io.StringIO()):
        bootstrap.seed()
    from app.bots import config as bot_config, factory
    from app.models import users
    field = bot_config.FIELDS_BY_KEY["profiles.inventory"]
    cleaned = bot_config.clean(field, {"public": 50, "friends": 50, "private": 50, "bogus": 9})
    check("profiles: shares are cleaned to whole percents adding to 100",
          sum(cleaned.values()) == 100 and set(cleaned) == {"public", "friends", "private"}
          and max(cleaned.values()) - min(cleaned.values()) <= 1, cleaned)
    check("profiles: an all-zero table falls back to the default",
          bot_config.clean(field, {"public": 0, "friends": 0, "private": 0}) == field.default)
    check("profiles: every privacy field has a setting",
          all(("profiles." + k) in bot_config.FIELDS_BY_KEY for k in users.PRIVACY_FIELDS))
    sections = {s["id"]: s for s in bot_config.schema()["sections"]}
    check("profiles: shown as a submenu of In-Game Behaviour",
          sections.get("profiles", {}).get("parent") == "ingame")
    # the old single "public server" share carries over
    db.set_meta(bot_config.META_KEY, json.dumps({"creation.public_server_share": 70}))
    bot_config.save({})
    check("profiles: the old public-server share carries over",
          bot_config.get("profiles.server") == {"public": 70, "friends": 30, "private": 0},
          bot_config.get("profiles.server"))
    bot_config.reset("profiles")
    check("profiles: reset returns the defaults",
          bot_config.get("profiles.server") == bot_config.FIELDS_BY_KEY["profiles.server"].default)
    bot_config.save({"profiles.inventory": {"public": 20, "friends": 30, "private": 50},
                     "profiles.theme": {"auto": 0, "dark": 100, "light": 0},
                     "profiles.messenger": {"on": 60, "off": 40}})
    rng = random.Random(11)
    draws = [factory.profile_settings(rng) for _ in range(6000)]
    share = {v: sum(1 for p, _t, _m in draws
                    if p.get("inventory", "public") == v) / 6000.0 * 100
             for v in ("public", "friends", "private")}
    check("profiles: inventory draws follow the chances",
          abs(share["public"] - 20) < 3 and abs(share["friends"] - 30) < 3
          and abs(share["private"] - 50) < 3, share)
    check("profiles: a 100% theme is always dealt",
          all(t == "dark" for _p, t, _m in draws))
    off = sum(1 for _p, _t, m in draws if m.get("messenger") is False) / 60.0
    check("profiles: messenger switch follows its chance", abs(off - 40) < 3, "%.1f%%" % off)
    check("profiles: only settings that differ from the default are stored",
          all(v != users.PRIVACY_FIELDS[k] for p, _t, _m in draws for k, v in p.items()))
    # what a bot's ledger says it paid is the market's own price
    from app.models import catalog, crates
    armory = [it for it in catalog.ALL_ITEMS if crates.in_armory(it)]
    hat = catalog.get("hat_traffic_cone")
    check("profiles: a bot pays the market's price, the Event Armory's premium included",
          bool(armory)
          and all(factory._cost(it) == crates.price_of(it) > int(it["price"]) for it in armory)
          and factory._cost(hat) == (crates.price_of(catalog.get("crate_classic"))
                                     + crates.price_of(catalog.get("key_standard"))),
          [it["id"] for it in armory if factory._cost(it) != crates.price_of(it)][:3])
    bot_config.save({"llm.enabled": False, "creation.username_source": "procedural",
                     "creation.profile_source": "procedural"})
    made = factory.create_batch(300, random.Random(12), None)
    rows = [dict(r) for r in db.query("SELECT * FROM users WHERE is_bot=1")]
    private = sum(1 for r in rows if users.privacy_of(r)["inventory"] == "private")
    hidden = sum(1 for r in rows if not users.prefs_of(r)["messenger"])
    check("profiles: created bots carry the settings",
          len(made) == 300 and len(rows) >= 300 and 0.35 < private / len(rows) < 0.65
          and all(users.theme_of(r) == "dark" for r in rows) and 0.25 < hidden / len(rows) < 0.55,
          "%d/%d private, %d hidden" % (private, len(rows), hidden))
    from app.bots import arms
    from app.models import avatars, catalog as cat, economy
    carry, honest = 0, True
    for card in made:
        hb = avatars.descriptor(int(card["id"]))["hotbar"]
        if any(e and not arms.free(e["item_id"]) for e in hb):
            carry += 1
        if not hb[0] or hb[0]["item_id"] != "use_pistol":
            honest = False
    check("profiles: most new bots carry weapons they bought, and the pistol stays",
          carry >= len(made) * 0.8 and honest, "%d/%d" % (carry, len(made)))
    events = sum(1 for r in db.query("SELECT i.item_id FROM inventory i JOIN users u ON u.id=i.user_id"
                                     " WHERE u.is_bot=1")
                 if (cat.get(r["item_id"]) or {}).get("slot") == "usable" and (cat.get(r["item_id"]) or {}).get("event"))
    check("profiles: some bots own event weapons from the Event Armory", events > 0, events)
    # bots from before: nothing bought, the free three on the hotbar, some Noogets
    old = [int(c["id"]) for c in made[:40]]
    bought_ids = [it["id"] for it in cat.by_slot("usable") if not arms.free(it["id"])]
    for uid in old:
        db.execute("DELETE FROM inventory WHERE user_id=? AND item_id IN (%s)"
                   % ",".join("?" * len(bought_ids)), [uid] + bought_ids)
        inv = {r["item_id"]: r["id"] for r in db.query(
            "SELECT id, item_id FROM inventory WHERE user_id=?", (uid,))}
        db.execute("UPDATE avatars SET hotbar=? WHERE user_id=?",
                   (json.dumps([inv.get(i, 0) for i in cat.DEFAULT_HOTBAR]), uid))
        db.execute("UPDATE users SET credits=6000 WHERE id=?", (uid,))
    first = factory.backfill_arms()
    armed = sum(1 for uid in old if any(e and not arms.free(e["item_id"])
                                        for e in avatars.descriptor(uid)["hotbar"]))
    paid = all(db.scalar("SELECT COUNT(*) FROM credit_ledger WHERE user_id=? AND reason LIKE 'Bought %'",
                         (uid,)) >= 1 for uid in old if economy.balance(uid) < 6000)
    check("profiles: the backfill arms the old bots, paid for from their balance",
          armed >= len(old) * 0.6 and paid and all(economy.balance(uid) >= 0 for uid in old),
          "%d/%d armed, %s" % (armed, len(old), first))
    check("profiles: a second backfill changes nothing", factory.backfill_arms() == {"armed": 0, "hotbars": 0})
    # "Hotbar changes": from the inventory only -- nothing bought, nothing given
    ids = [int(c["id"]) for c in made[40:120]]
    inv_before = {uid: sorted(r["id"] for r in db.query("SELECT id FROM inventory WHERE user_id=?", (uid,)))
                  for uid in ids}
    cash_before = {uid: economy.balance(uid) for uid in ids}
    rng2, changed, bad = random.Random(9), 0, []
    for _ in range(4):
        for uid in ids:
            if factory.change_hotbar(uid, {}, rng2) is not None:
                changed += 1
            owned_ids = {inv for inv, _item in factory.usable_owned(uid)}
            hb = [int(x or 0) for x in avatars.raw_avatar(uid)["hotbar"]]
            if any(i and i not in owned_ids for i in hb):
                bad.append(uid)
    same_inv = all(sorted(r["id"] for r in db.query("SELECT id FROM inventory WHERE user_id=?", (uid,)))
                   == inv_before[uid] for uid in ids)
    check("profiles: a hotbar change only uses what is in the bot's inventory",
          changed > 50 and not bad and same_inv and all(economy.balance(u) == cash_before[u] for u in ids),
          "%d changes, %d off-inventory" % (changed, len(bad)))
    plain = next((uid for uid in ids if all(arms.free(i) for _inv, i in factory.usable_owned(uid))), None)
    if plain is None:
        plain = ids[0]
        extra = [it["id"] for it in cat.by_slot("usable") if not arms.free(it["id"])]
        db.execute("DELETE FROM inventory WHERE user_id=? AND item_id IN (%s)" % ",".join("?" * len(extra)),
                   [plain] + extra)
        inv = {r["item_id"]: r["id"] for r in db.query("SELECT id, item_id FROM inventory WHERE user_id=?", (plain,))}
        db.execute("UPDATE avatars SET hotbar=? WHERE user_id=?",
                   (json.dumps([inv.get(i, 0) for i in cat.DEFAULT_HOTBAR]), plain))
    check("profiles: a bot with only the free three keeps them",
          factory.change_hotbar(plain, {}, rng2) is None)
    # the director's minute: online bots only, the rate from the Bots Zone
    from app.bots import director as dm
    d = dm.Director()
    d.load()
    online = [d.index_of(uid) for uid in ids[:30]]
    offline = [d.index_of(uid) for uid in ids[30:60]]
    for i in online:
        d.state[i] = dm.IDLE
    for i in offline:
        d.state[i] = dm.OFFLINE
    world = dm.WORLD_IDS[0]
    # the bot in a live round owns something beyond the free three, so it has a change to send
    live_i = next(i for i in online if any(not arms.free(item) for _inv, item in
                                           factory.usable_owned(int(d.uids[i]))))
    live_uid = int(d.uids[live_i])
    d.state[live_i] = dm.PLAYING
    d.world[live_i] = dm.WORLD_INDEX[world]
    d.live[world][live_uid] = 7
    snap = {uid: list(avatars.raw_avatar(uid)["hotbar"]) for uid in ids[:60]}
    bot_config.save({"ingame.hotbar_change_per_minute": 0})
    with d.lock:
        d._hotbar_roll(_now_int())
    check("profiles: Hotbar changes at 0% changes nobody", not d.ops[world] and
          all(list(avatars.raw_avatar(uid)["hotbar"]) == snap[uid] for uid in ids[:60]))
    bot_config.save({"ingame.hotbar_change_per_minute": 100})
    picked = []
    real_changes = d._hotbar_changes
    d._hotbar_changes = lambda picks, rate, cap: picked.extend(picks)
    with d.lock:
        d._hotbar_roll(_now_int())
    d._hotbar_changes = real_changes
    rolled = {uid for uid, _w, _i in picked}
    check("profiles: Hotbar changes only ever picks bots in a round",
          rolled and rolled <= {int(d.uids[i]) for i in range(d.n) if d.state[i] == dm.PLAYING})
    d._hotbar_changes([(live_uid, world, 7)] + [(int(d.uids[i]), "", None) for i in online if i != live_i],
                      1.0, 1.0)
    ops = [o for o in d.ops[world] if o.get("op") == "rearm"]
    owned_live = {inv for inv, _item in factory.usable_owned(live_uid)}
    check("profiles: a bot in a live round is sent its new hotbar, all of it its own",
          len(ops) == 1 and ops[0]["uid"] == live_uid and ops[0]["inst"] == 7
          and all(e is None or int(e["inv_id"]) in owned_live for e in ops[0]["hotbar"]),
          ops[:1])
    check("profiles: the changes are counted for the Bot Stats", d.stats()["counters"]["hotbar_changes"] > 0)
    # Loadout planning (Dynamic Modifiers): between games, from the inventory only
    inv_before = {uid: sorted(r["id"] for r in db.query("SELECT id FROM inventory WHERE user_id=?", (uid,)))
                  for uid in ids}
    cash_before = {uid: economy.balance(uid) for uid in ids}
    planned, off_inv = 0, []
    for uid in ids:
        if factory.plan_loadout(uid, {}, rng2, unsettled=True):
            planned += 1
        owned_ids = {inv for inv, _item in factory.usable_owned(uid)}
        if any(int(i or 0) and int(i) not in owned_ids for i in avatars.raw_avatar(uid)["hotbar"]):
            off_inv.append(uid)
    check("profiles: loadout planning only uses what is in the bot's inventory",
          planned > 10 and not off_inv
          and all(sorted(r["id"] for r in db.query("SELECT id FROM inventory WHERE user_id=?", (uid,)))
                  == inv_before[uid] and economy.balance(uid) == cash_before[uid] for uid in ids),
          "%d planned, %d off-inventory" % (planned, len(off_inv)))

    def loadout_picks(settings):
        bot_config.save(settings)
        got = []
        real = d._loadout_changes
        d._loadout_changes = lambda picks: got.extend(picks)
        with d.lock:
            d._loadout_roll(_now_int())
        d._loadout_changes = real
        return got
    full = {"modifiers.loadout_enabled": True, "modifiers.loadout_per_hour": 100,
            "modifiers.loadout_offline": True}
    picks = {u for u, _c, _cap, _r in loadout_picks(full)}
    in_round = {int(d.uids[i]) for i in range(d.n) if d.state[i] == dm.PLAYING}
    check("profiles: loadout planning never picks a bot that is in a round",
          picks and not picks & in_round, len(picks))
    online_only = {u for u, _c, _cap, _r in loadout_picks(dict(full, **{"modifiers.loadout_offline": False}))}
    check("profiles: with Offline bots too off, only bots online between games plan",
          online_only and all(d.state[d.index_of(u)] in (dm.IDLE, dm.WAKING) for u in online_only))
    check("profiles: Loadout planning switched off picks nobody",
          not loadout_picks(dict(full, **{"modifiers.loadout_enabled": False}))
          and not loadout_picks(dict(full, **{"modifiers.loadout_per_hour": 0})))
    # just after a game, more likely -- more again after a rough one
    fresh_off = [int(d.uids[i]) for i in offline]
    for uid in fresh_off[:10]:
        d.after_game[uid] = (_now_int(), True)
    slow = dict(full, **{"modifiers.loadout_per_hour": 5, "modifiers.loadout_after_game": 1000})
    tally = collections.Counter()
    for _ in range(40):
        for u, _c, _cap, _r in loadout_picks(slow):
            tally["after" if u in fresh_off[:10] else ("other" if u in fresh_off[10:20] else "-")] += 1
    check("profiles: just after a game a bot is likelier to plan its loadout",
          tally["after"] > tally["other"] * 3, dict(tally))
    bot_config.reset("modifiers")
    bot_config.reset("ingame")
    owner = rows[0]
    check("profiles: the site honours a bot's private inventory",
          users.can_view(dict(owner, privacy=json.dumps({"inventory": "private"})),
                         "inventory", 0, False) is False)
    bot_config.save({"profiles.vary": False})
    plain = [factory.profile_settings(rng) for _ in range(200)]
    check("profiles: switched off, every bot keeps the site defaults",
          all(p == {} and t == "auto" and m == {} for p, t, m in plain))
    bot_config.reset("profiles")
    # Shuffle loadouts (Bot Creation): every bot out of a live round, all five slots
    d.live[world][live_uid] = 7
    before = {uid: list(avatars.raw_avatar(uid)["hotbar"]) for uid in ids}
    kept_director = dm._director
    dm._director = d
    try:
        started, _message = factory.start_shuffle(ids)
        deadline = time.time() + 60.0
        while factory.job_status()["job"]["running"] and time.time() < deadline:
            time.sleep(0.05)
    finally:
        dm._director = kept_director
    job = factory.job_status()["job"]
    after = {uid: list(avatars.raw_avatar(uid)["hotbar"]) for uid in ids}
    own = {uid: dict(factory.usable_owned(uid)) for uid in ids}
    moved = [uid for uid in ids if after[uid] != before[uid]]
    check("shuffle: a bot in a live round keeps its hotbar", after[live_uid] == before[live_uid])
    check("shuffle: every other bot's hotbar is dealt again",
          started and job["kind"] == "shuffle" and not job["running"] and len(moved) == len(ids) - 1
          and job["changed"] == len(moved), (len(moved), len(ids), job.get("log", [])[-1:]))
    check("shuffle: only ever what the bot owns, never twice, always something to fight with",
          all(all(inv == 0 or inv in own[uid] for inv in after[uid])
              and len([i for i in after[uid] if i]) == len({i for i in after[uid] if i})
              and any(arms.role(own[uid][i]) != "gear" for i in after[uid] if i) for uid in moved))
    check("shuffle: all five slots move -- slot 1 is not always the pistol",
          sum(1 for uid in moved if own[uid].get(after[uid][0]) != "use_pistol") > len(moved) // 3)
    # what it dealt is kept: a restart's backfill never lays it out again,
    # and for a day neither loadout planning nor hotbar changes touch it
    factory.backfill_arms()
    kept = {uid: list(avatars.raw_avatar(uid)["hotbar"]) for uid in moved}
    check("shuffle: a restart keeps every hotbar the shuffle dealt",
          all(kept[uid] == after[uid] for uid in moved),
          sum(1 for uid in moved if kept[uid] != after[uid]))
    planned = sum(1 for uid in moved
                  if factory.plan_loadout(uid, {"explore": 1.0, "collector": 1.0},
                                          random.Random(uid), unsettled=True))
    changed_up = sum(1 for uid in moved
                     if factory.change_hotbar(uid, {"chaos": 1.0}, random.Random(uid)) is not None)
    check("shuffle: for a day planning and change-ups leave the dealt hotbars alone",
          all(factory.shuffle_held(uid) for uid in moved) and not factory.shuffle_held(live_uid)
          and planned == 0 and changed_up == 0, (planned, changed_up))
    check("shuffle: the hold ends after a day",
          not factory.shuffle_held(moved[0], factory._now() + factory.HOLD_SECONDS + 60))
    # Open shuffle: five random marketplace weapons, the new ones given
    pool = set(factory.market_weapons())

    def owned_rows(uid):
        return {int(r["id"]): (r["item_id"], r["source"], r["tier"]) for r in db.query(
            "SELECT id, item_id, source, tier FROM inventory WHERE user_id=?", (uid,))}

    inv_before = {uid: owned_rows(uid) for uid in ids}
    bars_before = {uid: list(avatars.raw_avatar(uid)["hotbar"]) for uid in ids}
    dm._director = d
    try:
        started, _message = factory.start_open_shuffle(ids)
        deadline = time.time() + 60.0
        while factory.job_status()["job"]["running"] and time.time() < deadline:
            time.sleep(0.05)
    finally:
        dm._director = kept_director
    job = factory.job_status()["job"]
    bars_after = {uid: list(avatars.raw_avatar(uid)["hotbar"]) for uid in ids}
    inv_after = {uid: owned_rows(uid) for uid in ids}
    dealt = [uid for uid in ids if uid != live_uid]
    new_rows = {uid: {k: v for k, v in inv_after[uid].items() if k not in inv_before[uid]} for uid in ids}
    check("open shuffle: the marketplace has weapons to deal", len(pool) >= catalog.HOTBAR_SIZE, len(pool))
    check("open shuffle: a bot in a live round keeps its hotbar and its inventory",
          bars_after[live_uid] == bars_before[live_uid] and inv_after[live_uid] == inv_before[live_uid])
    check("open shuffle: every other bot is dealt five different marketplace weapons it now owns",
          started and job["kind"] == "open_shuffle" and not job["running"] and job["changed"] == len(dealt)
          and all(len(bars_after[uid]) == catalog.HOTBAR_SIZE and all(bars_after[uid])
                  and len(set(bars_after[uid])) == catalog.HOTBAR_SIZE
                  and all(inv in inv_after[uid] and inv_after[uid][inv][0] in pool for inv in bars_after[uid])
                  for uid in dealt), (job.get("changed"), len(dealt), job.get("log", [])[-1:]))
    check("open shuffle: the weapons a bot lacked are added to its inventory, plain copies, once",
          job["given"] == sum(len(new_rows[uid]) for uid in ids)
          and all(src == "shuffle" and tier == "normal" for uid in ids for _item, src, tier in new_rows[uid].values())
          and all(len({item for item, _s, _t in new_rows[uid].values()}) == len(new_rows[uid]) for uid in ids)
          and all(item not in {i for i, _s, _t in inv_before[uid].values()}
                  for uid in ids for item, _s, _t in new_rows[uid].values()),
          (job.get("given"), sum(len(new_rows[uid]) for uid in ids)))
    check("open shuffle: nothing the bots had is taken away",
          all(set(inv_before[uid]) <= set(inv_after[uid]) for uid in ids))
    check("open shuffle: something to shoot at range on every hotbar",
          all(any(arms.role(inv_after[uid][inv][0]) != "melee" for inv in bars_after[uid]) for uid in dealt))
    factory.backfill_arms()
    check("open shuffle: the dealt hotbars are held like a plain shuffle's",
          all(factory.shuffle_held(uid) for uid in dealt)
          and all(list(avatars.raw_avatar(uid)["hotbar"]) == bars_after[uid] for uid in dealt))
    db.execute("DELETE FROM users WHERE is_bot=1")


def test_scale(count: int) -> None:
    print("\n== scale (%d bots) ==" % count)
    from app import bootstrap
    with contextlib.redirect_stdout(io.StringIO()):
        bootstrap.seed()
    from app.bots import config as bot_config, director as dm, factory
    bot_config.save({"llm.enabled": False, "creation.username_source": "procedural",
                     "creation.profile_source": "procedural"})
    d = dm.get()
    d.load()
    rng = random.Random(5)
    started = time.time()
    made = 0
    while made < count:
        made += len(factory.create_batch(min(250, count - made), rng, None))
    rate = made / max(0.001, time.time() - started)
    check("scale: created %d bots (%.0f/s)" % (made, rate), made == count)
    import app.game.registry as registry
    registry.STALE_AFTER = 1e9
    for world in dm.WORLD_IDS:
        registry.heartbeat(world, {"world": world, "players": 0, "instances": []})
    fresh = dm.Director()
    t = time.time()
    fresh.load()
    check("scale: director loads in under 5s", time.time() - t < 5, "%.2fs" % (time.time() - t))
    now = int(time.time())
    cost = 0.0
    for s in range(600):
        tt = now + s
        t0 = time.perf_counter()
        want = fresh.targets(tt)
        for i in fresh._due(tt, 800):
            fresh._event(i, tt, *want)
        if s % 5 == 0:
            fresh._control(tt)
        fresh._summarise(tt)
        cost += time.perf_counter() - t0
    per_tick = cost / 600 * 1000.0
    want_online, want_playing = fresh.targets(now + 600)
    check("scale: online tracks the curve (within 5%)",
          abs(fresh.online - want_online) <= max(5, want_online * 0.05),
          "%d vs %d" % (fresh.online, want_online))
    check("scale: director tick %.2f ms" % per_tick, per_tick < 25.0)
    import resource
    from app import config as site_config
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
    size = sum(p.stat().st_size
               for p in site_config.DB_PATH.parent.glob(site_config.DB_PATH.name + "*"))
    folders = sum(1 for _ in (site_config.DATA_DIR / "bots" / "accounts").glob("*/*"))
    print("  info  peak memory %.0f MB for the whole process; database %.1f MB (%.1f KB per bot);"
          " %d bot folders" % (rss, size / 1e6, size / 1024.0 / max(1, count), folders))


def test_joins() -> None:
    """"Players joined this week" (the home page, and the parents' landing):
    a bot the Bots Zone made today counts, though its profile shows a join
    date months back."""
    print("\n== bots in 'joined this week' ==")
    from app import bootstrap, db
    with contextlib.redirect_stdout(io.StringIO()):
        bootstrap.seed()
    from app.bots import config as bot_config, factory
    from app.family import community
    from app.social import feed

    week = int(time.time()) - 7 * 86400
    home_before = feed._stats_snapshot()["new_users_week"]
    land_before = community._snapshot(True)["new_week"]
    people_before = community._snapshot(False)["new_week"]
    bot_config.save({"llm.enabled": False, "creation.username_source": "procedural",
                     "creation.profile_source": "procedural"})
    made = factory.create_batch(25, random.Random(77), None)
    ids = [int(c["id"]) for c in made]
    marks = ",".join("?" * len(ids))
    backdated = int(db.scalar("SELECT COUNT(*) FROM users WHERE created_at<=? AND id IN (%s)" % marks,
                              [week] + ids))
    check("joins: the batch is made, most of it showing a join date over a week old",
          len(made) == 25 and backdated >= 10, (len(made), backdated))
    home = feed._stats_snapshot()["new_users_week"]
    check("joins: the home page's 'players joined this week' counts all 25 new bots",
          home - home_before == 25, (home_before, home))
    land = community._snapshot(True)["new_week"]
    check("joins: so does the parents' landing ('N joined this week')",
          land - land_before == 25, (land_before, land))
    people = community._snapshot(False)["new_week"]
    check("joins: ...and with BLOCKHAVEN_COMMUNITY_BOTS off, the landing counts people only",
          people == people_before, (people_before, people))
    old = int(time.time()) - 30 * 86400
    db.execute("UPDATE bot_profiles SET created_at=? WHERE user_id IN (%s)" % marks, [old] + ids)
    db.execute("UPDATE users SET created_at=? WHERE id IN (%s)" % marks, [old] + ids)
    home = feed._stats_snapshot()["new_users_week"]
    check("joins: bots made a month ago no longer count as this week's",
          home == home_before, (home_before, home))


def test_pets() -> None:
    """Bots' pets (app/bots/petgen.py): each one well made and unlike any
    other, stored the way a player's is, and dealt at the Bots Zone's rate --
    on creation and by "Shuffle pets"."""
    print("\n== bot pets ==")
    from app import bootstrap, db
    with contextlib.redirect_stdout(io.StringIO()):
        bootstrap.seed()
    from app.bots import config as bot_config, factory, petgen, personas
    from app.models import avatars, catalog, market, pet_care, users
    from app.models import pets as pet_model

    # ---- the designs themselves
    rng = random.Random(41)
    names, looks = set(), set()
    designs = []
    for i in range(700):
        tags = personas.draw_tags(rng, rng.randint(6, 9), {})
        traits = personas.derive_traits(tags, rng)
        designs.append((petgen.design(rng, traits, tags, names, looks), traits))
    allowed = set(catalog.PALETTE_HEX)
    bad_colour, bad_tags, bad_outfit, bad_name = [], [], [], []
    for pet, _traits in designs:
        own = {c.lower() for c in pet_model.SPECIES[pet["species"]]["colors"].values()}
        cols = pet["colors"]
        if sorted(cols) != sorted(pet_model.COLOR_KEYS) or any(
                v not in allowed and v not in own for v in cols.values()) \
                or cols["eyes"] == cols["skin"] or cols["hair"] == cols["skin"]:
            bad_colour.append(pet["name"])
        tags = pet["tags"]
        if not (1 <= len(tags) <= pet_model.MAX_TAGS) or len(set(tags)) != len(tags) or \
                any(t not in pet_model.TAGS for t in tags) or \
                any(frozenset((a, b)) in petgen.CONFLICTS for a in tags for b in tags if a != b):
            bad_tags.append((pet["name"], tags))
        slots = [pet_model.ITEMS_BY_ID[i]["slot"] for i in pet["outfit"]
                 if i in pet_model.ITEMS_BY_ID]
        if len(slots) != len(pet["outfit"]) or len(set(slots)) != len(slots) or \
                len(slots) > 4 or any(s not in pet_model.COSMETIC_SLOTS for s in slots):
            bad_outfit.append((pet["name"], pet["outfit"]))
        if pet_model.clean_name(pet["name"], "x") != pet["name"] or len(pet["name"]) > pet_model.NAME_MAX:
            bad_name.append(pet["name"])
    pets_only = [p for p, _t in designs]
    check("pets: every colour is the editor's palette or her species' own, faces readable",
          not bad_colour, bad_colour[:5])
    check("pets: one to three persona tags that fit together", not bad_tags, bad_tags[:3])
    check("pets: an outfit of up to four pieces, one per slot", not bad_outfit, bad_outfit[:3])
    check("pets: every name is a valid pet name", not bad_name, bad_name[:5])
    check("pets: 700 pets, 700 different names",
          len({p["name"].lower() for p in pets_only}) == 700)
    check("pets: 700 pets, 700 different looks",
          len({petgen._look_key(p["species"], p["colors"]) for p in pets_only}) == 700)
    species = collections.Counter(p["species"] for p in pets_only)
    schemes = collections.Counter(p["scheme"] for p in pets_only)
    check("pets: all five species and every colour scheme turn up",
          set(species) == set(pet_model.SPECIES_ORDER) and len(schemes) == len(petgen.SCHEMES),
          (dict(species), dict(schemes)))
    dressed = sum(1 for p in pets_only if p["outfit"])
    tag_counts = collections.Counter(len(p["tags"]) for p in pets_only)
    check("pets: most wear something and tag counts vary",
          0.4 < dressed / 700.0 < 0.95 and len(tag_counts) == 3, (dressed, dict(tag_counts)))
    led = set(petgen.LED_EYES) | {pet_model.SPECIES["pixel"]["colors"]["eyes"].lower()}
    check("pets: Pixel's LED eyes are always a bright colour",
          all(p["colors"]["eyes"] in led for p in pets_only if p["species"] == "pixel"),
          sorted({p["colors"]["eyes"] for p in pets_only if p["species"] == "pixel"} - led))
    rng2 = random.Random(7)
    rich = [petgen.design(rng2, {"wealth": 0.95}, (), set(), set()) for _ in range(400)]
    poor = [petgen.design(rng2, {"wealth": 0.05}, (), set(), set()) for _ in range(400)]
    epic = lambda group: sum(1 for p in group if pet_model.SPECIES[p["species"]]["rarity"] == "epic") / float(len(group))
    check("pets: richer owners have Epic pets more often", epic(rich) > epic(poor) + 0.1,
          (round(epic(rich), 2), round(epic(poor), 2)))

    # ---- created with a pet
    bot_config.save({"llm.enabled": False, "creation.username_source": "procedural",
                     "creation.profile_source": "procedural", "creation.pet_chance": 100})
    made = factory.create_batch(40, random.Random(42), None)
    problems = []
    for card in made:
        uid = int(card["id"])
        owned = pet_model.owned(uid)
        payload = pet_model.payload(uid)
        desc = avatars.descriptor(uid)
        row = users.get_by_id(uid)
        last = db.query_one("SELECT balance_after FROM credit_ledger WHERE user_id=?"
                            " ORDER BY created_at DESC, id DESC LIMIT 1", (uid,))
        care = pet_care.state(uid, payload["inv_id"]) if payload else None
        wear_ok = payload is not None and all(
            slot in pet_model.COSMETIC_SLOTS for slot in (payload.get("items") or {}))
        if not (len(owned) == 1 and payload and desc.get("pet") and desc["pet"]["name"] == card["pet"]["name"]
                and payload["colors"] == card["pet"]["colors"] and payload["tags"] == card["pet"]["tags"]
                and len(payload["items"]) == len(card["pet"]["outfit"]) and wear_ok and care
                and last is not None and int(last["balance_after"]) == int(row["credits"])):
            problems.append(card["name"])
    check("pets: at 100%%, all %d new bots arrive with their pet, drawn, worn and cared for" % len(made),
          len(made) == 40 and not problems, problems[:4])
    sample = made[0]
    uid, inv = int(sample["id"]), pet_model.active_id(int(sample["id"]))
    renamed = pet_model.save(uid, inv, name="Testpet")
    check("pets: a bot's pet answers the player's own pet calls (rename, compact, expand)",
          renamed["name"] == "Testpet"
          and pet_model.expand(pet_model.compact(pet_model.payload(uid)))["name"] == "Testpet")
    bot_config.save({"creation.pet_chance": 0})
    none = factory.create_batch(30, random.Random(43), None)
    check("pets: at 0%, nobody arrives with a pet",
          len(none) == 30 and not any(pet_model.payload(int(c["id"])) for c in none))
    bot_config.save({"creation.pet_chance": 40})
    some = factory.create_batch(300, random.Random(44), None)
    share = sum(1 for c in some if pet_model.payload(int(c["id"]))) / max(1, len(some))
    check("pets: at 40%, about 40% arrive with a pet", 0.31 < share < 0.49, "%.1f%%" % (share * 100))

    # ---- a real player's pet is never touched by a shuffle
    player = users.create_user("pet_owner_test", "hunter22")
    db.execute("UPDATE users SET credits=50000 WHERE id=?", (player["id"],))
    market.purchase(int(player["id"]), "pet_luna")
    theirs = pet_model.payload(int(player["id"]))

    def shuffle(chance: int) -> Dict[str, Any]:
        bot_config.save({"creation.pet_chance": chance})
        uids = [int(r["id"]) for r in db.query("SELECT id FROM users WHERE is_bot=1")]
        ok, _msg = factory.start_pet_shuffle(uids)
        deadline = time.time() + 120
        while time.time() < deadline:
            job = factory.job_status()["job"]
            if job and job.get("kind") == "pet_shuffle" and not job.get("running"):
                return job
            time.sleep(0.2)
        return {"timeout": True, "ok": ok}

    def audit() -> Dict[str, Any]:
        bots = [int(r["id"]) for r in db.query("SELECT id FROM users WHERE is_bot=1")]
        with_pet = [u for u in bots if pet_model.payload(u)]
        species_ids = petgen.species_item_ids()
        marks = ",".join("?" * len(species_ids))
        doubles = db.scalar("SELECT COUNT(*) FROM (SELECT user_id FROM inventory i JOIN users u ON u.id=i.user_id"
                            " WHERE u.is_bot=1 AND i.item_id IN (%s) GROUP BY user_id HAVING COUNT(*)>1)" % marks,
                            species_ids, 0)
        orphans = db.scalar("SELECT COUNT(*) FROM pets p LEFT JOIN inventory i ON i.id=p.inv_id WHERE i.id IS NULL", (), 0) + \
            db.scalar("SELECT COUNT(*) FROM pet_care c LEFT JOIN inventory i ON i.id=c.inv_id WHERE i.id IS NULL", (), 0)
        stray = db.scalar("SELECT COUNT(*) FROM avatars a JOIN users u ON u.id=a.user_id WHERE u.is_bot=1 AND a.pet>0"
                          " AND NOT EXISTS (SELECT 1 FROM inventory i WHERE i.id=a.pet AND i.user_id=a.user_id)", (), 0)
        loose = 0
        for u in bots:
            if not pet_model.payload(u) and db.scalar(
                    "SELECT COUNT(*) FROM inventory WHERE user_id=? AND item_id IN (%s)"
                    % ",".join("?" * len(petgen.all_item_ids())), [u] + petgen.all_item_ids(), 0):
                loose += 1
        names = [pet_model.payload(u)["name"].lower() for u in with_pet]
        looks = [petgen._look_key(pet_model.payload(u)["species"], pet_model.payload(u)["colors"]) for u in with_pet]
        return {"bots": len(bots), "with": len(with_pet), "doubles": doubles, "orphans": orphans,
                "stray": stray, "loose": loose, "unique_names": len(set(names)) == len(names),
                "unique_looks": len(set(looks)) == len(looks)}

    job = shuffle(50)
    a = audit()
    clean = lambda a: not a["doubles"] and not a["orphans"] and not a["stray"] and not a["loose"]
    check("pets: a 50% shuffle leaves about half the bots with a pet",
          not job.get("timeout") and 0.4 < a["with"] / max(1, a["bots"]) < 0.6, (job.get("given"), a))
    check("pets: after the shuffle, one pet each, nothing orphaned or left lying about", clean(a), a)
    check("pets: after the shuffle, every bot's pet has her own name and her own look",
          a["unique_names"] and a["unique_looks"], a)
    shuffle(100)
    a100 = audit()
    check("pets: a 100% shuffle gives every bot a pet, still all different",
          a100["with"] == a100["bots"] and clean(a100) and a100["unique_names"] and a100["unique_looks"], a100)
    shuffle(0)
    a0 = audit()
    check("pets: a 0% shuffle takes every bot's pet away, and her outfit", a0["with"] == 0 and clean(a0), a0)
    mine = pet_model.payload(int(player["id"]))
    check("pets: a player's own pet is never touched by a shuffle",
          mine is not None and theirs is not None and mine["inv_id"] == theirs["inv_id"]
          and mine["name"] == theirs["name"])
    census = petgen.census()
    check("pets: the Bots Zone's census counts them", census["bots"] == a0["bots"] and census["with_pet"] == 0, census)


def main(argv: List[str]) -> int:
    global VERBOSE
    parser = argparse.ArgumentParser()
    parser.add_argument("groups", nargs="*", default=["unit", "llm", "chat", "live", "profiles", "pets", "joins", "scale"])
    parser.add_argument("-v", "--verbose", action="store_true")
    parser.add_argument("--bots", type=int, default=20000)
    parser.add_argument("--seconds", type=float, default=150.0)
    args = parser.parse_args(argv[1:])
    VERBOSE = args.verbose
    isolate()
    if "unit" in args.groups:
        test_unit()
    if "llm" in args.groups:
        test_llm()
    if "chat" in args.groups:
        test_chat()
    if "live" in args.groups:
        test_live(args.seconds)
    if "profiles" in args.groups:
        test_profiles()
    if "pets" in args.groups:
        test_pets()
    if "joins" in args.groups:
        test_joins()
    if "scale" in args.groups:
        test_scale(args.bots)
    print("\n%d passed, %d failed" % (len(PASSED), len(FAILED)))
    for name in FAILED:
        print("  failed: %s" % name)
    return 1 if FAILED else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
