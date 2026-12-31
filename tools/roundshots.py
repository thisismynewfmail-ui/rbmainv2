#!/usr/bin/env python3
"""Pictures of an event world's round as somebody playing it sees it.

    python3 tools/roundshots.py prop_panic farm --when on+3 --as hider
    python3 tools/roundshots.py prop_panic farm --when warn+1 --as seeker --at "-20,0,0" --look "0.4,-0.1"
    python3 tools/roundshots.py prop_panic farm --when on+2 --cam "30,20,40,0,2,0" --cam "..."
    python3 tools/roundshots.py prop_panic farm --when news:thrown+0.3 --beside
    python3 tools/roundshots.py ... --shots 4 --every 0.5 --out /tmp/shots

Needs no server.  A round of bots is played on a simulated clock, the way
tools/eventtests.py plays one, with one more player in it: whatever their
browser would have been sent is kept, and then given to the real Game View
(templates/game.html and every script on it, its clock wound to match) in
headless Chromium.  So the twist, its creatures, the marks over people's
heads, the banners and the panel are all as they are in a round, and what
the server sends has to be what the client expects.

``--when`` is what to wait for: ``live+20`` (twenty seconds after the round
went live), ``warn+2`` / ``on+3`` / ``off+1`` (a clock twist's warning, the
thing itself, just after it: Prop Panic's), or ``news:<k>+0.5`` (a message
whose ``k`` is that: a twist's own news).  ``--go 2`` waits for the second time.

``--at`` stands the player somewhere (area coordinates; as a hider, ``--wear``
says what they are); ``--look`` is their yaw and pitch.  Each ``--cam`` is a
picture from there instead ("x,y,z,tx,ty,tz"), of the same moment, and
``--beside`` one from a few steps off whatever the news is about (whoever its
``id`` is, where they are by then, or its ``p``; failing that, somebody hiding).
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

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


class Wire:
    """The player's end of the connection: everything sent, with its time."""

    last_frame = 0.0

    def __init__(self, clock):
        self.clock = clock
        self.sent = []

    def send_json(self, payload) -> None:
        self.sent.append([self.clock.t, json.dumps(payload)])

    def close(self, *_args) -> None:
        pass


def record(args) -> dict:
    import tools.bottests as bottests
    import tools.eventtests as eventtests
    import app.game.instance as engine
    from app.game.bots.runner import BotRunner
    clock = eventtests.Clock()
    eventtests._patch(clock)
    host = bottests.FakeHost(args.world)
    inst = host.cls(host, host.world, 7, host.map)
    rng = random.Random(args.seed)
    inst.rng = random.Random(args.seed)
    inst.bots = BotRunner(inst)
    teams = inst.team_names()
    specs = [bottests._spec(500 + i, rng, teams[i % len(teams)]) for i in range(args.bots)]
    inst.bots.wake({"mode": inst.mode, "round": 1, "between": True}, specs)
    wire = Wire(clock)
    avatar = {"user_id": 1, "username": "you", "colors": {}, "items": {}, "hotbar": [None] * 5}
    me = inst.add_player(1, "you", avatar, wire)
    inst.bots.bot_cfg = host.bot_cfg
    host.bot_cfg["near_radius"] = 5000
    want, _, more = args.when.partition("+")
    more = float(more or 0.0)
    centre = inst.area["centre"]
    due, went, was, seen, news = None, 0, "", 0, {}
    for _ in range(int(args.limit / engine.TICK_DT)):
        clock.t += engine.TICK_DT
        me.last_message = clock.t
        me.spawn_protect_until = clock.t + 5.0          # (nobody spoils the picture)
        if inst.phase == "setup" and args.role and hasattr(inst, "hiders"):
            # (which team hides changes from round to round)
            team = inst.hiders if args.role == "hider" else inst.seekers
            if me.team != team:
                me.team = team
                me.send({"t": "team", "team": team})
                inst.broadcast({"t": "teams", "map": {me.pid: team}})
                inst.respawn_for_round(me)
        live = inst.phase
        inst.tick()
        if inst.phase == "active" and live != "active" and args.at:
            at = [float(v) for v in args.at.split(",")]
            at = [at[0] + centre[0], at[1], at[2] + centre[2]]
            if hasattr(inst, "put_player"):
                inst.put_player(me, at)
            else:
                me.pos = at
                inst.correct(me)
        if inst.phase == "active" and live != "active" and args.wear and hasattr(inst, "_become"):
            inst._become(me, args.wear if args.wear in inst.kinds else
                         "%s_%s" % (inst.area_id, args.wear), 0)
        if due is None and inst.phase == "active":
            if want == "live":
                went = args.go
            elif want.startswith("news:"):
                key = want[5:]
                for _t, text in wire.sent[seen:]:
                    if went < args.go and json.loads(text).get("k") == key:
                        went += 1
                        news = json.loads(text)
                seen = len(wire.sent)
            else:
                phase = (getattr(inst, "tw", None) or {}).get("phase", "")
                went += (was == "on" and phase != "on") if want == "off" else (phase == want and was != want)
                was = phase
            if went >= args.go:
                due = clock.t + more
                about = _about(inst, news)
                print("%s at %.0f s into the round, at %.1f,%.1f,%.1f" % (
                    args.when, clock.t - inst.live_since, about[0] - centre[0], about[1], about[2] - centre[2]))
        if due is not None and clock.t >= due + args.every * (args.shots - 1) + 0.2:
            break
    if due is None:
        raise SystemExit("nothing to wait for: %s never came in %d s" % (args.when, args.limit))
    beside = None
    if args.beside:
        about = _about(inst, news)
        about = [about[0], about[1] + 1.5, about[2]]
        for reach in (13.0, 9.0, 6.0):
            for k in range(12):
                a = 0.6 + k * math.tau / 12.0
                eye = [about[0] + math.sin(a) * reach, about[1] + reach * 0.45, about[2] + math.cos(a) * reach]
                if beside is None and inst.line_of_sight(about, eye):
                    beside = [eye, about]
    start = wire.sent[0][0]
    # every message, but only the last few seconds of the twenty-a-second ones
    kept = [m for m in wire.sent if m[0] > due - 6.0 or not m[1].startswith('{"t": "snap"')]
    errors = dict(getattr(inst, "_stage_errors", {}) or {})
    if errors:
        print("tick stages that threw:", errors)
    return {"messages": [[round((t - start) * 1000.0), text] for t, text in kept],
            "due": round((due - start) * 1000.0), "centre": centre, "beside": beside}


