#!/usr/bin/env python3
"""A whole race on one railroad, as a player's screen would show it.

    python3 tools/railrace.py firemountain                     # race it, and say what the screen said
    python3 tools/railrace.py firemountain --shots             # with pictures of the twist's moments
    python3 tools/railrace.py firemountain --at 40,95 --look red
    python3 tools/railrace.py firemountain --at 95 --look="-120,30,60,-40,4,0,70"
    python3 tools/railrace.py firemountain --seconds 700       # both races, with the tracks swapped
    python3 tools/railrace.py firemountain --clear             # only: is anything standing in a cart's way?

tools/areacheck.py puts a map's rigs, its arrival scene and its picture through
a browser; what it does not run is the race itself -- the client half of a
line's twist (``RailTwists``), its dress for a sweep, a drift or the carts,
the prompts, the words over the panel.  This does: the bots race the line on
a simulated clock with one stand-in person watching, everything the server
would have sent that person is kept, and tools/railrace.js plays it back
through the world's own plugin and the line's own script in headless Chromium.

It fails when anything throws, when the twist's half never draws, or when a
cart is held for a reason the screen has no word for; and it prints every
banner, every panel line, every prompt and every label the race brought up,
which is the quickest way to read a twist's words in the order a player meets
them.  ``--shots`` takes a picture a moment after each new thing the twist
does, from behind the cart it concerns.

Before any of that it runs a cart's outline down both lines from end to end
and says what stands in the way of it: a cart rolls along its line whatever is
there, straight through a hay bale, a lantern or somebody's house, and nothing
that audits the geometry alone knows where the carts go.

A newer line (app/models/world_areas/rail_rivals/) needs only its card, its
module and its script: it does not have to be in the rotation yet.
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
import time
from collections import defaultdict
from typing import Any, Dict, List, Sequence, Tuple

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

# what the race itself says, whichever line it is on, and the holds of E it
# has words for: the rest is the twist's
USUAL = {"coal", "stoke", "brake", "depot", "nope"}
HOLDS = {"coal", "stoke", "brake", "release", "dig", "raise", "lower"}
# parts the race may draw in a frame on top of the scenery (Longhorn's
# stampede, every steer of it at the camera's elbow, is four thousand)
MOST = 4500


class Wire:
    """Where a player's websocket would be: keeps what is sent down it."""

    def __init__(self, clock):
        self.clock = clock
        self.log: List[List[Any]] = []

    def send_json(self, payload: Dict[str, Any]) -> None:
        if payload.get("t") in ("welcome", "chat", "snap"):
            return                       # (the map is sent once; snapshots are thinned below)
        self.log.append([round(self.clock.t, 3), json.loads(json.dumps(payload))])


class _Dealt(random.Random):
    """While a race is run, every generator nobody seeded is dealt the next
    number instead: the same ``--seed`` is the same race, shot for shot."""
    dealt = 0

    def __init__(self, x=None):
        if x is None:
            _Dealt.dealt += 1
            x = _Dealt.dealt * 1009
        super().__init__(x)


def race(line: str, seconds: float, bots: int, seed: int) -> Dict[str, Any]:
    """Race ``line`` with bots: the map, and everything a client is sent."""
    real, wall = random.Random, time.time
    _Dealt.dealt = seed * 100000
    random.Random = _Dealt                      # type: ignore[misc]
    time.time = lambda: 1.7e9
    try:
        return _race(line, seconds, bots, seed)
    finally:
        random.Random, time.time = real, wall   # type: ignore[misc]


