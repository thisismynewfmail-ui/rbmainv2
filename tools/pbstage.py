#!/usr/bin/env python3
"""An island of Plunder Bay's, played and watched: its twist and its rides
the way somebody there sees them.

    python3 tools/pbstage.py slip                       # check it, and pictures
    python3 tools/pbstage.py slip --no-shots            # just check it
    python3 tools/pbstage.py slip --at 0.2,0.5,0.8      # how far through the twist
    python3 tools/pbstage.py slip --use bell            # stand at a ``bell`` mark and hold E
    python3 tools/pbstage.py slip --cam="x,y,z,tx,ty,tz[,fov]"

tools/areacheck.py has the island itself on the bench: its geometry, its
scenery, its arrival, and bots playing it.  What it cannot see is the two
halves of its twist -- app/game/worlds/areas/plunder_bay/<island>.py on the
server and PBTwists.register('<island>', ...) in its script -- working
together.  This plays a haul there on a simulated clock with the twist brought
on early, writes down every word the server says to one pirate, and plays that
back into the real plugin (static/js/worlds/plunder_bay.js) in a browser with
the time wound along by hand.  The pirate is walked through it: onto every
ride the island has, then along at the shoulder of whoever the twist is
closest to, hit by whatever they are hit by, and to any mark ``--use`` names,
holding E.  It checks

* that the server's half never throws, and says what the bots made of it;
* that the island's rides are clear and fair, that they carry a person from
  one end to the other, and that the browser's line is the server's;
* that the script's half never throws, whoever hears what in which order;
* that somebody who comes aboard half way through the twist sees it too;
* that nothing of it is left behind when it is over, nor when the server
  moves on in the middle of it;
* that every sound anything asked for is one somebody registered;

and takes pictures, with the panel, the banners and the names in them, from
behind whoever it is happening to.  It works for the first twenty islands too.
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
import time as wall
from collections import Counter
from typing import Any, Dict, List, Optional

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

PASSED: List[str] = []
FAILED: List[str] = []
NAMES = ["Anne", "Bart", "Calico", "Drake", "Edda", "Flint", "Grace", "Hook", "Ines", "Jack", "Kidd", "Lafitte",
         "Mary", "Ned"]


def check(name: str, ok: bool, detail: Any = "") -> bool:
    (PASSED if ok else FAILED).append(name)
    print("  %s  %s%s" % ("PASS" if ok else "FAIL", name, ("  (%s)" % (detail,)) if detail not in ("", None, []) else ""))
    return ok


def note(text: str) -> None:
    print("        %s" % text)


class Wire:
    """One pirate's connection: every message, with when it was said."""

    def __init__(self, clock: Any):
        self.clock, self.said = clock, []

    def send_json(self, message: Dict[str, Any]) -> None:
        self.said.append([round(self.clock.t, 3), json.dumps(message)])

    def close(self, *_a: Any, **_k: Any) -> None:
        pass


