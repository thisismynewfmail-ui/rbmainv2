#!/usr/bin/env python3
"""Headless tests for the event worlds (app/models/event_worlds/).

Needs no server.  For every event world (or the ones named)::

    python3 tools/eventtests.py                 # every event world
    python3 tools/eventtests.py rail_rivals     # just one
    python3 tools/eventtests.py rail_rivals --solo circus   # one of its areas, built and
                                                # tested on its own (client, map, play)
    python3 tools/eventtests.py rail_rivals --solo circus --only play --seconds 120
                                                # ... a short match, to try a thing out (rows that
                                                # need a whole round, or luck, will miss)
    python3 tools/eventtests.py --seconds 2000  # longer rounds of play

it checks, in order:

``catalogue``  the registry entry, its areas and their thumbnails, the
               badges (every level of every one builds a model, and every
               emblem is painted in static/js/engine/world_emblems.js),
               the speech events (each reads from every side and has
               stock lines), the Bots Zone subtab and the persona tag;
``client``     the world's scripts exist and register an arrival scene and
               a thumbnail for every area (and a card for the world); Sky
               Sprint's machines are the same machines in the browser as on
               the server, and a person's body can ride them;
``map``        the geometry audit tools/mapcheck.py runs, routes included;
``play``       a round of bots and one stand-in person on a simulated
               clock: rounds start, go live, end and move on to a new
               area, no tick stage ever throws, no bot is inside the map
               or needs rescuing from the void, bots move, and the world's
               own ``selftest`` (if it has one) is happy with what it saw;
``sleep``      the sleeping-round model advances for an hour, survives a
               snapshot, wakes into a live round of the world, and the
               live round goes back to sleep.
"""
from __future__ import annotations

import argparse
import math
import os
import random
import re
import shutil
import subprocess
import sys
import time
from typing import Any, Dict, List, Tuple

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

PASSED: List[str] = []
FAILED: List[str] = []


def check(name: str, ok: bool, detail: Any = "") -> bool:
    (PASSED if ok else FAILED).append(name)
    print("  %s  %s%s" % ("PASS" if ok else "FAIL", name,
                          "  (%s)" % (detail,) if detail not in ("", None) else ""))
    return ok


def isolate() -> None:
    """A throwaway data directory, the way tools/bottests.py runs."""
    sys.argv = [sys.argv[0]]
    import tools.bottests as bottests
    bottests.isolate()


# ================================================================ catalogue
def test_catalogue(module) -> None:
    from app.models import badges, worlds
    from app.bots import config as bot_config, personas, speech
    world = module.WORLD
    wid = world["id"]
    if world.get("hidden"):
        # a retired world: in the registry, and shut to everybody
        entry = worlds.get_any(wid)
        check("%s: in the world registry, hidden" % wid,
              entry is not None and worlds.get(wid) is None and not worlds.is_open(wid))
    else:
        entry = worlds.get(wid)
        check("%s: in the world registry and open" % wid, entry is not None)
    if entry is None:
        return
    areas = entry.get("areas") or []
    check("%s: at least four areas" % wid, len(areas) >= 4, len(areas))
    check("%s: every area has a name, a blurb and a thumbnail" % wid,
          all(a.get("name") and a.get("blurb") and a.get("thumb") for a in areas))
    check("%s: how-to-play steps" % wid, len(entry.get("howto") or []) >= 3)
    mine = [b for b in badges.BADGES_LIST if b["game"] == wid]
    check("%s: at least six badges" % wid, len(mine) >= 6, len(mine))
    built = True
    for badge in mine:
        for level in range(1, len(badge["thresholds"]) + 1):
            try:
                badges.model(badge["id"], level)
            except Exception as exc:          # noqa: BLE001
                built = False
                print("      %s level %d: %s" % (badge["id"], level, exc))
    check("%s: every badge builds at every level" % wid, built)
    emblems = open(os.path.join(ROOT, "static/js/engine/world_emblems.js")).read()
    missing = [b["emblem"] for b in mine if "'%s'" % b["emblem"] not in emblems]
    check("%s: every emblem is painted" % wid, not missing, ", ".join(missing))
    kinds = [k for k in speech.KINDS if k.group == wid]
    check("%s: speech events of its own" % wid, len(kinds) >= 4, len(kinds))
    sides_ok, stock_ok = True, True
    for kind in kinds:
        event = {"kind": kind.id, "by": "Fox", "by_team": "red", "team": "red",
                 "what": "something", "n": 2, "world": wid}
        for name, team in (("Fox", "red"), ("Owl", "red"), ("Owl", "blue"), ("Owl", "ffa")):
            text, relation = speech.describe(event, name, team)
            if not text:
                sides_ok = False
                print("      %s from %s/%s says nothing" % (kind.id, name, team))
        if not any(key[0] == kind.id for key in speech.CANNED):
            stock_ok = False
            print("      %s has no stock lines" % kind.id)
    check("%s: every speech event reads from every side" % wid, sides_ok)
    check("%s: every speech event has stock lines" % wid, stock_ok)
    section = module.BOT_SECTION[0]
    fields = [f for f in bot_config.FIELDS if f.section == section]
    check("%s: a Bots Zone subtab with its own settings" % wid,
          len(fields) >= 6 and any(f.toggle for f in fields), len(fields))
    check("%s: persona ties for the subtab" % wid, len(module.PERSONA_TIES) >= 6)
    tag = getattr(module, "PERSONA_TAG", {}).get("id")
    check("%s: a favourite-world persona tag" % wid, tag in personas.TAGS_BY_ID, tag)
    check("%s: bots weigh the world" % wid, ("w_" + wid) in personas.PACK_ORDER)


