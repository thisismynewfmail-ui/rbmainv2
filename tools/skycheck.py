#!/usr/bin/env python3
"""A Sky Sprint course's own machines on the bench (app/game/worlds/sky_machines.py).

    python3 tools/skycheck.py airships                  # every check
    python3 tools/skycheck.py airships --only halves,people
    python3 tools/skycheck.py airships --race           # a few races of bots: when they
                                                        # get home, where they fall and wait
    python3 tools/skycheck.py airships --shots          # pictures, machinery and all
    python3 tools/skycheck.py airships --shots --cam "x,y,z,tx,ty,tz[,fov]" --at 3,7.5 --twist

tools/areacheck.py says whether a course is sound; this says whether what the
course brought of its own is, in the four ways it can be wrong without anything
throwing:

``halves``  a machine is told twice, in Python for the server and in JavaScript
            for the browser.  Both are worked out for hundreds of the same
            moments and bodies, and have to come to the same thing;
``people``  a person (the client's own physics and plugin: tools/skycheck.js)
            is stood on every moving deck for a whole cycle, at 30, 60 and 144
            frames a second on an uneven line: they may not slide, sink, bounce
            or lose it.  Then they run every leg the machines have a part in,
            set off at moments all round the cycle with no thought at all (or
            none but to jump what they see coming): a leg nobody ever makes
            that way is one nobody will;
``bots``    the route proof tools/mapcheck.py makes, and what it does not say:
            how long a bot has to wait at each mark, and how long the gap is;
``draw``    every machine drawn all round its cycle without throwing, and how
            many parts they come to.

``--race`` is for any course, with machines or without: it runs whole races of
bots on a simulated clock and says how long the course is to run, how much of
the twist anybody sees, where on the line they fall off and how long they stand
about at each mark.

``--shots`` writes pictures of the course with all its machinery on it, from its
cameras and close to each of its own machines (areacheck's do not show what the
plugin draws).  A course need not be in the rotation yet.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import subprocess
import sys
import tempfile
from typing import Any, Dict, List, Sequence, Tuple

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

PAGE = ["engine/gl.js", "engine/geometry.js", "engine/shapes.js", "engine/textures.js", "engine/world_emblems.js",
        "engine/renderer.js", "engine/avatar.js", "engine/particles.js", "engine/audio.js", "game/physics.js",
        "game/rigs.js", "game/fauna.js", "game/mannequin.js", "game/area_intro.js", "game/arena.js"]

Result = Tuple[str, bool, Any]


class Course:
    """One course as areacheck's bench builds it, and its machines."""

    def __init__(self, area_id: str, bench: Any = None):
        from tools import areacheck, mapcheck
        self.bench = bench or areacheck.Bench("sky_sprint", area_id)
        data = self.bench.alone()
        self.record = data["markers"]["areas"][0]
        self.extra = self.record.get("extra") or {}
        self.marks = sorted((self.record.get("points") or {}).get("route") or [], key=lambda m: m["i"])
        parts = list(data["parts"])
        for d in (self.record.get("dynamic") or {}).values():
            if d.get("on", True) and d.get("group") != "gate":
                parts += d["parts"]
        self.solid = mapcheck.Solid(parts)
        self.shop = mapcheck._course_machines(self.record, self.marks, parts, float(self.extra.get("fall_y", -60.0))) \
            if self.extra.get("machines") else None
        self.payload = self.bench.payload()

    def node(self, job: Dict[str, Any], *more: str) -> str:
        handle, path = tempfile.mkstemp(suffix=".json")
        with os.fdopen(handle, "w") as fh:
            json.dump(dict(job, map=self.payload), fh)
        try:
            run = subprocess.run(["node", os.path.join(ROOT, "tools", "skycheck.js"), "--job", path] + list(more),
                                 capture_output=True, text=True, timeout=600)
        finally:
            os.unlink(path)
        if run.returncode:
            raise RuntimeError(run.stderr.strip()[-1500:] or "node stopped")
        if run.stderr.strip():
            print(run.stderr.strip()[-1500:])
        return run.stdout