def _race(line: str, seconds: float, bots: int, seed: int) -> Dict[str, Any]:
    import tools.areacheck as areacheck
    import tools.bottests as bottests
    import app.game.instance as engine
    from app.game.bots.runner import BotRunner
    bench = areacheck.Bench("rail_rivals", line)
    host = areacheck._host(bench, False)
    areacheck._aim_at(bench)
    clock = areacheck.Clock()
    originals = areacheck._patch(clock)
    try:
        random.seed(seed)
        inst = host.cls(host, host.world, 7, host.map)
        rng = random.Random(seed)
        inst.rng = random.Random(seed)
        inst.bots = BotRunner(inst)
        teams = inst.team_names()
        specs = [bottests._spec(500 + i, rng, teams[i % len(teams)]) for i in range(bots)]
        inst.bots.wake({"mode": inst.mode, "round": 1, "area": bench.area_id, "between": True}, specs)
        wire = Wire(clock)
        person = inst.add_player(1, "watcher", {"hotbar": []}, wire)
        host.bot_cfg["near_radius"] = 5000
        inst.bots.bot_cfg = host.bot_cfg
        start = clock.t
        wire.log.append([start, {"t": "state", "s": json.loads(json.dumps(inst.full_state()))}])
        held: Dict[str, float] = {}
        acts: set = set()
        for n in range(int(seconds / engine.TICK_DT)):
            clock.t += engine.TICK_DT
            person.last_message = clock.t
            inst.tick()
            for cart in inst.carts.values():
                if cart.held:
                    held[cart.held] = held.get(cart.held, 0.0) + engine.TICK_DT
            acts |= {p.extra["act"]["k"] for p in inst.players.values() if p.extra.get("act")}
            if n % 2 == 0:
                wire.log.append([round(clock.t, 3), json.loads(json.dumps(inst.snapshot()))])
        errors = dict(getattr(inst, "_stage_errors", {}) or {})
        return {"line": line, "name": bench.entry["name"], "start": start, "end": clock.t,
                "map": bench.payload(), "log": wire.log, "me": person.pid, "team": person.team,
                "world": {"id": "rail_rivals", "name": bench.world["name"], "engine": "arena",
                          "prefix": bench.world.get("prefix"), "colors": bench.world.get("colors"),
                          "team_names": bench.world.get("team_names")},
                "scripts": [u.lstrip("/") for u in bench.scripts()], "held": held,
                "acts": sorted(acts), "twist": inst.twist, "errors": errors, "rounds": inst.round_number,
                "centre": bench.payload()["markers"]["centre"],
                "observed": inst.observe()}
    finally:
        for module, now in originals:
            module.now = now


# --------------------------------------------- is the line clear for them?
# a cart with its load and its stack: half its width, and from how far over
# the line (the rails are half a unit over it) to how far
CART_HALF, CART_LOW, CART_HIGH = 2.45, 1.05, 7.1


def _turned(part: Dict[str, Any]) -> Tuple[Tuple[float, float, float], ...]:
    """A part's own axes in the world, the way the engine turns it: yaw, then
    pitch, then roll."""
    rx, ry, rz = part.get("r") or (0.0, 0.0, 0.0)
    cx, sx, cy, sy, cz, sz = (math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry),
                              math.cos(rz), math.sin(rz))
    return ((cy * cz + sy * sx * sz, -cy * sz + sy * sx * cz, sy * cx),
            (cx * sz, cx * cz, -sx),
            (-sy * cz + cy * sx * sz, sy * sz + cy * sx * cz, cy * cx))


def _inside(part: Dict[str, Any], axes, point: Sequence[float]) -> bool:
    d = [point[i] - part["p"][i] for i in range(3)]
    u, v, w = (abs(axes[0][k] * d[0] + axes[1][k] * d[1] + axes[2][k] * d[2]) / max(1e-6, part["s"][k] / 2.0)
               for k in range(3))
    if max(u, v, w) > 1.0:
        return False
    kind = part.get("t", "box")
    if kind == "sph":
        return u * u + v * v + w * w <= 1.0
    if kind == "cyl":
        return u * u + w * w <= 1.0
    if kind in ("cone", "wedge", "torus"):
        return u * u + w * w <= 0.6          # (near enough: the thick of it)
    return True


