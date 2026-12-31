#!/usr/bin/env python3
"""One map on the bench: every check a map has to pass, on its own, in seconds.

    python3 tools/areacheck.py blackout_relay stepwells
    python3 tools/areacheck.py sky_sprint airships --only geometry,client
    python3 tools/areacheck.py plunder_bay slip --shots                 # pictures too
    python3 tools/areacheck.py plunder_bay slip --only shots --cam "x,y,z,tx,ty,tz[,fov]"
    python3 tools/areacheck.py whodunit opera --only play --seconds 400

The world's own suites (relaytests, lltests, eventtests, mapcheck) build and
check a whole rotation, which is what matters before a change ships and far
too slow to build a map by.  This makes the game believe the world has only
the one map -- built by the world's own package, away from the origin, the
way it will really stand -- and puts that through:

``card``      its registry entry: a name nobody else has, a blurb, a script;
``geometry``  tools/mapcheck.py's whole audit, plus what it does not look at:
              low ceilings anywhere a player can get to, rig points that were
              never moved to where the map stands, solids turned so that they
              do not collide, and the size of the thing; and it measures how
              much of the ground is bare and level;
``client``    the world's scripts and the map's own in a real browser: they
              load without an error, every rig the map names is drawn for ten
              seconds from several places without one dying, the arrival
              scene plays from end to end, the picture draws, and the atlas
              cells it all takes are counted;
``walk``      a person (the client's own physics, tools/walkcheck.js) walks
              away from every spawn, and the server accepts every step;
``play``      bots play whole rounds on it on a simulated clock: nobody is
              ever inside the geometry, falls out of the world or stands
              still, the objective is played, the world's own self-test is
              happy, and it says how much of the map they saw.

``--shots`` writes pictures: the map's spectator cameras, two overviews and a
tour at eye height from places all over it, the arrival scene and the world
page picture, each kind on one contact sheet when Pillow is installed.

A newer map (app/models/world_areas/) needs only its card, its module and its
script to be checked: it does not have to be in the rotation yet.
"""
from __future__ import annotations

import argparse
import importlib
import json
import math
import os
import random
import re
import subprocess
import sys
import tempfile
import time
from typing import Any, Dict, List, Optional, Sequence, Tuple

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

PASSED: List[str] = []
FAILED: List[str] = []

RELAY, SURVIVAL = "blackout_relay", "last_light"
#: a second, quick-to-build map, so that a round's end has somewhere to go
COMPANION = {RELAY: "steamworks", SURVIVAL: "camp", "rail_rivals": "redrock",
             "prop_panic": "megamart", "whodunit": "express", "sky_sprint": "jade",
             "plunder_bay": "reef", "calamity_coast": "oldtown"}
SECONDS = {RELAY: 260.0, SURVIVAL: 240.0, "rail_rivals": 420.0, "prop_panic": 540.0,
           "whodunit": 480.0, "sky_sprint": 420.0, "plunder_bay": 380.0, "calamity_coast": 520.0}

MAX_PARTS = 14000
MAX_CELLS = 110            # atlas cells: 255 in all, and 24 players' faces and shirts want theirs
LOW_CEILING = 8.0          # a player is 5.4 tall and jumps nine
LOW_PATCH = 60.0           # square units of it before it is a problem rather than a nook


def check(name: str, ok: bool, detail: Any = "") -> bool:
    (PASSED if ok else FAILED).append(name)
    said = "" if detail is None or detail == "" or detail == [] or detail == {} or detail == () else \
        "  (%s)" % (detail,)
    print("  %s  %s%s" % ("PASS" if ok else "FAIL", name, said))
    return ok


def note(text: str) -> None:
    print("        %s" % text)


