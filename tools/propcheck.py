#!/usr/bin/env python3
"""What both sides of Prop Panic see of a place's twist, played back in the
real Game View.

    python3 tools/propcheck.py bakery                 # does its twist hold up?
    python3 tools/propcheck.py bakery --shots         # ... and what it looks like
    python3 tools/propcheck.py bakery --shots --at="x,y,z,tx,ty,tz[,fov]"
    python3 tools/propcheck.py bakery --kinds         # its own disguises, on a sheet

tools/areacheck.py plays a map with bots and draws its scenery, but nobody
real is ever in its rounds, so the half of a twist that runs in a browser --
the banners, the HUD's line, the marks, the prompt, what a body feels -- is
never run.  This plays a round on the server (bots on both sides, a
simulated clock) with two stand-in people in it, one hiding and one seeking,
and a third who joins in the middle of the twist.  Everything the server
sends each of them is kept, and then handed, on the same clock, to the page a
player has open (templates/game.html with every script of the round, in
headless Chromium), which is asked what it said, showed and played.

It reports, and fails on: a mark or a spawn the bots cannot always walk to; a
hook that throws, on either side; a twist that does not happen; a sound nobody registered; a body that is told one speed or
one gravity by the server and another by its own client (people are pulled
back when those disagree); a twist that draws too much.  It also prints what
is worth a look and cannot be judged: the lines each side was shown, what
the bots of each side were doing about it, who was given away and what for.

A place needs to be neither registered nor finished: its card, its map
module and its script are enough (as for areacheck).  ``--quiet`` leaves out
all but the verdicts; ``--seconds`` is how much of the round to watch.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter
from typing import Any, Dict, List, Optional, Sequence

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

WORLD = "prop_panic"
FAILED: List[str] = []
QUIET = False
STEP = 1 / 20.0


def check(name: str, ok: bool, detail: Any = "") -> bool:
    if not ok:
        FAILED.append(name)
    print("  %s  %s%s" % ("PASS" if ok else "FAIL", name,
                          "  (%s)" % (detail,) if detail not in ("", None, [], {}) else ""))
    return ok


def note(text: str) -> None:
    if not QUIET:
        print("        %s" % text)


# ================================================================ recording
class Tape:
    """A stand-in's socket: what the server sent, and when."""

    def __init__(self, clock):
        self.clock = clock
        self.log: List[Any] = []
        self.welcome: Optional[str] = None
        self.snap_at = -1.0

    def send_json(self, payload: Dict[str, Any]) -> None:
        kind = payload.get("t")
        if kind == "snap":                       # ten a second are plenty
            if self.clock.t - self.snap_at < 0.09:
                return
            self.snap_at = self.clock.t
        # (said at once: a list in it may be changed later)
        self.log.append([round(self.clock.t, 3), json.dumps(payload, separators=(",", ":"))])

    def note(self, what: str, **data: Any) -> None:
        """Something for the page that plays it back, not from the server."""
        self.log.append([round(self.clock.t, 3), json.dumps(dict(data, t="@" + what))])


def seat(inst, clock, uid: int, name: str, team: str):
    """Somebody real, on the side wanted."""
    from app.game.worlds.prop_panic import PropPanicWorld
    tape = Tape(clock)
    if team:
        inst.pick_team = lambda player: team
    try:
        person = inst.add_player(uid, name, dict(AVATAR, username=name), tape)
    finally:
        if team:
            del inst.pick_team
    assert isinstance(inst, PropPanicWorld)
    return person, tape


AVATAR: Dict[str, Any] = {}


def dress(inst, person, spot: Sequence[float]) -> None:
    """Put the hiding stand-in at ``spot``, as something of the place's own if
    there is one it fits, else as whatever is nearest."""
    from app.game.maps.events.prop_panic import catalogue
    from app.game.worlds import prop_panic as rules
    person.pos[0], person.pos[1], person.pos[2] = spot
    near = sorted(inst._decor_near(spot[0], spot[2], 60.0),
                  key=lambda e: (e["k"] not in catalogue.OWN.get(inst.area_id, ()),
                                 math.dist(e["p"], spot)))
    for entry in near:
        if inst.hull_fits(spot[0], spot[1], spot[2], rules.hull_size(inst.kinds, entry["k"], entry["q"])):
            inst._become(person, entry["k"], entry["q"], quiet=True)
            break
    inst.correct(person)