def _about(inst, news: dict) -> list:
    """Where whoever a piece of news is about is now, or where it happened, or
    somebody it might be about."""
    who = inst.players.get(news.get("id")) if isinstance(news.get("id"), int) else None
    if who is not None and inst.in_play(who):
        return list(who.pos)
    if isinstance(news.get("p"), list) and len(news["p"]) == 3 and \
            all(isinstance(v, (int, float)) for v in news["p"]):
        return list(news["p"])
    hiding = [p for p in inst.players.values() if p.team == getattr(inst, "hiders", "") and
              inst.in_play(p) and p.brain is not None]
    return list((hiding[0] if hiding else next(iter(inst.players.values()))).pos)


def page(world: dict) -> str:
    from app.http import templating
    from app.views.base import to_json
    return templating.render(
        "game.html", world=world, avatar={"user_id": 1, "username": "you", "colors": {}, "items": {},
                                          "hotbar": [None] * 5},
        status={}, controls={}, instance="", plan="", pin=False, ui="modern", csrf="",
        user={"id": 1, "username": "you", "is_admin": False}, SITE_NAME="BLOCKHAVEN", to_json=to_json)


def main(argv) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("world")
    parser.add_argument("area")
    parser.add_argument("--when", default="live+20")
    parser.add_argument("--go", type=int, default=1)
    parser.add_argument("--as", dest="role", default="seeker", choices=["hider", "seeker", ""])
    parser.add_argument("--at", default="")
    parser.add_argument("--wear", default="")
    parser.add_argument("--look", default="")
    parser.add_argument("--cam", action="append", default=[])
    parser.add_argument("--beside", action="store_true")
    parser.add_argument("--shots", type=int, default=1)
    parser.add_argument("--every", type=float, default=1.0)
    parser.add_argument("--bots", type=int, default=13)
    parser.add_argument("--seed", type=int, default=5)
    parser.add_argument("--limit", type=float, default=900.0, help="seconds of play to look through")
    parser.add_argument("--out", default=os.path.join(tempfile.gettempdir(), "shots"))
    from tools.shots import joined
    args = parser.parse_args(joined(argv[1:], ("--at", "--look", "--cam")))
    from app.game.maps import solo
    os.environ[solo.ENV] = os.environ["BLOCKHAVEN_FIRST_AREA"] = args.area
    import tools.eventtests as eventtests
    eventtests.isolate()
    from app.models import worlds
    job = record(args)
    ox, _, oz = job["centre"]
    job["cams"] = []
    for text in args.cam:
        v = [float(t) for t in text.split(",")]
        job["cams"].append([[v[0] + ox, v[1], v[2] + oz], [v[3] + ox, v[4], v[5] + oz]])
    beside = job.pop("beside")
    if beside:
        job["cams"].append(beside)
    job["look"] = [float(t) for t in args.look.split(",")] if args.look else None
    job.update(shots=args.shots, every=round(args.every * 1000.0), html=page(dict(worlds.get_any(args.world))),
               name="%s_%s_%s" % (args.area, args.when.replace(":", "_").replace("+", "_"), args.role))
    handle, path = tempfile.mkstemp(suffix=".json")
    with os.fdopen(handle, "w") as f:
        json.dump(job, f)
    code = subprocess.call(["node", os.path.join(ROOT, "tools", "roundshots.js"), "--job", path, "--out", args.out])
    os.remove(path)
    return code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