def test_client(module, solo_area: str = "") -> None:
    from app.models import worlds
    world = dict(worlds.get_any(module.WORLD["id"]))
    if solo_area:
        world["areas"] = [a for a in world.get("areas") or [] if a["id"] == solo_area]
        check("%s: %s is in the registry" % (world["id"], solo_area), bool(world["areas"]))
    wid = world["id"]
    scripts = [world.get("thumb_script")] + list(world.get("game_scripts") or [])
    texts = {}
    for url in scripts:
        path = os.path.join(ROOT, url.lstrip("/"))
        ok = os.path.exists(path)
        check("%s: %s exists" % (wid, url), ok)
        if ok:
            texts[url] = open(path).read()
    # (everything below only looks for words in them)
    node = shutil.which("node")
    if node:
        broken = [url for url in texts if subprocess.run(
            [node, "--check", os.path.join(ROOT, url.lstrip("/"))], capture_output=True).returncode]
        check("%s: every script parses" % wid, not broken, broken or "")
    game = "".join(texts.get(u, "") for u in world.get("game_scripts") or [])
    thumbs = texts.get(world.get("thumb_script"), "")
    # an area with a script of its own (static/js/worlds/<world>/<area>.js)
    # registers its scene, rigs and picture there; the world page loads it for
    # the area's picture and the Game View loads it after the world's own
    for area in world.get("areas") or []:
        if area.get("script"):
            check("%s: %s's own script is loaded with the game" % (wid, area["name"]),
                  area["script"] in (world.get("game_scripts") or []))
            thumbs += texts.get(area["script"], "")
    scenes = set(re.findall(r"""register\(\s*['"]([a-z0-9_]+)['"]""", game))
    cards = set(re.findall(r"""registerWorld\(\s*['"]([a-z0-9_]+)['"]""", thumbs))
    for area in world.get("areas") or []:
        check("%s: an arrival scene for %s" % (wid, area["name"]), area["thumb"] in scenes)
        check("%s: a thumbnail for %s" % (wid, area["name"]), area["thumb"] in cards)
    check("%s: a card for the world" % wid, world["thumb"] in cards)
    check("%s: a client plugin" % wid, "Arena.register('%s'" % wid in game)
    if not solo_area:
        return
    # every moving thing the place names is one a script draws
    import importlib
    data = importlib.import_module("app.game.maps.events.%s" % wid).build()
    kinds = set(re.findall(r"""(?:Rigs\.register|reg)\(\s*['"]([a-z0-9_]+)['"]""", game))
    used = {rig["kind"] for record in data["markers"]["areas"]
            for rig in (record.get("extra") or {}).get("rigs") or []}
    missing = sorted(k for k in used if k not in kinds and "'%s'" % k not in game)
    check("%s: every rig %s uses is registered" % (wid, solo_area), not missing, missing)
    check("%s: something in %s moves" % (wid, solo_area), len(used) >= 4, sorted(used))