class Haul:
    """The haul being played, and the one pirate being led about it."""

    def __init__(self, island: str, bots: int, seed: int):
        import tools.areacheck as bench_module
        import tools.bottests as bottests
        import app.game.instance as engine
        from app.game.bots.runner import BotRunner
        self.engine = engine
        self.bench = bench_module.Bench("plunder_bay", island)
        host = bench_module._host(self.bench, False)
        os.environ["BLOCKHAVEN_FIRST_AREA"] = island
        self.clock = bench_module.Clock()
        self.originals = bench_module._patch(self.clock)
        random.seed(seed)
        inst = self.inst = host.cls(host, host.world, 7, host.map)
        inst.rng.seed(seed)
        inst.bots = BotRunner(inst)
        rng = random.Random(seed)
        specs = [bottests._spec(500 + i, rng, "red" if i % 2 else "blue") for i in range(bots)]
        for i, spec in enumerate(specs):
            spec["name"] = spec["avatar"]["username"] = NAMES[i % len(NAMES)]
        inst.bots.wake({"mode": inst.mode, "round": 1, "area": island, "between": True}, specs)
        self.wire = Wire(self.clock)
        self.late = Wire(self.clock)
        self.me = inst.add_player(1, "You", {"hotbar": []}, self.wire)
        inst.bots.bot_cfg = host.bot_cfg
        host.bot_cfg["near_radius"] = 5000
        self.slowest = 0.0
        self.times: Dict[str, float] = {}
        self.doing: Counter = Counter()
        self.focus: List[List[float]] = []            # (when, whose shoulder)
        self.sampled = 0.0

    def close(self) -> None:
        for module, now in self.originals:
            module.now = now

    def tick(self) -> None:
        inst, t = self.inst, self.clock
        t.t += self.engine.TICK_DT
        self.me.last_message = t.t
        began = wall.perf_counter()
        inst.tick()
        self.slowest = max(self.slowest, wall.perf_counter() - began)
        if inst.phase == "active":
            self.times.setdefault("live", t.t)
        tw = inst.twist
        if tw.get("warned") and not tw["on"]:
            self.times.setdefault("warn", t.t)
        if tw.get("on"):
            self.times.setdefault("on", t.t)
            self.times["last"] = t.t
            if t.t - self.sampled > 1.0:
                self.sampled = t.t
                for p in inst.playing():
                    if p.brain is not None:
                        self.doing[str(p.extra.get("bot_doing") or "nothing much")] += 1
        elif "last" in self.times:
            self.times.setdefault("off", t.t)

    def put(self, at) -> None:
        self.me.pos = [float(v) for v in at]
        self.me.vel = [0.0, 0.0, 0.0]
        self.me.grounded = True
        self.me.last_ground_pos = list(self.me.pos)

    def thickest(self) -> Optional[Any]:
        """Whoever the twist is happening to: near one of its creatures or
        under one of its rings, somebody carrying before somebody who is not."""
        inst = self.inst
        spots = [n.pos for n in inst.npcs.values() if n.alive] + [h["at"] for h in inst.hazards]
        best, best_s = None, 1e9
        for p in inst.playing():
            if p.brain is None or not p.alive:
                continue
            near = min([math.dist(p.pos, s) for s in spots] or [120.0])
            score = near - (22.0 if inst._carried(p) is not None else 0.0)
            if self.focus and self.focus[-1][1] == p.pid:
                score -= 12.0                           # (nobody likes a camera that jumps about)
            if score < best_s:
                best, best_s = p, score
        return best

    def press(self, down: bool = True) -> None:
        self.inst.on_action(self.me, {"k": "use" if down else "unuse"})


def play(island: str, bots: int, seed: int, uses: List[str]) -> Dict[str, Any]:
    """A haul at ``island`` up to the end of its first twist, and a little on."""
    from app.game.worlds import plunder_rides
    haul = Haul(island, bots, seed)
    inst, clock, me = haul.inst, haul.clock, haul.me
    try:
        while inst.phase != "active":
            haul.tick()
        area = inst.area
        if inst.twist.get("kind"):
            inst.twist["next"] = 1e9                    # (it waits until the rides have been ridden)
        for _ in range(40):
            haul.tick()
        nav = getattr(inst.host, "nav", None)
        until = wall.time() + 60.0
        while nav is not None and not nav.ready and not nav.error and wall.time() < until:
            wall.sleep(0.05)
        # ---- every ride, from one end to the other
        wrong = plunder_rides.problems(inst, area) if inst.rides.list else []
        ridden: List[str] = []
        for ride in list(inst.rides.list):
            while not me.alive:
                haul.tick()
            inst.rides.spent.discard(me.pid)
            for _ in range(4):
                haul.put(ride.a)
                me.health = 100.0                     # (nobody is shooting at this one)
                haul.tick()
            ride.free = 0.0
            if me.pid not in inst.rides.riders:
                haul.put(ride.a)
                haul.press()
            began = clock.t
            while me.pid in inst.rides.riders and clock.t < began + 12.0:
                me.health = 100.0
                haul.tick()
            if math.dist(me.pos, ride.b) > 0.5:
                wrong.append("%s set its rider down %.1f from its landing" % (ride.name, math.dist(me.pos, ride.b)))
            else:
                ridden.append(ride.name)
            inst.on_action(me, {"k": "down"})
            haul.press(False)
            for _ in range(6):
                haul.tick()
        # ---- the twist, at the shoulder of whoever is in the thick of it
        extra = area.get("extra") or {}
        if inst.twist.get("kind"):
            inst.twist["next"] = clock.t + 3.0 + float(extra.get("warn") or 5.0)
        limit = clock.t + 150.0
        waiting = [m for kind in uses for m in (area.get("points") or {}).get(kind, [])[:1]]
        used = 0
        late = None
        halfway = 0.45 * float(extra.get("%s_for" % inst.twist.get("kind")) or 28.0)
        while clock.t < limit and inst.phase == "active":
            haul.tick()
            on = haul.times.get("on")
            if "off" in haul.times:
                limit = min(limit, haul.times["off"] + 9.0)
            if on is not None and late is None and clock.t > on + halfway:
                # somebody else comes aboard, and hears what the server tells them
                haul.times["late"] = clock.t
                late = inst.add_player(2, "Late", {"hotbar": []}, haul.late)
            if late is not None:
                late.last_message = clock.t
            if on is not None and waiting and clock.t > on + 6.0 + used * 5.0 and "off" not in haul.times:
                mark = waiting.pop(0)
                used += 1
                haul.put(mark["p"])
                for _ in range(4):
                    haul.tick()
                haul.press()
                for _ in range(70):
                    haul.put(mark["p"])
                    haul.tick()
                haul.press(False)
                continue
            who = haul.thickest()
            if who is None:
                continue
            if not haul.focus or haul.focus[-1][1] != who.pid:
                haul.focus.append([round(clock.t, 3), who.pid])
            if me.alive and me.pid not in inst.rides.riders and int(clock.t * 20) % 5 == 0:
                spot = [who.pos[0] + 1.7, who.pos[1], who.pos[2] + 1.2]
                haul.put(spot if inst.body_fits(*spot) else who.pos)
        crowd = {p.username: p.pid for p in inst.players.values()}
        said = Counter()
        for _when, text in haul.wire.said:
            message = json.loads(text)
            if message.get("t") == "pbx" and str(message.get("k", "")).startswith("tw_"):
                said[message["k"]] += 1
        return {"bench": haul.bench, "said": haul.wire.said, "late": haul.late.said, "times": haul.times, "doing": haul.doing, "heard": said,
                "me": me.pid, "names": crowd, "focus": haul.focus, "errors": dict(getattr(inst, "_stage_errors", {}) or {}),
                "slowest": haul.slowest * 1000.0, "centre": area["centre"], "kind": inst.twist.get("kind"),
                "own": inst.tw is not None, "cameras": area.get("cameras") or [], "wrong": wrong, "ridden": ridden,
                "counts": {k: v for k, v in inst.counts.items() if v}}
    finally:
        haul.close()