def face(tape: Tape, person, target: Sequence[float]) -> None:
    dx, dy, dz = (target[i] - person.pos[i] for i in range(3))
    person.yaw = math.atan2(dx, dz)
    tape.note("look", yaw=round(person.yaw, 3),
              pitch=round(math.atan2(dy - 3.0, max(1.0, math.hypot(dx, dz))), 3))


def look_at(inst, person, tape: Tape, clock, point: Optional[Sequence[float]]) -> None:
    """Stand somebody where they can see ``point``, some way off -- or, with
    nothing to see (or nowhere to see it from), where most can be seen."""
    stands = [p for p, _name in inst.searches] + inst.hides + \
        [[e["p"][0] + dx, e["p"][1], e["p"][2] + dz] for e in inst.decor[::4]
         for dx, dz in ((4.0, 0.0), (-4.0, 0.0), (0.0, 4.0), (0.0, -4.0))]
    stands = [p for p in stands if inst.body_fits(p[0], p[1] + 0.05, p[2]) and inst._floored(*p)]

    def clear(a: Sequence[float], b: Sequence[float]) -> float:
        d = math.dist(a, b)
        return 1.0 if d < 1e-3 else inst.ray_world(a, [(b[i] - a[i]) / d for i in range(3)], d) / d
    best = None
    if point is not None:
        goal = [point[0], point[1] + 2.5, point[2]]
        for p in stands:
            far = math.dist(p, point)
            if 9.0 < far < 60.0:
                free = clear([p[0], p[1] + 4.8, p[2]], goal)
                score = (100.0 if free > 0.97 else free * 40.0) - abs(far - 22.0)
                if best is None or score > best[0]:
                    best = (score, p, goal)
    if best is None or best[0] < 40.0:
        best = None
        for p in stands[:60]:
            eye = [p[0], p[1] + 4.8, p[2]]
            for k in range(12):
                goal = [eye[0] + math.sin(k * math.pi / 6) * 60.0, eye[1] - 5.0, eye[2] + math.cos(k * math.pi / 6) * 60.0]
                score = clear(eye, goal)
                if best is None or score > best[0]:
                    best = (score, p, goal)
    if best is not None:
        person.pos[:] = [float(v) for v in best[1]]
        person.extra["tp_grace"] = clock.t + 1.0
        inst.correct(person)
        face(tape, person, best[2])


