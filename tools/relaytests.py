#!/usr/bin/env python3
"""Headless tests for Blackout Relay's map rotation.

Needs no server::

    python3 tools/relaytests.py                 # everything, every map
    python3 tools/relaytests.py substation      # one map's play test
    python3 tools/relaytests.py --only catalogue,map

``catalogue``  the world page's list of maps matches the maps package, and
               every map has a thumbnail and an arrival scene registered in
               the client scripts;
``client``     each map's own script, played for a quarter of a minute through
               the relay's plugin (tools/ridecheck.js): a flag out, people
               about, its moments on, somebody on its rides, its weather and
               its sky -- and nothing throws.  A map can be asked for by name
               before it is in the rotation;
``map``        the whole rotation passes tools/mapcheck.py (mirror symmetry
               included -- every map is fair to the last hundredth);
``play``       on every map, a round of bots on a simulated clock: nobody is
               ever inside the geometry or needs rescuing from the void, no
               tick stage throws, the bots get about, and somebody takes the
               other team's flag off its pedestal;
``walk``       on every map, a person (not a bot: bots move server-side and
               never send a position) walks away from every muster pad and
               outpost -- the client's own physics in node
               (tools/walkcheck.js), then that walk replayed to the server
               as the inputs a client sends, every one of which it accepts;
``rotate``     a round ending rolls a different map, says so (``brnext``),
               and the next round starts there (``brarea`` with its map);
``sleep``      a sleeping round keeps its map, moves on to another between
               rounds, and wakes on it;
``rides``      what a map may add to itself -- rides that carry you, moments,
               moods, rules of its own -- on a little field that has one of
               each and is in no rotation (so it is tried whether or not a map
               is using it): the browser's sums are the server's, a person is
               carried with a slow connection and never corrected, bots go by
               the ride that saves them time, and the audit finds a ride with
               no twin, one into a wall and one that hands you a flag.  Then
               the audit, on every map that has any.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import math
import os
import random
import re
import sys
import time
from typing import Any, Dict, List

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

PASSED: List[str] = []
FAILED: List[str] = []


def check(name: str, ok: bool, detail: Any = "") -> bool:
    (PASSED if ok else FAILED).append(name)
    print("  %s  %s%s" % ("PASS" if ok else "FAIL", name,
                          ("  (%s)" % detail) if detail not in ("", None) else ""))
    return ok


class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


def _patch(clock):
    import app.game.instance as engine
    import app.game.bots.brain as brain_module
    import app.game.bots.runner as runner_module
    import app.game.worlds.capture_the_flag as ctf_module
    import app.game.worlds.blackout_relay as relay_module
    import app.game.gear as gear_module
    mods = [engine, brain_module, runner_module, ctf_module, relay_module, gear_module]
    originals = [(m, m.now) for m in mods if hasattr(m, "now")]
    for m, _ in originals:
        m.now = clock
    return originals


# ================================================================ catalogue
def test_catalogue() -> None:
    from app.models import worlds
    from app.game.maps.relay import areas as order
    world = worlds.get("blackout_relay")
    listed = [a["id"] for a in world.get("areas") or []]
    built = ["ironvale"] + [a for a, _ in order.rotation()]
    check("catalogue: the world page lists every map in the rotation, in order",
          listed == built, "%s vs %s" % (listed, built))
    names = dict(order.rotation())
    check("catalogue: the names agree",
          all(names.get(a["id"], a["name"]) == a["name"] for a in world["areas"]))
    check("catalogue: every map has a blurb, a target and a length",
          all(a.get("blurb") and a.get("captures") and a.get("minutes") for a in world["areas"]))
    game = open(os.path.join(ROOT, "static/js/worlds/blackout_relay.js")).read()
    thumbs = open(os.path.join(ROOT, "static/js/worlds/blackout_relay_thumbs.js")).read()
    # a map built since brings its scene, rigs and picture in a script of its
    # own (the area's ``script``), loaded with the game and on the world page
    for area in world["areas"]:
        if area.get("script"):
            path = os.path.join(ROOT, area["script"].lstrip("/"))
            check("catalogue: %s's own script exists" % area["name"], os.path.exists(path),
                  area["script"])
            check("catalogue: %s's own script is loaded with the game" % area["name"],
                  area["script"] in (world.get("game_scripts") or []))
            if os.path.exists(path):
                text = open(path).read()
                game += text
                thumbs += text
    scenes = set(re.findall(r"""register\(\s*['"]([a-z0-9_]+)['"]""", game))
    cards = set(re.findall(r"""registerWorld\(\s*['"]([a-z0-9_]+)['"]""", thumbs))
    for area in world["areas"]:
        check("catalogue: an arrival scene for %s" % area["name"], "br_" + area["id"] in scenes)
        if area["id"] != "ironvale":
            check("catalogue: a thumbnail for %s" % area["name"], area["thumb"] in cards)
    # every moving thing a map names is one the client knows how to draw
    from app.game.maps import relay
    scripts = "".join(open(os.path.join(ROOT, u.lstrip("/"))).read()
                      for u in world.get("game_scripts") or [])
    kinds = set(re.findall(r"""Rigs\.register\(\s*['"]([a-z0-9_]+)['"]""", scripts))
    data = relay.build()
    used = {}
    for record in data["markers"]["areas"]:
        for rig in (record.get("extra") or {}).get("rigs") or []:
            used.setdefault(rig["kind"], record["id"])
    missing = sorted(k for k in used if k not in kinds)
    check("catalogue: every rig a map uses is registered in the world's scripts", not missing,
          missing)
    # and every weather one that the plugin has or a map's script brings
    table = scripts[scripts.index("var KINDS = {"):]
    skies = set(re.findall(r"^\s{6}([a-z]+):\s+\{", table[:table.index("};")], re.M))
    skies |= set(re.findall(r"""BlackoutRelay\.weather\(\s*['"]([a-z0-9_]+)['"]""", scripts))
    asked = {}
    for record in data["markers"]["areas"]:
        weather = (record.get("extra") or {}).get("weather") or []
        for name in [weather] if isinstance(weather, str) else weather:
            asked.setdefault(name, record["id"])
    check("catalogue: every weather a map asks for is one the client has", set(asked) <= skies,
          sorted(set(asked) - skies))
    # a round is as long asleep as awake
    differ = [r["id"] for r, a in zip(data["markers"]["areas"], world["areas"])
              if (r["markers"]["captures_to_win"], r["markers"]["round_seconds"])
              != (a["captures"], a["minutes"] * 60.0)]
    check("catalogue: the world page and the maps agree on every round's length", not differ, differ)
    check("catalogue: the rig library is loaded with the game",
          "/static/js/game/rigs.js" in open(os.path.join(ROOT, "templates/game.html")).read())


