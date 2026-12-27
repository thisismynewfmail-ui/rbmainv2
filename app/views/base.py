"""Shared view plumbing: the router, auth decorators and template context."""
from __future__ import annotations

import functools
import logging
import time
from typing import Any, Callable, Dict, Optional

from .. import config, security
from ..http import router as R
from ..http import templating
from ..http.router import Request, Response
from ..models import pets, users
from ..pocket import device as pocket_device
from ..social import friends, messages

router = R.Router()

# The seasonal skin (app/models/season.py) is read by head.html and foot.html.
# A page rendered without the base context -- an error page, say -- still has
# to find the name, so it defaults to "no season" here.
templating.register_global("season", None)
# The same goes for the Pet Zone tab, which only a pet owner sees.
templating.register_global("nav_pet", False)
# ...and the family play-time strip, which only a child account sees.
templating.register_global("family_kid", None)
# ...and which side of the site it is, a phone's or a computer's.
templating.register_global("device", pocket_device.DESK)
# A world's rendered pictures (tools/thumbstudio): its card, at full size and
# card size, and its maps' -- "" for one not rendered (the page draws the live
# diorama instead).
from ..models import worlds as _worlds  # noqa: E402
templating.register_global("thumb_url", _worlds.thumb_url)
templating.register_global("thumb_small", _worlds.thumb_small)


def flash_redirect(location: str, message: str = "", kind: str = "ok") -> Response:
    if message:
        sep = "&" if "?" in location else "?"
        location = "%s%smsg=%s&kind=%s" % (
            location, sep, _quote(message), kind)
    return R.redirect(location)


def _quote(value: str) -> str:
    from urllib.parse import quote
    return quote(value, safe="")


def current_flash(req: Request) -> Optional[Dict[str, str]]:
    message = req.query.get("msg")
    if not message:
        return None
    return {"text": security.clean_text(message, 240, False),
            "kind": "bad" if req.query.get("kind") == "bad" else "ok"}


TICKER_CACHE = {"at": 0.0, "text": ""}


def site_ticker() -> str:
    """Rolling headline strip in the site header (refreshed once a minute).

    It reports finds, not receipts: an Unusual pull or an uncommon-or-better
    item turning up is news, somebody buying a plain tee-shirt is not.  The
    strip always carries at least the standing lines, so it never scrolls
    through empty space.
    """
    if time.time() - TICKER_CACHE["at"] < 60 and TICKER_CACHE["text"]:
        return TICKER_CACHE["text"]
    from ..game import registry as game_registry
    from ..models import inventory, users, worlds
    from ..social import feed
    bits = []
    stats = feed.stats_snapshot()
    bits.append("%d noogers registered" % stats["users"])
    playing = game_registry.total_players()
    if playing:     # "0 players in game right now" is not news
        bits.append("%d player%s in game right now" % (playing, "" if playing == 1 else "s"))
    bits.append("%d place visits logged" % stats["visits"])
    # New sign-ups are the friendliest thing on the strip, so they lead.
    now = time.time()
    for row in users.recent(4):
        if str(row.get("username") or "").lower().startswith("test_"):
            continue    # the test tools' throwaway accounts are not news
        age = now - int(row.get("created_at") or 0)
        if age < 7 * 86400:
            bits.append("WELCOME %s \u2014 joined %s"
                        % (row["username"], ago(row["created_at"])))
        else:
            bits.append("%s is one of the newest noogers here" % row["username"])
    from ..models import crates
    for event in crates.active_events():
        bits.append("EVENT: %s is on -- %d day%s left to unbox the %s"
                    % (event["name"], event["seconds_left"] // 86400,
                       "" if event["seconds_left"] // 86400 == 1 else "s",
                       crates.SERIES.get(event.get("series", ""), {}).get("name")
                       or "event crate")
                    if event["ends"] else "EVENT: %s is on" % event["name"])
    for row in crates.recent_openings(6):
        if row["tier"] == "unusual":
            bits.append("%s UNBOXED an UNUSUAL %s (%s)!"
                        % (row["username"], row["name"], row["effect_name"]))
        elif row["grade"] in ("legendary", "mythic"):
            bits.append("%s just unboxed the %s %s"
                        % (row["username"], row["grade_label"].lower(), row["name"]))
    for row in inventory.unusual_showcase(3):
        bits.append("%s owns an UNUSUAL %s (%s)"
                    % (row["username"], row["name"], row["effect_name"]))
    for row in inventory.notable_finds(4):
        bits.append("%s now owns the %s %s"
                    % (row["username"], row["rarity"], row["name"]))
    for world in worlds.all_worlds():
        status = game_registry.world_status(world["id"])
        if status["players"]:
            bits.append("%s: %d playing across %d instance%s"
                        % (world["name"], status["players"], status["instances"],
                           "" if status["instances"] == 1 else "s"))
    pocketed = game_registry.pocket_players()
    if pocketed:
        bits.append("%d playing the Pocket Worlds on phones and tablets" % pocketed)
    bits.append("Hats come out of crates now -- every crate can be an Unusual")
    bits.append("New here? You start with 2,000 Noogets: a crate and a key are 1,000")
    text = "  \u2022  ".join(bits)
    TICKER_CACHE["at"] = time.time()
    TICKER_CACHE["text"] = text
    return text