def record(bench, seconds: float, bots: int, seed: int) -> Dict[str, Any]:
    """A round with the place's twist in it, as three people were told it."""
    import random
    import tools.areacheck as areacheck
    import tools.bottests as bottests
    import app.game.instance as engine
    from app.game.bots.runner import BotRunner
    from app.game.worlds import prop_panic as rules
    host = areacheck._host(bench, False)
    areacheck._aim_at(bench)
    clock = areacheck.Clock()
    originals = areacheck._patch(clock)
    badges: Counter = Counter()
    host.report_badge = lambda player, stat, amount=1, mode="add": badges.update({stat: amount})
    try:
        inst = host.cls(host, host.world, 7, host.map)
        rng = random.Random(seed)
        random.seed(seed)
        inst.bots = BotRunner(inst)
        inst.bots.bot_cfg = host.bot_cfg
        teams = inst.team_names()
        specs = [bottests._spec(500 + i, rng, teams[i % len(teams)]) for i in range(bots)]
        inst.bots.wake({"mode": inst.mode, "round": 1, "area": bench.area_id, "between": True}, specs)
        AVATAR.update(next(iter(inst.players.values())).avatar)
        doings: Dict[str, Dict[str, set]] = {"hiders": {}, "seekers": {}}
        said = inst.doing

        def doing(brain, text):
            side = "seekers" if brain.p.team == inst.seekers else "hiders"
            doings[side].setdefault(re.sub(r"\d+", "#", text), set()).add(brain.p.pid)
            said(brain, text)
        inst.doing = doing
        reveals: Counter = Counter()
        shown = inst._reveal

        def reveal(prop, why, *more, **kw):
            if prop.pid not in inst.reveals:
                reveals[why] += 1
            return shown(prop, why, *more, **kw)
        inst._reveal = reveal
        # the first tick starts the round; then the two take their seats
        for _ in range(3):
            clock.t += engine.TICK_DT
            inst.tick()
        hider, h_tape = seat(inst, clock, 1, "Hiding", inst.hiders)
        seeker, s_tape = seat(inst, clock, 2, "Seeking", inst.seekers)
        late = l_tape = None
        people = [(hider, h_tape), (seeker, s_tape)]
        # (they are there to watch: nobody can find the one, and guessing
        # wrong costs the other nothing)
        hurt = inst.apply_damage

        def apply_damage(victim, *more, **kw):
            if victim is not hider and victim is not seeker:
                return hurt(victim, *more, **kw)
        inst.apply_damage = apply_damage
        # ... nor do the bots see the one who hides, or they would all stand
        # round it shooting
        look = inst._bot_perceive

        def perceive(*args, **kw):
            hider.alive, was = False, hider.alive
            try:
                return look(*args, **kw)
            finally:
                hider.alive = was
        inst._bot_perceive = perceive
        hides = [list(p) for p in inst.hides] or [list(hider.pos)]
        searches = [list(p) for p, _name in inst.searches] or [list(seeker.pos)]
        rng.shuffle(hides)
        twist, moments = inst.twist, []
        # (the first twelve places' twists can be watched too)
        cycles = twist in rules.CYCLES
        phase, began, ends_at, shown_off, tried = "idle", 0.0, None, False, False
        inst.phase_until = min(inst.phase_until, clock.t + 26.0)
        live_at = None
        stop = clock.t + seconds
        n = 0
        while clock.t < stop and (ends_at is None or clock.t < ends_at):
            clock.t += engine.TICK_DT
            n += 1
            for person, _ in people:
                person.last_message = clock.t
            if inst.phase == "setup" and n == 40:
                dress(inst, hider, hides[0])
                face(h_tape, hider, min(searches, key=lambda p: math.dist(p, hider.pos)))
            inst.tick()
            if inst.phase == "active" and live_at is None:
                live_at = clock.t
                look_at(inst, seeker, s_tape, clock, hider.pos)
                if inst.tw.get("next", 0) and cycles:
                    inst.tw["next"] = min(inst.tw["next"], clock.t + 9.0)
            now_phase = inst.tw.get("phase", "idle")
            if now_phase != phase:
                phase = now_phase
                moments.append([round(clock.t, 3), phase])
                began = clock.t
                if phase == "warn":
                    # what the seeker looks at: whatever the twist has put on
                    # the map, else the nearest place with a name
                    data = inst.tw.get("data") or {}
                    point = next((v for v in data.values() if isinstance(v, list) and len(v) == 3 and
                                  all(isinstance(c, (int, float)) for c in v)), None)
                    look_at(inst, seeker, s_tape, clock, point or hider.pos)
                if phase == "idle" and moments[:-1]:
                    if sum(1 for m in moments if m[1] == "idle") >= 2:
                        ends_at = clock.t + 3.0
                    elif cycles:
                        inst.tw["next"] = min(inst.tw.get("next", 0), clock.t + 8.0)
            if phase == "on" and late is None and clock.t - began > 2.0:
                late, l_tape = seat(inst, clock, 3, "Late", "")
                people.append((late, l_tape))
            if late is None and not cycles and live_at and clock.t - live_at > 25.0:
                late, l_tape = seat(inst, clock, 3, "Late", "")
                people.append((late, l_tape))
            if inst.place is not None and not shown_off and live_at and inst.phase == "active" and \
                    inst.in_play(hider) and (
                        (phase == "on" and clock.t - began > 3.5) or
                        (not cycles and clock.t - live_at > 40.0)):
                # the stand-in is given away for every reason there is, so
                # that each one's words and mark are seen
                shown_off = True
                for k, why in enumerate(inst.place.LEADS or {"": ()}):
                    h_tape.note("reason", why=why)
                    inst._reveal(hider, inst.area_id + ("_" + why if why else ""), 1.5 + k)
            if inst.place is not None and inst.phase == "active" and live_at and \
                    clock.t - live_at > 3.0 and not tried:
                tried = True
                for person, tape in people[:2]:
                    for item in inst.place.tools(inst.role_of(person)) or []:
                        # (used once each, straight ahead: through the
                        # server's own door, as the page is told to as well)
                        slot = next((i for i, h in enumerate(person.extra.get("loadout") or [])
                                     if h and h["item_id"] == item["item_id"]), None)
                        if slot is None:
                            continue
                        held, person.slot = person.slot, slot
                        person.stowed, person.next_fire = False, 0.0
                        aim = [math.sin(person.yaw), 0.0, math.cos(person.yaw)]
                        inst.handle_fire(person, {"d": aim})
                        person.slot = held
                        tape.note("fire", slot=slot, d=aim)
            if inst.phase == "active" and n % 5 == 0:
                for person, tape in people[:2]:
                    if inst.in_play(person):
                        tape.note("server", speed=round(inst.move_scale(person), 4),
                                  gravity=round(inst.gravity_for(person), 4))
            if inst.phase == "intermission":
                ends_at = ends_at or clock.t + 2.0
        return {"inst": inst, "tapes": {"hider": (hider.pid, h_tape.log), "seeker": (seeker.pid, s_tape.log),
                                        "late": (late.pid if late else 0, l_tape.log if l_tape else [])},
                "moments": moments, "errors": dict(getattr(inst, "_stage_errors", {}) or {}),
                "doings": doings, "reveals": reveals, "badges": badges, "live_at": live_at,
                "count": inst.counts.get(twist, 0), "end": round(clock.t, 3)}
    finally:
        for module, now in originals:
            module.now = now


