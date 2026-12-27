"""Which side of the site a visitor sees: ``touch`` or ``desk``.

The desktop worlds want a keyboard and a mouse and the pocket worlds want
thumbs, so the server has to know which it is talking to before it writes the
page.  In order:

1. ``?device=touch`` or ``?device=desk`` on any address -- the owner's
   switch, for looking at either side from anywhere.  It is remembered for a
   day; ``?device=auto`` forgets it.
2. the ``bh_device`` cookie, which is that choice, or the page's own
   correction (below)
3. what the browser says about itself: ``Sec-CH-UA-Mobile``, then the
   User-Agent

An iPad's Safari calls itself a Mac, and a big Android tablet asks for the
desktop site as a Linux computer; no header gives either away.  So the head
of every page carries a few lines of script (templates/partials/device.html)
that look for a touch screen with nothing finer attached, and when the server
guessed ``desk`` for one of those they store the cookie and load the page
once more, before anything is drawn.
"""
from __future__ import annotations

import re

COOKIE = "bh_device"
#: Not for longer: an address with ``?device=`` in it gets copied and sent on,
#: and whoever opens it has no idea why the site has changed sides.
COOKIE_AGE = 24 * 3600
TOUCH, DESK = "touch", "desk"

#: Phones and tablets by name.  "Mobi" is what nearly every phone browser
#: says (Mobile Safari, Opera Mobi, IEMobile, Firefox's "Mobile; rv:");
#: Android alone covers its tablets, which do not say it; CriOS, FxiOS and
#: EdgiOS only exist on an iPhone or an iPad, whatever else they claim.
#: ("Tablet" on its own is not here: old Internet Explorers on ordinary
#: computers carry "Tablet PC".)
_TOUCH_AGENT = re.compile(
    r"Mobi|iPhone|iPad|iPod|Android|CriOS|FxiOS|EdgiOS|Silk/|Kindle|KF[A-Z]{2,5}\b"
    r"|Windows Phone|Opera Mini|BlackBerry|BB10|PlayBook|webOS|OpenHarmony|\(Tablet;", re.I)
#: ...and the televisions and set-top boxes among the Androids: no thumbs.
_NOT_TOUCH = re.compile(r"\bTV\b|SmartTV|BRAVIA|\bAFT[A-Z]|GoogleTV|CrKey", re.I)


def asked(req) -> str:
    """The side this very request asks for with ``?device=``, or ""."""
    value = str(req.query.get("device") or "").strip().lower()
    return value if value in (TOUCH, DESK) else ""


def kind(req) -> str:
    """``touch`` or ``desk`` for this request."""
    choice = asked(req)
    if not choice and str(req.query.get("device") or "").strip().lower() != "auto":
        choice = str(req.cookies.get(COOKIE) or "").strip().lower()
    if choice in (TOUCH, DESK):
        return choice
    if req.headers.get("sec-ch-ua-mobile", "").strip() == "?1":
        return TOUCH
    # "?0" settles nothing: an Android tablet sends it too
    agent = req.headers.get("user-agent", "")
    return TOUCH if _TOUCH_AGENT.search(agent) and not _NOT_TOUCH.search(agent) else DESK


def touch_device(req) -> bool:
    """Is this a phone or a tablet (as far as anybody can tell)?"""
    return kind(req) == TOUCH


def remember(req, resp):
    """Keep a ``?device=`` choice in this browser's cookie (called for every
    response, so the switch works on any page).  Readable by the page: the
    script in its head leaves a choice alone."""
    choice = asked(req)
    if choice:
        resp.set_cookie(COOKIE, choice, max_age=COOKIE_AGE, http_only=False)
    elif str(req.query.get("device") or "").strip().lower() == "auto":
        resp.delete_cookie(COOKIE)
    return resp