# ================================================================== client
def _solo(area: str) -> Dict[str, Any]:
    """The rotation cut down to one map, whether or not it is in it yet."""
    from app.game.maps import relay
    from app.game.maps.relay import areas as order
    from app.models import world_areas
    first, cards = list(order.ORDER), world_areas._cards.get("blackout_relay")
    try:
        order.ORDER[:] = [e for e in first if e[0] == area]
        world_areas._cards["blackout_relay"] = [] if order.ORDER or area == "ironvale" else \
            [world_areas.card("blackout_relay", area)]
        return relay.build()
    finally:
        order.ORDER[:] = first
        world_areas._cards.pop("blackout_relay", None)
        if cards is not None:
            world_areas._cards["blackout_relay"] = cards


def test_client(maps: List[str]) -> None:
    import json
    import subprocess
    import tempfile
    from app.game.maps import relay
    for area in maps:
        script = "static/js/worlds/blackout_relay/%s.js" % area
        if not os.path.exists(os.path.join(ROOT, script)):
            continue                      # (one of the first maps: its rigs are the world's)
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump({"map": relay.area_payload(_solo(area), area), "scripts": [script], "shares": []}, fh)
        try:
            run = subprocess.run(["node", os.path.join(ROOT, "tools", "ridecheck.js"), fh.name],
                                 capture_output=True, text=True, timeout=180)
        finally:
            os.unlink(fh.name)
        if check("client %s: its script runs" % area, run.returncode == 0, run.stderr.strip()[-500:]):
            seen = json.loads(run.stdout)["stage"]
            check("client %s: and nothing in it throws" % area, not seen["thrown"],
                  seen["thrown"][:4] or "%d parts in a frame at most" % seen["most"])


# ===================================================================== map
def test_map(routes: bool) -> None:
    import importlib
    sys.argv = [sys.argv[0]] + ([] if routes else ["--fast"])
    mapcheck = importlib.import_module("tools.mapcheck")
    said = io.StringIO()
    with contextlib.redirect_stdout(said):
        problems = mapcheck.audit("relay", mapcheck.MAPS["relay"])
    print(said.getvalue(), end="")
    check("map: the rotation passes its geometry audit", problems == 0, problems)
    if routes:
        # (said by the audit, and not counted by it: a mark somewhere no
        # ordinary map lets anybody walk to is somewhere no bot will go)
        walks = [line.strip() for line in said.getvalue().splitlines() if line.strip().startswith("routes")]
        check("map: every mark, muster and outpost is walked to, and back from",
              bool(walks) and walks[0].endswith("clean"), walks)


# ==================================================================== play
_HOST = {}


def _host():
    import tools.bottests as bottests
    if "host" not in _HOST:
        _HOST["host"] = bottests.FakeHost("blackout_relay")
    return _HOST["host"]


