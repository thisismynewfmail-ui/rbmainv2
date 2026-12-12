"""Sign up, sign in, sign out and account settings."""
from __future__ import annotations

from .. import config, db
from ..http import router as R
from ..http.router import Request
from ..models import users
from .base import (api_error, api_ok, flash_redirect, login_required,
                   remember_theme, remember_ui, render, router, ui_cookie)

SAFE_NEXT_PREFIXES = ("/",)


def _safe_next(value: str) -> str:
    if not value or not value.startswith("/") or value.startswith("//"):
        return "/"
    return value


@router.route("/login", ("GET", "POST"))
def login(req: Request):
    if req.user is not None and req.method == "GET":
        return R.redirect("/")
    next_url = _safe_next(req.query.get("next", "/"))
    if req.method == "GET":
        return render(req, "login.html", next_url=next_url, error="")
    form = req.data()
    username = str(form.get("username", "")).strip()
    password = str(form.get("password", ""))
    ip = req.remote_addr
    # Two limits: a tight one per account (that is what stops brute forcing)
    # and a loose one per address, so a whole household behind one router --
    # or a test run -- does not lock itself out.
    if not db.rate_limit("login:user:%s" % username.lower()[:40], 12, 300):
        return render(req, "login.html", next_url=next_url,
                      error="Too many attempts for that account. Wait a minute.")
    if not db.rate_limit("login:ip:%s" % ip, 150, 300):
        return render(req, "login.html", next_url=next_url,
                      error="Too many attempts from this address. Wait a minute.")
    try:
        user = users.authenticate(username, password)
    except users.AuthError as exc:
        # A parent who typed their family account into the players' sign-in
        # goes on to their dashboard: the two share one username namespace,
        # so the name cannot mean anybody else.
        from ..family import accounts as family_accounts
        from ..family import views as family_views
        parent = family_accounts.try_authenticate(username, password)
        if parent is not None:
            return family_views.sign_parent_in(parent, req)
        db.audit(None, "auth.fail", username, {"ip": ip})
        return render(req, "login.html", next_url=next_url, error=str(exc),
                      status=401)
    # a browser signing in again (a stale sign-in tab, or another account)
    # hands back the session it held rather than leaving it live
    if req.session:
        users.end_session(req.session["token"])
    session = users.start_session(int(user["id"]),
                                  req.headers.get("user-agent", ""), ip)
    db.audit(int(user["id"]), "auth.login", user["username"], {"ip": ip})
    response = R.redirect(_safe_next(str(form.get("next", next_url))))
    response.set_cookie(config.SESSION_COOKIE, session["token"],
                        max_age=config.SESSION_TTL)
    return response


@router.route("/register", ("GET", "POST"))
def register(req: Request):
    if req.user is not None and req.method == "GET":
        return R.redirect("/")
    if req.method == "GET":
        return render(req, "register.html", error="", username="")
    form = req.data()
    username = str(form.get("username", "")).strip()
    password = str(form.get("password", ""))
    confirm = str(form.get("confirm", ""))
    if not db.rate_limit("register:%s" % req.remote_addr, 20, 3600):
        return render(req, "register.html", username=username,
                      error="Too many accounts created from here recently.")
    if password != confirm:
        return render(req, "register.html", username=username,
                      error="Those passwords do not match.")
    try:
        user = users.create_user(username, password)
    except users.AuthError as exc:
        return render(req, "register.html", username=username, error=str(exc))
    # the interface a new account starts with: what this device already
    # chose, otherwise the site's default (config.DEFAULT_UI) -- so the
    # account's "Modern look" switch is set from its first page
    users.set_ui(int(user["id"]), ui_cookie(req) or config.DEFAULT_UI)
    session = users.start_session(int(user["id"]),
                                  req.headers.get("user-agent", ""),
                                  req.remote_addr)
    response = R.redirect("/avatar?welcome=1")
    response.set_cookie(config.SESSION_COOKIE, session["token"],
                        max_age=config.SESSION_TTL)
    return response


@router.route("/logout", ("GET", "POST"))
def logout(req: Request):
    if req.session:
        users.end_session(req.session["token"])
    response = R.redirect("/login")
    response.delete_cookie(config.SESSION_COOKIE)
    return response


@router.route("/settings", ("GET", "POST"))
@login_required
def settings(req: Request):
    user = req.user
    if req.method == "GET":
        return render(req, "settings.html", error="", ok="")
    form = req.data()
    action = str(form.get("action", ""))
    if action == "profile":
        users.update_profile(int(user["id"]), str(form.get("blurb", "")),
                             str(form.get("location", "")))
        return flash_redirect("/settings", "Profile updated.")
    if action == "theme":
        theme = users.set_theme(int(user["id"]), str(form.get("theme", "auto")))
        return remember_theme(
            flash_redirect("/settings", "Appearance saved."), theme)
    if action == "ui":
        # the no-JavaScript way to flip the "M" (modern) interface
        ui = users.set_ui(int(user["id"]), str(form.get("ui", "")))
        return remember_ui(
            flash_redirect("/settings", "Appearance saved."), ui)
    if action == "password":
        from ..family import guard as family_guard
        if not family_guard.may_change_password(int(user["id"])):
            return flash_redirect("/settings", "Your grown-up looks after your "
                                  "password -- ask them if you need a new one.", "bad")
        try:
            users.change_password(int(user["id"]),
                                  str(form.get("current", "")),
                                  str(form.get("new", "")))
        except users.AuthError as exc:
            return flash_redirect("/settings", str(exc), "bad")
        response = R.redirect("/login?msg=Password%20changed.%20Sign%20in%20again.")
        response.delete_cookie(config.SESSION_COOKIE)
        return response
    return flash_redirect("/settings", "Nothing to do.", "bad")


@router.post("/api/settings/theme")
@login_required
def api_theme(req: Request):
    """Store the light/dark choice on the account.

    The account copy is what makes a phone and a desktop agree.  The same
    response also re-stamps the device cookie, so the choice is already on
    the wire for the next page load and survives a restart of the server
    (and a signed-out visit) without needing JavaScript to have run.
    """
    theme = users.set_theme(int(req.user["id"]),
                            str(req.data().get("theme", "auto")))
    return remember_theme(api_ok(theme=theme), theme)


@router.post("/api/settings/ui")
def api_ui(req: Request):
    """The "M" button: classic or modern interface.

    Signed in, the choice is stored on the account so it follows the player
    between devices.  Signed out it still answers -- the cookie it re-stamps
    is the whole of the setting for a visitor (or a parent, whose account
    lives elsewhere) -- so the button works for everybody.
    """
    ui = str(req.data().get("ui", "")).strip().lower()
    if ui not in users.UI_MODES:
        ui = ""
    if req.user is not None:
        ui = users.set_ui(int(req.user["id"]), ui)
    return remember_ui(api_ok(ui=ui), ui)