# ============================================================== the two halves
def _bodies(shop, machine, spec, t: float, view, rng: random.Random) -> List[Dict[str, Any]]:
    """Bodies about a machine: where it says it reaches, what it names as its
    place, and on top of whatever of it is solid."""
    from app.game.worlds import sky_machines as mk
    p, spots = spec["p"], []
    reach = shop.reach.get(int(spec["id"]))
    rects = [v for k, v in spec.items() if k in ("rect", "zone") or k.endswith("_rect")]
    for _ in range(5):
        spots.append([p[0] + rng.uniform(-9, 9), p[1] + rng.choice([0.0, 0.0, 1.0, 3.0, 6.0]), p[2] + rng.uniform(-9, 9)])
    if reach:
        for _ in range(6):
            spots.append([rng.uniform(reach[0], reach[1]), rng.choice([p[1], p[1], rng.uniform(reach[2], reach[3])]),
                          rng.uniform(reach[4], reach[5])])
    for r in rects:
        for _ in range(4):
            spots.append([rng.uniform(r[0], r[1]), p[1] + rng.choice([0.0, 0.0, 0.5, 2.0]), rng.uniform(r[2], r[3])])
    out = [{"p": s, "v": [rng.uniform(-22, 22), rng.choice([0.0, rng.uniform(-30, 30)]), rng.uniform(-22, 22)],
            "ground": rng.random() < 0.7, "on": None, "want": rng.choice([[0.0, 0.0], [1.0, 0.0], [0.6, -0.8]]),
            "use": rng.random() < 0.3}
           for s in spots]
    if type(machine).boxes is not mk.Machine.boxes:
        for k, car in enumerate(list(machine.boxes(spec, t, view))[:4]):
            if car is not None:
                out.append({"p": [(car[0][0] + car[1][0]) / 2.0, car[1][1], (car[0][2] + car[1][2]) / 2.0],
                            "v": [0.0, 0.0, 0.0], "ground": True, "on": k, "want": [0.0, 0.0], "use": k == 1})
    return out


def _same(a: Any, b: Any) -> bool:
    if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None:
        return bool(a) == bool(b) if a is not None and b is not None else a is None and b is None
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= 1e-3 + 1e-6 * abs(a)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return set(k for k in a if a[k] is not None) == set(k for k in b if b[k] is not None) and \
            all(_same(a[k], b[k]) for k in a if a[k] is not None)
    return a == b


def _samples(course: Course) -> Tuple[List[Dict[str, Any]], List[List[Dict[str, Any]]]]:
    """The moments and bodies to ask the script about, and what the Python says."""
    from app.game.worlds import sky_machines as mk
    rng = random.Random(11)
    samples, answers = [], []
    twist = str(course.extra.get("twist") or "")
    for machine, spec in course.shop.items:
        whole = float(machine.period(spec) or 20.0)
        moments, said = [], []
        for n in range(48):
            t = rng.uniform(0.0, whole * 2.3) if n % 6 else whole * n / 48.0
            clocks = {c: round(t + (0.0 if c == (spec.get("clock") or machine.clock) else rng.uniform(0, 9)), 4)
                      for c in mk.CLOCKS}
            t = clocks[spec.get("clock") or machine.clock]
            state = [None, t - 0.3, t - 1.7, t - 6.0][n % 4]
            state = None if state is None else round(state, 4)
            # (and what the others are set off at: one may read another's)
            states = {i: round(clocks["hazard"] - rng.uniform(0.0, 9.0), 4) for i in course.shop.by_id if rng.random() < 0.7}
            states.pop(int(spec["id"]), None)
            if state is not None:
                states[int(spec["id"])] = state
            view = mk.View(clocks, None, twist if n % 5 == 0 else "", states)
            bodies = _bodies(course.shop, machine, spec, t, view, rng)
            moment = {"t": t, "clocks": clocks, "state": state, "states": states, "twist": view.twist, "bodies": bodies, "rides": []}
            answer = {"boxes": [None if c is None else [list(c[0]), list(c[1])] for c in machine.boxes(spec, t, view)],
                      "touches": [], "rides": []}
            for b in bodies:
                fx = machine.touch(spec, t, mk.Body(b["p"], b["v"], b["ground"], b["on"], b["want"], b["use"]), view)
                answer["touches"].append(fx or None)
                if fx and fx.get("ride") is not None and len(moment["rides"]) < 6:
                    r = dict(fx["ride"], **{"from": list(b["p"]), "t0": t})
                    for age in (0.05, 0.4, 1.3, 3.0, 6.0):
                        pos, vel, done = machine.ride(spec, dict(r), age, t + age, view)
                        moment["rides"].append({"r": r, "age": age, "t": t + age})
                        answer["rides"].append([list(pos), list(vel), bool(done)])
            moments.append(moment)
            said.append(answer)
        samples.append({"kind": spec["kind"], "spec": spec, "moments": moments})
        answers.append(said)
    return samples, answers


