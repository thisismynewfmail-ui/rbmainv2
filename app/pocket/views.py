"""The pocket worlds' pages and their JSON API.

    /<id>                    the game page of a pocket world, on a phone or a
                             tablet; on a computer, a page that says where to
                             play it
    /api/pocket/start        a run begins
    /api/pocket/beat         still here (every eight seconds)
    /api/pocket/finish       a run is over: the score, the badge counts, the save
    /api/pocket/save         a world's save, between runs
    /api/pocket/scores       a map's boards

What the phone sends and what it reads back is static/js/pocket/app.js; what
it means is play.py and scores.py.  These functions only fetch and carry.
"""
from __future__ import annotations

import hashlib
import re
import socket
import time
from typing import Any, Callable, Dict, List
from urllib.parse import quote, urlsplit

from .. import config, db, security
from ..family import guard as family_guard
from ..game import registry as game_registry
from ..http import router as R
from ..http.router import Request, Response
from ..models import avatars, pocket_worlds, worlds
from ..views import base
from ..views.base import api_error, api_ok, login_required, router
from . import device, play, qr, scores, store


def register_world_routes() -> None:
    """Every pocket world has its page at the top of the site, like the
    desktop ones: /page_turner (and /play/page_turner)."""
    for world in pocket_worlds.defs():
        def handler(req: Request, _id: str = world["id"]):
            return game_page(req, _id)

        handler.__name__ = "pocket_%s" % world["id"]
        for path in ("/%s", "/play/%s"):
            router.add(path % world["id"], handler, ("GET",), name="pocket_" + (path % world["id"]))


# ================================================================== the page
def game_page(req: Request, world_id: str) -> Response:
    world = pocket_worlds.get(world_id)
    if world is None:
        return R.not_found("That world does not exist.")
    # an administrator can look at any of them from a computer
    if not device.touch_device(req) and not (req.user and req.user["is_admin"]):
        return desk_page(req, world)
    if req.user is None:
        wanted = _asked_map(req, world)
        return R.redirect("/login?next=" + quote("/%s%s" % (world_id, "?map=" + wanted if wanted else "")))
    # The game runs in the phone, signal or no signal, so a child who may not
    # play this one just now (it is switched off, it is bedtime) is told why
    # on its page rather than handed it.
    refused = family_guard.check_join(int(req.user["id"]), world_id)
    if refused:
        return base.flash_redirect("/worlds/" + world_id, refused, "bad")
    # Never out of the browser's cache: the Back button would bring back the
    # save as it was when the page was opened, and the game would keep that.
    return base.render(req, "pocket.html", world=world, scripts=pocket_worlds.scripts(world),
                       boot=boot(req, world)).no_cache()


def boot(req: Request, world: Dict[str, Any]) -> Dict[str, Any]:
    """``window.BH`` on the game page: everything the shell needs to open on
    its title without another request."""
    uid = int(req.user["id"])
    save, saved = store.load_save(uid, world["id"])
    return {
        "csrf": req.session["csrf"], "ui": base.ui_for(req), "site": config.FAMILY_BRAND,
        "back": _way_back(req),
        "user": {"id": uid, "name": req.user["username"], "admin": 1 if req.user["is_admin"] else 0},
        "world": {"id": world["id"], "name": world["name"], "genre": world["genre"],
                  "tagline": world["tagline"], "colors": world["colors"], "maps": maps_for(world)},
        # (theirs is read afresh: they may have come straight from a new hat)
        "avatar": dict(avatars.descriptor(uid, req.user["username"]), hotbar=[]),
        "cast": play.deal(uid, _phone(req)),
        "map": _asked_map(req, world), "live": pocket_worlds.live(world["id"]),
        "progress": scores.progress_of(uid, world),
        # ("saved" is when: a save left waiting in this phone is only put back
        # if it is newer, by our clock, which is "now")
        "save": save, "saved": saved, "now": round(time.time(), 3),
        # their family has set a limit: no run without the server's word
        "metered": 1 if family_guard.metered(uid) else 0,
    }


def maps_for(world: Dict[str, Any]) -> List[Dict[str, Any]]:
    """A world's maps as its game reads them, each with its picture's
    address ("" for one that has not been photographed yet)."""
    return [{"id": m["id"], "name": m["name"], "blurb": m["blurb"], "twist": m["twist"],
             "stars": m["stars"], "difficulty": m["difficulty"],
             "img": worlds.thumb_url(world["id"], m["id"])} for m in world["maps"]]


def _phone(req: Request) -> str:
    """Which signed-in browser this is, to tell two phones on one account
    apart: a fingerprint of its session, never the session itself."""
    token = str((req.session or {}).get("token") or "")
    return hashlib.sha256(token.encode()).hexdigest()[:16] if token else ""


def _asked_map(req: Request, world: Dict[str, Any]) -> str:
    """The map to open on: the one in the address (``?map=``), or the one a
    join plan landed on; "" for whatever is live."""
    plan = security.unsign(req.query.get("plan", "")) or {}
    wanted = req.query.get("map") or (plan.get("area") if plan.get("world") == world["id"] else "")
    return str(wanted) if pocket_worlds.map_of(world, str(wanted or "")) else ""


def _way_back(req: Request) -> str:
    """Where leaving the game goes: the page of ours it was opened from, or
    the worlds."""
    try:
        came = urlsplit(req.headers.get("referer", ""))
    except ValueError:
        return "/worlds"
    ours = came.netloc and came.netloc == req.headers.get("host", "")
    if ours and re.fullmatch(r"/|/worlds(/[a-z0-9_]+)?|/search|/profile/\w+", came.path):
        return came.path + ("?" + came.query if came.query else "")
    return "/worlds"


