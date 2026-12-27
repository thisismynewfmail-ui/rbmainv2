"""World browser, world detail pages and the in-browser Game View.

The pocket worlds, which are played on a phone, have their own game pages
(app/pocket/views.py); what is here for a world by its id -- its page, its
pictures, votes and favourites, where Load would go -- answers for both kinds.
"""
from __future__ import annotations

import re

from .. import config, db, security
from ..game import admin_tools
from ..game import registry as game_registry
from ..http import router as R
from ..http.router import Request
from ..models import avatars, pocket_worlds, users, worlds
from ..pocket import scores as pocket_scores
from .base import api_error, api_ok, login_required, render, router


def _world_rows(viewer_id: int = 0):
    rows = []
    favourites = set(worlds.favourites_of(viewer_id)) if viewer_id else set()
    for world in worlds.all_worlds():
        status = game_registry.world_status(world["id"])
        stats = worlds.stats(world["id"])
        rows.append({
            "world": world,
            "status": status,
            "stats": stats,
            "favourite": world["id"] in favourites,
            "vote": worlds.user_vote(world["id"], viewer_id) if viewer_id else 0,
        })
    rows.sort(key=lambda r: (-r["status"]["players"], -r["stats"]["visits"]))
    return rows


@router.get("/worlds")
def world_browser(req: Request):
    viewer = int(req.user["id"]) if req.user else 0
    return render(req, "worlds.html", rows=_world_rows(viewer),
                  total_players=game_registry.total_players(),
                  total_visits=worlds.total_visits())


@router.get("/worlds/<world_id>")
def world_detail(req: Request, world_id: str = ""):
    world = worlds.find(world_id)
    if world is None:
        return R.not_found("That world does not exist.")
    viewer = int(req.user["id"]) if req.user else 0
    status = game_registry.world_status(world_id)
    # Who is playing right now, and who visited lately, are public lists:
    # child accounts (app/family) are left off them.
    from ..family import children as family_children
    kids = family_children.directory.ids()
    players = [p for p in game_registry.players_in(world_id, 60)
               if int(p.get("user_id", 0) or 0) not in kids]
    pocket = worlds.is_pocket(world)
    return render(req, "world_detail.html", world=world, status=status,
                  # a pocket world's live map, how many minutes one lasts,
                  # and its maps' names by id
                  live=pocket_worlds.live(world_id) if pocket else None,
                  live_minutes=pocket_worlds.ROTATE // 60,
                  map_names={m["id"]: m["name"] for m in world["maps"]} if pocket else {},
                  stats=worlds.stats(world_id),
                  favourite=worlds.is_favourite(world_id, viewer) if viewer else False,
                  vote=worlds.user_vote(world_id, viewer) if viewer else 0,
                  leaderboard=worlds.leaderboard(
                      world_id, 10, pocket_scores.hidden_from(viewer) if pocket else ()),
                  players=players,
                  recent_visits=db.rows_to_dicts(db.query(
                      "SELECT v.created_at, u.username FROM world_visits v"
                      " JOIN users u ON u.id=v.user_id WHERE v.world_id=?"
                      " AND v.user_id NOT IN (SELECT user_id FROM family_children)"
                      " ORDER BY v.id DESC LIMIT 10", (world_id,))))


def _game_view(req: Request, world_id: str):
    world = worlds.get(world_id)
    if world is None:
        return R.not_found("That world does not exist.")
    if req.user is None:
        return R.redirect("/login?next=/%s" % world_id)
    return render(req, "game.html", world=world,
                  avatar=avatars.descriptor(int(req.user["id"]),
                                            req.user["username"]),
                  status=game_registry.world_status(world_id),
                  # bindings travel with the account, so they are on the page
                  # before the first frame rather than a fetch behind it
                  controls=users.controls_of(req.user),
                  instance=req.query.get("instance", ""),
                  # the join shuffle's signed plan (checked again by the join)
                  plan=_plan_param(req.query.get("plan", "")),
                  # the admin dashboard's Instances tab joins a round exactly
                  # (pinned): admins only, and nothing on the site links it
                  pin=bool(req.user["is_admin"]) and req.query.get("pin") == "1")


def _plan_param(raw: str) -> str:
    """A plan token as it came in the Game View's URL, if it looks like one
    (it is only trusted once the join has checked its signature)."""
    raw = str(raw or "")
    return raw if 0 < len(raw) <= 2048 and re.fullmatch(r"[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+", raw) else ""


def register_world_routes() -> None:
    """Each world gets its own top level page, e.g. /burger_tycoon."""
    for world in worlds.all_worlds():
        world_id = world["id"]

        def handler(req: Request, _wid=world_id):
            return _game_view(req, _wid)

        handler.__name__ = "game_view_%s" % world_id
        router.add("/%s" % world_id, handler, ("GET",),
                   name="game_%s" % world_id)
        router.add("/play/%s" % world_id, handler, ("GET",),
                   name="play_%s" % world_id)


#: How long a join plan (the map the shuffle landed on) holds good.
PLAN_TTL = 180