def _halves(course: Course, samples, answers, found) -> List[Result]:
    from app.game.worlds import sky_machines as mk
    out: List[Result] = []
    kinds: Dict[str, Dict[str, Any]] = {}
    for sample, said, got in zip(samples, answers, found):
        row = kinds.setdefault(sample["kind"], {"asked": 0, "wrong": []})
        if got.get("missing"):
            row["wrong"].append("the course's script has no SkySprint.machine('%s', ...)" % sample["kind"])
            continue
        machine = course.shop.by_id[int(sample["spec"]["id"])][0]
        if got["clock"] != machine.clock:
            row["wrong"].append("its clock is %r here and %r in the script" % (machine.clock, got["clock"]))
        for name in ("boxes", "touch", "ride"):
            mine = getattr(type(machine), name) is not getattr(mk.Machine, name)
            if mine != got["has"][name]:
                row["wrong"].append("%s has a %s and %s has not" % (("the Python", name, "the script") if mine else
                                                                  ("the script", name, "the Python")))
        for moment, a, b in zip(sample["moments"], said, got["moments"]):
            row["asked"] += 1 + len(a["touches"]) + len(a["rides"])
            what = "at %.3f (state %s, twist %r)" % (moment["t"], moment["state"], moment["twist"])
            if not _same(a["boxes"], b["boxes"]):
                k = next((k for k in range(max(len(a["boxes"]), len(b["boxes"])))
                          if k >= len(a["boxes"]) or k >= len(b["boxes"]) or not _same(a["boxes"][k], b["boxes"][k])), 0)
                row["wrong"].append("boxes %s: box %d is %s here, %s in the script" % (
                    what, k, a["boxes"][k:k + 1], b["boxes"][k:k + 1]))
            for body, x, y in zip(moment["bodies"], a["touches"], b["touches"]):
                if not _same(x, y):
                    row["wrong"].append("touch %s, a body at %s%s: %s here, %s in the script" % (
                        what, [round(v, 2) for v in body["p"]], "" if body["on"] is None else " on box %d" % body["on"], x, y))
            for ride, x, y in zip(moment["rides"], a["rides"], b["rides"]):
                if not _same(x, y):
                    row["wrong"].append("ride, %.2f s in: %s here, %s in the script" % (ride["age"], x, y))
    for kind, row in sorted(kinds.items()):
        out.append(("halves: %r comes to the same thing in both languages" % kind, not row["wrong"],
                    row["wrong"][:3] or "%d answers" % row["asked"]))
    return out


# ==================================================================== people
def _stands(course: Course) -> List[Dict[str, Any]]:
    out = []
    for machine, spec in course.shop.solid:
        cars = machine.boxes(spec, 0.0, course.shop.view)
        if spec.get("tw") or not cars:
            continue
        whole = float(machine.period(spec) or 20.0)
        out.append({"id": int(spec["id"]), "kind": spec["kind"], "p": spec["p"], "n": len(cars), "cycle": whole + 1.0,
                    "starts": [whole * k / max(1, min(6, len(cars))) for k in range(len(cars))]})
    return out