# ============================================================ the one map
class Bench:
    """The world with only this map in it (and, for the play test, one more)."""

    def __init__(self, world_id: str, area_id: str):
        from app.models import world_areas, worlds
        self.world_id, self.area_id = world_id, area_id
        self.world = worlds.get_any(world_id)
        if self.world is None:
            raise SystemExit("no such world: %s" % world_id)
        self.entry = next((a for a in self.world.get("areas") or [] if a["id"] == area_id), None)
        self.card = None
        try:
            self.card = world_areas.card(world_id, area_id)
        except ModuleNotFoundError as exc:
            if self.entry is None:
                raise SystemExit("%s has no map %r (no registry entry and no card: %s)"
                                 % (world_id, area_id, exc))
        self.registered = self.entry is not None
        if self.entry is None:
            entry = world_areas.entry(world_id, self.card)
            prefix = self.world.get("prefix") or {"last_light": "ll"}.get(world_id, world_id)
            entry.setdefault("thumb", "%s_%s" % (prefix, area_id))
            self.entry = entry
            self.world["areas"] = list(self.world.get("areas") or []) + [entry]
        if self.entry.get("script") and self.entry["script"] not in (self.world.get("game_scripts") or []):
            self.world["game_scripts"] = list(self.world.get("game_scripts") or []) + [self.entry["script"]]
        self._data: Dict[bool, Dict[str, Any]] = {}

    # ------------------------------------------------------- the packages
    def _narrow(self, wanted: Sequence[str]) -> Any:
        """Leave only ``wanted`` in the world's rotation, for this process."""
        from app.models import world_areas
        old = [a for a in wanted if a != self.area_id or self.card is None]
        world_areas._cards[self.world_id] = [self.card] if self.card is not None else []
        if self.world_id == RELAY:
            from app.game.maps import relay as package
            from app.game.maps.relay import areas
            areas.ORDER[:] = [e for e in _pristine(areas, "ORDER") if e[0] in old]
        elif self.world_id == SURVIVAL:
            from app.game.maps import lastlight as package
            from app.game.maps.lastlight import places
            places.ORDER[:] = [e for e in _pristine(places, "ORDER") if e[0] in old]
            package.AREAS[:] = [e for e in _pristine(package, "AREAS") if e[0] in old]
            package._LOADED[:] = []
        else:
            from app.game.maps.events import kit
            package = importlib.import_module("app.game.maps.events.%s" % self.world_id)
            package.AREAS[:] = [e for e in _pristine(package, "AREAS") if e[0] in old]
            # stand it where neither coordinate is nought, so a point somebody
            # forgot to place shows
            kit.OFFSETS[0] = (-2600.0, 2600.0)
        return package

    def build(self, companion: bool = False) -> Dict[str, Any]:
        if companion in self._data:
            return self._data[companion]
        wanted = [self.area_id]
        other = COMPANION.get(self.world_id)
        if companion and other and other != self.area_id:
            wanted.append(other)
        package = self._narrow(wanted)
        self.package = package
        data = package.build()
        areas = data["markers"]["areas"]
        if not any(a["id"] == self.area_id for a in areas):
            raise SystemExit("%s: the map package did not build %r (it built %s)"
                             % (self.world_id, self.area_id, [a["id"] for a in areas]))
        self._data[companion] = data
        return data

    def record(self) -> Dict[str, Any]:
        return next(a for a in self.build()["markers"]["areas"] if a["id"] == self.area_id)

    def alone(self) -> Dict[str, Any]:
        """The map data with nothing in it but this map's own parts."""
        data = self.build()
        record = dict(self.record())
        lo, hi = record["parts"]
        record["parts"] = [0, hi - lo]
        markers = {k: v for k, v in data["markers"].items()
                   if k in ("mode", "arena", "nav_spacing")}
        markers.update(areas=[record], nav_regions=[record["rect"]])
        return {"name": record["name"], "parts": data["parts"][lo:hi], "spawns": {},
                "markers": markers, "sky": record["sky"], "ambient": record["ambient"],
                "fog": record["fog"], "ground": record["ground"],
                "kill_y": record.get("kill_y", data["kill_y"])}

    def payload(self) -> Dict[str, Any]:
        data = self.build()
        if self.world_id in (RELAY, SURVIVAL):
            return self.package.area_payload(data, self.area_id)
        from app.game.maps.events import kit
        return kit.area_payload(data, self.area_id)

    def scripts(self) -> List[str]:
        """What the Game View would load for a round on this map: the world's
        own scripts and this map's, none of the other maps'."""
        others = {a.get("script") for a in self.world.get("areas") or []} - {self.entry.get("script")}
        return [u for u in self.world.get("game_scripts") or [] if u not in others]

    def scene_id(self) -> str:
        if self.world_id == SURVIVAL:
            return self.area_id
        if self.world_id == RELAY:
            return "br_" + self.area_id
        return self.entry["thumb"]

    def thumb_id(self) -> str:
        return self.entry.get("thumb") or "ll_" + self.area_id


_PRISTINE: Dict[Tuple[str, str], List[Any]] = {}


def _pristine(module, name: str) -> List[Any]:
    """The list as the module wrote it, whatever this process has since cut
    it down to."""
    key = (module.__name__, name)
    if key not in _PRISTINE:
        _PRISTINE[key] = list(getattr(module, name))
    return _PRISTINE[key]


# ================================================================== card
def test_card(bench: Bench) -> None:
    from app.models import worlds
    entry = bench.entry
    check("card: it has a name and a blurb", bool(entry.get("name")) and bool(entry.get("blurb")))
    blurb = str(entry.get("blurb") or "")
    check("card: the blurb is a paragraph, not a line or an essay", 120 <= len(blurb) <= 620, len(blurb))
    same = [(w["id"], a["id"]) for w in worlds.WORLDS for a in w.get("areas") or []
            if a is not entry and (a["id"], w["id"]) != (entry["id"], bench.world_id)
            and a.get("name", "").strip().lower() == entry["name"].strip().lower()]
    check("card: no other map has its name", not same, same or "")
    if entry.get("script"):
        path = os.path.join(ROOT, entry["script"].lstrip("/"))
        ok = check("card: its script is there", os.path.exists(path), entry["script"])
        if ok:
            run = subprocess.run(["node", "--check", path], capture_output=True, text=True)
            check("card: and parses", run.returncode == 0, run.stderr.strip()[-300:])
    if not bench.registered:
        note("not in the rotation yet (app/models/world_areas/%s/__init__.py)" % bench.world_id)