# ================================================================ machines
def test_machines(module, solo_area: str = "") -> None:
    """Sky Sprint's machines (app/game/worlds/sky_machines.py) are worked out
    twice, on the server for the bots and in the browser for a person: this asks
    both the same questions (tools/machinecheck.js answers for the browser)."""
    import importlib
    import json
    import shutil
    import subprocess
    import tempfile
    from app.game.worlds import sky_machines as sm, sky_sprint
    from app.models import worlds
    from tools import mapcheck
    wid = module.WORLD["id"]
    if not shutil.which("node"):
        print("  (no node here: the browser's machines go unchecked)")
        return
    data = importlib.import_module("app.game.maps.events.%s" % wid).build()
    own = {a["id"]: a.get("script") for a in worlds.get_any(wid)["areas"]}
    for area in data["markers"]["areas"]:
        extra = area.get("extra") or {}
        if not extra.get("machines"):
            continue
        rng = random.Random(11)
        name = "%s: %s" % (wid, area["id"])
        lo, hi = area["parts"]
        parts = list(data["parts"][lo:hi])
        for d in (area.get("dynamic") or {}).values():
            if d.get("on", True) and d.get("group") != "gate":
                parts += d["parts"]
        solid = mapcheck.Solid(parts)
        course = sm.Machinery(extra)
        first = next(iter((area.get("spawns") or {}).values()), [{"p": [0.0, 0.0, 0.0]}])[0]["p"]
        ask: Dict[str, Any] = {"extra": extra, "start": first,
                               "parts": [q for q in parts if q.get("col")], "poses": [], "touches": [],
                               "rides": [], "flights": [], "states": {},
                               "scripts": [u.lstrip("/") for u in [own.get(area["id"]) or ""]
                                           if u and os.path.exists(os.path.join(ROOT, u.lstrip("/")))]}
        want: Dict[str, List[Any]] = {"poses": [], "touches": [], "rides": [], "flights": []}
        for m in course.items:
            _ask_poses(m, rng, ask, want)
            _ask_touches(sm, m, rng, ask, want)
            _ask_rides(sm, m, course, solid, rng, ask, want)
        route = sorted((area.get("points") or {}).get("route") or [], key=lambda q: q["i"])
        _ask_flights(sm, sm.Machinery(extra), route, solid, float(extra.get("fall_y", -60.0)), ask, want)
        handle, path = tempfile.mkstemp(suffix=".json")
        with os.fdopen(handle, "w") as f:
            json.dump(ask, f)
        done = subprocess.run(["node", os.path.join(ROOT, "tools", "machinecheck.js"), path], capture_output=True,
                              text=True)
        os.unlink(path)
        if not check("%s's machines run in the browser" % name, done.returncode == 0, done.stderr[-600:]):
            continue
        got = json.loads(done.stdout)
        _see_twist(name, extra, got["shown"])
        check("%s: no machine is unknown to the browser, or trips there (or goes undrawn)" % name,
              not got["problems"] and got["shown"]["drawn"] > 0 and
              all(spec["k"] in got["kinds"] for spec in extra["machines"]),
              got["problems"][:3] or "%d parts drawn" % got["shown"]["drawn"])
        apart = []
        for q, a, b in zip(ask["poses"], want["poses"], got["poses"]):
            if not _alike(a, [b["poses"], b["boxes"]], 1e-6):
                apart.append("%s %d at %.2f" % (course.by_id[q["id"]].kind, q["id"], q["t"]))
        check("%s: every solid is in the same place on the server and in the browser" % name, not apart, apart[:4] or
              "%d moments" % len(want["poses"]))
        apart = []
        for q, a, b in zip(ask["touches"], want["touches"], got["touches"]):
            for j, (x, y) in enumerate(zip(a, b)):
                if not _alike(x, y, 1e-6):
                    apart.append("%s %d, step %d at %.2f: %s here, %s there" % (
                        course.by_id[q["id"]].kind, q["id"], j, q["steps"][j]["t"], x, y))
                    break
        check("%s: every machine does the same to a body on both" % name, not apart, apart[:3] or
              "%d touches, %d of them felt" % (sum(len(q) for q in want["touches"]),
                                                sum(1 for q in want["touches"] for x in q if x)))
        slips = ["%s %d body %d: %.2f off, in the air %d of %d frames" % (
            course.by_id[q["id"]].kind, q["id"], q["k"], b["worst"], b["off"], b["frames"])
            for q, b in zip(ask["rides"], got["rides"]) if b["worst"] > 0.35 or b["off"] > b["frames"] * 0.02]
        if ask["rides"]:
            check("%s: a person stays where they stand on what moves" % name, not slips, slips[:4] or
                  "%d rides" % len(ask["rides"]))
        legs: Dict[Tuple[int, int], List[str]] = {}
        apart = []
        for q, (key, why, end), b in zip(ask["flights"], want["flights"], got["flights"]):
            legs.setdefault(key, []).append(why)
            # (one that ends in a knock is a step further on over there)
            if math.dist(end, b["at"]) > (1.0 if "knocked" in why or "sent back" in why else 0.25):
                apart.append("%d -> %d (%s) at %.2f: %s here, %s there" % (
                    key + (", ".join(_kinds(course, route, key)), q["t"], [round(v, 1) for v in end],
                           [round(v, 1) for v in b["at"]])))
        lame = ["%d -> %d (%s): %d of %d, %s" % (
            key + (", ".join(_kinds(course, route, key)), runs.count(""), len(runs), next(w for w in runs if w)))
            for key, runs in sorted(legs.items()) if runs.count("") * 5 < len(runs) * 3]
        if legs:
            check("%s: a person's legs are up to every leg the machines run" % name, not lame, lame[:6] or
                  "%d of %d runs" % (sum(runs.count("") for runs in legs.values()), sum(map(len, legs.values()))))
            # (a hair's breadth can turn into another way round a corner: nearly all)
            check("%s: the browser carries a person's body to the same places" % name,
                  len(apart) * 12 <= len(want["flights"]), apart[:4] or "%d runs" % len(want["flights"]))