# ----------------------------------------------------------- on a computer
def desk_page(req: Request, world: Dict[str, Any]) -> Response:
    """A pocket world opened on a computer: what it is, and how to get it on
    a phone -- its address in letters, and as a square to point the camera at."""
    address = _address(req, "/" + world["id"])
    return base.render(req, "pocket_desk.html", world=world, address=address,
                       shown=re.sub(r"^https?://", "", address),
                       code=qr.svg(address), picture=worlds.thumb_url(world["id"]))


def _address(req: Request, path: str) -> str:
    """This site's address as this visitor reached it.  The Host header is
    only ever their own, but it goes on a page: anything that is not a plain
    host name gives way to the site's own domain."""
    host = req.headers.get("host", "")
    if not re.fullmatch(r"[A-Za-z0-9.\-]{1,200}(:\d{1,5})?|\[[0-9A-Fa-f:]{2,45}\](:\d{1,5})?", host):
        host = config.DOMAIN or "localhost"
    host = re.sub(r"^(localhost|127\.[\d.]+|\[::1\])(?=:|$)", lambda _here: _on_the_network(), host)
    return "%s://%s%s" % ("https" if config.TLS_ACTIVE else "http", host, path)


def _on_the_network() -> str:
    """This machine as a phone on the same Wi-Fi would call it: "localhost",
    to a phone, is the phone.  (Nothing is sent: a datagram socket only has
    to be pointed somewhere to say which address it would use.)"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.connect(("10.255.255.255", 1))
            return probe.getsockname()[0]
    except OSError:
        return "localhost"


# =================================================================== the API
def _answer(fn: Callable, *args: Any) -> Response:
    """A run function's answer as JSON, or its refusal."""
    try:
        return api_ok(**fn(*args))
    except play.Refused as exc:
        return api_error(str(exc), exc.status)


@router.post("/api/pocket/start")
@login_required
def api_start(req: Request):
    data = req.data()
    return _answer(play.begin, req.user, str(data.get("world", "")), str(data.get("map", "")), _phone(req))


@router.post("/api/pocket/beat")
@login_required
def api_beat(req: Request):
    data = req.data()
    return _answer(play.beat, req.user, str(data.get("world", "")), str(data.get("map", "")),
                   str(data.get("state", "")), _phone(req))


@router.post("/api/pocket/finish")
@login_required
def api_finish(req: Request):
    if not db.rate_limit("pocket.finish:%d" % int(req.user["id"]), 200, 300):
        return api_error("Slow down a little.", 429)
    return _answer(play.finish, req.user, req.data(), _phone(req))


@router.post("/api/pocket/save")
@login_required
def api_save(req: Request):
    data, uid = req.data(), int(req.user["id"])
    world = pocket_worlds.get(str(data.get("world", "")))
    if world is None:
        return api_error("There is no such world.", 404)
    if not db.rate_limit("pocket.save:%d" % uid, 150, 300):
        return api_error("Slow down a little.", 429)
    try:
        return api_ok(size=store.write_save(uid, world["id"], data.get("save")))
    except store.SaveError as exc:
        return api_error(str(exc), 413)


@router.get("/api/pocket/scores")
@login_required
def api_scores(req: Request):
    world_id, map_id = req.query.get("world", ""), req.query.get("map", "")
    if pocket_worlds.map_of(world_id, map_id) is None:
        return api_error("There is no such map.", 404)
    return api_ok(**scores.board(int(req.user["id"]), world_id, map_id, req.query.get("scope", "friends")))


# ========================================================== the join shuffle
#: How long the plan the shuffle carries holds good (views/worlds_view.py).
PLAN_TTL = 180


def destination(req: Request, world: Dict[str, Any], wanted: str = "") -> Response:
    """Where Play is about to take somebody in a pocket world: the map they
    asked for, or the live one.  The answer has the shape the desktop's has
    (worlds_view.join_destination) so the shuffle can land on it, with the
    live map and ``pocket: true`` beside it; there is no server to join."""
    uid = int(req.user["id"])
    refused = family_guard.check_join(uid, world["id"])
    if refused:
        return api_error(refused, 403)
    live = pocket_worlds.live(world["id"])
    spec = pocket_worlds.map_of(world, wanted) or pocket_worlds.map_of(world, live["map"])
    on_live = spec["id"] == live["map"]
    left = max(1, round((live["ends"] - time.time()) / 60))
    playing = game_registry.world_status(world["id"])["players"]
    plan = security.sign({"plan": 1, "uid": uid, "world": world["id"], "inst": 1, "area": spec["id"],
                          "fresh": False}, PLAN_TTL)
    return api_ok(
        plan=plan, instance=1, fresh=False, pocket=True, live=live,
        area={"id": spec["id"], "name": spec["name"], "blurb": spec["blurb"], "kind": "", "script": "",
              "img": worlds.thumb_url(world["id"], spec["id"])},
        round={"count": playing, "max": 0, "round": 1, "phase": "live" if on_live else "",
               "summary": ("Live map \u00b7 the next in %d min" % left) if on_live else "Your pick",
               "wave": 0, "captures": None, "area_round": 0, "rounds_per_area": 0},
        world={"id": world["id"], "name": world["name"], "genre": world["genre"],
               "round_label": world["round_label"], "teams": 0, "max_players": 0},
        reel=worlds.reel(world), go="/%s?map=%s" % (world["id"], spec["id"]))