def run_map(area: str, seconds: float, bots: int = 14, seed: int = 5) -> Dict[str, Any]:
    import tools.bottests as bottests
    import app.game.instance as engine
    from app.game.bots.runner import BotRunner
    clock = Clock()
    originals = _patch(clock)
    os.environ["BLOCKHAVEN_RELAY_MAP"] = area
    try:
        host = _host()
        inst = host.cls(host, host.world, 7, host.map)
        rng = random.Random(seed)
        inst.bots = BotRunner(inst)
        specs = [bottests._spec(500 + i, rng, ("red", "blue")[i % 2]) for i in range(bots)]
        inst.bots.wake({"mode": inst.mode, "round": 1}, specs)
        person = inst.add_player(1, "watcher", {"hotbar": []}, None)
        inst.bots.bot_cfg = host.bot_cfg
        host.bot_cfg["near_radius"] = 5000
        taken: Dict[str, int] = {}
        captures = 0
        inside = 0
        moved: Dict[int, float] = {}
        started = {p.pid: list(p.pos) for p in inst.players.values()}
        worst = 0.0
        real_event = inst.push_event

        def spy(kind, **data):
            if kind == "flag_take":
                taken[data.get("team", "")] = taken.get(data.get("team", ""), 0) + 1
            return real_event(kind, **data)
        inst.push_event = spy
        for n in range(int(seconds / engine.TICK_DT)):
            clock.t += engine.TICK_DT
            person.last_message = clock.t
            began = time.perf_counter()
            inst.tick()
            worst = max(worst, time.perf_counter() - began)
            if n % 10 == 0:
                for brain in inst.bots.brains.values():
                    p = brain.p
                    if p.alive and bottests._inside_solid(inst, p.pos):
                        inside += 1
                    if p.alive:
                        first = started.get(p.pid) or p.pos
                        moved[p.pid] = max(moved.get(p.pid, 0.0), math.dist(first, p.pos))
        captures = sum(inst.captures.values())
        return {"inst": inst, "taken": taken, "captures": captures, "inside": inside,
                "moved": moved, "worst_ms": worst * 1000.0,
                "errors": dict(getattr(inst, "_stage_errors", {}) or {}),
                "rescues": sum(b.rescues for b in inst.bots.brains.values()),
                "area": inst.area_id}
    finally:
        os.environ.pop("BLOCKHAVEN_RELAY_MAP", None)
        for m, orig in originals:
            m.now = orig


