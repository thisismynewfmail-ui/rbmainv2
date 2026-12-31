#!/usr/bin/env python3
"""A newer place of Whodunit's, played and watched: its twist the way the
guests see it.

    python3 tools/wdstage.py observatory                 # check it, and pictures
    python3 tools/wdstage.py observatory --no-shots      # just check it
    python3 tools/wdstage.py observatory --follow bot503 --at 0.3,0.6
    python3 tools/wdstage.py observatory --cam "x,y,z,tx,ty,tz[,fov]"

tools/areacheck.py has the place itself on the bench: its geometry, its
scenery, its arrival, and bots playing it.  What it cannot see is the two
halves of the place's house rules -- app/game/worlds/areas/whodunit/<place>.py
on the server and WdTwists.place('<place>', ...) in its script -- working
together.  This plays a case there on a simulated clock with the twist brought
on early, writes down every word the server says to one guest, and plays that
back into the real plugin (static/js/worlds/whodunit.js) in a browser with the
time wound along by hand.  It checks

* that the server's half never throws, and says what the bots made of it;
* that the script's half never throws, whoever hears what in which order;
* that somebody who walks in half way through the twist gets it too;
* that everything is put back when it is over: the light, the fog, the veil
  over the view -- and again when the case ends with it still on;
* that every sound the script names, or anything asked for, is one somebody
  registered;
* that each floor that moves (``common.ride``) takes a person's own body from
  landing to landing and back, by the game's own physics;

and takes pictures with the panel, the banners and the names in them: the
place a moment before the warning, then the twist, from over the shoulder of
the guests it happens to.  It works for the first twelve places too.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import re
import subprocess
import sys
import tempfile
from collections import Counter
from typing import Any, Dict, List

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

PASSED: List[str] = []
FAILED: List[str] = []
GUESTS = ["Agatha", "Basil", "Clara", "Dmitri", "Edith", "Felix", "Greta", "Hugo", "Iris", "Jasper",
          "Kitty", "Lionel", "Mabel", "Nigel"]
CLOTH = ["#3a6ac8", "#c83a5a", "#3a9a5a", "#d8a83a", "#7a4ab8", "#2a2a34", "#e8e0d0", "#c8783a", "#4ab8c8",
         "#8a2a2a", "#5a6a3a", "#e88ab0", "#6a7a8a", "#1a4a6a"]


def check(name: str, ok: bool, detail: Any = "") -> bool:
    (PASSED if ok else FAILED).append(name)
    print("  %s  %s%s" % ("PASS" if ok else "FAIL", name, ("  (%s)" % (detail,)) if detail not in ("", None) else ""))
    return ok


def note(text: str) -> None:
    print("        %s" % text)


class Wire:
    """One guest's connection: every message, with when it was said."""

    def __init__(self, clock: Any):
        self.clock, self.said = clock, []

    def send_json(self, message: Dict[str, Any]) -> None:
        self.said.append([round(self.clock.t, 3), json.dumps(message)])

    def close(self, *_a: Any, **_k: Any) -> None:
        pass


