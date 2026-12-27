"""Wires the routers, session handling and static files into one dispatcher."""
from __future__ import annotations

import hmac
import time
from typing import Optional

from . import config, db, security
from .http import router as R
from .http.router import Request, Response
from .http.server import Application, serve_static
from .models import users

# importing the view modules registers their routes on the shared router
from .views import base as views_base
from .views import (admin, admin_instances, auth, avatar_view, bots_admin, home,  # noqa: F401
                    internal, market_view, pets_view, profile, social_views, worlds_view)
# Family accounts: the parent landing page, onboarding, dashboards (app/family)
from .family import guard as family_guard
from .family import views as family_views
# ...and their memberships, paid through Stripe (off unless the admin's
# Payments tab switches them on)
from .family import membership as family_membership  # noqa: F401
from .views import payments_admin  # noqa: F401
# The Pocket Worlds, the phones' own games (app/pocket)
from .pocket import device as pocket_device
from .pocket import views as pocket_views

router = views_base.router
worlds_view.register_world_routes()
pocket_views.register_world_routes()

SAFE_METHODS = ("GET", "HEAD")
# /api/stripe/ is Stripe's webhook: no browser, no session, and every
# delivery is checked against its signature instead (app/family/billing.py).
CSRF_EXEMPT_PREFIXES = ("/internal/", "/api/stripe/")
# The sign-in and sign-up forms are filled in by somebody who is not signed
# in, so they never carry a session's token.  A browser that already holds a
# session cookie when one is sent -- a sign-in page left open in a tab, or
# restored from the cache after signing in elsewhere, which phones do all
# the time -- must not have its sign-in refused as a forgery: a cross-site
# post would not carry the (SameSite=Lax) session cookie anyway, so the check
# protected nothing here.  They are rate-limited instead.
SESSIONLESS_FORMS = ("/login", "/register")


def _load_session(req: Request) -> None:
    token = req.cookies.get(config.SESSION_COOKIE, "")
    session = users.get_session(token) if token else None
    if session is None:
        req.session = None
        req.user = None
        return
    user = users.get_by_id(int(session["user_id"]))
    # A child account its parent has paused is signed out wherever it is.
    if user is None or user["is_banned"] or not family_guard.session_ok(user):
        users.end_session(token)
        req.session = None
        req.user = None
        return
    session["token"] = token
    req.session = session
    req.user = user
    last = int(user.get("last_seen") or 0)
    if time.time() - last > 45:
        users.touch(int(user["id"]))


def _csrf_ok(req: Request) -> bool:
    if req.method in SAFE_METHODS:
        return True
    if any(req.path.startswith(prefix) for prefix in CSRF_EXEMPT_PREFIXES):
        return True
    if req.path in SESSIONLESS_FORMS:
        return True
    # The family pages answer to the parent's session, not a player's: a
    # parent and their child can be signed in on one computer at once, and a
    # parent's form must not be judged against the child's token.
    if family_views.is_family_path(req.path):
        return family_views.csrf_ok(req)
    if req.session is None:
        # Unauthenticated POSTs (login / register) are protected by their own
        # rate limits; there is no session state to forge yet.
        return True
    expected = req.session["csrf"]
    supplied = (req.headers.get("x-csrf-token")
                or req.data().get("csrf")
                or req.query.get("csrf") or "")
    return bool(expected) and hmac.compare_digest(str(supplied),
                                                 str(expected))


def dispatch(req: Request) -> Response:
    try:
        return _dispatch(req)
    finally:
        # The thread lives on after this -- waiting on a keep-alive socket
        # or proxying a websocket -- so it hands its database connection
        # back now rather than holding it for as long as the socket stays.
        db.release()


def _dispatch(req: Request) -> Response:
    if req.path.startswith("/static/"):
        return serve_static(str(config.STATIC_DIR), req.path[len("/static/"):],
                            req)
    if req.path == "/favicon.ico":
        return serve_static(str(config.STATIC_DIR), "img/favicon.svg", req)
    _load_session(req)
    if not _csrf_ok(req):
        if req.wants_json:
            return R.json_response(
                {"ok": False, "error": "Your session expired. Reload the page."},
                403)
        return R.error(403, "Security token mismatch -- reload and try again.")
    route, params = router.match(req.method, req.path)
    if route is None:
        if isinstance(params, set):
            return R.error(405, "That address does not accept %s." % req.method)
        if req.wants_json:
            return R.json_response(
                {"ok": False, "error": "There is nothing at %s." % req.path},
                404)
        return R.not_found()
    req.params = params
    response = route.handler(req, **params)
    if isinstance(response, Response):
        if req.method not in SAFE_METHODS:
            response.no_cache()
        # ?device=touch or ?device=desk, on any page, is kept in a cookie
        return pocket_device.remember(req, response)
    if isinstance(response, str):
        return R.html(response)
    return R.error(500, "Handler returned an unexpected value.")


def ws_backend(path: str):
    """Resolve /ws/game/<world_id> to the game host that owns that world."""
    from .game import registry as game_registry
    if not path.startswith("/ws/game/"):
        return None
    world_id = path[len("/ws/game/"):].strip("/")
    if not world_id:
        return None
    try:
        return game_registry.backend_for(world_id)
    finally:
        # This thread goes on to proxy the socket for as long as the player
        # stays: it must not keep a database connection all that time.
        db.release()


def create_app() -> Application:
    return Application(dispatch, ws_backend, str(config.STATIC_DIR))