# ============================================================== geometry
def test_geometry(bench: Bench, routes: bool = True) -> None:
    from tools import mapcheck
    data = bench.alone()

    class Module:
        MIRROR_AXIS = getattr(bench.package, "MIRROR_AXIS", None)

        @staticmethod
        def build():
            return data
    held, sys.argv = sys.argv, [sys.argv[0]] + ([] if routes else ["--fast"])
    try:
        problems = mapcheck.audit("%s/%s" % (bench.world_id, bench.area_id), Module)
    finally:
        sys.argv = held
    check("geometry: the audit is clean", problems == 0, problems)
    parts = data["parts"]
    check("geometry: a client can draw it", len(parts) <= MAX_PARTS, "%d parts of %d" % (len(parts), MAX_PARTS))
    stuck = [p for p in parts if p.get("col") and "r" in p and _tilted(p["r"])]
    check("geometry: nothing solid is turned so that it does not collide", not stuck,
          "%d, the first %s" % (len(stuck), mapcheck._describe(stuck[0])) if stuck else "")
    _rig_points(bench, data)
    _ceilings(bench, data)


def _tilted(r: Sequence[float]) -> bool:
    quarter = r[1] / (math.pi / 2.0)
    return abs(r[0]) > 1e-3 or abs(r[2]) > 1e-3 or abs(quarter - round(quarter)) > 1e-3


def _rig_points(bench: Bench, data: Dict[str, Any]) -> None:
    """Every rig has to stand where the map does.  Points among its
    parameters are only moved there under certain names, so any that look
    like a place near the map's own centre were left behind."""
    record = bench.record()
    x0, x1, z0, z1 = record["rect"]
    cx, _, cz = record["centre"]
    reach = 1500.0
    rigs = (record.get("extra") or {}).get("rigs") or []
    lost, doubtful = [], []
    for rig in rigs:
        p = rig["p"]
        if abs(p[0] - cx) > reach or abs(p[2] - cz) > reach:
            lost.append("%s at %s" % (rig["kind"], p))
        for key, value in rig.items():
            if key in ("p", "kind"):
                continue
            for point in _points_in(value):
                near_home = abs(point[0]) <= (x1 - x0) and abs(point[-1]) <= (z1 - z0)
                placed = abs(point[0] - cx) <= reach and abs(point[-1] - cz) <= reach
                if near_home and not placed and max(abs(point[0]), abs(point[-1])) > 12.0:
                    doubtful.append("%s.%s = %s" % (rig["kind"], key, point))
                    break
    check("geometry: every rig stands on the map", not lost, lost[:3])
    if doubtful:
        note("%d rig parameter(s) hold points in the map's own coordinates -- fine when the "
             "script adds the rig's p to them, lost otherwise: %s" % (len(doubtful), doubtful[:4]))
    note("%d rigs of %d kinds" % (len(rigs), len({r["kind"] for r in rigs})))


def _points_in(value: Any, depth: int = 0):
    if isinstance(value, (list, tuple)):
        if len(value) == 3 and all(isinstance(v, (int, float)) for v in value):
            yield list(value)
        elif depth < 3:
            for item in value:
                for found in _points_in(item, depth + 1):
                    yield found


def _start_points(record: Dict[str, Any]) -> List[List[float]]:
    points = [s["p"] for s in record.get("safe") or []]
    for team, spawns in sorted((record.get("spawns") or {}).items()):
        points += [s["p"] for s in spawns]
    points += [e["p"] for e in record.get("probes") or []]
    return points


def _standing(bench: Bench, data: Dict[str, Any], spacing: float = 3.0):
    """Everywhere on the map a player can get to and stand: [(x, y, z)], and
    the solids it was worked out from."""
    from tools import mapcheck
    record = data["markers"]["areas"][0]
    parts = list(data["parts"])
    for d in (record.get("dynamic") or {}).values():
        if d.get("on"):
            parts += d.get("parts") or []
    solid = mapcheck.Solid(parts)
    rect = tuple(record["rect"])
    nodes = mapcheck.walkable_graph(solid, rect, data["kill_y"], spacing)
    seen = set()
    for point in _start_points(record):
        start = mapcheck.nearest_node(nodes, rect, spacing, point)
        if start is not None and start not in seen:
            seen |= mapcheck.reachable_from(nodes, start)
    out = [(rect[0] + ix * spacing, nodes[(ix, iz)][level], rect[2] + iz * spacing)
           for ix, iz, level in seen]
    return out, solid, spacing