# The theme is remembered in three independent places on purpose: the
# account row (so a phone and a desktop agree), a cookie (so the server can
# stamp the right data-theme on the very first byte of HTML, and so the
# choice outlives a restart even for a visitor who never signs in) and
# localStorage (so it still works when cookies are refused).  Losing any one
# of them does not lose the setting.
THEME_COOKIE = "bh_theme"
THEME_COOKIE_AGE = 365 * 24 * 3600


def theme_for(req: Request) -> str:
    """The theme this request should be rendered in.

    An account that has actually chosen light or dark wins, because that is
    the choice that is meant to follow the player between devices.  Anything
    still on ``auto`` -- every signed-out visitor, and any account that has
    not picked -- falls back to what this browser last chose.
    """
    choice = users.theme_of(req.user) if req.user else "auto"
    if choice != "auto":
        return choice
    cookie = (req.cookies.get(THEME_COOKIE) or "").strip().lower()
    return cookie if cookie in ("light", "dark") else "auto"


def remember_theme(resp: Response, theme: str) -> Response:
    """Mirror a theme change onto the device cookie.

    ``auto`` means "stop overriding", so it clears the cookie rather than
    storing the word -- otherwise an account that deliberately went back to
    following the operating system would keep being dragged to whatever the
    browser last had.
    """
    if theme in ("light", "dark"):
        resp.set_cookie(THEME_COOKIE, theme, max_age=THEME_COOKIE_AGE,
                        http_only=False)
    else:
        resp.delete_cookie(THEME_COOKIE)
    return resp


# The interface -- "classic" or "modern" (the "M" button beside the dark-mode
# toggle) -- is remembered the same three ways as the theme: on the account
# (prefs.ui), in a cookie the server reads so the first byte of HTML already
# carries data-ui, and in localStorage for a browser that refuses cookies.
# It is independent of the theme: modern has a dark-ish palette (its "auto")
# and a light one, chosen by the same dark-mode toggle.
UI_COOKIE = "bh_ui"
UI_COOKIE_AGE = 365 * 24 * 3600


def ui_cookie(req: Request) -> str:
    """This device's own interface choice, or "" if it never made one."""
    cookie = (req.cookies.get(UI_COOKIE) or "").strip().lower()
    return cookie if cookie in users.UI_MODES else ""


def ui_choice(req: Request) -> str:
    """The interface somebody actually chose: the account's when it made
    one, otherwise this browser's cookie; "" when neither did."""
    choice = users.ui_of(req.user) if req.user else ""
    return choice or ui_cookie(req)


def ui_for(req: Request) -> str:
    """The interface this request renders in: the choice, or -- for a first
    visit, or an account that never chose -- the site's default
    (config.DEFAULT_UI).  A browser whose only choice is in localStorage
    gets it from the head script before the first paint."""
    return ui_choice(req) or config.DEFAULT_UI


def remember_ui(resp: Response, ui: str) -> Response:
    """Mirror an interface change onto the device cookie."""
    if ui in users.UI_MODES:
        resp.set_cookie(UI_COOKIE, ui, max_age=UI_COOKIE_AGE, http_only=False)
    else:
        resp.delete_cookie(UI_COOKIE)
    return resp


def sync_ui_cookie(req: Request, resp: Response) -> Response:
    """Bring this device's cookie into line with the signed-in account.

    The account's own choice wins on every page it renders (``ui_for``), but
    some pages only ever read the cookie: the family pages, which answer to
    a parent rather than to a player, and every page once the player signs
    out.  A cookie left over from before -- or none at all, on a browser
    that signed in to an account that chose on another device -- would have
    those pages read the other way, so one browser showed two interfaces.
    Re-stamping the cookie whenever the two disagree lets the device adopt
    the account's choice.  An account that never chose leaves the device's
    own choice alone."""
    choice = users.ui_of(req.user) if req.user else ""
    if choice and choice != ui_cookie(req):
        remember_ui(resp, choice)
    return resp


def _season(path: str) -> Optional[Dict[str, Any]]:
    """The holiday skin for this page, or None.  Decoration must never take
    a page down with it, so any failure renders the page undressed."""
    try:
        from ..models import season
        return season.current(path=path)
    except Exception:
        logging.getLogger(__name__).exception("season skin failed")
        return None