def play(place: str, bots: int, seed: int) -> Dict[str, Any]:
    """A case at ``place`` up to the end of its first twist, and a little on."""
    import tools.areacheck as bench_module
    import tools.bottests as bottests
    import app.game.instance as engine
    from app.game.bots.runner import BotRunner
    bench = bench_module.Bench("whodunit", place)
    host = bench_module._host(bench, False)
    os.environ["BLOCKHAVEN_FIRST_AREA"] = place
    clock = bench_module.Clock()
    originals = bench_module._patch(clock)
    try:
        random.seed(seed)
        inst = host.cls(host, host.world, 7, host.map)
        inst.rng.seed(seed)
        inst.bots = BotRunner(inst)
        rng = random.Random(seed)
        specs = [bottests._spec(500 + i, rng, "ffa") for i in range(bots)]
        for i, spec in enumerate(specs):
            cloth = CLOTH[i % len(CLOTH)]
            spec["name"] = GUESTS[i % len(GUESTS)]
            spec["avatar"]["username"] = spec["name"]
            spec["avatar"]["colors"] = {"torso": cloth, "left_arm": cloth, "right_arm": cloth}
        inst.bots.wake({"mode": inst.mode, "round": 1, "area": place, "between": True}, specs)
        wire = Wire(clock)
        person = inst.add_player(1, "You", {"hotbar": []}, wire)
        inst.bots.bot_cfg = host.bot_cfg
        host.bot_cfg["near_radius"] = 5000
        extra = inst.area.get("extra") or {}
        warn = float(extra.get("twist_warn") or 0.0)
        times: Dict[str, float] = {}
        doing: Counter = Counter()
        heard: Counter = Counter()
        slowest = 0.0
        import time as wall
        limit = clock.t + 170.0
        while clock.t < limit:
            clock.t += engine.TICK_DT
            person.last_message = clock.t
            began = wall.perf_counter()
            inst.tick()
            slowest = max(slowest, wall.perf_counter() - began)
            if inst.phase == "active" and "live" not in times:
                times["live"] = clock.t
                # a few seconds for the guests to be about, then the twist
                if inst.twist.get("kind"):
                    inst.twist["next"] = clock.t + 13.0 + warn
            if inst.twist.get("warn") and "warn" not in times:
                times["warn"] = clock.t
            if inst.twist.get("on"):
                times.setdefault("on", clock.t)
                times["last"] = clock.t
                if int(clock.t * 20) % 20 == 0:
                    for p in inst.playing():
                        if p.brain is not None:
                            doing[str(p.extra.get("bot_doing") or "nothing much")] += 1
            elif "last" in times and "off" not in times:
                times["off"] = clock.t
                limit = clock.t + 4.0
            if inst.phase == "intermission" and "live" in times:
                break
        for _when, text in wire.said:
            message = json.loads(text)
            if message.get("t") == "wdx" and message.get("k") == "tw":
                heard[str(message.get("what"))] += 1
        crowd = {"pid": person.pid, "names": {p.username: p.pid for p in inst.players.values()}}
        return {"bench": bench, "said": wire.said, "times": times, "doing": doing, "heard": heard, "crowd": crowd,
                "errors": dict(getattr(inst, "_stage_errors", {}) or {}), "slowest": slowest * 1000.0,
                "centre": inst.area["centre"], "house": inst.house is not None, "kind": inst.twist.get("kind"),
                "cameras": inst.area.get("cameras") or []}
    finally:
        for module, now in originals:
            module.now = now


def sounds(url: str) -> List[str]:
    """Every sound the place's script asks for by name."""
    if not url:
        return []
    with open(os.path.join(ROOT, url.lstrip("/")), encoding="utf-8") as fh:
        text = fh.read()
    found = re.findall(r"\b(?:play|sound|sound2d)\(\s*'([a-z0-9_]+)'", text)
    found += re.findall(r"\b(?:warnSound|onSound|offSound)\s*:\s*'([a-z0-9_]+)'", text)
    # (WdRig.play('sax', ...) is somebody playing one, not the sound of it)
    return sorted(set(found) - {"violin", "cello", "bass", "horn", "trumpet", "sax", "guitar", "drum", "piano"})


def trim(run: Dict[str, Any]) -> List[List[Any]]:
    """The conversation without the hours of nothing: one snapshot in ten
    until a few seconds before the warning, every one from there on."""
    from_here = run["times"].get("warn", run["times"].get("on", 0.0)) - 4.0
    out, k = [], 0
    for when, text in run["said"]:
        if when < from_here and text.startswith('{"t": "snap"'):
            k += 1
            if k % 10:
                continue
        out.append([when, text])
    return out