@router.get("/api/worlds/<world_id>/maps")
def world_maps(req: Request, world_id: str = ""):
    """The pictures the join shuffle spins through, so a card can load them
    while the pointer is still on its way to the Load button."""
    world = worlds.find(world_id)
    if world is None:
        return api_error("Unknown world.", 404)
    return api_ok(reel=worlds.reel(world))


@router.post("/api/game/destination")
@login_required
def join_destination(req: Request):
    """Where Load is about to put this player: the instance, the map it is
    on and how the round there stands -- plus a signed plan the Game View
    hands back to ``/api/game/join``, so the join lands exactly where the
    shuffle did (a fresh round is opened on the map it showed)."""
    data = req.data()
    world_id = str(data.get("world_id", ""))
    world = worlds.find(world_id)
    if world is None:
        return api_error("Unknown world.", 404)
    if not worlds.is_pocket(world) and game_registry.backend_for(world_id) is None:
        return api_error("That world's server is still starting up. Try again "
                         "in a moment.", 503)
    uid = int(req.user["id"])
    if not db.rate_limit("dest:%d" % uid, 40, 300):
        return api_error("You are joining servers too quickly.")
    if worlds.is_pocket(world):
        from ..pocket import views as pocket_views
        return pocket_views.destination(req, world, str(data.get("map", "") or ""))
    from ..family import guard as family_guard
    refused = family_guard.check_join(uid, world_id)
    if refused:
        return api_error(refused, 403)
    requested = str(data.get("instance", "") or "")
    dest = game_registry.destination(world_id, int(requested) if requested.isdigit() else None, uid)
    if dest is None:
        return api_error("Unknown world.", 404)
    area = next((a for a in (world.get("areas") or []) if a["id"] == dest["area"]), None)
    plan = security.sign({"plan": 1, "uid": uid, "world": world_id,
                          "inst": int(dest["instance"]), "area": dest["area"],
                          "fresh": bool(dest["fresh"])}, PLAN_TTL)
    return api_ok(plan=plan, instance=int(dest["instance"]), fresh=bool(dest["fresh"]),
                  area={"id": area["id"], "name": area["name"], "blurb": area.get("blurb", ""),
                        "img": worlds.thumb_url(world_id, area["id"]),
                        "kind": worlds.area_kind(world, area),
                        "script": area.get("script") or world.get("thumb_script") or ""}
                  if area else None,
                  round={"count": dest["count"], "max": dest["max"], "round": dest["round"],
                         "phase": dest["phase"], "summary": dest["summary"],
                         "wave": dest["wave"], "captures": dest["captures"],
                         "area_round": dest["area_round"],
                         "rounds_per_area": dest["rounds_per_area"]},
                  world={"id": world_id, "name": world["name"], "genre": world.get("genre", ""),
                         "round_label": world.get("round_label", ""),
                         "teams": int(world.get("team_count", 2) or 0),
                         "max_players": int(world.get("max_players") or 0)},
                  reel=worlds.reel(world),
                  go="/%s?instance=%d&plan=%s" % (world_id, int(dest["instance"]), plan))


def _join_plan(raw: str, uid: int, world_id: str):
    """A plan from ``/api/game/destination``, if it is this player's, for
    this world, and still good."""
    plan = security.unsign(raw) if raw else None
    if not plan or plan.get("plan") != 1:
        return None
    if int(plan.get("uid", 0) or 0) != uid or plan.get("world") != world_id:
        return None
    if int(plan.get("inst", 0) or 0) <= 0:
        return None
    return plan


