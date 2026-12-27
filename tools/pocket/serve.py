#!/usr/bin/env python3
"""A workbench for the Pocket Worlds: the real game page with no site behind it.

    python3 tools/pocket/serve.py [--port 8120]

  http://127.0.0.1:8120/                      every world
  http://127.0.0.1:8120/play/page_turner      one of them, offline: nothing is
  http://127.0.0.1:8120/play/conga?map=...    saved and nobody signs in

The page is templates/pocket.html exactly as the site serves it, with a stand-in
player.  World modules are read again on every request, and scripts are never
cached, so an edit shows on the next reload.  ``?look=N`` changes who you are,
``?test=1`` starts no clock (tools/pocket/play.js drives it).  Needs no
database, no game host and no privileges; it touches nothing.
"""
from __future__ import annotations

import argparse
import importlib
import mimetypes
import os
import random
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from app.http import templating                      # noqa: E402
from app.models import catalog, pocket_worlds        # noqa: E402


def to_json(value):
    import json
    return (json.dumps(value, separators=(",", ":"), default=str).replace("<", "\\u003c")
            .replace(">", "\\u003e").replace("&", "\\u0026"))


def look(seed: int, name: str):
    """Somebody dressed out of the real catalogue, the same every time."""
    r = random.Random(seed)
    by_slot = {}
    for item in catalog.ALL_ITEMS:
        by_slot.setdefault(item["slot"], []).append(item)

    def wear(slot):
        item = r.choice(by_slot[slot])
        return {"inv_id": 0, "item_id": item["id"], "name": item["name"], "slot": slot, "tier": "normal",
                "tier_color": "", "effect": "", "data": item.get("data", {})}
    skin = r.choice(["#f5cd30", "#f5cd30", "#e8b98a", "#8d5a3a", "#c98a5a", "#f0d5b8"])
    leg = r.choice(["#1b2a35", "#a4bd47", "#5a4632", "#2c4a7c"])
    items = {"face": wear("face"), "shirt": wear("shirt"), "pants": wear("pants")}
    if r.random() < 0.8:
        items["hair"] = wear("hair")
    if r.random() < 0.6:
        items["hat"] = wear("hat")
    if r.random() < 0.3:
        items["back"] = wear("back")
    return {"user_id": 900 + seed, "username": name, "body_type": r.choice(["male", "female"]), "updated_at": seed + 1,
            "colors": {"head": skin, "torso": r.choice(["#0d69ac", "#c4281c", "#2f9e55"]), "hips": leg, "left_arm": skin,
                       "right_arm": skin, "left_leg": leg, "right_leg": leg}, "items": items, "hotbar": [], "badge": None,
            "pet": {"species": r.choice(["fern", "ember", "luna", "mochi", "pixel"]), "items": {}, "colors": {}} if seed % 2 == 0 else None}


NAMES = ["Bricktopus", "PixelPatty", "NoobSlayer99", "MooseOnTheLoose", "Captain_Spork", "luna_loaf", "TurboTurnip", "zapzapzoe",
         "BlockSmith", "Wobblecat", "SirSquare", "jellybeanjo"]


#: tools/pocket/example.js: the how-to's worked example, which only lives here
EXAMPLE = {"id": "example", "name": "Star Picnic", "genre": "Example", "tagline": "Gather stars. Mind the sheep.", "colors": ["#3fa04a", "#3f7ae0", "#ffd23a"],
           "scripts": ["/tools/pocket/example.js"], "maps": [
               {"id": "meadow", "name": "Picnic Meadow", "twist": "Stars in the air are worth more than twice as much", "stars": [600, 2500, 6000]},
               {"id": "dusk", "name": "Mushroom Dusk", "twist": "The same picnic, by the light of the mushrooms", "stars": [600, 2500, 6000]}]}


#: one request at a time may be reading the registry again
READING = threading.Lock()


def find(world_id):
    if world_id == "example":
        return pocket_worlds._define(type("Example", (), {"WORLD": EXAMPLE}), 0)
    return pocket_worlds.get(world_id)


def fresh():
    """Read the worlds, and the registry they stand in, as they are on disk now."""
    pocket_worlds.reload()
    importlib.reload(pocket_worlds)


def boot(world, query):
    maps = [{"id": m["id"], "name": m["name"], "blurb": m["blurb"], "twist": m["twist"], "stars": m["stars"], "difficulty": m["difficulty"],
             "img": "/static/img/thumbs/%s/%s.webp" % (world["id"], m["id"])
             if os.path.exists(os.path.join(ROOT, "static/img/thumbs", world["id"], m["id"] + ".webp")) else ""} for m in world["maps"]]
    seed = int(query.get("look", "4"))
    return {"offline": True, "test": query.get("test") == "1", "csrf": "", "ui": "modern", "site": "NoogBlock", "back": "/",
            "user": {"id": 1, "name": "You", "admin": 0},
            "world": {"id": world["id"], "name": world["name"], "genre": world["genre"], "tagline": world["tagline"], "colors": world["colors"], "maps": maps},
            "avatar": look(seed, "You"), "cast": [{"name": n, "avatar": look(20 + i, n), "friend": i < 4} for i, n in enumerate(NAMES)],
            "map": query.get("map", ""), "live": pocket_worlds.live(world["id"]) or {"map": world["maps"][0]["id"], "ends": 4e9}, "progress": {"maps": {}}, "save": {}}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        pass

    def send(self, body, kind="text/html; charset=utf-8", status=200):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_GET(self):
        url = urlparse(self.path)
        query = {k: v[-1] for k, v in parse_qs(url.query).items()}
        if url.path == "/":
            with READING:
                fresh()
                return self.send("<h1>Pocket Worlds</h1><ul>%s</ul>" % "".join(
                    "<li><a href='/play/%s'>%s</a> (%d maps)</li>" % (w["id"], w["name"], len(w["maps"])) for w in pocket_worlds.defs()))
        if url.path.startswith("/play/"):
            with READING:
                fresh()
                world = find(url.path[6:].strip("/"))
                page = world and templating.render("pocket.html", world=world, ui=query.get("ui", "modern"), to_json=to_json,
                                                   boot=boot(world, query), scripts=pocket_worlds.scripts(world))
            return self.send(page) if page else self.send("no such world", status=404)
        full = os.path.realpath(os.path.join(ROOT, url.path.lstrip("/")))
        if full.startswith(ROOT + os.sep) and os.path.isfile(full) and "/data/" not in full and "/certs/" not in full:
            with open(full, "rb") as fh:
                return self.send(fh.read(), mimetypes.guess_type(full)[0] or "application/octet-stream")
        return self.send("not found", status=404)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8120)
    args = parser.parse_args()
    print("pocket worlds on http://127.0.0.1:%d/" % args.port, flush=True)
    ThreadingHTTPServer(("127.0.0.1", args.port), Handler).serve_forever()