# =================================================================== the page
def page(world: Dict[str, Any], name: str) -> str:
    """The Game View as the site would serve it to ``name``."""
    from app.http import templating
    from app.models import users
    from app.views import base
    user = {"id": 1, "username": name, "is_admin": 0}
    ctx = {"world": world, "avatar": dict(AVATAR), "user": user, "csrf": "", "ui": "modern", "prefs": {},
           "controls": getattr(users, "DEFAULT_CONTROLS", {}) or {}, "instance": "", "plan": "", "pin": False,
           "to_json": base.to_json, "status": {}, "season": None, "family_kid": None, "theme": "",
           "page_title": "", "path": "/" + WORLD, "is_admin": False}
    return templating.render("game.html", **ctx)


def played(bench, took: Dict[str, Any], out: str, args) -> Optional[Dict[str, Any]]:
    os.makedirs(out, exist_ok=True)
    job = {"tapes": [], "moments": took["moments"], "live_at": took["live_at"], "end": took["end"],
           "place": bench.area_id, "shots": bool(args.shots), "html": page(bench.world, "Hiding"),
           "step": 1 / 15.0, "at": None}
    if args.at:
        numbers = [float(v) for v in args.at.split(",")]
        centre = bench.record().get("centre") or [0.0, 0.0, 0.0]
        job["at"] = [[numbers[0] + centre[0], numbers[1], numbers[2] + centre[2]],
                     [numbers[3] + centre[0], numbers[4], numbers[5] + centre[2]],
                     numbers[6] if len(numbers) > 6 else 70.0]
    for who, (pid, log) in took["tapes"].items():
        if pid and log:
            job["tapes"].append({"who": who, "id": pid, "log": log})
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        json.dump(job, fh)
        path = fh.name
    try:
        # (twice, if it must: a browser on a busy machine is not always up
        # in time, and that says nothing about the place)
        for attempt in range(2):
            run = subprocess.run(["node", os.path.join(ROOT, "tools", "propcheck.js"), "--job", path,
                                  "--out", out], capture_output=True, text=True, timeout=900)
            lines = [ln for ln in run.stdout.strip().splitlines() if ln.startswith("{")]
            if not run.returncode and lines:
                return json.loads(lines[-1])
    finally:
        os.unlink(path)
    print(run.stdout[-2000:])
    print(run.stderr[-3000:])
    return None