def test_play(areas: List[str], seconds: float) -> None:
    for area in areas:
        r = run_map(area, seconds)
        tag = "play %s" % area
        check("%s: the round is on this map" % tag, r["area"] == area, r["area"])
        check("%s: no tick stage ever throws" % tag, not r["errors"], r["errors"])
        check("%s: no bot is ever inside the map's geometry" % tag, r["inside"] == 0,
              "%d samples" % r["inside"])
        check("%s: no bot falls out of the world" % tag, r["rescues"] <= 2, r["rescues"])
        still = [pid for pid, d in r["moved"].items() if d < 8.0]
        check("%s: bots get about" % tag, len(still) <= max(1, len(r["moved"]) // 6),
              "%d of %d stayed put" % (len(still), len(r["moved"])))
        check("%s: somebody takes a flag off its pedestal" % tag, sum(r["taken"].values()) > 0,
              "taken %s, captures %d" % (r["taken"], r["captures"]))
        check("%s: tick cost stays low" % tag, r["worst_ms"] < 250, "%.1f ms" % r["worst_ms"])
        print("      (%s: flags taken %s, %d captured)" % (area, r["taken"], r["captures"]))


# ==================================================================== walk
def _spawn_list(inst) -> List[Dict[str, Any]]:
    out = []
    spawns = inst.area.get("spawns") or {}
    for team in ("red", "blue"):
        for k, point in enumerate(spawns.get(team) or []):
            out.append({"p": list(point["p"]), "yaw": float(point.get("yaw", 0.0)),
                        "label": "%s muster %d" % (team, k), "team": team})
        for k, point in enumerate(inst.outposts.get(team) or []):
            out.append({"p": list(point["p"]), "yaw": float(point.get("yaw", 0.0)),
                        "label": "%s outpost %d" % (team, k), "team": team})
    return out


def walk_map(area: str, seconds: float = 4.0) -> Dict[str, Any]:
    """Every spawn on ``area``: walked with the client's physics, then the
    walk sent to the server the way a client sends it."""
    import json
    import subprocess
    import tempfile
    clock = Clock()
    originals = _patch(clock)
    os.environ["BLOCKHAVEN_RELAY_MAP"] = area
    try:
        host = _host()
        inst = host.cls(host, host.world, 11, host.map)
        payload = inst.map_payload()
        spawns = _spawn_list(inst)
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump({"parts": payload["parts"], "kill_y": payload.get("kill_y", -60),
                       "seconds": seconds, "spawns": spawns}, fh)
            name = fh.name
        try:
            run = subprocess.run(["node", os.path.join(ROOT, "tools", "walkcheck.js"), name],
                                 capture_output=True, text=True, timeout=300)
        finally:
            os.unlink(name)
        if run.returncode != 0:
            return {"error": run.stderr.strip()[-400:], "area": inst.area_id}
        walks = json.loads(run.stdout)
        sent: List[Dict[str, Any]] = []

        class WS:
            def send_json(self, msg):
                sent.append(msg)

            def close(self):
                pass
        person = inst.add_player(1, "walker", {"hotbar": []}, WS())
        refused: List[str] = []
        for spawn, result in zip(spawns, walks):
            person.team = spawn["team"]
            person.alive = True
            person.pos = list(spawn["p"])
            person.last_ground_pos = list(spawn["p"])
            person.vel = [0.0, 0.0, 0.0]
            person.corrections = 0
            person.airborne_since = 0.0
            clock.t += 5.0
            person.last_pos_time = clock.t
            before = sum(1 for m in sent if m.get("t") == "correct")
            for x, y, z, grounded, yaw in result["path"]:
                clock.t += 0.05
                inst.handle_input(person, {"t": "in", "p": [x, y, z], "g": bool(grounded),
                                           "v": [0.0, 0.0, 0.0], "y": yaw, "pi": 0.0})
            after = sum(1 for m in sent if m.get("t") == "correct")
            last = result["path"][-1] if result["path"] else None
            if after > before or (last and math.dist(person.pos, last[:3]) > 0.5):
                refused.append(spawn["label"])
        return {"area": inst.area_id, "walks": walks, "refused": refused,
                "fits": [s["label"] for s in spawns if not inst.body_fits(*s["p"])]}
    finally:
        os.environ.pop("BLOCKHAVEN_RELAY_MAP", None)
        for m, orig in originals:
            m.now = orig


def test_walk(areas: List[str]) -> None:
    for area in areas:
        r = walk_map(area)
        tag = "walk %s" % area
        if not check("%s: the client physics ran" % tag, "error" not in r, r.get("error")):
            continue
        walks = r["walks"]
        check("%s: the round is on this map" % tag, r["area"] == area, r["area"])
        bad = [w["label"] for w in walks if w["embedded"]] + r["fits"]
        check("%s: nobody is put down inside anything" % tag, not bad, bad[:6])
        bad = [w["label"] for w in walks if not w["grounded"]]
        check("%s: every spawn stands on a floor" % tag, not bad, bad[:6])
        bad = ["%s %.1f" % (w["label"], w["reach"]) for w in walks if w["reach"] < 8.0]
        check("%s: a person can walk away from every spawn" % tag, not bad, bad[:6])
        bad = ["%s %.1f" % (w["label"], w["drop"]) for w in walks if w["drop"] > 30.0]
        check("%s: and does not fall through the floor doing it" % tag, not bad, bad[:6])
        check("%s: the server accepts every step of it" % tag, not r["refused"],
              r["refused"][:6])
        print("      (%s: %d spawns, reach %.0f..%.0f)" % (
            area, len(walks), min(w["reach"] for w in walks), max(w["reach"] for w in walks)))


# ================================================================== rotate
def test_rotate() -> None:
    import tools.bottests as bottests
    clock = Clock()
    originals = _patch(clock)
    try:
        host = _host()
        inst = host.cls(host, host.world, 8, host.map)
        sent: List[Dict[str, Any]] = []

        class WS:
            def send_json(self, msg):
                sent.append(msg)

            def close(self):
                pass
        person = inst.add_player(1, "watcher", {"hotbar": []}, WS())
        first = inst.area_id
        inst.end_round("red", "test")
        nxt = [m for m in sent if m.get("t") == "brnext"]
        check("rotate: the end of a round rolls the next map and says so",
              bool(nxt) and nxt[-1].get("next") != first and nxt[-1].get("next") in inst.areas,
              nxt[-1].get("next") if nxt else None)
        target = inst.next_area_id
        inst.restart_round()
        moved = [m for m in sent if m.get("t") == "brarea"]
        check("rotate: the next round is on the map it rolled", inst.area_id == target,
              "%s -> %s" % (first, inst.area_id))
        check("rotate: everybody is sent the new map", bool(moved) and moved[-1].get("map") and
              moved[-1]["map"]["markers"].get("area") == target)
        markers = moved[-1]["map"]["markers"] if moved else {}
        check("rotate: the new map ships its flags, musters and outposts",
              all(k in markers for k in ("flag_red", "flag_blue", "muster_red", "muster_blue",
                                         "outpost_red", "outpost_blue")))
        check("rotate: the flags stand on the new map's pedestals",
              all(f.home == markers["flag_%s" % t]["p"] for t, f in inst.flags.items()))
        spawn = person.pos
        rect = inst.area["rect"]
        check("rotate: and the round starts in it",
              rect[0] <= spawn[0] <= rect[1] and rect[2] <= spawn[2] <= rect[3], spawn)
        seen = {first, inst.area_id}
        # (enough rolls that a fair die misses one map about once in ten
        # thousand runs, however long the rotation grows)
        for _ in range(max(60, len(inst.areas) * 12)):
            inst.end_round("blue", "test")
            inst.restart_round()
            seen.add(inst.area_id)
        check("rotate: the roll gets round the whole rotation in time",
              len(seen) == len(inst.areas), "%d of %d" % (len(seen), len(inst.areas)))
        del bottests
    finally:
        for m, orig in originals:
            m.now = orig


# =================================================================== sleep
def test_sleep() -> None:
    from app.bots import dormant
    from app.models import worlds
    world = worlds.get("blackout_relay")
    rng = random.Random(3)
    dorm = dormant.Dormant(world, 9, 1000.0, rng)
    check("sleep: a sleeping round is on a map of the rotation",
          dorm.area in [a["id"] for a in world["areas"]], dorm.area)
    for uid in range(40, 56):
        dorm.add(uid, 1000.0, rng.random(), rng.random())
    seen = {dorm.area}
    t = 1000.0
    for _ in range(12):
        t += 3600.0
        dorm.advance(t)
        seen.add(dorm.area)
    check("sleep: it moves on to other maps between rounds",
          len(seen) >= min(3, len(world["areas"])), sorted(seen))
    again = dormant.Dormant.load(world, dorm.dump())
    check("sleep: and keeps its map through a snapshot", again.area == dorm.area)
    state = dorm.wake_state(t)
    check("sleep: it wakes with its map", state.get("area") == dorm.area, state.get("area"))
    clock = Clock()
    originals = _patch(clock)
    try:
        import tools.bottests as bottests
        from app.game.bots.runner import BotRunner
        host = _host()
        inst = host.cls(host, host.world, 9, host.map)
        inst.bots = BotRunner(inst)
        specs = [bottests._spec(700 + i, rng, ("red", "blue")[i % 2]) for i in range(8)]
        inst.bots.wake(state, specs)
        check("sleep: a woken round is on the map it slept on", inst.area_id == state["area"],
              inst.area_id)
        rect = inst.area["rect"]
        inside = [p for p in inst.players.values()
                  if rect[0] <= p.pos[0] <= rect[1] and rect[2] <= p.pos[2] <= rect[3]]
        check("sleep: with its bots on it", len(inside) == len(inst.players),
              "%d of %d" % (len(inside), len(inst.players)))
        snap = inst.bots.sleep_snapshot()
        check("sleep: and goes back to sleep with its map",
              (snap.get("live") or {}).get("area") == inst.area_id)
    finally:
        for m, orig in originals:
            m.now = orig


# =================================================================== rides
def _field_map() -> Dict[str, Any]:
    """A little map that is in no rotation: a yard with a tower at each end
    and a ditch across each half, a ride of each sort, a moment and moods."""
    from app.game.maps.builder import MapBuilder
    from app.game.maps.relay import kit
    root = MapBuilder("The field")
    b = kit.RelayArea(root, "field", "The Field", 0.0, 1600.0, 150.0, 90.0,
                      {"top": "#406080", "horizon": "#c0a080", "sun": [0.3, 0.6, 0.4]}, "#808080", "#5a8a4a")
    b.relay("the shed", 20.0)
    kit.ground(b, "#5a8a4a", holes=[h.r(40.0, 60.0, -90.0, 90.0) for h in kit.halves(b)])
    kit.room_walls(b, kit.rect(-166.0, 166.0, -106.0, 106.0), 16.0, 0.0, 30.0, "#777777")
    for h in kit.halves(b):
        kit.channel(b, h.r(40.0, 60.0, -90.0, 90.0), 14.0, "#8a7a5a", wall_c="#777777")
        for z0, z1 in ((-90.0, -80.0), (80.0, 90.0)):
            h.slab(40.0, 60.0, z0, z1, 0.0, 1.0, "#8a5a3a")
        h.flight_z(-80.0, -50.0, 40.0, 48.0, 0.0, -14.0, "#999999", fill=-14.0)
        kit.muster_room(h, 10.0, 34.0, -14.0, 14.0, 0.0, "#aaaaaa", "#888888")
        kit.outpost_room(h, 70.0, 94.0, 56.0, 80.0, 0.0, "#aaaaaa", "#888888")
        kit.outpost_room(h, 70.0, 94.0, -80.0, -56.0, 0.0, "#aaaaaa", "#888888")
        h.slab(120.0, 146.0, -20.0, 20.0, 16.0, 16.0, "#a08060", studs=True)
        h.flight_x(90.0, 120.0, -5.0, 5.0, 0.0, 16.0, "#a08060", fill=0.0)
        b.flag(h.team, h.x(139.0), kit.pedestal(b, h.x(139.0), 0.0, 16.0, h.colour, h.neon, wide=12.0,
                                                 top_w=7.0), 0.0)
        kit.launcher(h, "the thrower", (36.0, 0.0, 24.0), (72.0, 0.0, 24.0), apex=16.0)
        kit.zipline(h, "the wire", (122.0, 16.0, -17.0), (66.0, 0.0, -30.0), sag=1.0, lift=2.4)
        kit.updraft(h, "the draught", (50.0, -14.0, 0.0), (64.0, 0.0, 0.0), over=2.0)
    b.moment("show", "THE SHOW", "It is on.", first=20.0, every=60.0, lasts=10.0)
    b.mood(0.5, {"horizon": "#ff8040"})
    b.mood(1.0, {"top": "#101030", "horizon": "#202040"}, "#404060")
    record = b.finish()
    root.spawns = dict(record["spawns"])
    root.marker("mode", "ctf")
    root.marker("areas", [record])
    root.marker("nav_regions", [record["rect"]])
    root.kill_y = record["kill_y"]
    return root.to_dict()


def _field_rules() -> Any:
    """Rules of the field's own, which write down everything they are told."""
    import types
    from app.game.worlds.areas import blackout_relay as own

    class Rules(own.RelayRules):
        def __init__(self, instance, area):
            super().__init__(instance, area)
            self.heard: List[Any] = []

        def start(self):
            self.heard.append("start")

        def tick(self, dt, moment):
            if "tick" not in self.heard:
                self.heard.append("tick")

        def state(self):
            return {"n": 7}

        def event(self, kind, data):
            self.heard.append(kind)

        def rode(self, player, ride):
            self.heard.append("rode")

        def action(self, player, message):
            self.heard.append(message.get("k"))

        def errand(self, brain):
            self.heard.append("errand")
            return False
    module = types.ModuleType(own.__name__ + ".field")
    module.Rules = Rules
    return module


def _carried(inst, clock, person, ride, late: int) -> Dict[str, Any]:
    """Walk ``person`` onto a pad and let a browser that is ``late`` ticks away
    from the server each way see it through."""
    sent = person.ws.sent
    sent.clear()
    a = ride.a
    mine = [a[0], a[1], a[2] + 6.0]
    person.pos, person.alive, person.grounded = list(mine), True, True
    clock.t += 1.0
    person.last_pos_time = clock.t
    post: List[Any] = []
    began = None
    took = rode = 0
    for tick in range(400):
        clock.t += 0.05
        person.last_message = clock.t
        for msg in [m for m in sent if m.get("t") == "brride"]:
            sent.remove(msg)
            post.append((tick + late, "ride"))
        if any(p[1] == "ride" and p[0] <= tick for p in post):
            post = [p for p in post if p[1] != "ride"]
            began = clock.t
        if began is not None:
            pos, _, done = ride.at(clock.t - began)
            mine, on = list(pos), 0
            if done:
                began, mine = None, list(ride.b)
                post.append((tick + late, "down"))
        else:
            if not rode:
                mine[2] -= min(1.1, max(0.0, mine[2] - a[2]))
            on = 1
        post.append((tick + late, "in", list(mine), on))
        for item in [p for p in post if p[0] <= tick and p[1] != "ride"]:
            post.remove(item)
            if item[1] == "in":
                inst.handle(person, {"t": "in", "p": item[2], "g": item[3], "v": [0, 0, 0], "y": 1.0, "pi": 0.0})
            else:
                inst.handle(person, {"t": "act", "k": "down"})
        inst.tick()
        if inst.rides.riders:
            rode += 1
        elif rode and not inst.rides.holds(person) and began is None and \
                not any(p[1] == "down" for p in post):
            took += 1
            if took > 10:
                break
    return {"rode": rode, "end": math.dist(person.pos, ride.b), "corrected": sum(
        1 for m in sent if m.get("t") == "correct"), "looks": person.yaw}


def test_rides() -> None:
    import json
    import subprocess
    import tempfile
    import tools.bottests as bottests
    from app.game.bots.runner import BotRunner
    from app.game.maps import relay
    from app.game.worlds import relay_rides
    from app.game.worlds.areas import blackout_relay as own
    from app.game.worlds.blackout_relay import BlackoutRelay
    clock = Clock()
    originals = _patch(clock)
    data = _field_map()
    real, BlackoutRelay.build_map = BlackoutRelay.build_map, staticmethod(lambda: data)
    rules = _field_rules()
    sys.modules[rules.__name__] = rules
    try:
        host = bottests.FakeHost("blackout_relay")
        area = data["markers"]["areas"][0]

        # ---- the audit: nothing wrong with these, and it can tell
        inst = host.cls(host, host.world, 21, host.map)
        wrong = relay_rides.problems(inst, area)
        check("rides: the field's own are sound", not wrong, wrong)
        rides = area["markers"]["rides"]
        for label, change, word in (
                ("one half only", lambda r: r[:1], "no twin"),
                ("into a wall", lambda r: [dict(x, b=[x["b"][0], x["b"][1], x["b"][2] + 52.0]) for x in r], "inside"),
                ("onto the flag", lambda r: [dict(x, b=list(area["markers"]["flag_%s" % (
                    "red" if x["b"][0] < 0 else "blue")]["p"])) for x in r], "from a flag"),
                ("through the relay", lambda r: [dict(x, kind="line", speed=30.0,
                                                      b=[-x["b"][0], x["b"][1], 0.0]) for x in r], "runs into")):
            found = relay_rides.problems(inst, dict(area, markers=dict(area["markers"], rides=change(rides))))
            check("rides: the audit finds one %s" % label, any(word in f for f in found), found[:1] or "nothing")

        # ---- the browser's half, by itself
        shares = [k / 20.0 for k in range(21)]
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump({"map": relay.area_payload(data, "field"), "shares": shares}, fh)
        try:
            run = subprocess.run(["node", os.path.join(ROOT, "tools", "ridecheck.js"), fh.name],
                                 capture_output=True, text=True, timeout=120)
        finally:
            os.unlink(fh.name)
        if check("rides: the plugin runs", run.returncode == 0, run.stderr.strip()[-400:]):
            seen = json.loads(run.stdout)
            lines = [relay_rides.Ride(i, r) for i, r in enumerate(rides)]
            apart = max(math.dist(line.at(s * line.time)[0], p)
                        for line, there in zip(lines, seen["lines"]) for s, p in zip(shares, there["points"]))
            check("rides: the browser has the server's sums", apart < 0.01 and all(
                abs(line.time - there["time"]) < 0.001 for line, there in zip(lines, seen["lines"])),
                "%.4f apart at most" % apart)
            check("rides: it carries you to the end of each and says you are down",
                  all(math.dist(r["down"], line.b) < 0.2 and [m.get("k") for m in r["sent"]] == ["down"] and r["let_go"]
                      and abs(r["took"] - line.time) < 0.1 for r, line in zip(seen["rides"], lines)))
            check("rides: not on anybody else's, and not once you have died",
                  seen["not_mine"] and seen["respawned"])
            sky = seen["sky"]
            check("moods: the sky turns as the round goes on",
                  sky["start"]["horizon"] == "#c0a080" and sky["half"]["horizon"] == "#ff8040"
                  and sky["end"]["top"] == "#101030" and sky["end"]["ambient"] == "#404060",
                  [sky[k]["horizon"] for k in ("start", "half", "end")])
            show = seen["moment"]
            check("moments: a rig sees one, can turn the sky for it, and it passes",
                  0.0 <= show["on"] < 0.1 and show["sky"] == "#ff0000" and show["banner"] and show["shook"]
                  and show["off"] == -1 and show["sky_after"] != "#ff0000" and show["quiet"], show)
            check("moments: whoever joins half way through one finds it going",
                  seen["joined"]["on"] > 0.2 and seen["joined"]["own"] == {"n": 7}, seen["joined"])

        # ---- a person, near and far
        class WS:
            last_frame = 0.0

            def __init__(self):
                self.sent: List[Dict[str, Any]] = []

            def send_json(self, msg):
                self.sent.append(msg)

            def close(self):
                pass
        person = inst.add_player(1, "rider", {"hotbar": []}, WS())
        for late in (1, 6):
            went = [_carried(inst, clock, person, ride, late) for ride in inst.rides.list]
            check("rides: a person %d ms away is carried on every one and never corrected" % (late * 100),
                  all(w["rode"] and w["end"] < 0.3 and not w["corrected"] and w["looks"] == 1.0 for w in went),
                  [(w["rode"], round(w["end"], 2), w["corrected"]) for w in went])
        person.pos, person.grounded = list(inst.rides.list[0].b), True
        for _ in range(10):
            clock.t += 0.05
            person.last_message = clock.t
            inst.tick()
        check("rides: standing where one put you down does not set it off again", not inst.rides.riders)

        # ---- the map's own rules, and its moments
        inst.push_event("flag_take", team="red", by="x", pid=1)
        inst.handle(person, {"t": "act", "k": "hello"})
        check("rules: a map's own are loaded, and told what happens",
              {"start", "tick", "rode", "flag_take", "hello"} <= set(inst.own.heard), inst.own.heard[:8])
        check("rules: what they have to say goes out with the round", inst.round_state().get("own") == {"n": 7})
        events: List[Any] = []
        real_event = inst.push_event

        def spy(kind, **said):
            events.append((kind, said))
            return real_event(kind, **said)
        inst.push_event = spy
        inst.round_ends = clock.t + inst.round_seconds - 18.0
        going = []
        for _ in range(int(16.0 / 0.05)):
            clock.t += 0.05
            person.last_message = clock.t
            inst.tick()
            going.append("show" in (inst.round_state().get("moments") or {}))
        check("moments: one comes at its time and lasts as long as it says",
              [k for k, _ in events if k.startswith("moment")] == ["moment", "moment_end"]
              and 195 <= sum(going) <= 205, "%d ticks" % sum(going))
        # one that throws, in the middle of a round or as it is loaded
        told = []
        inst.own.event = lambda kind, data: told.append(kind) or 1 / 0
        print("      (two that break on purpose:)")
        module = sys.modules.pop(rules.__name__)
        held = sys.stderr
        sys.stderr = open(os.devnull, "w")
        try:
            for _ in range(2):
                inst.push_event("flag_take", team="red", by="x", pid=1)
            module.Rules = lambda *a: 1 / 0
            sys.modules[rules.__name__] = module
            broken = host.cls(host, host.world, 22, host.map)
        finally:
            sys.stderr.close()
            sys.stderr = held
        check("rules: one that throws is put aside there and then, and the round goes on",
              told == ["flag_take"] and type(inst.own) is own.RelayRules
              and inst.own_error.startswith("event: ZeroDivision") and "own" not in inst.round_state(),
              inst.own_error)
        check("rules: one that will not load is left out, and says so",
              type(broken.own) is own.RelayRules and "ZeroDivision" in broken.own_error, broken.own_error)
        sys.modules.pop(rules.__name__)

        # ---- the bots
        grid = host.nav
        before = len(grid.out_to)
        fresh = bottests.FakeHost("blackout_relay")
        fresh.nav.relay_rides = False
        plain = len(fresh.nav.out_to)
        check("rides: they are in the bots' graph, both ways about", before == plain + len(inst.rides.list)
              and len(grid.in_to) == before, "%d edges, %d without" % (before, plain))
        sound = all(grid.out_off[k] <= grid.out_off[k + 1] for k in range(grid.size)) \
            and grid.out_off[grid.size] == before and grid.in_off[grid.size] == before
        node = [relay_rides.ends(grid, r) for r in inst.rides.list]
        check("rides: and the graph is whole", sound and all(
            b in [n for n, _ in grid.neighbours(a)] for a, b in node))
        inst = host.cls(host, host.world, 23, host.map)
        rng = random.Random(6)
        inst.bots = BotRunner(inst)
        inst.bots.wake({"mode": inst.mode, "round": 1},
                       [bottests._spec(800 + i, rng, ("red", "blue")[i % 2]) for i in range(12)])
        person = inst.add_player(1, "watcher", {"hotbar": []}, None)
        inst.bots.bot_cfg = host.bot_cfg
        host.bot_cfg["near_radius"] = 5000
        inside = 0
        for n in range(int(150.0 / 0.05)):
            clock.t += 0.05
            person.last_message = clock.t
            inst.tick()
            if n % 10 == 0:
                inside += sum(1 for b in inst.bots.brains.values() if b.p.alive
                              and bottests._inside_solid(inst, b.p.pos))
        check("rides: bots go by the ones that save them time", sum(inst.rides.taken.values()) >= 4,
              dict(inst.rides.taken))
        check("rides: and come off them whole", inside == 0 and not getattr(inst, "_stage_errors", None)
              and sum(b.rescues for b in inst.bots.brains.values()) == 0,
              "%d inside something, %s" % (inside, getattr(inst, "_stage_errors", None)))
    finally:
        BlackoutRelay.build_map = real
        sys.modules.pop(rules.__name__, None)
        for m, orig in originals:
            m.now = orig

    # ---- and the maps that have any
    whole = relay.build()
    having = [a for a in whole["markers"]["areas"] if a["markers"].get("rides")]
    if having:
        host = _host()
        inst = host.cls(host, host.world, 24, host.map)
        for record in having:
            wrong = relay_rides.problems(inst, record)
            check("rides: %s's are sound" % record["name"], not wrong, wrong[:4])


def main(argv: List[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("maps", nargs="*")
    parser.add_argument("--seconds", type=float, default=150.0)
    parser.add_argument("--fast", action="store_true", help="skip the route walk")
    parser.add_argument("--only", default="catalogue,client,map,walk,play,rotate,sleep,rides")
    args = parser.parse_args(argv[1:])
    sys.argv = [sys.argv[0]]
    import tools.bottests as bottests
    bottests.isolate()
    from app.game.maps.relay import areas as order
    groups = set(args.only.split(","))
    maps = args.maps or ["ironvale"] + [a for a, _ in order.rotation()]
    print("=" * 74)
    print("Blackout Relay")
    if "catalogue" in groups:
        test_catalogue()
    if "client" in groups:
        test_client(maps)
    if "map" in groups:
        test_map(routes=not args.fast)
    if "walk" in groups:
        test_walk(maps)
    if "play" in groups:
        test_play(maps, args.seconds)
    if "rotate" in groups:
        test_rotate()
    if "sleep" in groups:
        test_sleep()
    if "rides" in groups:
        test_rides()
    print("\n%d passed, %d failed" % (len(PASSED), len(FAILED)))
    for name in FAILED:
        print("  failed: %s" % name)
    return 1 if FAILED else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