def main(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("place")
    parser.add_argument("--bots", type=int, default=14)
    parser.add_argument("--seed", type=int, default=5)
    parser.add_argument("--no-shots", action="store_true")
    parser.add_argument("--follow", default="", help="whose shoulder: a guest's name (%s...)" % ", ".join(GUESTS[:3]))
    parser.add_argument("--at", default="0.25,0.7", help="how far through the twist the pictures are taken")
    parser.add_argument("--cam", action="append", default=[], help="and from here: x,y,z,tx,ty,tz[,fov]")
    parser.add_argument("--out", default="")
    args = parser.parse_args(argv[1:])
    sys.argv = [sys.argv[0]]
    import tools.bottests as bottests
    bottests.isolate()
    run = play(args.place, args.bots, args.seed)
    times = run["times"]
    print("=" * 74)
    print("%s -- the twist (%s)%s" % (run["bench"].entry["name"], run["kind"] or "none",
                                     "" if run["house"] else ", by the world's own rules"))
    check("server: nothing in the rules ever throws", not run["errors"], run["errors"] or "")
    came = check("server: the twist comes and goes", "on" in times and "off" in times,
                 {k: round(v - times.get("live", v), 1) for k, v in times.items()})
    check("server: a tick stays cheap", run["slowest"] < 150.0, "%.1f ms at worst" % run["slowest"])
    if run["heard"]:
        note("said: %s" % ", ".join("%s x%d" % kv for kv in run["heard"].most_common(10)))
    total = float(sum(run["doing"].values()) or 1)
    note("what the bots did in it: %s" % "; ".join("%s %d%%" % (what, round(100 * n / total))
                                                  for what, n in run["doing"].most_common(9)))
    if not came:
        return 1
    out = args.out or os.path.join(tempfile.gettempdir(), "wdstage", args.place)
    ox, _, oz = run["centre"]
    cams = []
    for text in args.cam:
        v = [float(t) for t in text.split(",")]
        cams.append([[v[0] + ox, v[1], v[2] + oz], [v[3] + ox, v[4], v[5] + oz], v[6] if len(v) > 6 else 62])
    bench = run["bench"]
    job = {"said": trim(run), "times": times, "me": run["crowd"]["pid"], "names": run["crowd"]["names"],
           "world": {k: bench.world[k] for k in ("id", "name", "prefix", "colors", "mode")},
           "scripts": [u.lstrip("/") for u in bench.scripts()], "place": args.place,
           "follow": args.follow, "at": [float(t) for t in args.at.split(",")] if not args.no_shots else [],
           "named": sounds(bench.entry.get("script") or ""),
           "cams": cams, "cameras": [[c["p"], c["t"], 62] for c in run["cameras"]][:2]}
    handle, path = tempfile.mkstemp(suffix=".json")
    with os.fdopen(handle, "w") as fh:
        json.dump(job, fh)
    try:
        ran = subprocess.run(["node", os.path.join(ROOT, "tools", "wdstage.js"), "--job", path, "--out", out],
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
    check("client: nor for somebody who walks in half way through", not found["late_errors"], found["late_errors"][:4] or "")
    check("client: who sees the twist as the others do", found["late_same"], found["late"])
    check("client: everything is put back when it is over", not found["left_on"], found["left_on"] or "")
    check("client: and when the case ends with it on", not found["cut_short"], found["cut_short"] or "")
    check("client: every sound it asks for is registered", not found["silent"], found["silent"][:8] or "")
    for key, wrong in sorted(found["rides"].items()):
        check("client: %s takes a person from landing to landing, and back" % key, not wrong, wrong[:4] or "")
    check("client: a frame stays light", found["ms"] < 12.0, "%.1f ms of script and %d parts at most" % (found["ms"], found["parts"]))
    note("at its darkest %.2f; the furthest you see %d; banners: %s" % (
        found["dark"], found["far"], "; ".join(found["banners"][:6]) or "none"))
    for name in found["files"]:
        print("  " + name)
    _sheet(found["files"], os.path.join(out, "%s_twist_sheet.jpg" % args.place))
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