# ==================================================================== verdicts
def verdict(bench, took: Dict[str, Any], seen: Optional[Dict[str, Any]]) -> None:
    inst, place = took["inst"], took["inst"].place
    check("server: the round is on this map", inst.area_id == bench.area_id, inst.area_id)
    check("server: no hook throws", not took["errors"], took["errors"])
    if place is None:
        note("the place has no rules of its own (app/game/worlds/areas/prop_panic/%s.py): the twist is %r"
             % (bench.area_id, inst.twist))
    else:
        check("server: its twist happens", took["count"] > 0, "%d times" % took["count"])
        check("server: somebody arriving is told about it", len(place.TEXT[0]) > 30 and len(place.TEXT[1]) > 10,
              "TEXT")
    note("moments: %s" % ("  ".join("%s %.0fs" % (what, t - (took["live_at"] or t)) for t, what in took["moments"])
                          or "no cycle"))
    note("given away: %s" % (", ".join("%s x%d" % kv for kv in took["reveals"].most_common()) or "nobody"))
    found = took["badges"].get("pp_tricks", 0)
    note("finds the twist got the credit for: %d of %d" % (found, inst.counts.get("found", 0)))
    ordinary = _ordinary()
    for side in ("hiders", "seekers"):
        own = sorted(((len(who), text) for text, who in took["doings"][side].items()
                      if not any(text.startswith(o) for o in ordinary)), reverse=True)
        note("%s' bots, about the place: %s" % (side, "; ".join("%s (%d)" % (t, k) for k, t in own[:8]) or
                                               "nothing of their own"))
    if not check("client: the Game View played it back", seen is not None):
        return
    for who, r in seen["people"].items():
        check("client: nothing throws for %s" % {"hider": "somebody hiding", "seeker": "somebody seeking",
                                                 "late": "somebody who comes in the middle"}[who],
              not r["errors"], r["errors"][:3])
    check("client: every sound it plays is one somebody registered", not seen["silent"], seen["silent"][:8])
    for who in ("hider", "seeker"):
        r = seen["people"].get(who) or {}
        for what in ("speed", "gravity"):
            odd = r.get("odd_" + what) or []
            check("client: the server and the %s's client agree about %s" % (who, what), len(odd) <= 2,
                  "at %s" % ", ".join("%.1fs: %s there, %s here" % tuple(o) for o in odd[:3]) if odd else "")
    parts = max((r["twist_parts"] for r in seen["people"].values()), default=0)
    ms = max((r["twist_ms"] for r in seen["people"].values()), default=0.0)
    check("client: what the twist draws is light enough", parts <= 4000, "%d parts in a frame at most, %.1f ms"
          % (parts, ms))
    if place is not None:
        if not check("client: the twist has its half in the place's script", seen["has_spec"],
                     "PropPanic.twist(%r, ...)" % bench.area_id):
            return
        joined = seen["people"].get("late")
        if joined is not None and place.CYCLE:
            check("client: somebody who comes in the middle of it is told by the HUD", bool(joined["hud"]),
                  "" if joined["hud"] else "their first state said it was on")
        sent = set(seen["heard"])
        unheard = sorted(sent - set(seen["built_in"]) - set(seen["messages"]))
        if unheard:
            note("told to clients, with nothing under ``messages`` for it (a rig may be listening for "
                 "pp_<name>): %s" % ", ".join(unheard))
        spare = sorted(set(seen["messages"]) - sent)
        if spare:
            note("messages this round never sent: %s" % ", ".join(spare))
    for who in ("hider", "seeker", "late"):
        r = seen["people"].get(who)
        if not r:
            continue
        for what, title in (("hud", "HUD"), ("banners", "banner"), ("toasts", "toast"), ("prompts", "prompt")):
            for line in r[what][:9]:
                note("%-6s %-6s %s" % (who, title, line))
    note("sounds: %s" % ", ".join(seen["sounds"][:24]))


def _ordinary() -> List[str]:
    """What the bots are doing at any place (so that the rest is this one's)."""
    text = open(os.path.join(ROOT, "app/game/worlds/prop_panic.py")).read()
    out = set()
    for match in re.finditer(r'self\.doing\(\s*brain,\s*"([^"%]+)', text):
        out.add(match.group(1).strip())
    return sorted((o for o in out if len(o) > 5), key=len, reverse=True) + \
        ["following", "hiding", "looking", "searching", "a "]