def _legs(course: Course) -> List[Dict[str, Any]]:
    """The machines' legs as a person takes them: from a little back, at a
    run."""
    shop, out = course.shop, []
    for i in range(len(shop.marks) - 1):
        if not shop.mine(i):
            continue
        a, b = shop.marks[i], shop.marks[i + 1]
        party = [shop.by_id[n] for n in shop._party(i)]
        again = max([float(m.repeat(s) or 0.0) for m, s in party] + [3.0])
        jump = int(a.get("how", 0)) == 1
        leg: Dict[str, Any] = {"i": a["i"], "jump": jump, "limit": 12.0 if a.get("ride") is not None else 5.0}
        toward = b["p"]
        if b.get("on") is not None:
            m, s = shop.by_id[int(b["on"])]
            toward = s["p"]
        if a.get("on") is not None:
            m, s = shop.by_id[int(a["on"])]
            car = next((c for c in m.boxes(s, 0.0, shop.view) if c is not None), None)
            room = (min(car[1][0] - car[0][0], car[1][2] - car[0][2]) / 2.0 - 1.5) if car else 0.0
            back = max(0.0, min(3.0, room))
            again = float(m.period(s) or again)
        else:
            back = 0.0 if a.get("use") is not None else 4.0         # (a hand has to reach the lever)
            while back > 0.0 and not _floor(course, a["p"], toward, back):
                back -= 1.0
        dx, dz = toward[0] - a["p"][0], toward[2] - a["p"][2]
        flat = math.hypot(dx, dz) or 1.0
        ux, uz = dx / flat, dz / flat
        leg["run"] = 0.0 if not jump else (0.1 + back / 15.0)
        off = a.get("off") or [0.0, 0.0]
        if a.get("on") is not None:
            leg["from"] = {"on": int(a["on"]), "off": [off[0] - ux * back, off[1] - uz * back]}
        else:
            leg["from"] = {"on": None, "p": [a["p"][0] - ux * back, a["p"][1], a["p"][2] - uz * back]}
        leg["to"] = {"on": None if b.get("on") is None else int(b["on"]), "p": b["p"],
                     "car": b.get("car"), "off": b.get("off") or [0.0, 0.0]}
        if a.get("ride") is not None:
            leg["via"] = shop._zone(a)
        low = [a["p"][1], b["p"][1]] + [shop.reach[int(m["on"])][2] + 3.0 for m in (a, b)
                                       if m.get("on") is not None and shop.reach.get(int(m["on"]))]
        leg["floor"] = min(low) - 7.0
        count = min(48, max(16, int(again / 0.25)))
        cars = [None] if a.get("on") is None else \
            ([int(a["car"])] if a.get("car") is not None else [0])
        leg["moments"] = [{"t": 60.0 + again * n / count, "car": k} for k in cars for n in range(count)]
        if a.get("use") is not None:
            # E first; then off at any moment of the ten seconds after it
            leg["use"] = True
            leg["moments"] = [{"t": 60.0, "car": None, "wait": n * 0.25} for n in range(40)]
        elif a.get("on") is None and shop.set_off(i):
            # what the legs before it set off is what lets anybody through
            leg["moments"] = [{"t": 60.0 + n * 0.25, "car": None, "states": [list(p) for p in shop.set_off(i, 60.0).items()]}
                              for n in range(40)]
        out.append(leg)
    return out


def _floor(course: Course, at: Sequence[float], toward: Sequence[float], back: float) -> bool:
    dx, dz = toward[0] - at[0], toward[2] - at[2]
    flat = math.hypot(dx, dz) or 1.0
    x, z = at[0] - dx / flat * back, at[2] - dz / flat * back
    ground = course.solid.ground_under(x, at[1] + 0.3, z)
    return ground is not None and abs(ground - at[1]) < 0.4 and not course.solid.blocked(x, at[1] + 0.1, z)


def _people(course: Course, found: Dict[str, Any], lines: List[str]) -> List[Result]:
    out: List[Result] = []
    by_machine: Dict[int, List[Dict[str, Any]]] = {}
    for row in found["stand"]:
        by_machine.setdefault(row["id"], []).append(row)
    for ident, rows in sorted(by_machine.items()):
        name = course.shop.name(ident)
        bad = [r for r in rows if r["slid"] > 0.12 or r["gap"] > 0.12 or r["lost"] > 1 or r["rough"] > 0.06 or
               r["squashed"] or r["ended"].startswith("fell")]
        spec = course.shop.by_id[ident][1]
        worst = max(rows, key=lambda r: (r["slid"], r["gap"]))
        out.append(("people: %s (machine %d) carries whoever stands on it" % (name, ident), not bad or bool(spec.get("drops")),
                    "%d rides of a whole cycle: slid %.3f at most, %.3f off the deck, %.3f in a step%s" % (
                        len(rows), worst["slid"], max(r["gap"] for r in rows), max(r["rough"] for r in rows),
                        "; box %d at %d frames a second %s" % (bad[0]["n"], bad[0]["fps"], bad[0]["ended"] or (
                            "is squashed" if bad[0]["squashed"] else "loses it for %d steps" % bad[0]["lost"])) if bad else "")))
    for row, leg in zip(found["legs"], _legs(course)):
        if row.get("pulled") is False:
            out.append(("people: E does something at route %d" % row["i"], False, "nothing is set off by it"))
        share, hops = 100.0 * row["good"] / max(1, row["tries"]), row["hopping"]
        lines.append("route %d: a person setting off at any old moment makes it %d%% of the time%s%s" % (
            row["i"], round(share), "" if hops is None else ", %d%% if they jump what is coming" % round(
                100.0 * hops / max(1, row["tries"])),
            "  (%s)" % ", ".join("%s %d" % kv for kv in sorted(row["why"].items())) if row["why"] else ""))
        out.append(("people: route %d can be done by a person" % row["i"], max(row["good"], hops or 0) > 0 or
                    not row["tries"], "%d of %d" % (max(row["good"], hops or 0), row["tries"])))
    return out