def _kinds(course, route, key) -> List[str]:
    return sorted({course.by_id[k].kind for k in _named(route, key)})


def _see_twist(name: str, extra: Dict[str, Any], shown: Dict[str, Any]) -> None:
    """A twist a course brings itself is in none of the world's own lists: what
    its ``twist_text`` says has to be what people see, and its ``twist_fx`` what
    they feel."""
    from app.game.worlds import sky_sprint
    text, fx, kind = extra.get("twist_text") or {}, extra.get("twist_fx") or {}, extra.get("twist", "")
    if kind in sky_sprint.TWIST_RATES:
        return
    check("%s's own twist has all its words" % name,
          all(text.get(k) for k in ("warn", "warnSub", "on", "onSub", "off", "colour", "chip")),
          [k for k in ("warn", "warnSub", "on", "onSub", "off", "colour", "chip") if not text.get(k)])
    check("%s: and people see them: the warning, the banner, the chip and the bar" % name,
          (shown.get("warn") or [""])[0] == text.get("warn") and (shown.get("on") or [""])[0] == text.get("on") and
          str(text.get("chip")) in str(shown.get("chip")) and text.get("chip") in (shown.get("bars") or []), shown)
    check("%s: and it does to people what it does to the bots" % name,
          [round(v, 3) for v in shown["scales"]] == [fx.get("speed", 1.0), fx.get("jump", 1.0), fx.get("gravity", 1.0)]
          and shown["after"] == 1, shown["scales"])


def _alike(a: Any, b: Any, eps: float) -> bool:
    if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None or isinstance(a, str):
        return a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= eps * max(1.0, abs(a))
    if isinstance(a, dict) and isinstance(b, dict):
        return set(a) == set(b) and all(_alike(a[k], b[k], eps) for k in a)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(_alike(x, y, eps) for x, y in zip(a, b))
    return False