@router.post("/api/game/join")
@login_required
def join_ticket(req: Request):
    data = req.data()
    world_id = str(data.get("world_id", ""))
    if worlds.is_pocket(world_id):
        # its game runs in the phone: there is no server of it to join
        return api_error("%s is played on a phone or a tablet. Open /%s there!"
                         % (worlds.find(world_id)["name"], world_id))
    world = worlds.get(world_id)
    if world is None:
        return api_error("Unknown world.", 404)
    backend = game_registry.backend_for(world_id)
    if backend is None:
        return api_error("That world's server is still starting up. Try again "
                         "in a moment.", 503)
    uid = int(req.user["id"])
    if not db.rate_limit("join:%d" % uid, 40, 300):
        return api_error("You are joining servers too quickly.")
    # the map the join shuffle landed on (a fresh round is opened on it)
    plan = _join_plan(str(data.get("plan", "") or ""), uid, world_id)
    plan_area = str(plan.get("area") or "") if plan else ""
    if plan_area not in [a["id"] for a in (world.get("areas") or [])]:
        plan_area = ""
    # A child account's family rules (app/family): play-time limit, quiet
    # hours, worlds their parent has switched off, a paused account.
    from ..family import guard as family_guard
    refused = family_guard.check_join(uid, world_id)
    if refused:
        return api_error(refused, 403)
    # One live game session per account.  If this player is already in a
    # world -- the same one in another tab, or a different one entirely --
    # that session is pulled first, so the two windows can never both be
    # holding the same character.  This happens before the ticket exists, so
    # the older instance is gone by the time the new socket opens.
    previous = game_registry.drop_user_everywhere(
        uid, "You started playing in another window.")
    if previous:
        db.audit(uid, "game.takeover", world_id, {"dropped": previous})
    # The ticket goes in the socket URL, so it carries the avatar by
    # reference -- item ids, not models -- and the host rebuilds the models
    # from the catalogue (avatars.compact / avatars.expand).
    avatar = avatars.compact(avatars.descriptor(uid, req.user["username"]))
    ticket = security.sign({
        "uid": uid,
        "name": req.user["username"],
        "world": world_id,
        "avatar": avatar,
        "admin": bool(req.user["is_admin"]),
        # the in-game Admin Tools (app/game/admin_tools.py): admin_system only
        "tools": admin_tools.allowed_user(req.user),
        # a child's chat setting, for the host's Safe Chat (None for others)
        "fam": family_guard.ticket_flags(uid),
        # an admin joining one particular round from the dashboard's
        # Instances tab is seated in it even when it is full
        "pin": bool(req.user["is_admin"]) and bool(data.get("pin"))
        and str(data.get("instance", "") or "").isdigit(),
        # the map the shuffle showed: the host opens a fresh round on it
        # (a round that is already running stays where it is)
        "area": plan_area,
    }, config.GAME_TICKET_TTL)
    instance = str(data.get("instance", "") or "")
    if plan:
        instance = str(int(plan["inst"]))
    # Where to seat them.  With bots about, the director picks: another
    # real player's round first, then a sleeping bot round (woken now,
    # mid-game, before the socket opens), then a fresh one.
    from ..bots import director as bot_director
    director = bot_director.running()
    # a fresh round the shuffle already numbered is the host's to open; the
    # director is not asked again (it does not know the number yet)
    if director is not None and not (plan and plan.get("fresh")):
        try:
            chosen = director.place_human(world_id, int(instance) if instance.isdigit()
                                          else None, uid)
        except Exception:
            import traceback
            traceback.print_exc()
            chosen = None
        # with a plan, the round it named is the one: the director has only
        # made room in it (a round gone back to sleep since is opened afresh
        # on the plan's map rather than swapped for a different one)
        if chosen and not plan:
            instance = str(int(chosen))
    ws_path = "/ws/game/%s?ticket=%s" % (world_id, ticket)
    if instance.isdigit():
        ws_path += "&instance=%s" % instance
    db.audit(uid, "game.join", world_id)
    return api_ok(ticket=ticket, ws=ws_path, world=world,
                  status=game_registry.world_status(world_id))


@router.get("/api/game/controls")
@login_required
def get_controls(req: Request):
    """This account's key bindings and aim settings."""
    return api_ok(controls=users.controls_of(req.user))


@router.post("/api/game/controls")
@login_required
def save_controls(req: Request):
    """Store the bindings the pause menu just changed.

    Everything is validated on the way in -- unknown actions dropped, key
    codes checked, numbers clamped to the same range the sliders offer -- so
    a hand-rolled POST cannot put anything in the column that the game (or a
    later template render) would not expect to find there.
    """
    data = req.data()
    payload = data.get("controls") if isinstance(data.get("controls"), dict) else data
    stored = users.set_controls(int(req.user["id"]), payload)
    return api_ok(controls=stored)


@router.get("/api/worlds/status")
def worlds_status(req: Request):
    payload = {}
    for world in worlds.both_kinds():
        status = game_registry.world_status(world["id"])
        stats = worlds.stats(world["id"])
        payload[world["id"]] = {
            "players": status["players"],
            "instances": status["instances"],
            "online": status["online"],
            "capacity": world["max_players"],
            "visits": stats["visits"],
            "rating": stats["rating"],
            "instance_list": [
                {"id": i["id"], "count": i["count"], "max": i["max"],
                 "phase": i.get("phase", ""), "round": i.get("round", 1)}
                for i in status.get("instance_list", [])],
            "instances_hidden": status.get("instances_hidden", 0),
        }
        if worlds.is_pocket(world):
            # the map every phone is on, and when it changes
            payload[world["id"]]["live"] = pocket_worlds.live(world["id"])
    return api_ok(worlds=payload, total=game_registry.total_players())


@router.post("/api/worlds/vote")
@login_required
def world_vote(req: Request):
    data = req.data()
    world_id = str(data.get("world_id", ""))
    if worlds.find(world_id) is None:
        return api_error("Unknown world.")
    stats = worlds.vote(world_id, int(req.user["id"]),
                        str(data.get("vote", "up")) == "up")
    return api_ok(stats=stats,
                  vote=worlds.user_vote(world_id, int(req.user["id"])))


@router.post("/api/worlds/favourite")
@login_required
def world_favourite(req: Request):
    world_id = str(req.data().get("world_id", ""))
    if worlds.find(world_id) is None:
        return api_error("Unknown world.")
    state = worlds.toggle_favourite(world_id, int(req.user["id"]))
    return api_ok(favourite=state, stats=worlds.stats(world_id))