# ====================================================================== bots
def _bots(course: Course, lines: List[str]) -> List[Result]:
    shop = course.shop
    wrong = shop.prove()
    out: List[Result] = [("bots: every leg the machines have a part in can be raced", not wrong, wrong[:4] or "")]
    from app.game.worlds import sky_machines as mk
    twist = str(course.extra.get("twist") or "")
    if twist and not wrong:
        # (no fault: a bot waits a twist out.  But it is good to know.)
        rates = {c: float((course.extra.get("twist_rates") or {}).get(c, 1.0)) for c in mk.CLOCKS}
        slower = shop.prove(twist, rates)
        lines.append("with the twist on, every leg can still be raced" if not slower else
                     "with the twist on: " + "; ".join(slower[:3]))
    for i in range(len(shop.marks) - 1):
        a = shop.marks[i]
        if not shop.mine(i) or a.get("on") is not None:
            continue
        wholes = [float(m.repeat(s) or 0.0) for m, s in (shop.by_id[n] for n in shop._party(i))]
        span = min(40.0, max(wholes + [4.0]) * 2.0)
        found = shop.set_off(i)
        if found:
            looks = [shop._look(i, mk.View({c: n * mk.LOOK for c in mk.CLOCKS}, states=dict(found)), None)[0] for n in range(200)]
            first = next((n for n, ok in enumerate(looks) if ok), None)
            lines.append("route %d: %s, and %s" % (
                a["i"], "E" if a.get("use") is not None else "once what is before it is set off", "the way is never clear"
                if first is None else "%.1f s later the way is clear, for %.1f s" % (first * mk.LOOK, sum(looks) * mk.LOOK)))
            out.append(("bots: nobody waits longer than fourteen seconds at route %d" % a["i"],
                        first is not None and first * mk.LOOK <= 14.0, "" if first is None else "%.1f s" % (first * mk.LOOK)))
            continue
        ready = [shop._look(i, mk.View({c: n * mk.LOOK for c in mk.CLOCKS}), None)[0] for n in range(int(span / mk.LOOK))]
        share = sum(ready) / float(len(ready))
        waits, run = [0.0], 0.0
        for ok in ready + ready:
            run = 0.0 if ok else run + mk.LOOK
            waits.append(run)
        gap = shop.window(i)
        lines.append("route %d: good to go %d%% of the time, %s at a stretch, %.1f s to wait at most" % (
            a["i"], round(share * 100), "%.1f s" % gap if gap is not None else "-", max(waits)))
        out.append(("bots: nobody waits longer than fourteen seconds at route %d" % a["i"], max(waits) <= 14.0,
                    "%.1f s" % max(waits)))
    return out


def check(area_id: str, only: Sequence[str] = ("halves", "people", "bots", "draw"), bench: Any = None
          ) -> Tuple[List[Result], List[str]]:
    """Every check asked for: (name, passed, detail) of each, and lines worth
    reading besides.  Nothing at all for a course with no machines of its own."""
    course = Course(area_id, bench)
    if course.shop is None:
        return [], ["%s has no machines of its own" % area_id]
    lines: List[str] = []
    out: List[Result] = []
    if set(only) & {"halves", "people", "draw"}:
        samples, answers = _samples(course)
        script = str(course.bench.entry.get("script") or "").lstrip("/")
        job = {"scripts": ["static/js/game/physics.js", "static/js/game/rigs.js", "static/js/worlds/sky_sprint.js"] +
               ([script] if script and os.path.exists(os.path.join(ROOT, script)) else []),
               "samples": samples, "stand": _stands(course) if "people" in only or "draw" in only else [],
               "legs": _legs(course) if "people" in only else []}
        found = json.loads(course.node(job))
        if "halves" in only:
            out += _halves(course, samples, answers, found["parity"])
        if "people" in only:
            out += _people(course, found, lines)
        if "draw" in only:
            out.append(("draw: every machine is drawn, all round its cycle", not found["errors"], found["errors"][:4] or
                        "%d parts in a frame at most, all the course's machinery together" % found["draw"]["most"]))
    if "bots" in only:
        out += _bots(course, lines)
    return out, lines