def fouled(data: Dict[str, Any]) -> List[str]:
    """Everything a cart would roll through on its way down either line."""
    from app.game.worlds.rail_rivals import Lane
    parts, cell = data["parts"], 10.0
    marks = data["markers"]
    ox, _oy, oz = marks["centre"]
    grid = defaultdict(list)
    axes = [_turned(part) for part in parts]
    for n, part in enumerate(parts):
        reach = [sum(abs(axes[n][i][k]) * part["s"][k] / 2.0 for k in range(3)) for i in range(3)]
        lo = [part["p"][i] - reach[i] for i in range(3)]
        hi = [part["p"][i] + reach[i] for i in range(3)]
        for gx in range(int(lo[0] // cell), int(hi[0] // cell) + 1):
            for gz in range(int(lo[2] // cell), int(hi[2] // cell) + 1):
                grid[(gx, gz)].append((n, lo, hi))
    found: Dict[int, str] = {}
    for lane, points in sorted((marks["extra"].get("lanes") or {}).items()):
        path = Lane(points)
        d = 2.0
        while d < path.length - 4.0:
            x, z, yaw = path.at(d)[:3]
            y, fx, fz = path.height(d), math.sin(yaw), math.cos(yaw)
            for i in range(9):
                u = CART_HALF * (i / 4.0 - 1.0)
                px, pz = x + fz * u, z - fx * u
                for n, lo, hi in grid.get((int(px // cell), int(pz // cell)), ()):
                    if n in found or not (lo[0] <= px <= hi[0] and lo[2] <= pz <= hi[2]) or \
                            hi[1] < y + CART_LOW or lo[1] > y + CART_HIGH:
                        continue
                    if any(_inside(parts[n], axes[n], (px, y + CART_LOW + (CART_HIGH - CART_LOW) * k / 8.0, pz))
                           for k in range(9)):
                        part = parts[n]
                        found[n] = "lane %s, %.0f along: %s at (%.1f, %.1f, %.1f) %gx%gx%g %s" % (
                            lane, d, part.get("t", "box"), part["p"][0] - ox, part["p"][1], part["p"][2] - oz,
                            round(part["s"][0], 1), round(part["s"][1], 1), round(part["s"][2], 1), part["c"])
            d += 0.6
    return [found[n] for n in sorted(found)]


def clear(line: str) -> List[str]:
    import tools.areacheck as areacheck
    return fouled(areacheck.Bench("rail_rivals", line).payload())


def moments(run: Dict[str, Any], most: int = 9) -> List[float]:
    """When to look: a moment after each new thing the twist did."""
    seen, out = set(), []
    for at, msg in run["log"]:
        if msg.get("t") != "rrx" or msg.get("k") in USUAL:
            continue
        key = (msg["k"], str(msg.get("state", "")), str(msg.get("on", "")))
        if key in seen:
            continue
        seen.add(key)
        out.append(round(at - run["start"] + 1.5, 2))
    if not out:
        out = [30.0, 90.0, 160.0]
    return sorted(set(out))[:most]


def main(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("line")
    parser.add_argument("--seconds", type=float, default=330.0, help="simulated seconds (a race is about 300)")
    parser.add_argument("--bots", type=int, default=14)
    parser.add_argument("--seed", type=int, default=5)
    parser.add_argument("--shots", action="store_true", help="pictures of the twist's moments")
    parser.add_argument("--at", default="", help="seconds into the run to take pictures at instead")
    parser.add_argument("--look", action="append", default=[],
                        help="from where: red, blue, held (whichever cart is held, or leads), or a view "
                             "in the map's own coordinates x,y,z,tx,ty,tz[,fov]")
    parser.add_argument("--out", default="", help="where the pictures go")
    parser.add_argument("--clear", action="store_true",
                        help="only see whether anything stands in the carts' way (a second or two)")
    parser.add_argument("--digest", action="store_true",
                        help="a hash of everything drawn (the same before and after a change that "
                             "should change nothing)")
    args = parser.parse_args(argv[1:])
    sys.argv = [sys.argv[0]]
    import tools.bottests as bottests
    bottests.isolate()
    if args.clear:
        standing = clear(args.line)
        print("%s: %s" % (args.line, "both lines are clear" if not standing else
                          "%d things stand in the carts' way" % len(standing)))
        for row in standing:
            print("      " + row)
        return 1 if standing else 0
    run = race(args.line, args.seconds, args.bots, args.seed)
    print("=" * 74)
    print("Rail Rivals -- %s (the twist: %s)" % (run["name"], run["twist"] or "none"))
    at = [float(t) for t in args.at.split(",") if t] or (moments(run) if args.shots else [])
    out = args.out or os.path.join(tempfile.gettempdir(), "railrace", args.line)
    job = dict(run, at=at, look=args.look or ["held"], digest=args.digest)
    handle, path = tempfile.mkstemp(suffix=".json")
    with os.fdopen(handle, "w") as fh:
        json.dump(job, fh)
    try:
        done = subprocess.run(["node", os.path.join(ROOT, "tools", "railrace.js"), "--job", path, "--out", out],
                              capture_output=True, text=True, timeout=900)
    finally:
        os.unlink(path)
    try:
        said = json.loads(done.stdout.strip().splitlines()[-1])
    except (IndexError, ValueError):
        print(done.stdout[-1500:])
        print(done.stderr[-3000:])
        return 1
    failed = []

    def check(name: str, ok: bool, detail: Any = "") -> None:
        print("  %s  %s%s" % ("PASS" if ok else "FAIL", name, "  (%s)" % (detail,) if detail not in ("", [], {}) else ""))
        if not ok:
            failed.append(name)
    standing = fouled(run["map"])
    check("the lines are clear: nothing stands in a cart's way", not standing,
          "%d things: %s" % (len(standing), "; ".join(standing[:4])) if standing else "")
    check("the server half: no tick stage throws", not run["errors"], run["errors"])
    check("the client half: nothing throws", not said["errors"], said["errors"][:4])
    if run["twist"] not in ("", "signal", "drifts", "bridges", "firedamp"):
        check("the client half is there (RailTwists.%s)" % run["twist"], said["twist"])
        check("and draws something", said["twist_parts"] > 0 or said["twist_quiet"],
              "%d parts in a frame at most, %.2f ms" % (said["twist_parts"], said["twist_ms"]))
    if (run["map"]["markers"].get("extra") or {}).get("cart_style"):
        check("the carts' own look is there (RailTwists.cartLooks)", said["cart_look"])
    wordless = [r for r in run["held"] if not said["held"].get(r)]
    check("every reason a cart is held has a word on the screen", not wordless, wordless)
    unsaid = [a for a in run["acts"] if a not in HOLDS and not said["labels"].get(a)]
    check("every hold of E the bots made has a label", not unsaid, unsaid)
    check("the race's own drawing is light enough", said["race_parts"] < MOST,
          "%d parts of %d in a frame at most, %.2f ms" % (said["race_parts"], MOST, said["race_ms"]))
    print("  carts held: %s" % (", ".join("%s %.0fs (%s)" % (r, s, said["held"].get(r, "?"))
                                          for r, s in sorted(run["held"].items())) or "never"))
    print("  the twist saw: %s" % (run["observed"].get("twist") or "{}"))
    for title, key in (("banners", "banners"), ("the panel's line", "hud"), ("prompts (standing at each mark)", "prompts"),
                       ("hold labels", "labels"), ("sounds", "sounds")):
        rows = said[key] if isinstance(said[key], list) else ["%s: %s" % kv for kv in sorted(said[key].items())]
        print("  %s:" % title)
        for row in rows[:40]:
            print("      %s" % row)
    if said.get("digest"):
        print("  digest %s" % said["digest"])
    files = said.get("files") or []
    for name in files:
        print("  " + name)
    if len(files) > 1:
        _sheet(files, os.path.join(out, "%s_race.jpg" % args.line))
    print("\n%s" % ("all well" if not failed else "%d failed: %s" % (len(failed), "; ".join(failed))))
    return 1 if failed else 0


def _sheet(files: List[str], path: str) -> None:
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return
    cols = 3 if len(files) > 4 else 2
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (640 * cols, 360 * rows), "#111")
    draw = ImageDraw.Draw(sheet)
    for i, name in enumerate(files):
        x, y = (i % cols) * 640, (i // cols) * 360
        sheet.paste(Image.open(name).convert("RGB").resize((640, 360)), (x, y))
        draw.text((x + 8, y + 6), os.path.basename(name)[:-4], fill="#ffffff", stroke_width=2, stroke_fill="#000000")
    sheet.save(path, quality=88)
    print("  sheet: %s" % path)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
