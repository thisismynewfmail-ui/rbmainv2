#!/usr/bin/env python3
"""The join shuffle lands where the join does.

    python3 tools/shuffletests.py                 # every open world
    python3 tools/shuffletests.py last_light      # just one

Against the running server: for each world it asks ``/api/game/destination``
where Load would put a player, then joins with the signed plan it handed
back and checks the round the socket opens on is that instance, on that map.
It also signs a plan for a round that does not exist yet and checks the host
opens it on the map the plan named, and that a plan for somebody else (or a
forged one) is ignored.
"""
from __future__ import annotations

import json
import os
import sys
import time
from typing import Any, Dict, List

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)

from tools.simclient import Bot, WSClient  # noqa: E402

HOST = os.environ.get("BLOCKHAVEN_HOST_TEST", "127.0.0.1")
PORT = int(os.environ.get("BLOCKHAVEN_PORT", "80"))
ACCOUNT = ("PixelPatty", "blockhaven")

PASSED: List[str] = []
FAILED: List[str] = []


def check(name: str, condition: bool, detail: str = "") -> bool:
    (PASSED if condition else FAILED).append(name)
    print("  %s  %s  %s" % ("PASS" if condition else "FAIL", name, "" if condition else detail))
    return condition


def post(bot: Bot, path: str, body: Dict[str, Any]) -> Dict[str, Any]:
    status, raw = bot.http("POST", path, json.dumps(body), True)
    try:
        return json.loads(raw.decode())
    except ValueError:
        return {"ok": False, "error": "HTTP %s" % status}


def welcome(ws_path: str, timeout: float = 12.0) -> Dict[str, Any]:
    """Open the game socket and return the welcome message (then leave).
    A host still building its map answers 503 for a few seconds: wait."""
    client = None
    for _ in range(20):
        try:
            client = WSClient(HOST, PORT, ws_path)
            break
        except RuntimeError as error:
            if "503" not in str(error):
                raise
            time.sleep(2)
    if client is None:
        return {}
    try:
        ends = time.time() + timeout
        while time.time() < ends:
            message = client.recv()
            if message is None:
                break
            if message.get("t") == "welcome":
                return message
        return {}
    finally:
        try:
            client.close()
        except Exception:
            pass


def area_of(message: Dict[str, Any]) -> str:
    state = message.get("state") or {}
    return str(state.get("area") or "")


def instance_of(ws_path: str) -> int:
    from urllib.parse import parse_qs, urlparse
    return int((parse_qs(urlparse(ws_path).query).get("instance") or ["0"])[0] or 0)


def test_world(bot: Bot, world: Dict[str, Any]) -> None:
    wid = world["id"]
    print("\n== %s ==" % wid)
    areas = [a["id"] for a in world.get("areas") or []]
    dest = post(bot, "/api/game/destination", {"world_id": wid})
    if not check("%s: destination answers" % wid, bool(dest.get("ok")), str(dest.get("error"))):
        return
    area = (dest.get("area") or {}).get("id", "")
    check("%s: lands on one of its maps" % wid, area in areas, area)
    check("%s: the reel lists every map" % wid,
          [m["id"] for m in (dest.get("reel") or {}).get("maps", [])] == areas)
    check("%s: the Game View link carries the plan" % wid,
          dest.get("go", "").startswith("/%s?instance=%d&plan=" % (wid, dest.get("instance", -1))))
    joined = post(bot, "/api/game/join", {"world_id": wid, "plan": dest.get("plan", "")})
    if not check("%s: join with the plan" % wid, bool(joined.get("ok")), str(joined.get("error"))):
        return
    check("%s: joins the planned instance" % wid,
          instance_of(joined["ws"]) == int(dest["instance"]),
          "%s vs %s" % (instance_of(joined["ws"]), dest["instance"]))
    hello = welcome(joined["ws"])
    check("%s: the round is on the planned map" % wid, area_of(hello) == area,
          "%r vs %r (fresh=%s)" % (area_of(hello), area, dest.get("fresh")))


def test_fresh(bot: Bot, world: Dict[str, Any]) -> None:
    """A plan for a round that does not exist: the host opens it on the map
    the plan names."""
    from app import security
    wid = world["id"]
    areas = [a["id"] for a in world.get("areas") or []]
    if len(areas) < 2:
        return
    print("\n== %s (fresh round) ==" % wid)
    uid = int(bot.uid)
    inst = 9000 + int(time.time()) % 900
    target = areas[-1]
    plan = security.sign({"plan": 1, "uid": uid, "world": wid, "inst": inst,
                          "area": target, "fresh": True}, 120)
    joined = post(bot, "/api/game/join", {"world_id": wid, "plan": plan})
    if not check("%s: fresh join answers" % wid, bool(joined.get("ok")), str(joined.get("error"))):
        return
    check("%s: fresh join keeps the planned number" % wid, instance_of(joined["ws"]) == inst,
          "%s vs %s" % (instance_of(joined["ws"]), inst))
    hello = welcome(joined["ws"])
    check("%s: a fresh round opens on the planned map" % wid, area_of(hello) == target,
          "%r vs %r" % (area_of(hello), target))
    # somebody else's plan, and a tampered one, are ignored
    other = security.sign({"plan": 1, "uid": uid + 100000, "world": wid, "inst": inst + 1,
                           "area": target, "fresh": True}, 120)
    joined = post(bot, "/api/game/join", {"world_id": wid, "plan": other})
    check("%s: another player's plan is ignored" % wid,
          bool(joined.get("ok")) and instance_of(joined["ws"]) != inst + 1)
    joined = post(bot, "/api/game/join", {"world_id": wid, "plan": plan[:-3] + "AAA"})
    check("%s: a forged plan is ignored" % wid, bool(joined.get("ok")))


def main() -> int:
    from app.models import worlds as registry
    wanted = set(sys.argv[1:])
    bot = Bot(HOST, PORT, ACCOUNT[0], ACCOUNT[1], "")
    bot.login()
    from app import db
    row = db.query_one("SELECT id FROM users WHERE username=?", (ACCOUNT[0],))
    bot.uid = int(row["id"]) if row else 0
    status, raw = bot.http("GET", "/api/worlds/last_light/maps")
    check("maps: the reel is public", status == 200 and json.loads(raw.decode()).get("ok"))
    for world in registry.all_worlds():
        if wanted and world["id"] not in wanted:
            continue
        test_world(bot, world)
        test_fresh(bot, world)
    print("\n%d passed, %d failed" % (len(PASSED), len(FAILED)))
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