def _ask_poses(m, rng, ask, want) -> None:
    if not m.bodies:
        return
    for j in range(40):
        t = 50.0 + rng.uniform(0.0, 3.0) * m.cycle()
        mix = (0.0, 0.0, 0.4, 1.0)[j % 4] if m.s.get("twist") or m.s.get("tw") else 0.0
        m.mix, m.twisted = mix, mix > 0.0
        ask["poses"].append({"id": m.id, "t": t, "mix": mix})
        want["poses"].append([[m.pose(k, t) for k in range(m.bodies)], [list(q) for q in m.solids(t)]])
        m.mix, m.twisted = 0.0, False


def _ask_touches(sm, m, rng, ask, want) -> None:
    """Bodies let loose about a machine, the way they really come at it: a run of
    steps each, so that what it remembers of them is asked too."""
    if type(m).touch is sm.Machine.touch:
        return
    box = m.box
    # half of them start where it can be felt: tried for with a body put at random
    spots = []
    for _ in range(1500):
        t = 50.0 + rng.uniform(0.0, 3.0) * m.cycle()
        pos = [rng.uniform(box[0], box[1]), rng.uniform(box[2], box[3]), rng.uniform(box[4], box[5])]
        body = sm.Body()
        body.pos, body.airborne, body.speed = pos, True, 22.0
        a = rng.uniform(0.0, math.tau)
        body.wish = (math.sin(a), math.cos(a))
        if m.touch(body, t, 1.0 / 120.0):
            spots.append((t, pos, a))
            if len(spots) >= 20:
                break
    for j in range(40):
        if j < len(spots):
            t, pos, a = spots[j]
            pos = list(pos)
        else:
            t, a = 50.0 + rng.uniform(0.0, 3.0) * m.cycle(), rng.uniform(0.0, math.tau)
            pos = [rng.uniform(box[0], box[1]), rng.uniform(box[2], box[3]), rng.uniform(box[4], box[5])]
        dt = rng.choice((0.05, 1.0 / 120.0, 1.0 / 60.0))
        body, steps, felt = sm.Body(), [], []
        go = rng.choice((0.0, 6.0, 22.0))
        for _ in range(24):
            body.pos = list(pos)
            body.airborne, body.vy = rng.random() < 0.7, rng.uniform(-30.0, 34.0)
            body.speed, body.wish = go, (math.sin(a), math.cos(a)) if go else (0.0, 0.0)
            body.look, body.pitch, body.letgo = a, rng.uniform(-0.8, 0.5), rng.random() < 0.02
            steps.append({"t": t, "dt": dt, "pos": list(pos), "vy": body.vy, "air": body.airborne, "speed": body.speed,
                          "wish": list(body.wish), "look": body.look, "pitch": body.pitch, "letgo": body.letgo})
            fx = m.touch(body, t, dt)
            fx = {k: (list(v) if isinstance(v, tuple) else v) for k, v in (fx or {}).items() if k != "tally"}
            felt.append(fx or None)
            t += dt * 3.0
            pos = [pos[0] + math.sin(a) * go * dt * 3.0, pos[1] + rng.uniform(-0.4, 0.4), pos[2] + math.cos(a) * go * dt * 3.0]
        ask["touches"].append({"id": m.id, "steps": steps, "state": m.state()})
        want["touches"].append(felt)