def _ceilings(bench: Bench, data: Dict[str, Any]) -> None:
    """Headroom, and how level and bare the ground is."""
    from tools import mapcheck
    record = data["markers"]["areas"][0]
    course = bool((record.get("points") or {}).get("route"))
    places, solid, spacing = _standing(bench, data)
    if not places:
        check("geometry: somewhere to stand", False)
        return
    hw, hd = mapcheck.PLAYER_SIZE[0] / 2.0, mapcheck.PLAYER_SIZE[2] / 2.0
    low: Dict[Tuple[int, int], Tuple[float, Tuple[float, float, float]]] = {}
    under = 0
    clear_under: List[float] = []
    for x, y, z in places:
        clear = 1e9
        for lo, hi in solid.near(x, z):
            if hi[0] > x - hw and lo[0] < x + hw and hi[2] > z - hd and lo[2] < z + hd \
                    and lo[1] >= y + 1.0:
                clear = min(clear, lo[1] - y)
        if clear < 60.0:
            under += 1
            clear_under.append(clear)
        if clear < LOW_CEILING:
            low[(int(round(x / spacing)), int(round(z / spacing)))] = (clear, (x, y, z))
    patches = _patches(low, spacing)
    cx, _, cz = record["centre"]
    bad = ["%.0f sq units %.1f high round (%.0f, %.1f, %.0f)" % (
        area, h, at[0] - cx, at[1], at[2] - cz) for area, h, at in patches if area >= LOW_PATCH]
    check("geometry: no low ceilings anywhere a player can get to (under %.0f)" % LOW_CEILING, not bad,
          "%d patches: %s" % (len(bad), "; ".join(bad[:5])) if bad else "")
    clear_under.sort()
    note("%d%% of where you can stand is under something, the middle ceiling %.0f high" % (
        round(100.0 * under / len(places)), clear_under[len(clear_under) // 2] if clear_under else 0))
    if course:
        return
    # bare and level: nothing taller than a step, and no change of height,
    # within a dozen units.  Every floor counts, not just the top one.
    columns: Dict[Tuple[int, int], List[float]] = {}
    for x, y, z in places:
        columns.setdefault((int(round(x / spacing)), int(round(z / spacing))), []).append(y)
    reach = 12.0
    span = int(reach // spacing)
    ring = [(dx, dz) for dx in range(-span, span + 1, 2) for dz in range(-span, span + 1, 2)]
    bare: Dict[Tuple[int, int], Tuple[float, Tuple[float, float, float]]] = {}
    count = 0
    for x, y, z in places:
        ix, iz = int(round(x / spacing)), int(round(z / spacing))
        if any(not any(abs(h - y) <= 0.3 for h in columns.get((ix + dx, iz + dz), ()))
               for dx, dz in ring):
            continue
        if any(hi[0] > x - reach and lo[0] < x + reach and hi[2] > z - reach and lo[2] < z + reach
               and hi[1] > y + 1.0 and lo[1] < y + 6.0 for lo, hi in solid.near(x, z)):
            continue
        bare[(ix, iz)] = (0.0, (x, y, z))
        count += 1
    level = _patches(bare, spacing)
    share = 100.0 * count / len(places)
    heights: Dict[float, int] = {}
    for _x, y, _z in places:
        heights[round(y, 1)] = heights.get(round(y, 1), 0) + 1
    common = max(heights.values()) * 100.0 / len(places)
    biggest = ["%.0f sq units round (%.0f, %.0f)" % (area, at[0] - cx, at[2] - cz)
               for area, _h, at in level[:3]]
    lo_y, hi_y = min(p[1] for p in places), max(p[1] for p in places)
    note("level and bare: %.0f%% of the ground (biggest: %s); %.0f%% of it at one height; "
         "walkable from %.0f to %.0f, %d levels" % (share, ", ".join(biggest) or "none", common,
                                                  lo_y, hi_y, len(heights)))
    if bench.card is not None:
        check("geometry: not flat (under 14% level and bare, no more than 60% at one height)",
              share <= 14.0 and common <= 60.0, "%.0f%% bare, %.0f%% at one height" % (share, common))


def _patches(cells: Dict[Tuple[int, int], Tuple[float, Any]], spacing: float
             ) -> List[Tuple[float, float, Any]]:
    """Cells that touch, joined up: (area, the lowest value in it, where)."""
    left = set(cells)
    out = []
    while left:
        start = left.pop()
        stack, group = [start], [start]
        while stack:
            ix, iz = stack.pop()
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    k = (ix + dx, iz + dz)
                    if k in left:
                        left.discard(k)
                        stack.append(k)
                        group.append(k)
        worst = min(group, key=lambda k: cells[k][0])
        middle = sorted(group)[len(group) // 2]
        out.append((len(group) * spacing * spacing, cells[worst][0], cells[middle][1]))
    return sorted(out, key=lambda e: (-e[0], e[1]))


# ================================================================ client
def browser(bench: Bench, job: Dict[str, Any], out: str) -> Optional[Dict[str, Any]]:
    """Run tools/areacheck.js on this map; what it found, or None."""
    job = dict(job, map=bench.payload(), scripts=[u.lstrip("/") for u in bench.scripts()],
               thumb_script=str(bench.world.get("thumb_script") or "").lstrip("/"),
               own=str(bench.entry.get("script") or "").lstrip("/"),
               scene=bench.scene_id(), thumb=bench.thumb_id(), world=bench.world_id,
               info={"name": bench.entry["name"], "round": 3, "logo": bench.world["name"].upper(),
                     "line": "ONE ROUND, THEN THE SERVER MOVES ON", "kicker": "NOW ENTERING",
                     "attempt": 1, "tries": 3})
    handle, path = tempfile.mkstemp(suffix=".json")
    with os.fdopen(handle, "w") as fh:
        json.dump(job, fh)
    try:
        run = subprocess.run(["node", os.path.join(ROOT, "tools", "areacheck.js"), "--job", path,
                              "--out", out], capture_output=True, text=True, timeout=400)
    finally:
        os.unlink(path)
    text = run.stdout.strip().splitlines()
    try:
        return json.loads(text[-1])
    except (IndexError, ValueError):
        print(run.stdout[-1500:])
        print(run.stderr[-3000:])
        return None


def _looks(bench: Bench) -> List[List[List[float]]]:
    """A few places to stand and look from (the rigs are drawn from there)."""
    payload = bench.payload()
    views = [[c["p"], c["t"], 60] for c in payload["markers"].get("cameras") or []][:4]
    x0, x1, z0, z1 = payload["markers"]["area_rect"]
    cx, _, cz = payload["markers"].get("centre") or [(x0 + x1) / 2.0, 0.0, (z0 + z1) / 2.0]
    views.append([[cx + (x1 - x0) * 0.2, 30.0, cz + (z1 - z0) * 0.2], [cx, 4.0, cz], 70])
    return views


def test_client(bench: Bench, out: str) -> None:
    kinds = sorted({r["kind"] for r in (bench.record().get("extra") or {}).get("rigs") or []})
    found = browser(bench, {"mode": "check", "looks": _looks(bench), "kinds": kinds}, out)
    if not check("client: the scripts ran in a browser", found is not None):
        return
    check("client: nothing throws while they load", not found["load_errors"], found["load_errors"][:3])
    check("client: every rig the map names is drawn by its scripts", not found["missing_kinds"],
          found["missing_kinds"][:8])
    check("client: ten seconds of rigs, from all over, and none dies", not found["dead"] and
          not found["rig_errors"], (found["dead"][:5], found["rig_errors"][:3])
          if found["dead"] or found["rig_errors"] else "")
    check("client: the arrival scene is there and plays through",
          found["scene"] and not found["scene_errors"], found["scene_errors"][:3])
    check("client: the world page's picture is there and draws",
          found["thumb"] and not found["thumb_errors"], found["thumb_errors"][:3])
    check("client: the signs and patterns fit the atlas", found["cells"] <= MAX_CELLS,
          "%d cells of %d" % (found["cells"], MAX_CELLS))
    check("client: every pattern the map names is painted", not found["unpainted"], found["unpainted"][:8])
    check("client: the rigs are light enough", found["rig_parts_max"] <= 9000,
          "%d parts in a frame at most, %.1f ms of script" % (found["rig_parts_max"], found["rig_ms"]))
    note("arrival scene: %.1f ms a frame; %d cues%s" % (
        found["scene_ms"], found["scene_cues"], "" if found["scene_cues"] else " (a silent arrival)"))
    own = bench.entry.get("script")
    if own:
        text = open(os.path.join(ROOT, own.lstrip("/"))).read()
        mine = set(re.findall(r"""Rigs\.register\(\s*['"]([a-z0-9_]+)['"]""", text))
        stray = sorted(k for k in mine if not k.startswith(bench.area_id))
        check("client: the rigs its script brings are named for the map", not stray, stray[:6])


# ================================================================== walk
def _patch(clock) -> List[Tuple[Any, Any]]:
    """Every module that keeps time, on the simulated clock."""
    names = ["app.game.instance", "app.game.bots.brain", "app.game.bots.runner",
             "app.game.bots.survival", "app.game.gear", "app.game.worlds.capture_the_flag",
             "app.game.worlds.blackout_relay", "app.game.worlds.last_light",
             "app.game.worlds.infected"]
    originals = []
    for name in names:
        module = importlib.import_module(name)
        if hasattr(module, "now"):
            originals.append((module, module.now))
            module.now = clock
    return originals


class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


_HOSTS: Dict[Any, Any] = {}


def _host(bench: Bench, companion: bool) -> Any:
    """tools/bottests.py's stand-in host, on this world cut down to the bench's."""
    import tools.bottests as bottests
    key = (bench.world_id, bench.area_id, companion)
    if key not in _HOSTS:
        data = bench.build(companion)
        from app.game.host import load_world_class
        cls = load_world_class(bench.world_id)
        real = cls.build_map
        cls.build_map = staticmethod(lambda: data)
        try:
            _HOSTS[key] = bottests.FakeHost(bench.world_id)
        finally:
            cls.build_map = real
    return _HOSTS[key]


def _aim_at(bench: Bench) -> None:
    for name in ("BLOCKHAVEN_FIRST_AREA", "BLOCKHAVEN_RELAY_MAP", "BLOCKHAVEN_LL_AREA"):
        os.environ[name] = bench.area_id


def test_walk(bench: Bench) -> None:
    host = _host(bench, False)
    _aim_at(bench)
    clock = Clock()
    originals = _patch(clock)
    try:
        inst = host.cls(host, host.world, 11, host.map)
        record = bench.record()
        spawns: List[Dict[str, Any]] = []
        for k, s in enumerate(record.get("safe") or []):
            spawns.append({"p": list(s["p"]), "yaw": float(s.get("yaw", 0.0)), "label": "pad %d" % k})
        for team, points in sorted((record.get("spawns") or {}).items()):
            for k, s in enumerate(points):
                spawns.append({"p": list(s["p"]), "yaw": float(s.get("yaw", 0.0)), "team": team,
                               "label": "%s spawn %d%s" % (team, k, " (stage %d)" % s["stage"]
                                                           if s.get("stage") else "")})
        for team in ("red", "blue"):
            for k, s in enumerate((record.get("markers") or {}).get("outpost_%s" % team) or []):
                spawns.append({"p": list(s["p"]), "yaw": float(s.get("yaw", 0.0)), "team": team,
                               "label": "%s outpost %d" % (team, k)})
        payload = inst.map_payload()
        parts = list(payload["parts"])
        for d in ((payload.get("markers") or {}).get("dynamic") or {}).values():
            if d.get("on") and d.get("group") != "gate":
                parts += d.get("parts") or []
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump({"parts": parts, "kill_y": payload.get("kill_y", -60), "seconds": 4.0,
                       "spawns": spawns}, fh)
            name = fh.name
        try:
            run = subprocess.run(["node", os.path.join(ROOT, "tools", "walkcheck.js"), name],
                                 capture_output=True, text=True, timeout=300)
        finally:
            os.unlink(name)
        if not check("walk: the client's physics ran", run.returncode == 0, run.stderr.strip()[-300:]):
            return
        walks = json.loads(run.stdout)
        bad = [w["label"] for w in walks if w["embedded"]] + \
              [s["label"] for s in spawns if not inst.body_fits(*s["p"])]
        check("walk: nobody is put down inside anything", not bad, bad[:6])
        bad = [w["label"] for w in walks if not w["grounded"]]
        check("walk: every spawn stands on a floor", not bad, bad[:6])
        bad = ["%s %.1f" % (w["label"], w["reach"]) for w in walks if w["reach"] < 8.0]
        check("walk: a person can walk away from every spawn", not bad, bad[:6])
        if not record.get("void"):
            bad = ["%s %.1f" % (w["label"], w["drop"]) for w in walks if w["drop"] > 30.0]
            check("walk: and does not fall through the floor doing it", not bad, bad[:6])
        note("%d spawns, reach %.0f..%.0f" % (len(walks), min(w["reach"] for w in walks),
                                             max(w["reach"] for w in walks)))
    finally:
        for module, now in originals:
            module.now = now


# ================================================================== play
def test_play(bench: Bench, seconds: float, bots: int = 14, seed: int = 5) -> None:
    import tools.bottests as bottests
    import app.game.instance as engine
    from app.game.bots.runner import BotRunner
    host = _host(bench, True)
    _aim_at(bench)
    clock = Clock()
    originals = _patch(clock)
    try:
        inst = host.cls(host, host.world, 7, host.map)
        rng = random.Random(seed)
        random.seed(seed)
        inst.bots = BotRunner(inst)
        teams = inst.team_names()
        specs = [bottests._spec(500 + i, rng, teams[i % len(teams)]) for i in range(bots)]
        state = {"mode": inst.mode, "round": 1, "area": bench.area_id}
        if bench.world_id not in (RELAY, SURVIVAL):
            state["between"] = True
        inst.bots.wake(state, specs)
        person = inst.add_player(1, "watcher", {"hotbar": []}, None)
        person.alive = True
        inst.bots.bot_cfg = host.bot_cfg
        host.bot_cfg["near_radius"] = 5000
        events: Dict[str, int] = {}
        real_event = inst.push_event

        def spy(kind, **data):
            events[kind] = events.get(kind, 0) + 1
            return real_event(kind, **data)
        inst.push_event = spy
        record = next(a for a in host.map["markers"]["areas"] if a["id"] == bench.area_id)
        marks = record.get("landmarks") or []
        seen_marks = set()
        cells: Dict[Tuple[int, int], int] = {}
        inside: List[Any] = []
        moved: Dict[int, float] = {}
        first: Dict[int, List[float]] = {}
        observations: List[Any] = []
        phases: Dict[str, int] = {}
        areas_seen = [inst.area_id]
        worst = 0.0
        total = 0.0
        ticks = int(seconds / engine.TICK_DT)
        here = 0
        for n in range(ticks):
            clock.t += engine.TICK_DT
            person.last_message = clock.t
            began = time.perf_counter()
            inst.tick()
            spent = time.perf_counter() - began
            worst = max(worst, spent)
            total += spent
            phase = getattr(inst, "phase", "")
            phases[phase] = phases.get(phase, 0) + 1
            if inst.area_id != areas_seen[-1]:
                areas_seen.append(inst.area_id)
            if n % 10:
                continue
            on_map = inst.area_id == bench.area_id
            here += on_map
            for brain in inst.bots.brains.values():
                p = brain.p
                if not p.alive or not on_map:
                    continue
                if bottests._inside_solid(inst, p.pos):
                    inside.append([round(p.pos[0] - record["centre"][0], 1), round(p.pos[1], 1),
                                   round(p.pos[2] - record["centre"][2], 1)])
                start = first.setdefault(p.pid, list(p.pos))
                moved[p.pid] = max(moved.get(p.pid, 0.0), math.dist(start, p.pos))
                cells[(int(p.pos[0] // 16), int(p.pos[2] // 16))] = 1
                for i, m in enumerate(marks):
                    if i not in seen_marks and math.hypot(m["p"][0] - p.pos[0], m["p"][2] - p.pos[2]) < 26:
                        seen_marks.add(i)
            if hasattr(inst, "observe") and on_map:
                observations.append(inst.observe())
        errors = dict(getattr(inst, "_stage_errors", {}) or {})
        check("play: the round is on this map", here > 0 and areas_seen[0] == bench.area_id,
              " -> ".join(areas_seen))
        check("play: no tick stage ever throws", not errors, errors)
        check("play: no bot is ever inside the map's geometry", not inside,
              "%d samples, the first at %s" % (len(inside), inside[0]) if inside else "")
        rescues = sum(b.rescues for b in inst.bots.brains.values())
        check("play: no bot falls out of the world", rescues <= 2, rescues)
        still = [pid for pid, d in moved.items() if d < 8.0]
        check("play: the bots get about", bool(moved) and len(still) <= max(1, len(moved) // 6),
              "%d of %d stayed put" % (len(still), len(moved)))
        check("play: the tick stays cheap", worst < 0.3, "%.1f ms at worst, %.2f on average"
              % (worst * 1000.0, total * 1000.0 / max(1, ticks)))
        if bench.world_id == RELAY:
            check("play: somebody takes a flag off its pedestal", events.get("flag_take", 0) > 0,
                  {k: v for k, v in events.items() if "flag" in k or "capture" in k})
        elif bench.world_id == SURVIVAL:
            kills = inst.round_kills + inst.wave_kills
            check("play: the waves come and the infected die", inst.wave >= 1 and kills > 10,
                  "wave %d, %d killed" % (inst.wave, kills))
        else:
            check("play: a round goes live and comes to an end",
                  phases.get("active", 0) > 0 and inst.round_number >= 2, phases)
        selftest = getattr(inst, "selftest", None)
        if selftest is not None:
            result = {"inst": inst, "host": host, "areas": areas_seen, "phases": phases,
                      "inside": len(inside), "moved": moved, "errors": errors, "rescues": rescues,
                      "rounds": inst.round_number, "worst_ms": worst * 1000.0,
                      "observations": observations, "seconds": seconds}
            for name, ok, detail in selftest(result):
                check("play: %s" % name, ok, detail)
        if marks:
            missed = [m.get("name", "?") for i, m in enumerate(marks) if i not in seen_marks]
            share = len(seen_marks) / float(len(marks))
            note("the bots came by %d of its %d named places%s" % (
                len(seen_marks), len(marks), "; never: " + ", ".join(missed[:8]) if missed else ""))
            if bench.card is not None:
                check("play: the bots see most of the map (half its named places or more)",
                      share >= 0.5, "%d of %d" % (len(seen_marks), len(marks)))
        note("events: %s" % ", ".join("%s %d" % kv for kv in sorted(events.items(), key=lambda e: -e[1])[:14]))
    finally:
        for module, now in originals:
            module.now = now


# ================================================================= shots
def _tour(bench: Bench, count: int) -> List[Tuple[str, List[Any]]]:
    """Eye-height views from places spread all over the map, each looking
    the way it can see furthest that still has something in it."""
    data = bench.alone()
    places, solid, _spacing = _standing(bench, data, 4.0)
    if not places:
        return []
    rng = random.Random(4)
    pool = rng.sample(places, min(len(places), 900))
    chosen = [min(pool, key=lambda p: math.dist(p, _start_points(data["markers"]["areas"][0])[0]))]
    while len(chosen) < count and len(chosen) < len(pool):
        chosen.append(max(pool, key=lambda p: min(math.dist(p, c) for c in chosen)))
    views = []
    for i, (x, y, z) in enumerate(chosen):
        eye = [x, y + 4.7, z]
        best, best_d = 0.0, -1.0
        for k in range(16):
            yaw = k * math.pi / 8.0
            dx, dz = math.sin(yaw), math.cos(yaw)
            d = 3.0
            while d < 110.0:
                px, pz = eye[0] + dx * d, eye[2] + dz * d
                if any(lo[0] <= px <= hi[0] and lo[1] <= eye[1] <= hi[1] and lo[2] <= pz <= hi[2]
                       for lo, hi in solid.near(px, pz)):
                    break
                d += 3.0
            # far enough to see something, not off the edge of the world
            score = d if d < 109.0 else 70.0
            if score > best_d:
                best, best_d = yaw, score
        views.append(("eye%d" % i, [eye, [eye[0] + math.sin(best) * 20, eye[1] - 0.8,
                                         eye[2] + math.cos(best) * 20], 75]))
    return views


def shots(bench: Bench, out: str, cams: Sequence[str], tour: int, intro_times: Sequence[float],
          state: Dict[str, Any], what: Sequence[str]) -> None:
    os.makedirs(out, exist_ok=True)
    payload = bench.payload()
    record = bench.record()
    ox, _, oz = record["centre"]
    views: List[Tuple[str, List[Any]]] = []
    for i, text in enumerate(cams):
        v = [float(t) for t in text.split(",")]
        views.append(("cam%d" % i, [[v[0] + ox, v[1], v[2] + oz], [v[3] + ox, v[4], v[5] + oz],
                                    v[6] if len(v) > 6 else 60]))
    if not cams and "views" in what:
        for i, cam in enumerate((payload["markers"].get("cameras") or [])[:6]):
            views.append(("spec%d" % i, [cam["p"], cam["t"], 60]))
        hx, hz = (record.get("half") or [None, None])
        x0, x1, z0, z1 = record["rect"]
        hx, hz = hx or (x1 - x0) / 2.0, hz or (z1 - z0) / 2.0
        span = max(hx, hz * 1.6)
        views.append(("top", [[ox, span * 1.25, oz + 1.0], [ox, 0.0, oz], 60]))
        views.append(("over", [[ox - hx * 0.8, max(70.0, span * 0.42), oz + hz * 1.1], [ox, 0.0, oz], 62]))
    if not cams and "tour" in what:
        views += _tour(bench, tour)

    def place(p):
        return [p[0] + ox, p[1], p[2] + oz]
    for who in (state.get("players") or []) + (state.get("zombies") or []):
        who["pos"] = place(who["pos"])
    for flag in state.get("flags") or []:
        if flag.get("pos"):
            flag["pos"] = place(flag["pos"])
    if state.get("viewer"):
        state["viewer"]["eye"] = place(state["viewer"]["eye"])
    job = {"mode": "shots", "views": [[n] + v for n, v in views], "prefix": bench.area_id,
           "intro_times": list(intro_times) if "intro" in what and not cams else [],
           "picture": "thumb" in what and not cams, "rig_state": state,
           "width": 1280, "height": 720}
    found = browser(bench, job, out)
    if found is None:
        check("shots: the pictures were taken", False)
        return
    for line in found.get("errors") or []:
        note("[page] %s" % line)
    files = found.get("files") or []
    for name in files:
        print("  " + name)
    _colour(files)
    _sheets(bench, files, out)


def _colour(files: Sequence[str]) -> None:
    """How colourful the eye-height pictures are (Hasler and Suesstrunk's
    measure) and how bright: a number to argue with, not a verdict."""
    try:
        from PIL import Image, ImageStat
    except ImportError:
        return
    scores, lights = [], []
    for name in files:
        if "_eye" not in name and "_spec" not in name:
            continue
        image = Image.open(name).convert("RGB").resize((160, 90))
        px = list(image.getdata())
        rg = [p[0] - p[1] for p in px]
        yb = [0.5 * (p[0] + p[1]) - p[2] for p in px]

        def stats(v):
            m = sum(v) / len(v)
            return m, math.sqrt(sum((x - m) ** 2 for x in v) / len(v))
        (m1, s1), (m2, s2) = stats(rg), stats(yb)
        scores.append(math.hypot(s1, s2) + 0.3 * math.hypot(m1, m2))
        lights.append(sum(ImageStat.Stat(image.convert("L")).mean))
    if scores:
        note("colourfulness %.0f on average (least %.0f, most %.0f); brightness %.0f of 255" % (
            sum(scores) / len(scores), min(scores), max(scores), sum(lights) / len(lights)))


def _sheets(bench: Bench, files: Sequence[str], out: str) -> None:
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return
    groups: Dict[str, List[str]] = {}
    for name in files:
        kind = "intro" if "_intro" in name else ("tour" if "_eye" in name else "views")
        groups.setdefault(kind, []).append(name)
    for kind, names in groups.items():
        if len(names) < 2:
            continue
        cols = 3 if len(names) > 4 else 2
        w, h = 640, 360
        rows = (len(names) + cols - 1) // cols
        sheet = Image.new("RGB", (w * cols, h * rows), "#111")
        draw = ImageDraw.Draw(sheet)
        for i, name in enumerate(names):
            x, y = (i % cols) * w, (i // cols) * h
            sheet.paste(Image.open(name).convert("RGB").resize((w, h)), (x, y))
            draw.text((x + 8, y + 6), os.path.basename(name)[:-4], fill="#ffffff", stroke_width=2,
                      stroke_fill="#000000")
        path = os.path.join(out, "%s_sheet_%s.jpg" % (bench.area_id, kind))
        sheet.save(path, quality=88)
        print("  sheet: %s" % path)


def main(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("world")
    parser.add_argument("area")
    parser.add_argument("--only", default="card,geometry,client,walk,play")
    parser.add_argument("--fast", action="store_true", help="skip the route walk of the geometry audit")
    parser.add_argument("--seconds", type=float, default=0.0, help="simulated seconds of play")
    parser.add_argument("--bots", type=int, default=14)
    parser.add_argument("--seed", type=int, default=5)
    parser.add_argument("--shots", action="store_true", help="and take pictures")
    parser.add_argument("--what", default="views,tour,intro,thumb", help="which pictures")
    parser.add_argument("--tour", type=int, default=9, help="how many eye-height views")
    parser.add_argument("--cam", action="append", default=[],
                        help="a view of your own, in the map's coordinates: x,y,z,tx,ty,tz[,fov]")
    parser.add_argument("--intro-times", default="0.6,1.6,2.6,3.6,4.8,6.2")
    parser.add_argument("--rigstate", default="", help="JSON (or a file of it): players, flags, events "
                        "for the rigs to react to, as tools/shots.py takes it")
    parser.add_argument("--out", default="", help="where pictures go")
    args = parser.parse_args(argv[1:])
    sys.argv = [sys.argv[0]]
    import tools.bottests as bottests
    bottests.isolate()
    groups = set(args.only.split(","))
    if args.shots or args.cam:
        groups.add("shots")
    out = args.out or os.path.join(tempfile.gettempdir(), "areacheck", args.world, args.area)
    bench = Bench(args.world, args.area)
    print("=" * 74)
    print("%s -- %s" % (bench.world["name"], bench.entry["name"]))
    if "card" in groups:
        test_card(bench)
    if "geometry" in groups:
        test_geometry(bench, routes=not args.fast)
    if "client" in groups:
        test_client(bench, out)
    if "walk" in groups:
        test_walk(bench)
    if "shots" in groups:
        state: Dict[str, Any] = {}
        if args.rigstate:
            text = args.rigstate
            if os.path.exists(text):
                with open(text) as fh:
                    text = fh.read()
            state = json.loads(text)
        shots(bench, out, args.cam, args.tour, [float(t) for t in args.intro_times.split(",")],
              state, args.what.split(","))
    if "play" in groups:
        test_play(bench, args.seconds or SECONDS.get(args.world, 300.0), args.bots, args.seed)
    print("\n%d passed, %d failed" % (len(PASSED), len(FAILED)))
    for name in FAILED:
        print("  failed: %s" % name)
    return 1 if FAILED else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
