#!/usr/bin/env python3
"""A Last Light place's own set piece, on stage and in play.

    python3 tools/llpiece.py sluice                       # pictures of it, start to finish
    python3 tools/llpiece.py sluice --at 2,5,8 --cam="-190,22,60,-80,0,-4"
    python3 tools/llpiece.py sluice --watch 300 --wave 6  # do the bots use it?

By default the set piece (app/game/worlds/areas/last_light/<place>.py) is
set off by a person at its station with a crowd of the infected stood where
it bites; everything the server sends them is written down and played back
through the real client -- the survival view, the world's plugin and the
place's own rigs -- in a headless browser (tools/llpiece.js), and pictures
are taken at the moments asked for: ``--at`` is in seconds from when it is
set off (by default half way through the warning, four times while it runs,
and just after), ``--cam`` in the place's coordinates, ``--modern`` for the
modern interface.  It says what the prompt read, what was heard and whether
anything threw.

``--watch`` plays the place with bots instead and says each time it goes off:
who did it, how many of the infected were standing in it, whether any of the
bots were, and what it took.  ``--wave`` starts them at a later wave, when
there are more of the infected about.

The place does not have to be in the rotation: its card, map, rules and
script are enough.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import subprocess
import sys
import tempfile
from typing import Any, Dict, List

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def _round(area: str, bots: int = 0, seed: int = 5):
    """A round at the place on a clock of our own: (clock, the round, tick)."""
    from tools import areacheck, bottests
    bench = areacheck.Bench("last_light", area)
    host = areacheck._host(bench, bool(bots))
    areacheck._aim_at(bench)
    clock = areacheck.Clock()
    areacheck._patch(clock)
    inst = host.cls(host, host.world, 7, host.map)
    if bots:
        from app.game.bots.runner import BotRunner
        random.seed(seed)
        rng = random.Random(seed)
        inst.bots = BotRunner(inst)
        inst.bots.wake({"mode": inst.mode, "round": 1, "area": area},
                       [bottests._spec(500 + i, rng, inst.team_names()[0]) for i in range(bots)])
        inst.bots.bot_cfg = host.bot_cfg
        host.bot_cfg["near_radius"] = 5000
    if inst.piece is None:
        raise SystemExit("%s has no set piece (app/game/worlds/areas/last_light/%s.py), or it "
                         "would not set itself up" % (area, area))
    return clock, inst


def record(area: str) -> Dict[str, Any]:
    """Set it off with somebody there, and write down what they are sent."""
    from app.game.worlds import set_pieces
    clock, inst = _round(area)
    sent: List[Any] = []

    class Socket:
        def send_json(self, message):
            sent.append([round(clock.t, 3), json.loads(json.dumps(message))])

        def close(self):
            pass
    person = inst.add_player(1, "Walker", {"hotbar": []}, Socket())

    def tick(seconds: float) -> None:
        for _ in range(max(1, int(round(seconds / 0.05)))):
            clock.t += 0.05
            person.last_message = clock.t
            inst.tick()
    inst.on_player_ready(person)
    tick(1.0)
    inst.begin_wave()
    piece = inst.piece
    stations = [s for s in inst.area["points"].get("station", []) if not s.get("free")]
    for z in set_pieces._crowd(inst, piece):              # (who stay there for it)
        z.state = "walk"
        piece.stun(z, 1.5 + (stations[0].get("hold", 0) if stations else 0.0) + piece.WARN +
                   piece.RUN * 0.7)
    person.pos = list(stations[0]["p"] if stations else inst.area["safe"][0]["p"])
    person.spawn_protect_until = 1e9
    tick(1.0)
    start = clock.t
    if stations:
        inst.on_action(person, {"k": "use"})
        tick(stations[0].get("hold", 0) + 0.2)
    if piece.stage == set_pieces.READY:
        piece.trigger(person)
        start = clock.t
    off = clock.t - piece.t
    tick(piece.WARN + piece.RUN + 4.0)
    heaviest = max([len(json.dumps(m)) for _t, m in sent if m.get("t") == "zpiece"] or [0])
    print("set off by %s; took %d of the infected; %d messages about it, %d bytes at most%s" % (
        "holding E for %.1f s" % stations[0].get("hold", 0) if stations else "itself",
        piece.taken, sum(1 for _t, m in sent if m.get("t") == "zpiece"), heaviest,
        "; IT THREW (above)" if inst.piece_slips else ""))
    aim = piece.AIM
    return {"map": inst.map_payload(), "sent": [[round(t - off, 3), m] for t, m in sent],
            "me": person.pid, "at": person.pos, "warn": piece.WARN, "run": piece.RUN,
            "aim": list(aim) if aim else None, "constants": {"walk": 22, "jump": 34, "gravity": 62},
            "began": round(start - off, 3)}


def pictures(area: str, args: argparse.Namespace) -> int:
    told = record(area)
    warn, run = told["warn"], told["run"]
    at = [float(t) for t in args.at.split(",")] if args.at else \
        [warn * 0.5] + [warn + run * k for k in (0.12, 0.4, 0.7, 0.95)] + [warn + run + 1.5]
    if args.cam:
        cam = [float(v) for v in args.cam.split(",")]
    else:
        # from one corner of where it bites, looking down its length
        x0, x1, z0, z1 = told["aim"] or (-60.0, 60.0, -60.0, 60.0)
        wide, deep = x1 - x0, z1 - z0
        reach = min(120.0, max(wide, deep) * 0.45)
        cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
        cam = [cx - reach, 12.0 + reach * 0.28, cz + min(reach, deep / 2.0 + 26.0), cx + reach * 0.35, 0.0, cz]
    out = args.out or os.path.join(tempfile.gettempdir(), "areacheck", "last_light", area)
    os.makedirs(out, exist_ok=True)
    told.update(cam=cam, times=at, modern=args.modern)
    path = os.path.join(out, "%s_piece.json" % area)
    with open(path, "w") as fh:
        json.dump(told, fh)
    code = subprocess.call(["node", os.path.join(ROOT, "tools", "llpiece.js"), path, out])
    os.unlink(path)
    return code


def watch(area: str, seconds: float, wave: int, bots: int, seed: int) -> int:
    clock, inst = _round(area, bots, seed)
    person = inst.add_player(1, "watcher", {"hotbar": []}, None)
    person.alive = True
    if wave > 1:
        inst.start_round(area, wave=wave, setup=8.0)
    piece, stage, crowds, caught, end = inst.piece, "ready", [], 0, clock.t + seconds
    began = clock.t
    while clock.t < end:
        clock.t += 0.05
        person.last_message = clock.t
        inst.tick()
        if inst.piece is not piece:
            if inst.piece is None:
                print("it was switched off")
                return 1
            piece, stage = inst.piece, "ready"            # (a new round of the place)
        if inst.phase == "active" and int(clock.t * 20) % 20 == 0:
            crowds.append(len(piece.infected(piece.AIM, piece.AIM_Y)))
        if piece.stage != stage:
            ours = [p for p in piece.people(piece.AIM, piece.AIM_Y) if p.brain is not None]
            print("%6.1f s  wave %-2d %-5s %-22s %2d infected where it bites, %d bots, %d taken" % (
                clock.t - began, inst.wave, piece.stage,
                "by " + getattr(piece.by, "username", "itself") if piece.stage != "ready" else "",
                len(piece.infected(piece.AIM, piece.AIM_Y)), len(ours), piece.taken))
            if piece.stage == "run":
                caught += len(ours)
            stage = piece.stage
    crowds.sort()
    print("went off %d times in %.0f s; bots caught in it: %d; infected where it bites: usually %d, "
          "one second in ten %d or more, at most %d" % (
              inst.piece_runs, seconds, caught, crowds[len(crowds) // 2] if crowds else 0,
              crowds[len(crowds) * 9 // 10] if crowds else 0, crowds[-1] if crowds else 0))
    if not inst.piece_runs:
        print("(nobody set it off: a bot does when %d or more are standing in AIM, or the lure is "
              "bringing them there -- is AIM on a way they come, or round the lure's focus?)"
              % piece.BOT_CROWD)
    return 0


def main(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("area")
    parser.add_argument("--at", default="", help="when to take pictures, in seconds from it being set off")
    parser.add_argument("--cam", default="", help="x,y,z,tx,ty,tz in the place's coordinates")
    parser.add_argument("--modern", action="store_true", help="in the modern interface")
    parser.add_argument("--out", default="", help="where the pictures go")
    parser.add_argument("--watch", type=float, default=0.0, metavar="SECONDS",
                        help="play it with bots instead, for this long")
    parser.add_argument("--wave", type=int, default=1)
    parser.add_argument("--bots", type=int, default=14)
    parser.add_argument("--seed", type=int, default=5)
    args = parser.parse_args(argv[1:])
    sys.argv = [sys.argv[0]]
    from tools import bottests
    bottests.isolate()
    if args.watch:
        return watch(args.area, args.watch, args.wave, args.bots, args.seed)
    return pictures(args.area, args)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