def _ask_rides(sm, m, course, solid, rng, ask, want) -> None:
    """Bodies stood on whatever a machine carries: where the server's own body
    would stay put, a person's has to."""
    if not m.bodies or m.s.get("bounce") or m.s.get("tw") or m.kind == "walls":
        return
    for _ in range(12):
        k, t = rng.randrange(m.bodies), 50.0 + rng.uniform(0.0, 3.0) * m.cycle()
        shapes = m.shapes(k, t)
        at = m.pose(k, t)
        if at is None or not m.footing(k, t) or not shapes:
            continue
        ox, oz, w, d, _, top = shapes[rng.randrange(len(shapes))]
        off = [ox + rng.uniform(-0.5, 0.5) * max(0.0, w - 2.6), oz + rng.uniform(-0.5, 0.5) * max(0.0, d - 2.0)]
        if abs(top) > 1e-6:
            continue
        seconds = min(6.0, m.cycle())
        body = sm.Body()
        body.still = lambda pos, reach=4.0: solid.near(pos[0], pos[2])
        body.happened = lambda *a: None
        dx, dz = sm.turned(off[0], off[1], at[3])
        body.pos = [at[0] + dx, at[1], at[2] + dz]
        course.place(sm.Clocks(t, t, t, t))
        stays = True
        for _ in range(int(seconds / sm.TICK)):
            course.step(course.T.ahead(sm.TICK), [body], sm.TICK)
            course.act(body, sm.TICK)            # (a jet on the same back)
            now = m.pose(k, m.t(course.T))
            if now is None or body.on != (m.id, k) or body.airborne or body.push != (0.0, 0.0):
                stays = False
                break
            bx, bz = sm.turned(body.pos[0] - now[0], body.pos[2] - now[2], -now[3])
            stays = stays and math.hypot(bx - off[0], bz - off[1]) < 0.3
        if stays:
            ask["rides"].append({"id": m.id, "k": k, "t": t, "off": off, "seconds": seconds})


def _named(route, key) -> List[int]:
    names = []
    for mark in route:
        if key[0] <= mark["i"] <= key[1]:
            ids = mark.get("m") if mark["i"] < key[1] else None
            names += ids if isinstance(ids, list) else ([] if ids is None else [ids])
            if mark.get("on"):
                names.append(mark["on"][0])
    return names


def _ask_flights(sm, course, route, solid, fall_y, ask, want) -> None:
    """Every leg a machine runs, from one still mark to the next, by a person's
    body (it speeds up and slows down) with a bot's judgement -- and every key it
    pressed, for the browser to end up in the same place."""
    for i in range(len(route) - 1):
        if route[i].get("on") is not None or not course.runs(route[i], route[i + 1]):
            continue
        last = i + 1
        while last + 1 < len(route) and route[last].get("on") is not None:
            last += 1
        cycle = max([course.by_id[k].cycle() for k in _named(route, (route[i]["i"], route[last]["i"]))] or [1.0])
        for j in range(5):
            t0 = 50.0 * cycle + cycle * ((j * 0.618 + 0.3) % 1.0)
            runner = sm.Person(course, solid, route, i, sm.Clocks(t0, t0, t0, t0), fall_y)
            start = list(runner.pos)
            why = runner.run(2.5 * cycle + 14.0)
            ask["flights"].append({"t": t0, "start": start, "keys": runner.keys})
            want["flights"].append(((route[i]["i"], route[last]["i"]), why, list(runner.pos)))


# ===================================================================== map
def test_map(module, routes: bool) -> None:
    import importlib
    sys.argv = [sys.argv[0]] + ([] if routes else ["--fast"])
    mapcheck = importlib.import_module("tools.mapcheck")
    wid = module.WORLD["id"]
    problems = mapcheck.audit(wid, mapcheck.MAPS[wid])
    check("%s: the map passes its geometry audit" % wid, problems == 0, problems)


# ==================================================================== play
class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


def _patch(clock):
    import app.game.instance as engine
    import app.game.bots.brain as brain_module
    import app.game.bots.runner as runner_module
    import app.game.bots.survival as mind_module
    import app.game.gear as gear_module
    patched = [engine, brain_module, runner_module, mind_module, gear_module]
    originals = [(m, m.now) for m in patched if hasattr(m, "now")]
    for m, _ in originals:
        m.now = clock
    return originals