def trim(run: Dict[str, Any]) -> List[List[Any]]:
    """The conversation without the hours of nothing: every snapshot while
    somebody is riding and from a few seconds before the twist, one in ten
    of the rest."""
    from_here = run["times"].get("warn", run["times"].get("on", 0.0)) - 4.0
    out, k, riding = [], 0, 0.0
    for when, text in run["said"]:
        if '"k": "ride"' in text:
            riding = when + 9.0
        if when < from_here and when > riding and text.startswith('{"t": "snap"'):
            k += 1
            if k % 10:
                continue
        out.append([when, text])
    return out


def main(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("island")
    parser.add_argument("--bots", type=int, default=14)
    parser.add_argument("--seed", type=int, default=5)
    parser.add_argument("--no-shots", action="store_true")
    parser.add_argument("--at", default="0.12,0.4,0.75", help="how far through the twist the pictures are taken")
    parser.add_argument("--use", default="", help="mark kinds to stand at and hold E: bell,winch")
    parser.add_argument("--cam", action="append", default=[], help="and from here: --cam=x,y,z,tx,ty,tz[,fov]")
    parser.add_argument("--out", default="")
    args = parser.parse_args(argv[1:])
    sys.argv = [sys.argv[0]]
    import tools.bottests as bottests
    bottests.isolate()
    run = play(args.island, args.bots, args.seed, [k for k in args.use.split(",") if k])
    times = run["times"]
    print("=" * 74)
    print("%s -- the twist (%s)%s" % (run["bench"].entry["name"], run["kind"] or "none",
                                     "" if run["own"] else ", by the world's own rules"))
    check("server: nothing in the rules ever throws", not run["errors"], run["errors"] or "")
    came = check("server: the twist comes and goes", "on" in times and "off" in times,
                 {k: round(v - times.get("live", v), 1) for k, v in times.items()})
    check("server: a tick stays cheap", run["slowest"] < 150.0, "%.1f ms at worst" % run["slowest"])
    if run["ridden"] or run["wrong"]:
        check("server: the rides are clear, fair and carry you over", not run["wrong"], run["wrong"][:5] or
              ", ".join(run["ridden"]))
    if run["heard"]:
        note("said: %s" % ", ".join("%s x%d" % kv for kv in run["heard"].most_common(12)))
    note("counted: %s" % ", ".join("%s %d" % kv for kv in sorted(run["counts"].items())))
    total = float(sum(run["doing"].values()) or 1)
    note("what the bots did in it: %s" % "; ".join("%s %d%%" % (what, round(100 * n / total))
                                                  for what, n in run["doing"].most_common(10)))
    if not came:
        return 1
    out = args.out or os.path.join(tempfile.gettempdir(), "pbstage", args.island)
    ox, _, oz = run["centre"]
    cams = []
    for text in args.cam:
        v = [float(t) for t in text.split(",")]
        cams.append([[v[0] + ox, v[1], v[2] + oz], [v[3] + ox, v[4], v[5] + oz], v[6] if len(v) > 6 else 62])
    bench = run["bench"]
    job = {"said": trim(run), "late": [row for row in run["late"] if row[0] < times.get("late", 0.0) + 6.0], "times": times, "me": run["me"], "names": run["names"], "focus": run["focus"],
           "world": {k: bench.world.get(k) for k in ("id", "name", "prefix", "colors", "mode", "team_names")},
           "scripts": [u.lstrip("/") for u in bench.scripts()], "island": args.island, "kind": run["kind"],
           "rides": run["ridden"], "at": [float(t) for t in args.at.split(",")] if not args.no_shots else [],
           "cams": cams, "cameras": [[c["p"], c["t"], 62] for c in run["cameras"]][:2]}
    handle, path = tempfile.mkstemp(suffix=".json")
    with os.fdopen(handle, "w") as fh:
        json.dump(job, fh)
    try:
        ran = subprocess.run(["node", os.path.join(ROOT, "tools", "pbstage.js"), "--job", path, "--out", out],
                             capture_output=True, text=True, timeout=600)
    finally:
        os.unlink(path)
    try:
        found = json.loads(ran.stdout.strip().splitlines()[-1])
    except (IndexError, ValueError):
        print(ran.stdout[-1500:])
        print(ran.stderr[-3000:])
        check("client: the browser ran", False)
        return 1
    check("client: the script's half never throws", not found["errors"], found["errors"][:4] or "")
    if run["ridden"]:
        check("client: a rider's own line is the server's", found["ride_gap"] is not None and found["ride_gap"] < 0.6,
              "%s apart at most, over %d snapshots" % (found["ride_gap"], found["ride_seen"]))
    check("client: nor for somebody who comes aboard half way through", not found["late_errors"], found["late_errors"][:4] or "")
    if found["twist_parts"]:
        check("client: who sees the twist as the others do", found["late_parts"] > 0,
              "%d parts of it, %d for the others" % (found["late_parts"], found["same_parts"]))
        check("client: nothing of it is left when it is over", found["after_parts"] <= found["before_parts"] + 2,
              "%d parts before it, %d at its height, %d after" % (found["before_parts"], found["twist_parts"], found["after_parts"]))
    check("client: and it lets go when the server moves on", not found["leave_errors"], found["leave_errors"][:4] or "")
    check("client: every sound it asks for is registered", not found["silent"], found["silent"][:8] or "")
    check("client: a frame stays light", found["ms"] < 12.0, "%.1f ms of script, %d parts at most" % (found["ms"], found["parts"]))
    note("banners: %s" % ("; ".join(found["banners"][:12]) or "none"))
    note("prompts: %s" % ("; ".join(found["prompts"][:12]) or "none"))
    for name in found["files"]:
        print("  " + name)
    _sheet(found["files"], os.path.join(out, "%s_twist_sheet.jpg" % args.island))
    print("\n%d passed, %d failed" % (len(PASSED), len(FAILED)))
    for name in FAILED:
        print("  failed: %s" % name)
    return 1 if FAILED else 0


def _sheet(files: List[str], path: str) -> None:
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return
    if len(files) < 2:
        return
    cols, w, h = 3, 640, 360
    sheet = Image.new("RGB", (w * cols, h * int(math.ceil(len(files) / float(cols)))), "#111")
    draw = ImageDraw.Draw(sheet)
    for i, name in enumerate(files):
        x, y = (i % cols) * w, (i // cols) * h
        sheet.paste(Image.open(name).convert("RGB").resize((w, h)), (x, y))
        draw.text((x + 8, y + h - 18), os.path.basename(name)[:-4], fill="#ffffff", stroke_width=2, stroke_fill="#000000")
    sheet.save(path, quality=88)
    print("  sheet: %s" % path)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