# =================================================================== the grid
def reach(bench) -> None:
    """Can the bots walk to every mark, wherever their grid falls?

    They find their way on points four units apart (app/game/bots/nav.py), and
    where those points fall on a place depends on every other place in the
    world: a door that has a point in it today may have none when the next
    place opens.  So the place is tried with the grid moved a unit at a time
    both ways, from where each side comes in."""
    from collections import deque
    from app.game.bots import nav
    from app.game.instance import GameInstance
    data = bench.build(False)
    area = next(a for a in data["markers"]["areas"] if a["id"] == bench.area_id)
    boxes = nav.walkable_colliders(data, GameInstance._build_colliders(data))
    spacing = nav.spacing_for(data)
    marks = [(kind, m["p"], m.get("name") or "") for kind in ("search", "hide")
             for m in (area["points"].get(kind) or [])]
    lost: Counter = Counter()
    shut: Counter = Counter()
    tries = 0
    for px in range(int(spacing)):
        for pz in range(int(spacing)):
            grid = nav.NavGrid(WORLD, data, boxes, spacing=spacing)
            grid.x0, grid.z0 = grid.x0 - px, grid.z0 - pz
            grid.nx, grid.nz = grid.nx + 1, grid.nz + 1
            grid.build()
            grid.ready = True
            tries += 1
            for side in ("props", "hunters"):
                start = next((n for n in (grid.nearest(s["p"], reach=3) for s in area["spawns"].get(side) or [])
                              if n >= 0), -1)
                seen, queue = {start}, deque([start])
                while queue and start >= 0:
                    for node, _cost in grid.neighbours(queue.popleft()):
                        if node not in seen:
                            seen.add(node)
                            queue.append(node)
                missed = [i for i, (_k, p, _n) in enumerate(marks) if grid.nearest(p) not in seen]
                if len(missed) > len(marks) / 2:
                    shut[side] += 1            # it is where they come in that is cut off
                else:
                    lost.update(missed)
    centre = area["centre"]
    told = ["%s (%.0f, %.0f, %.0f)%s in %d of %d" % (
        marks[i][0], marks[i][1][0] - centre[0], marks[i][1][1], marks[i][1][2] - centre[2],
        " " + marks[i][2] if marks[i][2] else "", n, tries * 2) for i, n in lost.most_common(6)]
    check("server: neither side's bots are ever shut in where they come in", not shut,
          ", ".join("the %s, in %d of %d" % (side, n, tries) for side, n in shut.items()))
    check("server: bots can walk to every mark, wherever their grid falls", not lost,
          "%d of %d cannot always be reached: %s" % (len(lost), len(marks), "; ".join(told)) if lost else "")


# ================================================================ disguises
def sheet(bench, out: str) -> None:
    """Every disguise of the place's own, three quarters on and from the
    side, inside the box a shot at it hits."""
    from app.game.maps.events.prop_panic import catalogue
    own = list(catalogue.OWN.get(bench.area_id, ()))
    if not own:
        print("  %s draws no disguises of its own" % bench.area_id)
        return
    for key in own:
        wrong = catalogue.faults(key)
        kind = catalogue.KINDS[key]
        print("  %-30s %-26s %4.1f x %4.1f x %4.1f  hp %-3d  x%.2f  %s" % (
            (key, kind["name"]) + tuple(kind["size"]) + (kind["hp"], kind["speed"], "; ".join(wrong) or "ok")))
    os.makedirs(out, exist_ok=True)
    job = {"sheet": [dict(catalogue.payload([k])[k], key=k) for k in own]}
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        json.dump(job, fh)
        path = fh.name
    try:
        run = subprocess.run(["node", os.path.join(ROOT, "tools", "propcheck.js"), "--job", path, "--out", out,
                              "--world-script", bench.entry.get("script", "")],
                             capture_output=True, text=True, timeout=300)
    finally:
        os.unlink(path)
    print(run.stdout.strip() or run.stderr[-1500:])


def main(argv: List[str]) -> int:
    global QUIET
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("place")
    parser.add_argument("--shots", action="store_true", help="pictures of the twist, from both sides")
    parser.add_argument("--at", default="", help="look from here instead (the map's own x,y,z,tx,ty,tz[,fov])")
    parser.add_argument("--kinds", action="store_true", help="only draw the place's own disguises")
    parser.add_argument("--seconds", type=float, default=170.0)
    parser.add_argument("--bots", type=int, default=12)
    parser.add_argument("--seed", type=int, default=5)
    parser.add_argument("--out", default="")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv[1:])
    QUIET = args.quiet
    sys.argv = [sys.argv[0]]
    import tools.bottests as bottests
    import tools.areacheck as areacheck
    bottests.isolate()
    bench = areacheck.Bench(WORLD, args.place)
    out = args.out or os.path.join(tempfile.gettempdir(), "propcheck", args.place)
    print("=" * 74)
    print("Prop Panic -- %s, as its players see it" % bench.entry["name"])
    if args.kinds:
        bench.build(False)
        sheet(bench, out)
        return 0
    reach(bench)
    took = record(bench, args.seconds, args.bots, args.seed)
    seen = played(bench, took, out, args)
    verdict(bench, took, seen)
    if args.shots and seen:
        for name in seen["files"]:
            print("  %s" % os.path.join(out, name))
    print("\n%s" % ("all well" if not FAILED else "%d failed: %s" % (len(FAILED), "; ".join(FAILED))))
    return 1 if FAILED else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