def run_world(world_id: str, seconds: float, bots: int = 14, seed: int = 5,
              watcher: bool = True) -> Dict[str, Any]:
    sys.argv = [sys.argv[0]]
    import tools.bottests as bottests
    import app.game.instance as engine
    from app.game.bots.runner import BotRunner
    clock = Clock()
    originals = _patch(clock)
    try:
        host = bottests.FakeHost(world_id)
        inst = host.cls(host, host.world, 7, host.map)
        rng = random.Random(seed)
        inst.bots = BotRunner(inst)
        teams = inst.team_names()
        specs = [bottests._spec(500 + i, rng, teams[i % len(teams)]) for i in range(bots)]
        inst.bots.wake({"mode": inst.mode, "round": 1, "between": True}, specs)
        person = None
        if watcher:
            person = inst.add_player(1, "watcher", {"hotbar": []}, None)
            inst.bots.bot_cfg = host.bot_cfg
            host.bot_cfg["near_radius"] = 5000
        ticks = int(seconds / engine.TICK_DT)
        areas_seen = [inst.area_id]
        phases = {}
        inside = 0
        moved = {}
        started = {p.pid: list(p.pos) for p in inst.players.values()}
        worst = 0.0
        observations: List[Dict[str, Any]] = []
        for n in range(ticks):
            clock.t += engine.TICK_DT
            if person is not None:
                person.last_message = clock.t
            began = time.thread_time()          # its own work, however busy the machine
            inst.tick()
            worst = max(worst, time.thread_time() - began)
            phases[inst.phase] = phases.get(inst.phase, 0) + 1
            if inst.area_id != areas_seen[-1]:
                areas_seen.append(inst.area_id)
            if n % 10 == 0:
                for brain in inst.bots.brains.values():
                    p = brain.p
                    if p.alive and bottests._inside_solid(inst, p.pos):
                        inside += 1
                    if p.alive:
                        first = started.get(p.pid) or p.pos
                        moved[p.pid] = max(moved.get(p.pid, 0.0), math.dist(first, p.pos))
                if hasattr(inst, "observe"):
                    observations.append(inst.observe())
        errors = dict(getattr(inst, "_stage_errors", {}) or {})
        return {"inst": inst, "host": host, "areas": areas_seen, "phases": phases,
                "inside": inside, "moved": moved, "errors": errors,
                "rescues": sum(b.rescues for b in inst.bots.brains.values()),
                "rounds": inst.round_number, "worst_ms": worst * 1000.0,
                "observations": observations, "seconds": seconds}
    finally:
        for m, orig in originals:
            m.now = orig