def _family_banner(user: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not user:
        return None
    try:
        from ..family import guard as family_guard
        return family_guard.banner(user)
    except Exception:
        logging.getLogger(__name__).exception("family banner failed")
        return None


def context(req: Request, **extra: Any) -> Dict[str, Any]:
    user = req.user
    ctx: Dict[str, Any] = {
        "page_title": "Home",
        "page_script": "",
        "extra_scripts": [],
        "search_term": req.query.get("q", ""),
        "ticker": site_ticker(),
        "user": user,
        "csrf": req.session["csrf"] if req.session else "",
        "flash": current_flash(req),
        "now": int(time.time()),
        "path": req.path,
        "nav_unread": messages.unread_count(user["id"]) if user else 0,
        "nav_requests": friends.pending_count(user["id"]) if user else 0,
        "nav_friends": friends.count_friends(user["id"]) if user else 0,
        # the Pet Zone tab: one indexed lookup, and only for a signed-in user
        "nav_pet": pets.owns_any(int(user["id"])) if user else False,
        "is_admin": bool(user and user["is_admin"]),
        "prefs": users.prefs_of(user) if user else dict(users.PREF_DEFAULTS),
        "theme": theme_for(req),
        # "touch" on a phone or a tablet, which is shown the pocket worlds,
        # "desk" on a computer (app/pocket/device.py); <html data-device>
        "device": pocket_device.kind(req),
        # "classic", "modern", or "" (never chosen: renders classic)
        "ui": ui_for(req),
        "ui_chosen": ui_choice(req),
        "ui_default": config.DEFAULT_UI,
        # the parents' landing in the look this page is in
        "parent_landing": "/parent_signup_l_m" if ui_for(req) == "modern" else "/parent_signup_l",
        # A child account's own play-time strip (app/family): today's time
        # left and quiet hours.  None for every other account.
        "family_kid": _family_banner(user),
        "season": _season(req.path),
        "fmt_time": fmt_time,
        "fmt_date": fmt_date,
        "fmt_num": fmt_num,
        "ago": ago,
        "to_json": to_json,
    }
    ctx.update(extra)
    return ctx


def render(req: Request, template: str, status: int = 200, /,
           **extra: Any) -> Response:
    return sync_ui_cookie(req, R.template(template, status, **context(req, **extra)))


def login_required(fn: Callable) -> Callable:
    @functools.wraps(fn)
    def wrapper(req: Request, *args, **kwargs):
        if req.user is None:
            if req.wants_json:
                return R.json_response({"ok": False, "error": "Sign in first."},
                                       401)
            return R.redirect("/login?next=%s" % _quote(req.path))
        return fn(req, *args, **kwargs)
    return wrapper


def admin_required(fn: Callable) -> Callable:
    """Non-admins are quietly dropped back to the home page."""
    @functools.wraps(fn)
    def wrapper(req: Request, *args, **kwargs):
        if req.user is None or not req.user["is_admin"]:
            if req.wants_json:
                return R.json_response({"ok": False, "error": "Not found."}, 404)
            return R.redirect("/")
        return fn(req, *args, **kwargs)
    return wrapper


def api_error(message: str, status: int = 400) -> Response:
    return R.json_response({"ok": False, "error": message}, status)


def api_ok(**payload: Any) -> Response:
    payload["ok"] = True
    return R.json_response(payload)


def to_json(value: Any) -> str:
    """JSON safe to embed either in an HTML attribute or inside <script>.

    The template escapes quotes for the attribute case; the replacements here
    stop a value from closing the script tag or breaking a JS string.
    """
    import json
    text = json.dumps(value, separators=(",", ":"), default=str)
    return (text.replace("<", "\\u003c").replace(">", "\\u003e")
                .replace("&", "\\u0026")
                .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))


# ------------------------------------------------------------------ filters

def fmt_num(value: Any) -> str:
    try:
        return "{:,}".format(int(value))
    except (TypeError, ValueError):
        return str(value)


def fmt_date(timestamp: Any) -> str:
    try:
        return time.strftime("%d %b %Y", time.localtime(int(timestamp)))
    except (TypeError, ValueError, OSError):
        return "--"


def fmt_time(timestamp: Any) -> str:
    try:
        return time.strftime("%d %b %Y, %H:%M", time.localtime(int(timestamp)))
    except (TypeError, ValueError, OSError):
        return "--"


def ago(timestamp: Any) -> str:
    try:
        delta = int(time.time()) - int(timestamp)
    except (TypeError, ValueError):
        return "--"
    if delta < 0:
        delta = 0
    if delta < 60:
        return "%d seconds ago" % delta
    if delta < 3600:
        return "%d minute%s ago" % (delta // 60, "" if delta // 60 == 1 else "s")
    if delta < 86400:
        return "%d hour%s ago" % (delta // 3600, "" if delta // 3600 == 1 else "s")
    if delta < 86400 * 30:
        return "%d day%s ago" % (delta // 86400, "" if delta // 86400 == 1 else "s")
    return fmt_date(timestamp)