# ==================================================================== a race
def race(area_id: str, races: int = 3, bots: int = 14, seed: int = 5) -> List[str]:
    """Whole races on the course, and what there is to say about them."""
    import app.game.instance as engine
    import tools.bottests as bottests
    import tools.eventtests as eventtests
    from app.game.bots.runner import BotRunner
    from app.game.host import load_world_class
    course = Course(area_id)
    data = course.bench.build()
    cx, _, cz = course.record["centre"]
    cls = load_world_class("sky_sprint")
    real = cls.build_map
    cls.build_map = staticmethod(lambda: data)
    try:
        host = bottests.FakeHost("sky_sprint")
    finally:
        cls.build_map = real
    os.environ["BLOCKHAVEN_FIRST_AREA"] = area_id
    clock = eventtests.Clock()
    eventtests._patch(clock)
    random.seed(seed)
    rng = random.Random(seed)
    inst = host.cls(host, host.world, 7, host.map)
    inst.bots = BotRunner(inst)
    inst.bots.wake({"mode": inst.mode, "round": 1, "area": area_id, "between": True},
                   [bottests._spec(500 + i, rng, ("red", "blue")[i % 2]) for i in range(bots)])
    person = inst.add_player(1, "watcher", {"hotbar": []}, None)
    inst.bots.bot_cfg = host.bot_cfg
    host.bot_cfg["near_radius"] = 5000
    fell: Dict[int, List[List[float]]] = {}
    waits: Dict[int, Dict[int, float]] = {}
    out: List[str] = []
    done_fell = inst._fell

    def falling(player, moment):
        mind = player.extra.get("ss_mind") or {}
        if player.extra.get("ss_done") is None:
            fell.setdefault(int(mind.get("i", 0)), []).append([player.pos[0] - cx, player.pos[1], player.pos[2] - cz])
        return done_fell(player, moment)
    inst._fell = falling
    live, home, twists, was_on, seen = None, {}, [], False, 0
    for _ in range(int(races * 260.0 / engine.TICK_DT)):
        clock.t += engine.TICK_DT
        person.last_message = clock.t
        inst.tick()
        if inst.phase == "active":
            if live is None:
                live, home, twists, was_on = clock.t, {}, [], False
            if inst.twist["on"] and not was_on:
                twists.append(clock.t - live)
            was_on = inst.twist["on"]
            for p in inst.players.values():
                if p.brain is None:
                    continue
                if p.extra.get("ss_done") is not None:
                    home.setdefault(p.pid, clock.t - live)
                elif str(p.extra.get("bot_doing") or "").startswith("waiting"):
                    i = int((p.extra.get("ss_mind") or {}).get("i", 0))
                    waits.setdefault(i, {})
                    waits[i][p.pid] = waits[i].get(p.pid, 0.0) + engine.TICK_DT
        elif live is not None:
            times = sorted(home.values())
            ahead = sum(1 for t in times if twists and t > twists[0])
            out.append("race %d: %d of %d home%s; it lasted %.0f s; %s" % (
                seen + 1, len(times), bots, " -- the first after %.0f s, half of them by %.0f, the last at %.0f" % (
                    times[0], times[len(times) // 2], times[-1]) if times else "", clock.t - live,
                "the twist came at %s: %d of them were still out on the course" % (
                    ", ".join("%.0f" % t for t in twists), ahead + bots - len(times)) if twists else
                "it was over before the twist ever came"))
            live, seen = None, seen + 1
            if seen >= races:
                break
    out.append("a race: %.1f falls, %.1f bonks, %.1f knocks and catches, %.1f power-ups" % tuple(
        inst.counts[k] / float(max(1, seen)) for k in ("falls", "bonks", "hits", "powers")))
    for i, spots in sorted(fell.items(), key=lambda kv: -len(kv[1]))[:6]:
        mid = [sum(s[a] for s in spots) / len(spots) for a in (0, 2)]
        out.append("fell on the way to route %d: %d times (round %.0f, %.0f)" % (i, len(spots), mid[0], mid[1]))
    for i, by in sorted(waits.items(), key=lambda kv: -sum(kv[1].values()))[:6]:
        out.append("waited at route %d: %.1f s each a race, on average" % (i, sum(by.values()) / float(bots * max(1, seen))))
    errors = getattr(inst, "_stage_errors", None)
    if errors:
        out.append("A TICK THREW: %s" % (errors,))
    return out


# ==================================================================== pictures
def shots(area_id: str, out: str, cams: Sequence[str], times: Sequence[float], twist: bool) -> None:
    course = Course(area_id)
    ox, _, oz = course.record["centre"]
    views: List[Dict[str, Any]] = []
    if cams:
        for i, text in enumerate(cams):
            v = [float(x) for x in text.split(",")]
            for t in times:
                views.append({"name": "%s_cam%d_%g" % (area_id, i, t), "eye": [v[0] + ox, v[1], v[2] + oz],
                              "at": [v[3] + ox, v[4], v[5] + oz], "fov": v[6] if len(v) > 6 else 60, "t": t, "twist": twist})
    else:
        for i, cam in enumerate(course.record.get("cameras") or []):
            views.append({"name": "%s_spec%d" % (area_id, i), "eye": cam["p"], "at": cam["t"], "t": times[0], "twist": twist})
        seen = set()
        for machine, spec in (course.shop.items if course.shop else []):
            if spec["kind"] in seen:
                continue
            seen.add(spec["kind"])
            p = spec["p"]
            r = course.shop.reach.get(int(spec["id"]))
            far = max(14.0, min(46.0, max(r[1] - r[0], r[5] - r[4], r[3] - r[2]) * 0.8)) if r else 18.0
            for t in times:
                views.append({"name": "%s_%s_%g" % (area_id, spec["kind"], t), "eye": [p[0] - far * 0.7, p[1] + far * 0.35, p[2] + far * 0.8],
                              "at": list(p), "t": t, "twist": twist or bool(spec.get("tw"))})
    script = str(course.bench.entry.get("script") or "").lstrip("/")
    world = [u.lstrip("/") for u in course.bench.scripts()]
    pages = ["static/js/" + f for f in PAGE] + world + ([script] if script and script not in world else [])
    print(course.node({"pages": pages, "views": views, "scripts": []}, "--pictures", out).strip())


def main(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("course")
    parser.add_argument("--only", default="halves,people,bots,draw")
    parser.add_argument("--race", type=int, nargs="?", const=3, default=0, metavar="N",
                        help="N races of bots instead of checks (3)")
    parser.add_argument("--shots", action="store_true", help="pictures instead of checks")
    parser.add_argument("--cam", action="append", default=[], help="x,y,z,tx,ty,tz[,fov] in the course's own coordinates")
    parser.add_argument("--at", default="", help="the moments (the clocks' time, seconds) to picture")
    parser.add_argument("--twist", action="store_true", help="with the twist on")
    parser.add_argument("--out", default="")
    given: List[str] = []
    for word in argv[1:]:
        # (--cam -40,20,... : a view may well begin with a minus)
        if given and given[-1] == "--cam":
            given[-1] = "--cam=" + word
        else:
            given.append(word)
    args = parser.parse_args(given)
    sys.argv = [sys.argv[0]]
    import tools.bottests as bottests
    bottests.isolate()
    if args.race:
        for line in race(args.course, args.race):
            print("  " + line)
        return 0
    if args.shots or args.cam:
        shots(args.course, args.out or os.path.join(tempfile.gettempdir(), "skycheck", args.course), args.cam,
              [float(t) for t in args.at.split(",") if t] or [4.0], args.twist)
        return 0
    results, lines = check(args.course, args.only.split(","))
    for name, ok, detail in results:
        print("  %s  %s%s" % ("PASS" if ok else "FAIL", name, "  (%s)" % (detail,) if detail not in ("", None, []) else ""))
    for line in lines:
        print("        " + line)
    failed = [name for name, ok, _ in results if not ok]
    print("\n%d passed, %d failed" % (len(results) - len(failed), len(failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