def test_play(module, seconds: float, solo_area: str = "") -> None:
    wid = module.WORLD["id"]
    r = run_world(wid, seconds)
    inst = r["inst"]
    check("%s: no tick stage ever throws" % wid, not r["errors"], r["errors"])
    check("%s: rounds go live" % wid, r["phases"].get("active", 0) > 0, r["phases"])
    if solo_area:
        # (one area on its own: there is nowhere to move on to)
        check("%s: a round of %s ends and another starts" % (wid, solo_area), r["rounds"] >= 2,
              "%d rounds" % r["rounds"])
    else:
        check("%s: rounds end and start again" % wid, r["rounds"] >= 3, "%d rounds" % r["rounds"])
        check("%s: the server moves on to a new area" % wid, len(set(r["areas"])) >= 2,
              " -> ".join(r["areas"]))
    check("%s: no bot is ever inside the map's geometry" % wid, r["inside"] == 0,
          "%d samples" % r["inside"])
    check("%s: no bot falls out of the world" % wid, r["rescues"] <= 2, r["rescues"])
    still = [pid for pid, d in r["moved"].items() if d < 8.0]
    check("%s: bots get about (all but a couple move)" % wid,
          len(still) <= max(1, len(r["moved"]) // 6), "%d of %d stayed put" %
          (len(still), len(r["moved"])))
    check("%s: tick cost stays low" % wid, r["worst_ms"] < 250, "%.1f ms worst" % r["worst_ms"])
    selftest = getattr(inst, "selftest", None)
    if selftest is not None:
        for name, ok, detail in selftest(r):
            check("%s: %s" % (wid, name), ok, detail)


# =================================================================== sleep
def test_sleep(module) -> None:
    sys.argv = [sys.argv[0]]
    import tools.bottests as bottests
    from app.bots import dormant
    from app.models import worlds
    from app.game.bots.runner import BotRunner
    world = worlds.get(module.WORLD["id"])
    if world is None:
        print("  (hidden: no sleeping rounds to test)")
        return
    wid = world["id"]
    rng = random.Random(3)
    dorm = dormant.Dormant(world, 9, 1000.0, rng)
    for uid in range(40, 52):
        dorm.add(uid, 1000.0, rng.random(), rng.random())
    before = dorm.round
    dorm.advance(1000.0 + 3600.0)
    check("%s: a sleeping round moves on in an hour" % wid, dorm.round > before,
          "round %d, %s" % (dorm.round, dorm.summary()))
    again = dormant.Dormant.load(world, dorm.dump())
    check("%s: a sleeping round survives a snapshot" % wid,
          again.area == dorm.area and again.round == dorm.round and
          len(again.members) == len(dorm.members))
    state = dorm.wake_state(1000.0 + 3600.0)
    check("%s: it wakes with a state" % wid, state.get("area") in [a["id"] for a in world["areas"]])
    clock = Clock()
    originals = _patch(clock)
    try:
        host = bottests.FakeHost(wid)
        inst = host.cls(host, host.world, 9, host.map)
        inst.bots = BotRunner(inst)
        teams = inst.team_names()
        specs = [bottests._spec(700 + i, rng, teams[i % len(teams)]) for i in range(8)]
        state["between"] = False
        state["phase"] = "active"
        inst.bots.wake(state, specs)
        check("%s: a woken round is under way in the right area" % wid,
              inst.phase == "active" and inst.area_id == state["area"],
              "%s in %s" % (inst.phase, inst.area_id))
        snap = inst.bots.sleep_snapshot()
        live = snap.get("live") or {}
        check("%s: and goes back to sleep with its area" % wid, live.get("area") == inst.area_id)
        dorm2 = dormant.Dormant(world, 9, clock.t, rng)
        for row in snap["bots"]:
            dorm2.members[row["uid"]] = dormant.Member(row["team"], clock.t, 0.5, 0.5)
        dorm2.from_live(live, clock.t)
        check("%s: the sleeping round adopts it" % wid, dorm2.area == inst.area_id)
    finally:
        for m, orig in originals:
            m.now = orig


def main(argv: List[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("worlds", nargs="*")
    parser.add_argument("--seconds", type=float, default=0.0)
    parser.add_argument("--fast", action="store_true", help="skip the route walk")
    parser.add_argument("--only", default="")
    parser.add_argument("--area", default="",
                        help="start the play test in this area (a railroad, an island...)")
    parser.add_argument("--solo", default="", metavar="AREA",
                        help="build and test only this area of the world")
    args = parser.parse_args(argv[1:])
    if args.solo:
        from app.game.maps import solo
        os.environ[solo.ENV] = args.solo
        args.area = args.solo
    if args.area:
        os.environ["BLOCKHAVEN_FIRST_AREA"] = args.area
    isolate()
    from app.models import event_worlds
    # a hidden world is left out unless it is asked for by name
    wanted = args.worlds or [w for w in event_worlds.ids()
                             if not event_worlds.by_id(w).WORLD.get("hidden")]
    groups = set((args.only or ("client,map,play" if args.solo else
                                "catalogue,client,map,play,sleep")).split(","))
    for wid in wanted:
        module = event_worlds.by_id(wid)
        if module is None:
            print("unknown event world %r (have: %s)" % (wid, ", ".join(event_worlds.ids())))
            return 2
        print("=" * 74)
        print(module.WORLD["name"])
        if "catalogue" in groups:
            test_catalogue(module)
        if "client" in groups:
            test_client(module, args.solo)
            if wid == "sky_sprint":
                test_machines(module, args.solo)
        if "map" in groups:
            test_map(module, routes=not args.fast)
        if "play" in groups:
            # a world whose rounds run long (a race down a whole railroad)
            # says how long a run it needs to see three of them
            # long enough to see the server move on -- unless one area is
            # being tried out on its own, for just as long as was asked
            seconds = args.seconds if args.solo and args.seconds else \
                max(args.seconds or 420.0, float(getattr(module, "TEST_SECONDS", 0)))
            test_play(module, seconds, args.solo)
        if "sleep" in groups:
            test_sleep(module)
    print("\n%d passed, %d failed" % (len(PASSED), len(FAILED)))
    for name in FAILED:
        print("  failed: %s" % name)
    return 1 if FAILED else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
