#!/usr/bin/env python3
"""The Pocket Worlds' server half: runs, scores, privacy, families, pages.

Needs no server and works in a throwaway data directory:

    python3 tools/pockettests.py            # everything
    python3 tools/pockettests.py runs       # one group (device, live, worlds,
                                            # runs, boards, ghosts, cast,
                                            # saves, sessions, presence,
                                            # family, badges, bots, pages, qr)

The rules are proved with stand-in worlds of the tests' own, slipped into the
registry before anything reads it, so nothing here waits for a game to be
finished; the ``worlds`` group then holds every world that *is* registered to
the shape the site needs of it (howto_readmes/pocket_worlds.txt).

Time is the tests' own too: ``later(seconds)`` moves every clock in the
process on at once, and the ticker is turned by hand.
"""
from __future__ import annotations

import importlib.machinery
import json
import os
import re
import sys
import tempfile
import threading
import time
import traceback
import types

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)

from app import config  # noqa: E402

_tmp = tempfile.mkdtemp(prefix="bh-pockettests-")
config.DATA_DIR = config.Path(_tmp)
config.DB_PATH = config.DATA_DIR / "t.sqlite3"
os.environ["BLOCKHAVEN_BOTS"] = "0"

RESULTS = {"pass": 0, "fail": 0}


def check(cond, label):
    if cond:
        RESULTS["pass"] += 1
    else:
        RESULTS["fail"] += 1
        print("  FAIL  %s" % label)
    return bool(cond)


# ---------------------------------------------------------------- stand-ins
def _stand_in(world_id, name, badges=(), derived=None, **extra):
    """A pocket world module that exists only here."""
    path = "app.models.pocket_worlds." + world_id
    module = types.ModuleType(path)
    module.__spec__ = importlib.machinery.ModuleSpec(path, None)
    module.WORLD = dict({
        "id": world_id, "name": name, "genre": "Test Runner", "added": "2026-12-27",
        "tagline": "Run. Test. Repeat.", "description": "A stand-in for the tests.",
        "colors": ["#3fa04a", "#3f7ae0", "#ffd23a"], "features": ["16 maps"], "howto": [],
        "guide": {"intensity": "gentle", "kind": "Running game", "note": "Only the tests play it."},
        "scripts": ["/static/js/pocket/worlds/%s.js" % world_id],
        "score_rate": 100, "score_burst": 1000,
        "maps": [{"id": "map%02d" % i, "name": "%s %d" % (name, i), "blurb": "Map %d." % i,
                  "twist": "Rule %d" % i, "difficulty": 1, "stars": [500, 1500, 3000]} for i in range(1, 17)],
    }, **extra)
    module.FAMILY = ("pk_" + world_id, {"mesh": "star", "face": "#123456", "ribbon": "#ff0000",
                                        "wing": "#ffffff", "wing_mesh": "wing"})
    module.BADGES, module.DERIVED = list(badges), derived or {}
    sys.modules[path] = module
    return module


RANKS = ["One", "Two", "Three", "Four", "Five", "Six"]
A = _stand_in("zz_alpha", "Alpha Test", badges=[
    ("za_runs", "Alpha Runs", "za_runs", [1, 10, 30, 80, 200, 500], RANKS, "Runs.", "em_trophy", "runs"),
    ("za_coins", "Alpha Coins", "za_coins", [50, 500, 2000, 8000, 20000, 60000], RANKS, "Coins.", "em_star",
     "coins"),
    ("za_combo", "Alpha Combo", "za_combo", [5, 10, 20, 40, 60, 100], RANKS, "Best combo.", "em_bolt", "best combo",
     {"mode": "max"}),
    ("za_maps", "Alpha Maps", "za_maps", [1, 4, 8, 12, 14, 16], RANKS, "Maps won.", "em_compass", "maps")],
    derived={"za_maps": "za_map_"})
B = _stand_in("zz_beta", "Beta Test",
              guide={"intensity": "action", "kind": "Building game", "note": "Only the tests build it."})

from app.models import pocket_worlds  # noqa: E402

REAL = list(pocket_worlds.MODULES)           # the worlds that ship
pocket_worlds.MODULES[:0] = ["zz_alpha", "zz_beta"]

from app import db, security  # noqa: E402

_clock = [0.0]
_real_time = time.time
time.time = lambda: _real_time() + _clock[0]


def later(seconds):
    _clock[0] += seconds


def until(true, seconds=5.0):
    """Give another thread a moment (of real time) to make something so."""
    end = _real_time() + seconds
    while not true() and _real_time() < end:
        time.sleep(0.01)
    return true()


_real = {}


def setup():
    from app import bootstrap
    from app.models import worlds
    from app.pocket import play
    db.init_db()
    bootstrap.sync_catalog()
    worlds.ensure_rows()
    # the ticker is turned by hand; only its own test lets it run
    _real["wake"], play.wake = play.wake, lambda: None


_n = [0]


def player(prefix="Player", name=None):
    from app.models import users
    _n[0] += 1
    return users.create_user(name or "%s%d" % (prefix, _n[0]), "pass1234")


def parent():
    from app.family import accounts
    _n[0] += 1
    name = "Mum%d" % _n[0]
    return accounts.create(name, "longenough1", "Sam", "%s@example.com" % name.lower(),
                           "parent", "America/New_York", -300, {})


def kid(par, age=9, **controls):
    from app.family import children
    _n[0] += 1
    return children.create(par, "Mia", time.gmtime().tm_year - age, "Kid%d" % _n[0], "kidpass9", {}, controls)


def befriend(a, b):
    db.execute("INSERT OR REPLACE INTO friendships(user_low,user_high,requester_id,status,created_at,updated_at)"
               " VALUES(?,?,?,'accepted',?,?)", (min(a["id"], b["id"]), max(a["id"], b["id"]), a["id"], 1, 1))


def refused(fn, status=None):
    """The words of a refusal, or None when there was none."""
    from app.pocket import play
    try:
        fn()
    except play.Refused as exc:
        return str(exc) if status in (None, exc.status) else "status %d: %s" % (exc.status, exc)
    return None


def run(user, score, map_id="map01", world="zz_alpha", after=30, phone="", **extra):
    """One whole run: begin, play for ``after`` seconds, finish."""
    from app.pocket import play
    began = play.begin(user, world, map_id, phone)
    later(after)
    body = {"world": world, "map": map_id, "run": began["run"], "score": score, "won": True, "seconds": after,
            "stats": [], "secret": False, "trace": ""}
    body.update(extra)
    return play.finish(user, body, phone)


def request(method, path, body=None, user=None, headers=None, cookies="", csrf=True):
    """A request through the real dispatcher (no sockets).  ``user`` signs in."""
    from app import webapp
    from app.http.router import Request
    from app.models import users
    head = {"host": "noogblock.test", "user-agent": DESKTOP}
    if user is not None:
        session = _sessions.setdefault(int(user["id"]), users.start_session(int(user["id"])))
        cookies = "; ".join(c for c in ("%s=%s" % (config.SESSION_COOKIE, session["token"]), cookies) if c)
        if csrf and method == "POST":
            head["x-csrf-token"] = session["csrf"]
    if cookies:
        head["cookie"] = cookies
    head.update(headers or {})
    raw = b""
    if body is not None:
        raw = body if isinstance(body, bytes) else json.dumps(body).encode()
        head.setdefault("content-type", "application/json")
    path, _, query = path.partition("?")
    return webapp.dispatch(Request(method, path, query, head, raw, "127.0.0.1"))


def api(method, path, body=None, user=None, **kw):
    response = request(method, path, body, user, **kw)
    out = json.loads(response.body.decode("utf-8"))
    out["status"] = response.status
    return out


def page(response):
    return response.body.decode("utf-8")


_sessions = {}
DESKTOP = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
IPHONE = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko)"
          " Version/17.5 Mobile/15E148 Safari/604.1")
ON_PHONE = {"user-agent": IPHONE}


# ==================================================================== groups
def test_device():
    """Which side of the site a browser is shown."""
    from app.http.router import Request
    from app.pocket import device

    def kind(agent, query="", cookie="", **headers):
        head = {"user-agent": agent}
        head.update({k.replace("_", "-"): v for k, v in headers.items()})
        if cookie:
            head["cookie"] = cookie
        return device.kind(Request("GET", "/", query, head, b"", "127.0.0.1"))

    touch = {
        "iPhone": IPHONE,
        "iPod": "Mozilla/5.0 (iPod touch; CPU iPhone OS 12_5 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148",
        "old iPad": "Mozilla/5.0 (iPad; CPU OS 12_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/12.1 Mobile/15E148 Safari/604.1",
        "Chrome on an iPad asking for desktops": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/131.0 Safari/604.1",
        "Android phone": "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36",
        "Android tablet": "Mozilla/5.0 (Linux; Android 13; SM-X700) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Firefox on Android": "Mozilla/5.0 (Android 14; Mobile; rv:132.0) Gecko/132.0 Firefox/132.0",
        "Firefox on an Android tablet": "Mozilla/5.0 (Android 13; Tablet; rv:132.0) Gecko/132.0 Firefox/132.0",
        "Kindle Fire": "Mozilla/5.0 (Linux; Android 9; KFTRWI) AppleWebKit/537.36 (KHTML, like Gecko) Silk/108.4.6 like Chrome/108.0.5359.128 Safari/537.36",
        "Silk asking for desktops": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Silk/108.4.6 like Chrome/108.0.5359.128 Safari/537.36",
        "Windows Phone": "Mozilla/5.0 (Windows Phone 10.0; Android 6.0.1; Microsoft; Lumia 950) AppleWebKit/537.36 Edge/15.15254",
        "Opera Mini": "Opera/9.80 (J2ME/MIDP; Opera Mini/9.80/37.6283; U; en) Presto/2.12.423 Version/12.16",
        "BlackBerry": "Mozilla/5.0 (BB10; Touch) AppleWebKit/537.10+ (KHTML, like Gecko) Version/10.0.9 Mobile Safari/537.10+",
        "Samsung Internet": "Mozilla/5.0 (Linux; Android 13; SAMSUNG SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) SamsungBrowser/21.0 Chrome/110.0.5481.154 Mobile Safari/537.36",
    }
    desk = {
        "Windows": DESKTOP,
        "Mac (and an iPad's Safari, which nobody can tell from here)": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15",
        "Linux": "Mozilla/5.0 (X11; Linux x86_64; rv:132.0) Gecko/20100101 Firefox/132.0",
        "a Chromebook": "Mozilla/5.0 (X11; CrOS x86_64 14541.0.0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "an old Internet Explorer with Tablet PC": "Mozilla/4.0 (compatible; MSIE 8.0; Windows NT 6.1; Trident/4.0; Tablet PC 2.0)",
        "an Android television": "Mozilla/5.0 (Linux; Android 11; BRAVIA 4K VH2) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "no user agent at all": "",
    }
    for name, agent in touch.items():
        check(kind(agent) == "touch", "touch: %s" % name)
    for name, agent in desk.items():
        check(kind(agent) == "desk", "desk: %s" % name)
    check(kind("Something New/1.0", sec_ch_ua_mobile="?1") == "touch", "Sec-CH-UA-Mobile says it is a phone")
    check(kind(DESKTOP, sec_ch_ua_mobile="?0") == "desk", "...or that it is not")
    check(kind(touch["Android tablet"], sec_ch_ua_mobile="?0") == "touch",
          "an Android tablet says ?0 and is still a tablet")
    check(kind(IPHONE, cookie="bh_device=desk") == "desk" and kind(DESKTOP, cookie="bh_device=touch") == "touch",
          "the cookie beats what the browser says")
    check(kind(DESKTOP, cookie="bh_device=banana") == "desk", "a cookie that is neither is no answer")
    check(kind(DESKTOP, "device=touch", "bh_device=desk") == "touch", "?device= beats the cookie, at once")
    check(kind(IPHONE, "device=auto", "bh_device=desk") == "touch", "?device=auto goes back to looking")
    check(kind(IPHONE, "device=toaster") == "touch", "a nonsense ?device= is ignored")

    # the switch is kept, on any page (one that turns out not to be there, too)
    for path in ("/help", "/worlds", "/parent-signin", "/worlds/nowhere"):
        got = request("GET", path + "?device=touch")
        check(any(c.startswith("bh_device=touch;") and "HttpOnly" not in c for c in got.cookies),
              "?device=touch is remembered from %s, where the page's script can read it" % path)
    check(all("Max-Age=86400;" in c + ";" for c in got.cookies if "bh_device" in c),
          "...for a day: an address with it in gets passed on")
    check(not any("bh_device" in c for c in request("GET", "/help").cookies), "nothing is remembered unasked")
    check(any(c.startswith("bh_device=;")
              for c in request("GET", "/help?device=auto", cookies="bh_device=desk").cookies),
          "?device=auto forgets it")
    # what the page is told, and its own second opinion
    html = page(request("GET", "/help"))
    check('data-device="desk"' in html.split(">", 2)[1] and 'device: "desk"' in html, "the page knows it is a desk")
    check('data-device="touch"' in page(request("GET", "/help", headers=ON_PHONE)).split(">", 2)[1],
          "...or a phone")
    head = html.split("</head>")[0]
    check("bh_device=touch" in head and head.index("bh_device=touch") < head.index('rel="stylesheet"'),
          "the head looks for a touch screen before anything is painted")


def test_live():
    """The live map: the same for everybody, every map before any again."""
    for world in pocket_worlds.defs():
        wid, n = world["id"], len(world["maps"])
        start = pocket_worlds.live(wid, 1_800_000_000)["ends"]
        seen = [pocket_worlds.live(wid, start + k * pocket_worlds.ROTATE + 1) for k in range(n * 6)]
        slot = seen[0]["slot"] % n
        cycles = [[s["map"] for s in seen[i:i + n]] for i in range((n - slot) % n, len(seen) - n + 1, n)]
        check(cycles and all(len(set(c)) == n for c in cycles), "%s: every map comes round once a cycle" % wid)
        check(all(a["map"] != b["map"] for a, b in zip(seen, seen[1:])),
              "%s: never the same map twice running" % wid)
        check(all(a["next"] == b["map"] and a["next_name"] == b["name"] for a, b in zip(seen, seen[1:])),
              "%s: the next map is the next map" % wid)
        check(all(b["ends"] - a["ends"] == pocket_worlds.ROTATE for a, b in zip(seen, seen[1:])),
              "%s: a map lasts eight minutes" % wid)
        t = start + 100
        check(pocket_worlds.live(wid, t) == pocket_worlds.live(wid, t + 300), "%s: it holds still in between" % wid)
    alpha, beta = (pocket_worlds.live(w, 1_800_000_000)["ends"] for w in ("zz_alpha", "zz_beta"))
    check(alpha != beta, "worlds turn over at different moments")
    check(pocket_worlds.live("zz_nowhere") is None, "no such world, no live map")


def _has_picture(emblem):
    """Is there a badge picture by this name?  They are painted by three
    scripts, which either say the whole name or, for the holidays' own, have
    it (less its ``em_``) in the table of icons."""
    def script(name):
        return open(os.path.join(BASE, "static/js/engine", name), encoding="utf-8").read()

    drawn = "".join(script(name) for name in ("textures.js", "world_emblems.js", "pocket_emblems.js"))
    return re.search(r"\b%s\b" % re.escape(emblem), drawn) is not None \
        or re.search(r"^ +%s: function \(t\)" % re.escape(emblem[3:]), drawn, re.M) is not None


#: Modules an author might save half way through: what is in each, and
#: whether the site can show the world all the same.
HALF_WRITTEN = [
    ("", "an empty file", False), ("WORLD = {", "a line cut short", False),
    ("WORLD = None", "no entry", False), ("WORLD = {'name': 'X', 'maps': [{'id': 'a', 'name': 'A'}]}", "no id", False),
    ("WORLD = {'id': 'zz_half', 'name': 'X', 'maps': []}", "no maps", False),
    ("WORLD = {'id': 'zz_half', 'name': 'X', 'maps': [{'id': 'a'}]}", "a map with no name", False),
    ("WORLD = {'id': 'zz_half', 'name': 'X', 'maps': [{'id': 'a', 'name': 'A', 'stars': ['lots']}]}",
     "stars that are not numbers", False),
    ("WORLD = {'id': 'zz_half', 'name': 'X', 'maps': [{'id': 'a', 'name': 'A'}]}", "nothing but a name and a map", True)]


def test_half_written():
    """A slip in one game's data is that game's trouble and nobody else's."""
    import contextlib
    import io
    folder = tempfile.mkdtemp(prefix="bh-half-")
    path = os.path.join(folder, "zz_half.py")
    kept = {m: sys.modules[m] for m in ("app.models.pocket_worlds.zz_alpha", "app.models.pocket_worlds.zz_beta")}
    pocket_worlds.__path__.append(folder)
    pocket_worlds.MODULES.append("zz_half")
    try:
        for text, name, shown in HALF_WRITTEN:
            with open(path, "w") as fh:
                fh.write(text + "\n")
            os.utime(path, (1, len(text)))          # (or Python would trust what it compiled a moment ago)
            said = io.StringIO()
            with contextlib.redirect_stderr(said):
                pocket_worlds.reload()
                sys.modules.update(kept)            # (these two are not in any file)
                ids = pocket_worlds.ids()
            check("zz_alpha" in ids and ("zz_half" in ids) is shown,
                  "%s: %s" % (name, "shown as far as it goes" if shown else "left out, and the others are not"))
            check(shown or "zz_half" in said.getvalue(), "...and the console says whose it was")
            pages = ["/worlds/zz_half", "/zz_half"] if shown else []
            check(all(request("GET", path, headers=ON_PHONE).status in (200, 303)
                      for path in ["/", "/worlds", "/api/worlds/status"] + pages), "...the pages all open (%s)" % name)
    finally:
        pocket_worlds.MODULES.remove("zz_half")
        pocket_worlds.__path__.remove(folder)
        pocket_worlds.reload()
        sys.modules.update(kept)
    check({"zz_alpha", "zz_beta"} <= set(pocket_worlds.ids()) and "zz_half" not in pocket_worlds.ids(),
          "and then everything is as it was")


def test_worlds():
    """Every registered world's module, held to the shape the site needs."""
    from app import webapp
    from app.family import controls
    from app.models import badges, worlds
    test_half_written()
    taken = {r.raw.strip("/").split("/")[0] for r in webapp.router.routes
             if not getattr(r, "name", "").startswith("pocket_")}
    present = [m for m in pocket_worlds.modules() if m.WORLD["id"] not in ("zz_alpha", "zz_beta")]
    loaded = {m.__name__.rsplit(".", 1)[-1] for m in present}
    folder = os.path.join(BASE, "app", "models", "pocket_worlds")
    written = {f[:-3] for f in os.listdir(folder) if f.endswith(".py") and f != "__init__.py"}
    check(written <= set(REAL), "every world module here is listed in MODULES: %s" % sorted(written - set(REAL)))
    check(written & set(REAL) <= loaded, "...and imports: %s" % sorted((written & set(REAL)) - loaded))
    ids = [w["id"] for w in pocket_worlds.defs()]
    check(len(ids) == len(set(ids)), "world ids are unique")
    missing = []
    for module in present:
        w, wid = module.WORLD, module.WORLD["id"]
        check(re.fullmatch(r"[a-z][a-z0-9_]{2,39}", wid) is not None, "%s: a plain id" % wid)
        check(module.__name__.endswith("." + wid), "%s: kept in a module of the same name" % wid)
        check(wid not in worlds.WORLDS_BY_ID and wid not in taken,
              "%s: no desktop world or page has that name" % wid)
        maps = w.get("maps") or []
        check(len(maps) >= 15, "%s: at least fifteen maps (%d)" % (wid, len(maps)))
        check(len({m["id"] for m in maps}) == len(maps) and len({m["name"] for m in maps}) == len(maps),
              "%s: every map has its own id and name" % wid)
        for m in maps:
            label = "%s/%s" % (wid, m.get("id"))
            stars = m.get("stars") or []
            check(re.fullmatch(r"[a-z0-9_]{1,40}", m["id"]) is not None, "%s: a plain id" % label)
            check(m["id"] not in ("card", "reel", "card-640"),
                  "%s: not the name of the world's own picture" % label)
            check(len(stars) == 3 and all(isinstance(s, int) for s in stars) and 0 < stars[0] < stars[1] < stars[2],
                  "%s: three goals, each further than the last" % label)
            check(0 < len(m.get("blurb", "")) <= 200,
                  "%s: a blurb of up to 200 characters (%d)" % (label, len(m.get("blurb", ""))))
            check(0 < len(m.get("twist", "")) <= 90,
                  "%s: a twist of up to 90 characters (%d)" % (label, len(m.get("twist", ""))))
        check(all(w.get(k) for k in ("name", "genre", "tagline", "description", "added", "features", "howto")),
              "%s: everything its page shows" % wid)
        check(len(w.get("colors") or []) == 3 and all(security.valid_color(c) for c in w["colors"]),
              "%s: three colours" % wid)
        check(all(step.get("title") and step.get("text") for step in w.get("howto") or []),
              "%s: how to play, each step with a title and a line" % wid)
        guide = w.get("guide") or {}
        check(guide.get("intensity") in controls.INTENSITY and guide.get("kind") and guide.get("note"),
              "%s: a parent's guide" % wid)
        check(w.get("score_rate", 2000) * 60 + w.get("score_burst", 20000)
              >= max([m["stars"][2] for m in maps] or [0]) / 5,
              "%s: its honest rate lets three stars be earned" % wid)
        for script in pocket_worlds.scripts(pocket_worlds.get(wid) or w):
            if not os.path.exists(os.path.join(BASE, script.lstrip("/"))):
                missing.append(script)
        own = getattr(module, "BADGES", [])
        check(len(own) >= 1, "%s: badges of its own" % wid)
        for spec in own:
            steps, ranks = spec[3], spec[4]
            check(len(steps) == len(ranks) <= len(badges.TIERS) and list(steps) == sorted(set(steps))
                  and steps[0] > 0,
                  "%s: badge %s climbs" % (wid, spec[0]))
            check(badges.BADGES.get(spec[0], {}).get("game") == wid,
                  "%s: badge %s is in the catalogue, once" % (wid, spec[0]))
            check({b["game"] for b in badges.BY_STAT.get(spec[2], [])} == {wid},
                  "%s: badge %s counts something no other game does (%s)" % (wid, spec[0], spec[2]))
            check(_has_picture(spec[6]), "%s: badge %s has a picture (%s)" % (wid, spec[0], spec[6]))
        check(set(getattr(module, "DERIVED", None) or {}) <= {spec[2] for spec in own},
              "%s: a stat worked out from marks is one a badge counts" % wid)
        for prefix in (getattr(module, "DERIVED", None) or {}).values():
            others = [s for s, listed in badges.BY_STAT.items() if s.startswith(prefix) and listed[0]["game"] != wid] \
                + [m.WORLD["id"] for m in present if m is not module
                   and any(p.startswith(prefix) or prefix.startswith(p) for p in (getattr(m, "DERIVED", None) or {}).values())]
            check(prefix.endswith("_") and not others, "%s: nobody else's marks begin %s (%s)" % (wid, prefix, others))
            check(len(prefix) + max([len(m["id"]) for m in maps] or [0]) <= 48,
                  "%s: a mark's whole name fits in 48 characters (%s)" % (wid, prefix))
        check(all(len(spec[2]) <= 48 for spec in own), "%s: so do its stats" % wid)
        check(module.FAMILY[0] in badges.FAMILIES and module.FAMILY[1].get("mesh"),
              "%s: a plate for its badges" % wid)
    if missing:
        print("  note  scripts not written yet: %s" % ", ".join(sorted(set(missing))))
    print("  note  %d of %d worlds registered so far" % (len(present), len(REAL)))
    check(len(badges.BADGES) == len(badges.BADGES_LIST), "badge ids are unique")


def test_runs():
    """A run's token, and what a score has to be to count."""
    from app.models import badges
    from app.pocket import play, scores, store
    a, b = player(), player()
    first = play.begin(a, "zz_alpha", "map01")
    check(all(k in first for k in ("run", "seed", "daily", "live", "ghosts", "cast")),
          "a start hands out everything")
    check(0 <= first["seed"] < 2 ** 32 and 0 <= first["daily"] < 2 ** 32, "dice the engine can take")
    again, other = play.begin(a, "zz_alpha", "map01"), play.begin(b, "zz_alpha", "map01")
    check(first["daily"] == again["daily"] == other["daily"]
          and len({first["seed"], again["seed"], other["seed"]}) == 3,
          "today's dice are everybody's, a run's are its own")
    check(play.begin(b, "zz_alpha", "map02")["daily"] != first["daily"], "...and another map has others")
    # (these two numbers are PK.hash's own, from static/js/pocket/core.js)
    check(play._daily("zz_alpha", "map01", "2026-12-27") == 288387861
          and play._daily("zz_alpha", "map02", "2027-01-05") == 98938307,
          "...and the same a phone works out for itself when it has to")
    check("cast" not in again, "a crowd the phone has is not sent twice")
    check(refused(lambda: play.begin(a, "zz_nowhere", "map01"), 404)
          and refused(lambda: play.begin(a, "zz_alpha", "map99"), 404),
          "no such world or map")

    later(30)
    body = {"world": "zz_alpha", "map": "map01", "run": first["run"], "score": 1600, "won": True, "seconds": 29}
    head, sig = first["run"].split(".")
    forged = [("", "no token"), ("nonsense", "nonsense"), (head + "." + sig[:-4] + "AAAA", "a forged signature"),
              (head[:-3] + "AAA." + sig, "a doctored run"),
              (security.sign({"plan": 1, "uid": a["id"]}, 99), "a token for something else")]
    for token, name in forged:
        check(refused(lambda: play.finish(a, dict(body, run=token)), 409), "refused: %s" % name)
    check(refused(lambda: play.finish(b, body), 409), "refused: somebody else's run")
    check(refused(lambda: play.finish(a, dict(body, map="map02")), 409), "refused: moved to another map")
    check(refused(lambda: play.finish(a, dict(body, world="zz_beta")), 409), "refused: moved to another world")
    check(scores.progress_of(a["id"], A.WORLD) == {"maps": {}}, "none of that was booked")

    got = play.finish(a, body)
    check(got["ranked"] and got["progress"] == {"best": 1600, "stars": 2, "plays": 1, "secret": 0},
          "a run is booked: %s" % got["progress"])
    check({"friends", "world"} == set(got["rank"]) and isinstance(got["badges"], list),
          "the results screen has what it reads")
    twice = play.finish(a, dict(body, score=2900))
    check(not twice["ranked"] and twice["progress"]["plays"] == 1 and twice["progress"]["best"] == 1600,
          "a token works once; handing it in again books nothing")
    # it waited in the phone
    late = play.begin(a, "zz_alpha", "map01")
    later(2 * 3600)
    got = play.finish(a, {"world": "zz_alpha", "map": "map01", "run": late["run"], "score": 1700, "seconds": 61,
                          "late": True})
    check(got["ranked"] and got["progress"]["best"] == 1700, "a run that finished offline counts when it arrives")
    late = play.begin(a, "zz_alpha", "map01")
    later(play.RUN_TTL + 5)
    check(refused(lambda: play.finish(a, dict(body, run=late["run"], late=True)), 409), "but not for ever")

    # honest scores: 100 a second and 1,000 for luck
    c = player()
    cases = [(4000, 30, True, "exactly as many as the rate allows"), (4100, 30, False, "more than the rate allows"),
             (1500, 1, True, "a short run has five seconds' grace"), (-5, 30, False, "a negative score"),
             ("900", 30, False, "a score in words"), (12.5, 30, False, "half a point"), (True, 30, False, "true"),
             (None, 30, False, "no score"), (10 ** 30, 30, False, "a silly number")]
    plays, best = 0, 0
    for score, after, good, name in cases:
        got, plays = run(c, score, "map03", after=after), plays + 1
        best = max(best, score) if good else best
        check(got["ranked"] is good, "%s: %s" % ("counts" if good else "does not count", name))
        check(got["progress"]["plays"] == plays and got["progress"]["best"] == best,
              "...and is a go either way (%s)" % name)
    check(not run(c, 100, "map03", after=10, seconds=400)["ranked"], "does not count: longer than the clock says")
    check(not run(c, 100, "map03", after=10, seconds="long")["ranked"],
          "does not count: seconds that are not a number")
    check(run(c, 100, "map03", after=10, seconds=55)["ranked"], "a start that was slow to answer is allowed for")
    check(db.scalar("SELECT COUNT(*) FROM audit_log WHERE actor_id=? AND action='pocket.unranked'",
                    (c["id"],)) == 9,
          "a run that does not add up is left in the administrator's log")
    # one that waited in the phone is held to the time it took, not to the wait
    check(run(c, 7000, "map03", after=7200, seconds=60, late=True)["ranked"]
          and not run(c, 7001, "map03", after=7200, seconds=60, late=True)["ranked"],
          "two hours in a tunnel are not two hours of play")
    check(not run(c, 100, "map03", after=60, seconds=10 ** 400, late=True)["ranked"], "nor is a run for ever")
    # stars are the server's
    d = player()
    for score, stars in ((499, 0), (500, 1), (1499, 1), (1500, 2), (3000, 3), (600, 3)):
        got = run(d, score, "map04", stars=3)
        check(got["progress"]["stars"] == stars,
              "%d points: %d stars (a star is never taken back)" % (score, stars))
    # the day's record and its trace
    run(d, 900, "map05", trace="900:abc")
    run(d, 700, "map05", trace="700:abc")
    row = db.query_one("SELECT * FROM pocket_days WHERE user_id=? AND map_id='map05'", (d["id"],))
    check(row["best"] == 900 and row["trace"] == "900:abc" and row["day"] == store.day_of(),
          "the day keeps its best run's trace")
    check(scores.clean_trace('[[1,2.5,"up"],[3,4]]') == '[[1,2.5,"up"],[3,4]]', "a trace may be JSON")
    check(scores.clean_trace("x" * 6000) and not scores.clean_trace("x" * 6001) and not scores.clean_trace("<b>")
          and not scores.clean_trace("caf\u00e9") and not scores.clean_trace(["a"]),
          "a trace is short and plain, or nothing")
    check(run(d, 100, "map06", secret=True)["progress"]["secret"] == 1
          and run(d, 100, "map06")["progress"]["secret"] == 1, "a Golden Nooger stays found")
    # one that turns up while the ending plays: the same run, handed in again
    for order in ("the score first", "the secret first"):
        e = player()
        began = play.begin(e, "zz_alpha", "map06")
        later(30)
        body = {"world": "zz_alpha", "map": "map06", "run": began["run"], "score": 800, "won": True, "seconds": 30,
                "stats": [["za_runs", 1]]}
        both = [dict(body, secret=False), dict(body, secret=True)]
        for one in both if order == "the score first" else both[::-1]:
            got = play.finish(e, one)
        have = badges.stats_of(e["id"])
        check(got["progress"] == {"best": 800, "stars": 1, "plays": 1, "secret": 1}
              and (have.get("pk_secrets"), have.get("za_runs")) == (1, 1),
              "a secret found after the score had gone is kept, and nothing twice (%s): %s" % (order, got["progress"]))
    cheat = player()
    began = play.begin(cheat, "zz_alpha", "map06")
    later(5)
    for _ in range(2):
        got = play.finish(cheat, dict(body, run=began["run"], score=10 ** 9, seconds=5, secret=True))
    check(got["progress"]["secret"] == 0, "but not on a run that does not add up")
    f = player()                            # (the two can cross: the run itself not in the book yet)
    check(scores.keep_secret(f["id"], "zz_alpha", "map06", 1) and not scores.keep_secret(f["id"], "zz_alpha", "map06", 1)
          and run(f, 800, "map06")["progress"] == {"best": 800, "stars": 1, "plays": 1, "secret": 1},
          "whichever of the two the book hears of first")
    stats = db.query_one("SELECT * FROM game_stats WHERE user_id=? AND world_id='zz_alpha'", (d["id"],))
    check(stats["rounds"] == 10 and stats["wins"] == 10
          and stats["score"] == 499 + 500 + 1499 + 1500 + 3000 + 600 + 1600 + 200,
          "runs, wins and points go on the player's record")
    # days gone by
    later(9 * 86400)
    store.sweep()
    check(db.scalar("SELECT COUNT(*) FROM pocket_days WHERE user_id=?", (d["id"],)) == 0
          and db.scalar("SELECT COUNT(*) FROM pocket_bests WHERE user_id=?", (d["id"],)) > 0,
          "old days are swept, bests are not")
    check(play.begin(a, "zz_alpha", "map01")["daily"] != first["daily"], "another day, other dice")
    # and a deleted account takes everything with it
    db.execute("DELETE FROM users WHERE id=?", (d["id"],))
    check(db.scalar("SELECT COUNT(*) FROM pocket_bests WHERE user_id=?", (d["id"],)) == 0,
          "a deleted account's scores go with it")
    # too many starts at once
    quick = player()
    for _ in range(150):
        play.begin(quick, "zz_beta", "map01")
    check(refused(lambda: play.begin(quick, "zz_beta", "map01"), 429), "starts are rate-limited, a long way up")


def test_boards():
    """Places, and who may see whom."""
    from app.pocket import scores
    me, pal, stranger = player("Me"), player("Pal"), player("Stranger")
    child, banned, tester = kid(parent()), player("Banned"), player(name="test_%d" % _real_time())
    befriend(me, pal)
    points = [(me, 1000), (pal, 1500), (stranger, 1500), (child, 2500), (banned, 2700), (tester, 2800)]
    for who, score in points:
        run(who, score, "map07")

    def names(viewer, scope, map_id="map07"):
        return [r["name"] for r in scores.board(viewer["id"], "zz_alpha", map_id, scope)["rows"]]

    check(names(me, "all")[0] == banned["username"], "anybody may be on everybody's board")
    db.execute("UPDATE users SET is_banned=1 WHERE id=?", (banned["id"],))
    check(names(me, "all")[0] == pal["username"], "a ban takes a name off it there and then")
    db._memo.clear()                        # (...and out of the counting within a minute)

    board = scores.board(me["id"], "zz_alpha", "map07", "all")
    check([(r["place"], r["name"], r["score"]) for r in board["rows"]] ==
          [(1, pal["username"], 1500), (1, stranger["username"], 1500), (2, me["username"], 1000)],
          "equal scores share a place and the next follows on: %s" % board["rows"])
    check(board["rows"][2]["me"] and board["me"]["place"] == 2 and board["of"] == 3, "my own row is marked")
    check([r["stars"] for r in board["rows"]] == [2, 2, 1], "rows carry their stars")
    check(names(me, "today") == names(me, "all"), "today's board says the same today")
    check(names(me, "friends") == [pal["username"], me["username"]], "the friends' board is friends")
    for viewer, name in ((me, "a player"), (stranger, "a stranger")):
        check(child["username"] not in names(viewer, "all") + names(viewer, "today"),
              "%s never sees a child's name" % name)
    check(names(child, "all")[0] == child["username"], "the child sees themselves")
    check(banned["username"] not in names(child, "all") and tester["username"] not in names(child, "all"),
          "banned and test accounts are on nobody's board")
    check(names(tester, "all")[0] == tester["username"], "...but their own")
    befriend(pal, child)
    check(names(pal, "all")[0] == child["username"] and names(pal, "friends")[0] == child["username"],
          "a child's friend sees them")
    check(child["username"] not in names(me, "all"), "...and a friend's friend does not")

    def on_page(viewer):
        """Who, of these three, is among the top scores on the world's own page."""
        table = page(request("GET", "/worlds/zz_alpha", user=viewer)).split("wd-top")[1].split("wd-visits")[0]
        return {who["username"] for who in (pal, child, banned) if "/profile/%s\"" % who["username"] in table}

    check(on_page(None) == on_page(stranger) == {pal["username"]}, "the world's page keeps children from strangers")
    check(on_page(child) == on_page(pal) == {pal["username"], child["username"]},
          "...and not from themselves or a friend")
    # places, on the results screen
    rank = scores.standing(me["id"], "zz_alpha", "map07")
    check(rank["friends"] == {"place": 2, "of": 2, "mine": 1000, "next": {"name": pal["username"], "score": 1500}},
          "who to catch: %s" % rank["friends"])
    check(rank["world"] == {"place": 2, "of": 3}, "a place among the people on the board: %s" % rank["world"])
    check(scores.standing(pal["id"], "zz_alpha", "map07")["world"] == {"place": 2, "of": 4},
          "a place counts who that player may see")
    fresh = scores.standing(player()["id"], "zz_alpha", "map07")
    check(fresh["world"] == {"place": 3, "of": 4} and fresh["friends"]["of"] == 1,
          "no score yet is last place: %s" % fresh)
    # a long board, and being below the fold
    rows = [{"uid": player("Crowd")["id"], "world": "zz_alpha", "map": "map08", "day": "2026-01-01", "at": 1,
             "score": 5000 - i, "stars": 3} for i in range(60)]
    scores.book(rows)
    run(me, 700, "map08")
    long = scores.board(me["id"], "zz_alpha", "map08", "all")
    check(len(long["rows"]) == 50 and long["me"] == {"place": 61, "name": me["username"], "score": 700, "me": True,
                                                     "friend": False, "stars": 1} and long["of"] == 61,
          "fifty rows, and my own wherever it is: %s" % long["me"])
    check(names(me, "today", "map08") == [me["username"]], "yesterday's scores are not today's")
    later(86400)
    check(names(me, "today") == [] and len(names(me, "all")) == 3, "a new day has an empty board")
    check(scores.board(me["id"], "zz_alpha", "map07", "nonsense")["scope"] == "friends",
          "an unknown board is the friends' one")
    totals = scores.totals_of(me["id"])
    check(totals["zz_alpha"]["stars"] == 2 and totals["zz_alpha"]["played"] == 2,
          "star totals for the world cards: %s" % totals)
    # goals made easier since: an old best is worth what it is worth now
    spec = pocket_worlds.map_of("zz_alpha", "map07")
    spec["stars"] = [100, 200, 300]
    check(scores.progress_of(me["id"],
                             A.WORLD | {"maps": pocket_worlds.get("zz_alpha")["maps"]})["maps"]["map07"]["stars"] == 3,
          "easier goals give the stars an old best deserves")
    spec["stars"] = [500, 1500, 3000]


def test_ghosts():
    from app.pocket import play, scores
    me, pal, near, top = player(), player(), player(), player()
    child = kid(parent())
    befriend(me, pal)
    run(me, 1000, "map09")
    for who, score in ((pal, 2000), (near, 1200), (top, 3500), (child, 1100)):
        run(who, score, "map09", trace="t%d" % score)
    run(player(), 1050, "map09")            # nobody saw how: no trace, no ghost
    got = scores.ghosts(me["id"], "zz_alpha", "map09")
    check([(g["name"], g["trace"], g["friend"]) for g in got] ==
          [(pal["username"], "t2000", True), (near["username"], "t1200", False), (top["username"], "t3500", False)],
          "a friend just above, somebody just above, the leader: %s" % [g["name"] for g in got])
    check(all(g["avatar"]["username"] == g["name"] and g["avatar"]["hotbar"] == [] for g in got),
          "ghosts wear their own clothes")
    befriend(me, child)
    check(scores.ghosts(me["id"], "zz_alpha", "map09")[0]["name"] == child["username"],
          "a child's ghost runs with their friends only")
    check(play.begin(me, "zz_alpha", "map09")["ghosts"][0]["score"] == 1100, "a start brings them along")
    later(86400)
    check(scores.ghosts(me["id"], "zz_alpha", "map09") == [], "yesterday's ghosts are gone")


def test_cast():
    from app.models import users
    from app.pocket import scores
    me, pal, shy, kid_friend, hidden = player("Caster"), player("Pal"), player("Shy"), kid(parent()), kid(parent())
    befriend(me, pal)
    befriend(me, kid_friend)
    users.set_privacy(shy["id"], {"online": "friends"})
    db._memo.clear()
    people = scores.cast(me["id"])
    names = [p["name"] for p in people]
    check(len(people) == 10 and len(set(names)) == 10, "always ten people: %s" % names)
    check({names[0], names[1]} == {pal["username"], kid_friend["username"]} and people[0]["friend"]
          and people[1]["friend"],
          "friends come first")
    check(hidden["username"] not in names and shy["username"] not in names,
          "a child, or somebody who keeps to friends, is no stranger's extra")
    check(all(p["avatar"]["hotbar"] == [] and p["avatar"]["items"] is not None
              and p["avatar"]["colors"]["head"] for p in people),
          "everybody is dressed, and nobody armed")
    check(me["username"] not in names, "I am not in my own crowd")
    check(scores.cast(me["id"]) is people, "the same crowd for a while: dealing one is work")
    # nobody about at all
    db.execute("UPDATE users SET last_seen=1")
    db._memo.clear()
    lonely = scores.cast(player("Lonely")["id"])
    db.execute("UPDATE users SET last_seen=1")
    made_up = [p["name"] for p in lonely if not security.valid_username(p["name"])]
    check(len(lonely) == 10 and len(made_up) >= 9, "an empty server still has a crowd: %s" % made_up)
    check(all(p["avatar"]["items"] for p in lonely) and json.dumps(lonely), "...dressed from the real catalogue")
    began = _real_time()
    for _ in range(200):
        scores.cast(me["id"])
    check(_real_time() - began < 0.1, "a crowd already dealt costs nothing")


def test_saves():
    """What a world keeps between runs."""
    from app.pocket import play, store

    def kept(who, world="zz_alpha"):
        return store.load_save(who["id"], world)[0]

    me, other = player(), player()
    check(kept(me) == {}, "no save yet")
    data = {"fish": ["cod", "caf\u00e9"], "n": 3, "deep": {"a": [1, 2.5, None, True]}}
    check(api("POST", "/api/pocket/save", {"world": "zz_alpha", "save": data}, me)["ok"], "a save is kept")
    check(kept(me) == data and kept(me, "zz_beta") == {}
          and kept(other) == {}, "for that player, in that world")
    for bad, name in (([1, 2], "a list"), ("text", "text"), (None, "nothing"),
                      ({"x": "y" * 40000}, "more than 32 KB")):
        got = api("POST", "/api/pocket/save", {"world": "zz_alpha", "save": bad}, me)
        check(got["status"] == 413 and not got["ok"], "not kept: %s" % name)
    check(request("POST", "/api/pocket/save", b'{"world":"zz_alpha","save":{"x":NaN}}', me).status == 413,
          "not kept: not-a-number")
    check(kept(me) == data, "and the last good one stays")
    check(store.write_save(me["id"], "zz_alpha", {"x": "y" * 32000}) < store.SAVE_MAX,
          "just under the limit is fine")
    check(api("POST", "/api/pocket/save", {"world": "zz_nowhere", "save": {}}, me)["status"] == 404,
          "no such world")
    run(me, 100, save={"with": "the score"})
    check(kept(me) == {"with": "the score"}, "a save rides along with a score")
    lost = {"world": "zz_alpha", "map": "map01", "run": "", "score": 1, "save": {"kept": 1}}
    check(refused(lambda: play.finish(me, lost), 409) and kept(me) == {"kept": 1},
          "and is kept even when the run cannot be")
    run(me, 100, save={"x": "y" * 40000})
    check(kept(me) == {"kept": 1},
          "a save too big never costs a child the score, or the old save")
    # one that waited in the phone for a signal comes by itself, with its time
    # on it: the page has to be able to tell which is newer (App in app.js)
    waited = play.begin(me, "zz_alpha", "map01")
    later(60)
    body = {"world": "zz_alpha", "map": "map01", "run": waited["run"], "score": 100, "seconds": 50, "late": True}
    check(play.finish(me, dict(body, save={"n": 1}))["ranked"] and kept(me) == {"kept": 1},
          "a run that comes in late leaves the save alone")
    check(refused(lambda: play.finish(other, dict(body, save={"not": "yours"})), 409) and kept(other) == {},
          "...above all somebody else's: brothers and sisters share a phone")

    def told(who):
        html = page(request("GET", "/zz_alpha", user=who, headers=ON_PHONE))
        return json.loads(re.search(r"window\.BH = (\{.*?\});\n", html).group(1))

    later(100)
    api("POST", "/api/pocket/save", {"world": "zz_alpha", "save": {"n": 2}}, me)
    at = time.time()
    later(500)
    boot = told(me)
    check(boot["save"] == {"n": 2} and at - 2 <= boot["saved"] <= at and abs(boot["now"] - time.time()) < 5,
          "the page knows when its save was kept, and what time it is here")
    check(told(other)["saved"] == 0 and told(other)["save"] == {}, "never is never")


def test_sessions():
    """One live session per account, on one phone, in one world."""
    from app.game import registry
    from app.pocket import play
    me = player()
    play.begin(me, "zz_alpha", "map01", "phone-a")
    check("kick" not in play.beat(me, "zz_alpha", "map01", "playing", "phone-a"), "playing, undisturbed")
    play.begin(me, "zz_alpha", "map02", "phone-b")
    got = play.beat(me, "zz_alpha", "map01", "playing", "phone-a")
    check("another phone" in got.get("kick", ""),
          "a second phone takes over, and the first is told: %s" % got.get("kick"))
    check("another phone" in play.beat(me, "zz_alpha", "map01", "playing", "phone-a").get("kick", ""),
          "it cannot just carry on")
    check("kick" not in play.beat(me, "zz_alpha", "map01", "menu", "phone-a")
          and "kick" not in play.beat(me, "zz_alpha", "map02", "playing", "phone-b"),
          "its title screen disturbs nobody")
    play.begin(me, "zz_beta", "map01", "phone-b")
    check(play.world_of(me["id"]) == "zz_beta", "one world at a time")
    later(play.QUIET + 5)
    check("kick" not in play.beat(me, "zz_alpha", "map01", "playing", "phone-a")
          and play.world_of(me["id"]) == "zz_alpha",
          "a phone that has gone quiet can be taken over from")
    for _ in range(10):                     # phone a is put down on its title, still awake
        later(8)
        play.beat(me, "zz_alpha", "map01", "menu", "phone-a")
    check("kick" not in play.beat(me, "zz_beta", "map01", "playing", "phone-b")
          and play.world_of(me["id"]) == "zz_beta",
          "a title screen left open holds nothing against a run whose start was lost")

    # the desktop's rounds: a real little host, listening for the signed word
    import http.server
    heard, slow = [], []

    class Host(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            raw = self.rfile.read(int(self.headers["Content-Length"]))
            time.sleep(sum(slow))
            if security.check_service_signature(raw, self.headers["X-Service-Signature"]):
                heard.append(json.loads(raw))
            self.send_response(200)
            self.send_header("Content-Length", "13")
            self.end_headers()
            self.wfile.write(b'{"dropped":1}')

        def log_message(self, *_args):
            pass

    server = http.server.HTTPServer(("127.0.0.1", 0), Host)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    registry.register_backend("sky_sprint", "127.0.0.1", server.server_port)
    try:
        gamer = player()
        slow.append(0.6)
        began = _real_time()
        play.begin(gamer, "zz_alpha", "map01")
        check(_real_time() - began < 0.5, "a start does not wait for a busy game host")
        slow.clear()
        check(until(lambda: heard) and [h["user_id"] for h in heard] == [gamer["id"]] and heard[0]["action"] == "drop",
              "a pocket run pulls the player out of a desktop round")
        check(play.world_of(gamer["id"]) == "zz_alpha", "...and not out of itself")
        later(5)
        play.begin(gamer, "zz_alpha", "map01")
        time.sleep(0.2)
        check(len(heard) == 1, "the next run does not ask the hosts again")
        # straight back to the computer, while the hosts are still being asked
        fickle = player()
        registry.register_backend("last_light", "127.0.0.1", server.server_port)
        slow.append(0.3)
        play.begin(fickle, "zz_alpha", "map01")
        time.sleep(0.1)
        play.drop_user(fickle["id"], "You started playing in another window.")
        time.sleep(0.8)
        slow.clear()
        registry._backends.pop("last_light", None)
        check(sum(h["user_id"] == fickle["id"] for h in heard) == 1, "a round joined since is not pulled out from under them")
        got = api("POST", "/api/game/join", {"world_id": "sky_sprint"}, gamer)
        check(got["ok"] and play.world_of(gamer["id"]) is None, "joining a desktop round ends the pocket one")
        check("another window" in play.beat(gamer, "zz_alpha", "map01", "menu").get("kick", ""),
              "and the phone says so")
        play.begin(gamer, "zz_alpha", "map01")
        play.beat(gamer, "zz_alpha", "map01", "menu")
        later(10)
        for _ in range(9):
            later(8)
            play.beat(gamer, "zz_alpha", "map01", "menu")
        api("POST", "/api/game/join", {"world_id": "sky_sprint"}, gamer)
        check("kick" not in play.beat(gamer, "zz_alpha", "map01", "menu"),
              "a phone on its title screen is left in peace")
    finally:
        registry._backends.pop("sky_sprint", None)
        server.shutdown()


def test_presence():
    """Playing a pocket world shows wherever playing any world shows."""
    from app.game import registry
    from app.models import users, worlds
    from app.pocket import play
    play._seats.clear()
    play.tick()
    me = player("Seen")
    before = registry.total_players()
    status = registry.world_status("zz_alpha")
    check(status["online"] and status["players"] == 0, "a pocket world nobody is playing is not 'down'")
    play.begin(me, "zz_alpha", "map03")
    play.tick()
    status = registry.world_status("zz_alpha")
    check(status["players"] == status["humans"] == 1 and status["bots"] == 0
          and registry.total_players() == before + 1, "counted in the world and in the total")
    check(registry.player_world(me["id"]) == "Alpha Test" and users.presence_label(me) == "Playing Alpha Test",
          "named on the profile")
    check(registry.human_place(me["id"]) == ("zz_alpha", 1) and registry.player_place(me["id"]) == ("zz_alpha", 1),
          "and placed")
    row = registry.players_in("zz_alpha")[0]
    check(row["name"] == me["username"] and row["map"] == "map03", "listed among who is in it, with the map")
    check("Playing" in page(request("GET", "/profile/" + me["username"], user=me)) and
          "Alpha Test" in page(request("GET", "/profile/" + me["username"], user=me)), "the profile page says so")
    # between runs, then away
    play.beat(me, "zz_alpha", "map03", "menu")
    later(8)
    play.beat(me, "zz_alpha", "map03", "menu")
    play.tick()
    check(registry.player_world(me["id"]) == "Alpha Test", "still there on the results screen")
    for _ in range(9):
        later(8)
        play.beat(me, "zz_alpha", "map03", "menu")
    play.tick()
    check(registry.player_world(me["id"]) is None, "but not for ever on a title screen")
    play.begin(me, "zz_alpha", "map03")
    play.tick()
    later(play.QUIET + 2)
    play.tick()
    check(registry.player_world(me["id"]) is None and registry.world_status("zz_alpha")["players"] == 0,
          "a phone that goes quiet is gone in twenty seconds")
    later(play.FAREWELL + 1)
    check(not play.tick(), "and then there is nothing left to do")
    # the record
    db.execute("DELETE FROM world_visits WHERE user_id=?", (me["id"],))
    peak = worlds.stats("zz_beta")["peak_players"]
    visits = worlds.stats("zz_beta")["visits"]
    play.begin(me, "zz_beta", "map01")
    for _ in range(3):
        later(8)
        play.beat(me, "zz_beta", "map01", "playing")
        play.tick()
    play.flush()
    check(worlds.stats("zz_beta")["visits"] == visits, "twenty-four seconds is not a visit yet")
    later(8)
    play.beat(me, "zz_beta", "map01", "playing")
    for _ in range(3):                      # paused; the first of these is how anybody knows
        later(8)
        play.beat(me, "zz_beta", "map01", "menu")
        play.tick()
    play.flush()
    check(worlds.stats("zz_beta")["visits"] == visits + 1
          and worlds.stats("zz_beta")["peak_players"] == max(1, peak),
          "half a minute of play is one visit")
    played = worlds.player_stats(me["id"])["worlds"]["zz_beta"]["playtime"]
    check(39 <= played <= 41, "forty seconds played, and the menus after that not among them (%s)" % played)
    play.beat(me, "zz_beta", "map01", "playing")
    later(500)
    play.tick()
    play.flush()
    more = worlds.player_stats(me["id"])["worlds"]["zz_beta"]["playtime"] - played
    check(play.FRESH - 1 <= more <= play.FRESH + 1, "a phone put to sleep mid-run stops counting (%s)" % more)
    # an account deleted while it was playing
    ghost = player()
    play.begin(ghost, "zz_beta", "map01")
    later(10)
    db.execute("DELETE FROM users WHERE id=?", (ghost["id"],))
    play.tick()
    play.flush()
    check(True, "an account deleted mid-run upsets nobody")
    # the ticker itself: one thread, started by a player, gone when they are
    play._seats.clear()
    asleep, step = play.wake, play.TICK
    play.wake, play.TICK = _real["wake"], 0.02
    try:
        play.begin(me, "zz_beta", "map01")
        first = play._ticker
        play.begin(player(), "zz_beta", "map01")
        check(first is not None and first.is_alive() and play._ticker is first, "one ticker, however many players")
        check(until(lambda: registry.world_status("zz_beta")["players"] == 2), "it reports them by itself")
        later(play.QUIET + 5)
        until(lambda: not play._seats)
        later(play.FAREWELL + 1)
        first.join(5)
        check(not first.is_alive() and play._ticker is None, "and it stops with the last of them")
    finally:
        play.wake, play.TICK = asleep, step


def test_family():
    """A child's rules hold in a pocket world, by the desktop's own code."""
    from app.family import activity, children, controls, guard, insights
    from app.pocket import play
    tracker = activity.tracker
    mum = parent()
    known = children._world_ids()
    check("zz_alpha" in known and "sky_sprint" in known, "a parent can switch off either kind")
    check(controls.WORLD_GUIDE["zz_alpha"]["kind"] == "Running game",
          "a pocket world brings its own parent's guide")
    check(set(controls.defaults(7)["worlds_blocked"]) == {"last_light", "whodunit"},
          "a young child starts with only the intense ones off")

    child = kid(mum, weekday_minutes=10, weekend_minutes=10)
    cid = int(child["id"])
    info = children.directory.get(cid)

    def play_for(seconds, state="playing", world="zz_alpha", who=child):
        """The phone beats every eight seconds, the ticker ticks every two."""
        said = []
        for step in range(int(seconds)):
            later(1)
            if step % 8 == 7:
                said.append(play.beat(who, world, "map01", state))
            if step % 2:
                play.tick()
        return said

    play.begin(child, "zz_alpha", "map01")
    play.tick()
    play_for(120)
    used = tracker.seconds_today(info)
    check(114 <= used <= 124, "two minutes of play are two minutes of the day (%.0f)" % used)
    play_for(200, "menu")
    check(tracker.seconds_today(info) - used <= 8,
          "a title screen costs nothing once the phone has said it is one (%.0f)" % (tracker.seconds_today(info) - used))
    # ten short runs are one sitting on the parent's timeline
    before = db.scalar("SELECT COUNT(*) FROM family_play_log WHERE user_id=?", (cid,))
    for _ in range(4):
        play.begin(child, "zz_alpha", "map01")
        play_for(30)
        play.beat(child, "zz_alpha", "map01", "menu")
        play_for(12, "menu")
    check(db.scalar("SELECT COUNT(*) FROM family_play_log WHERE user_id=?", (cid,)) == before + 1,
          "runs with a breath between them are one session")
    # what the parent sees
    live = insights.live_status(children.get(int(mum["id"]), cid))
    check(live["state"] == "playing" and live["label"] == "Playing Alpha Test",
          "the dashboard says what they are playing: %s" % live["label"])
    report = insights.child_report(children.get(int(mum["id"]), cid))
    row = next(w for w in report["play"]["worlds"] if w["id"] == "zz_alpha")
    check(row["name"] == "Alpha Test" and row["platform"] == "pocket" and row["intensity"] == "gentle",
          "and how much of it")
    choice = {w["id"]: w for w in report["controls"]["worlds"]}
    check(choice["zz_alpha"]["platform"] == "pocket" and choice["sky_sprint"]["platform"] == "desktop"
          and choice["zz_beta"]["note"] == "Only the tests build it." and choice["zz_alpha"]["allowed"],
          "the rules editor lists both kinds, and says which is which")

    # the warning, then the end
    play.begin(child, "zz_alpha", "map01")
    said = play_for(200)
    notices = [n for b in said for n in b["notices"]]
    check(any("5 minutes" in n for n in notices) and len(notices) == 1, "a five-minute warning, once: %s" % notices)
    said = play_for(330)
    kicks = [b["kick"] for b in said if b.get("kick")]
    check(any("1 minute" in n for b in said for n in b["notices"]), "a one-minute warning")
    check(kicks and "play time for today" in kicks[0], "and a kind goodbye: %s" % kicks[:1])
    used = tracker.seconds_today(info)
    check(595 <= used <= 615, "the ten minutes were ten minutes (%.0f)" % used)
    check(refused(lambda: play.begin(child, "zz_alpha", "map01"), 403)
          and "today" in refused(lambda: play.begin(child, "zz_beta", "map01")),
          "no new runs today, in any world")
    check(play.world_of(cid) is None, "they are out of the game")
    check("kick" in play.beat(child, "zz_alpha", "map01", "playing"),
          "a phone that carries on regardless is told again")
    check(db.scalar("SELECT COUNT(*) FROM family_alerts WHERE user_id=? AND kind='limit_reached'", (cid,)) == 1,
          "the parent hears of it once")
    tracker.flush()
    check(db.scalar("SELECT ended_by FROM family_play_log WHERE user_id=? ORDER BY id DESC LIMIT 1",
                    (cid,)) == "limit", "the timeline says what ended it")

    # switched off, quiet hours, paused
    second = kid(mum)
    sid = int(second["id"])
    children.set_controls(int(mum["id"]), sid, {"worlds_blocked": ["zz_beta", "nowhere"]})
    check(children.directory.get(sid)["controls"]["worlds_blocked"] == ["zz_beta"],
          "only worlds that exist can be switched off")
    check("switched Beta Test off" in (refused(lambda: play.begin(second, "zz_beta", "map01"), 403) or ""),
          "a world switched off cannot be started")
    play.begin(second, "zz_alpha", "map01")
    play_for(10, who=second)
    children.set_controls(int(mum["id"]), sid, {"worlds_blocked": ["zz_alpha"]})
    said = play_for(16, who=second)
    check(any("switched Alpha Test off" in b.get("kick", "") for b in said),
          "switched off mid-run, it ends mid-run")
    local = activity._local(children.directory.get(sid), time.time())
    children.set_controls(int(mum["id"]), sid,
                          {"worlds_blocked": [], "quiet": True,
                           "quiet_start": "%02d:00" % ((local.hour - 1) % 24),
                           "quiet_end": "%02d:00" % ((local.hour + 2) % 24)})
    check("quiet time" in (refused(lambda: play.begin(second, "zz_alpha", "map01"), 403) or ""),
          "quiet hours are quiet here too")
    got = api("POST", "/api/pocket/start", {"world": "zz_alpha", "map": "map01"}, second)
    check(got["status"] == 403 and "quiet time" in got["error"], "and the phone is told in as many words")
    children.set_controls(int(mum["id"]), sid, {"quiet": False, "worlds_blocked": ["zz_beta"]})
    # (a page once open plays on without a signal, so it is not handed out)
    got = request("GET", "/zz_beta", user=second, headers=ON_PHONE)
    check(got.status == 303 and got.headers["Location"].startswith("/worlds/zz_beta?msg=")
          and "switched Beta Test off" in page(request("GET", got.headers["Location"], user=second, headers=ON_PHONE)),
          "a world switched off does not open: its page says why")
    check(request("GET", "/zz_alpha", user=second, headers=ON_PHONE).status == 200, "...and the others do")
    play.begin(second, "zz_alpha", "map01")
    children.sign_out_everywhere(int(mum["id"]), sid, "Your grown-up signed you out.")
    check(until(lambda: play.world_of(sid) is None), "a parent signing them out ends it")
    check(api("POST", "/api/pocket/beat", {"world": "zz_alpha", "map": "map01", "state": "playing"},
              second)["status"] == 401, "and the phone is signed out")
    # nobody else is metered
    check(tracker.live_session(int(player()["id"])) is None, "grown players are nobody's business")
    check([guard.metered(int(who["id"])) for who in (child, second, player())] == [True, False, False],
          "the page of a child whose day has an end is told so")
    test_two_at_once()


def test_two_at_once():
    """Two windows side by side on a tablet, or a phone and a computer: two
    minutes on the clock are two minutes of the day, however they are spent."""
    from app.family import activity, children
    from app.models import worlds
    from app.pocket import play

    def two_minutes(windows, host=None):
        """Every window beats each eight seconds, at its own moment.
        ``host``: a game host that has this child in a round as well."""
        child = kid(parent())
        cid = int(child["id"])
        play.begin(child, "zz_alpha", "map01", "tablet")
        play.tick()
        joins = "SELECT COUNT(*) FROM audit_log WHERE actor_id=%d AND action='game.join'" % cid
        before = db.scalar(joins)
        for step in range(120):
            later(1)
            for world, state, moment in windows:
                if step % 8 == moment:
                    play.beat(child, world, "map01", state, "tablet")
            if step % 2:
                play.tick()
            elif host:
                activity.on_heartbeat(host, {"instances": [{"id": 1, "players": [{"user_id": cid}]}]})
        play.flush()
        played = sum(int(w["playtime"]) for w in worlds.player_stats(cid)["worlds"].values())
        return (activity.tracker.seconds_today(children.directory.get(cid)), played,
                db.scalar("SELECT COUNT(*) FROM family_play_log WHERE user_id=?", (cid,)), db.scalar(joins) - before)

    playing = ("zz_alpha", "playing", 7)
    for beside, name in ((("zz_alpha", "menu", 3), "the same world's title screen open beside it"),
                         (("zz_beta", "menu", 3), "another world's title screen open beside it"),
                         (("zz_beta", "playing", 3), "another world played beside it")):
        metered, played, sittings, joins = two_minutes([playing, beside])
        check(114 <= metered <= 124 and 114 <= played <= 124,
              "%s: two minutes are two minutes (%.0f metered, %d played)" % (name, metered, played))
        check(sittings == 1 and joins == 0, "...in one sitting (%d, %d joins)" % (sittings, joins))
    for state, name in (("playing", "a run on the phone and a round on the computer"),
                        ("menu", "a title screen on the phone and a round on the computer")):
        metered, _played, sittings, _joins = two_minutes([("zz_alpha", state, 7)], host="sky_sprint")
        check(114 <= metered <= 124 and sittings <= 2,
              "%s: the clock runs once (%.0f metered, %d on the timeline)" % (name, metered, sittings))


def test_badges():
    from app.models import badges
    from app.pocket import play, stats
    me = player()
    live = pocket_worlds.live("zz_alpha")["map"]
    other = next(m["id"] for m in A.WORLD["maps"] if m["id"] != live)
    got = run(me, 600, live, after=10,
              stats=[["za_runs", 1], ["za_coins", 40], ["za_coins", 30], ["za_combo", 12, "max"],
                     ["za_combo", 7, "max"], ["za_map_" + live, 1, "max"], ["br_kills", 50],
                     ["pk_stars", 500], ["za_maps", 16]])
    have = badges.stats_of(me["id"])
    check(have.get("za_runs") == 1 and have.get("za_coins") == 70 and have.get("za_combo") == 12,
          "a world's own stats are counted: %s" % have)
    check("br_kills" not in have and have.get("pk_stars") == 1,
          "another world's are not, and the shared ones are the server's")
    check(have.get("za_maps") == 1 and have.get("za_map_" + live) == 1,
          "a derived stat is worked out from its marks, never sent")
    check(have.get("pk_live") == 1 and have.get("pk_worlds") == 1, "a run on the live map, in a pocket world")
    names = [b["title"] for b in got["badges"]]
    check(any("Alpha Runs" in n for n in names) and any("Right Here, Right Now" in n for n in names)
          and all(set(b) == {"title", "body", "color"} for b in got["badges"]),
          "and the results screen is told: %s" % names)
    run(me, 600, other, after=10)
    check(badges.stats_of(me["id"])["pk_live"] == 1, "a run on another map is not a live one")
    run(me, 3000, other, secret=True)
    run(me, 100, "map01", world="zz_beta")
    have = badges.stats_of(me["id"])
    check((have["pk_stars"], have["pk_maps3"], have["pk_secrets"], have["pk_worlds"]) == (4, 1, 1, 2),
          "stars, clean sweeps, Golden Noogers and worlds add up: %s" % have)
    # no more of anything than one run could hold
    greedy = player()
    run(greedy, 100,
        stats=[["za_runs", 10 ** 9], ["za_coins", 1e300], ["za_combo", 10 ** 9, "max"], ["za_runs", -5],
               ["za_coins", "lots"], "za_runs", None, []])
    have = badges.stats_of(greedy["id"])
    check(have["za_runs"] == 100 and have["za_coins"] == 12000 and have["za_combo"] == 1000,
          "a greedy phone gets a good run's worth: %s" % have)
    check(max(badges.level_for(b, have[b["stat"]]) for b in badges.BADGES_LIST
              if b["stat"] in ("za_runs", "za_coins")) < 6, "...and never a badge's last rank")
    marks = [["za_map_x%d" % i, 1, "max"] for i in range(60)] + [["za_map_<b>", 1, "max"], ["za_map_", 1, "max"]]
    run(greedy, 100, stats=marks)
    run(greedy, 100, stats=[["za_map_y%d" % i, 1] for i in range(60)])
    held = [s for s in badges.stats_of(greedy["id"]) if s.startswith("za_map_")]
    check(len(held) == 16 and all(re.fullmatch(r"za_map_x\d+", s) for s in held),
          "only as many marks as there are to have (%d)" % len(held))
    check(stats.from_run(greedy["id"], "zz_beta", [["za_runs", 1]]) == [], "a world with no badges counts nothing")
    B.BADGES = [("half", "a badge")]
    check(run(greedy, 100, world="zz_beta", stats=[["half", 1]])["ranked"],
          "a world whose badges do not add up still counts its runs")
    B.BADGES = []
    cheat = player()
    run(cheat, 10 ** 9, stats=[["za_runs", 1]], secret=True)
    check(badges.stats_of(cheat["id"]) == {}, "a run that does not add up earns no badges")
    # the catalogue
    shared = [b for b in badges.BADGES_LIST if b["game"] == "pocket"]
    check(len(shared) == 5 and all(len(b["thresholds"]) == 6 and b["family"] == "pocket" for b in shared),
          "five shared badges, six ranks each, on their own plate")
    check({b["stat"] for b in shared} == {"pk_stars", "pk_maps3", "pk_secrets", "pk_live", "pk_worlds"},
          "one for each stat")
    check(badges.GAMES["zz_alpha"] == "Alpha Test" and badges.GAMES["pocket"] == "Pocket Worlds",
          "badges are filed under their world's name")
    check(all(badges.model(b["id"], level) for b in shared for level in range(1, 7)), "every rank has a medal")
    check(all(_has_picture(b["emblem"]) for b in shared), "and every one its picture")
    check(all(_has_picture(b["emblem"]) for b in badges.BADGES_LIST if b["game"] not in pocket_worlds.ids())
          and not _has_picture("em_no_such_thing"), "(as every badge of the desktop's has)")
    html = page(request("GET", "/profile-editor", user=me))
    check("Alpha Test" in html and "Pocket Worlds" in html and "Beta Test" not in html,
          "the badge showcase has a section for each game that has given one")
    check(request("GET", "/profile/" + me["username"]).status == 200, "and the profile shows them")
    check(play.world_of(0) is None, "nobody is nowhere")


def test_bots():
    """The synthetic players' light touch, against a director of our own."""
    import random
    from app.bots import config as bot_config
    from app.bots import director as director_module
    from app.game import registry
    from app.models import users, worlds
    from app.pocket import bots, play, scores

    class Director:
        """As much of the bot director as anybody here asks for."""
        _thread, loaded = True, True

        def __init__(self, uids):
            self.uids, self.asleep, self.busy, self.asked = uids, set(), {}, 0
            self.online = len(uids)

        def enabled(self):
            return True

        def is_bot(self, uid):
            return uid in self.uids

        def bot_online(self, uid):
            return uid not in self.asleep

        def bot_world(self, uid):
            return self.busy.get(uid)

        def bot_place(self, uid):
            return self.busy.get(uid), 1 if uid in self.busy else 0

        def idle_sample(self, limit):
            self.asked = max(self.asked, limit)
            return [(u, 0.5) for u in random.sample(self.uids, min(limit, len(self.uids))) if self.bot_online(u)
                    and u not in self.busy]

        def world_view(self, _world):
            return {"players": 0, "instances": 0, "list": []}

        def dormant_players(self, _world, _room):
            return []

        def online_sample(self, limit):
            return self.uids[:limit]

    crowd = [int(player("Bot")["id"]) for _ in range(60)]
    db.execute("UPDATE users SET is_bot=1, last_seen=1 WHERE id IN (%s)" % ",".join(map(str, crowd)))
    fake = Director(crowd)
    saved, director_module._director = director_module._director, fake
    only = {"zz_alpha", "zz_beta"}
    read = pocket_worlds._read
    pocket_worlds._read = (read[0], [w for w in pocket_worlds.defs() if w["id"] in only])
    writes = []
    booked, scores.book = scores.book, lambda runs: (writes.append(len(runs)), booked(runs))[1]
    try:
        check(not bots.running() and bots.tick(time.time()) == {}, "nothing happens until they are let in")
        play._seats.clear()
        bots.start()
        check(bots.running(), "main.py lets them in")
        most, both = 0, set()
        for _ in range(600):                 # twenty minutes
            later(2)
            play.tick()
            most = max(most, len(bots._sittings))
            both |= {w for w in only if registry.world_status(w)["bots"]}
        check(0 < most <= 6 and both == only,
              "a few at a time, never more than a tenth of those online (%d of 60)" % most)
        check(fake.asked <= bots.START_AT_ONCE, "the director is asked for a few names at a time")
        rows = db.rows_to_dicts(db.query("SELECT b.* FROM pocket_bests b JOIN users u ON u.id=b.user_id WHERE u.is_bot=1"))
        check(len(rows) >= 15 and all(r["best"] > 0 and r["plays"] >= 1 for r in rows),
              "they leave scores behind (%d)" % len(rows))
        check(all(r["stars"] == pocket_worlds.stars_for(pocket_worlds.map_of(r["world_id"], r["map_id"]),
                                                        r["best"]) for r in rows),
              "worth the stars anybody's would be")
        uid = next(iter(bots._sittings))
        name = pocket_worlds.get(bots._sittings[uid]["world"])["name"]
        check(registry.player_world(uid) == name
              and users.presence_label(users.get_by_id(uid)) == "Playing " + name,
              "a bot's profile says what it is playing")
        me = player()
        check(registry.world_status("zz_alpha")["humans"] == 0, "and nobody mistakes them for people")
        board = scores.board(me["id"], "zz_alpha",
                             max(rows, key=lambda r: r["best"] if r["world_id"] == "zz_alpha" else 0)["map_id"],
                             "all")
        check(board["rows"], "boards have life on a quiet server")
        check(worlds.stats("zz_alpha")["visits"] > 0
              and worlds.player_stats(rows[0]["user_id"])["total"]["rounds"] > 0,
              "their goes are on the record like anybody's")
        # called away
        uid = next(iter(bots._sittings))
        fake.busy[uid] = "sky_sprint"
        play.tick()
        check(uid not in bots._sittings and registry.player_place(uid) is None,
              "one called to a desktop round just goes")
        fake.busy.clear()
        # the budget
        writes.clear()
        bots._done[:] = [{"uid": crowd[0], "world": "zz_alpha", "map": "map01", "at": 1, "day": "2026-01-01",
                          "score": 5, "stars": 0, "playtime": 60, "visit": False} for _ in range(500)]
        bots._clock.update(write=0.0, minute=0.0, rows=0.0)
        play.tick()
        check(sum(writes) * bots.ROWS_A_GO <= bots.ROWS_A_MINUTE and not bots._done,
              "never more than %d rows a minute" % bots.ROWS_A_MINUTE)
        # the switches
        config.POCKET_BOTS = False
        check(bots.tick(time.time()) == {} and not bots.running(), "config.POCKET_BOTS turns them off")
        config.POCKET_BOTS = True
        director_module._director = None
        check(bots.tick(time.time()) == {} and not bots.running(), "and so does having no bots")
        director_module._director = fake
        keep, bot_config.get = bot_config.get, lambda key: False if key == "worlds.enabled" else keep(key)
        check(bots.tick(time.time()) == {}, "and the Bots Zone's own switch")
        bot_config.get = keep
    finally:
        bots._on = False
        scores.book = booked
        director_module._director = saved
        pocket_worlds._read = read
        bots._sittings.clear()
    # believable scores
    spec, rng = pocket_worlds.map_of("zz_alpha", "map01"), random.Random(5)
    for knack, low, high in ((0.1, 0.0, 1.2), (0.5, 1.0, 2.2), (0.95, 2.2, 3.0)):
        got = [bots.score_for(spec, knack, rng) for _ in range(800)]
        stars = sum(pocket_worlds.stars_for(spec, s) for s in got) / 800.0
        check(low <= stars <= high, "a bot this good (%.2f) averages %.2f stars" % (knack, stars))
        check(0 < min(got) and max(got) <= spec["stars"][2] * 1.25 and all(s % 5 == 0 for s in got),
              "and never a score nobody could beat")
    # a hundred thousand of them
    real = director_module.Director()
    n = 100_000
    from array import array
    real.n, real.uids, real.state = n, array("I", range(1, n + 1)), bytearray(
        director_module.IDLE if i % 5 == 0 else director_module.OFFLINE for i in range(n))
    real.traits["gamer"], real.traits["skill"] = array("f", [0.6]) * n, array("f", [0.5]) * n
    began = time.perf_counter()
    for _ in range(100):
        picked = real.idle_sample(3)
    took = (time.perf_counter() - began) * 10
    check(took < 1.0 and picked and all(real.state[u - 1] == director_module.IDLE for u, _s in picked),
          "asking a director of 100,000 takes %.2f ms" % took)
    check(real.idle_sample(0) == [], "and nothing when there is no room")
    # their rows do not pile up
    from app.pocket import store
    later(15 * 86400)
    gone = store.sweep()
    check(gone > 0
          and db.scalar("SELECT COUNT(*) FROM pocket_bests b JOIN users u ON u.id=b.user_id WHERE u.is_bot=1") == 0,
          "bots' old scores fade")
    check(db.scalar("SELECT COUNT(*) FROM pocket_bests b JOIN users u ON u.id=b.user_id WHERE u.is_bot=0") > 0,
          "people's last")


def test_pages():
    from app.models import users, worlds
    from app.pocket import play
    me = player("Pager")
    # the game page, on a phone
    got = request("GET", "/zz_alpha", headers=ON_PHONE)
    check(got.status == 303 and got.headers["Location"] == "/login?next=/zz_alpha",
          "signed out: to the sign-in and back")
    got = request("GET", "/zz_alpha?map=map05", headers=ON_PHONE)
    check(got.headers["Location"] == "/login?next=/zz_alpha%3Fmap%3Dmap05",
          "...to the very map: %s" % got.headers["Location"])
    run(me, 1600, "map05", save={"hat": 1})
    got = request("GET", "/zz_alpha?map=map05", user=me,
                  headers=dict(ON_PHONE, referer="http://noogblock.test/worlds/zz_alpha"))
    html = page(got)
    check(got.status == 200 and 'id="pocket"' in html and "{{" not in html and "{%" not in html,
          "the game page renders")
    check("no-store" in got.headers.get("Cache-Control", ""), "and is never kept: it carries the save")
    boot = json.loads(re.search(r"window\.BH = (\{.*?\});\n", html).group(1))
    check(boot["world"]["id"] == "zz_alpha" and len(boot["world"]["maps"]) == 16
          and boot["world"]["maps"][0]["stars"] == [500, 1500, 3000], "with the world and its maps")
    check(all(k in boot
              for k in ("csrf", "ui", "site", "back", "user", "avatar", "cast", "map", "live", "progress", "save",
                        "saved", "now", "metered")),
          "and all the shell reads: %s" % sorted(boot))
    check(boot["map"] == "map05" and boot["back"] == "/worlds/zz_alpha"
          and boot["user"] == {"id": me["id"], "name": me["username"], "admin": 0},
          "the map asked for, and the way back")
    check(boot["progress"]["maps"]["map05"] == {"best": 1600, "stars": 2, "plays": 1, "secret": 0}
          and boot["save"] == {"hat": 1}, "their record and their save")
    check(boot["avatar"]["username"] == me["username"] and boot["avatar"]["hotbar"] == []
          and len(boot["cast"]) == 10, "their avatar and their crowd")
    check(boot["live"]["map"] == pocket_worlds.live("zz_alpha")["map"] and "test" not in boot
          and "offline" not in boot, "the live map, for real")
    check("/static/js/pocket/worlds/zz_alpha.js" in html
          and html.index("pocket/app.js") < html.index("worlds/zz_alpha.js"),
          "the world's script comes after the shell")
    session = _sessions[int(me["id"])]
    check(session["token"] not in html, "nobody's session token is on the page")
    evil = request("GET", "/zz_alpha?map=%3C%2Fscript%3E", user=me,
                   headers=dict(ON_PHONE, referer="http://evil.test/worlds"))
    boot = json.loads(re.search(r"window\.BH = (\{.*?\});\n", page(evil)).group(1))
    check(boot["map"] == "" and boot["back"] == "/worlds",
          "a map that is not one, and a way back that is not ours, are ignored")
    check(request("GET", "/play/zz_alpha", user=me, headers=ON_PHONE).status == 200,
          "/play/ works as it does for the others")
    # on a computer
    got = request("GET", "/zz_alpha")
    html = page(got)
    check(got.status == 200 and 'id="pocket"' not in html and "phone or a tablet" in html
          and "noogblock.test/zz_alpha" in html
          and "<svg viewBox" in html and "{{" not in html, "a computer is told where to play it, signed in or not")
    check("bh_device=touch" in html, "a tablet that says it is a computer is found out there too")
    check("evil" not in page(request("GET", "/zz_alpha", headers={"host": '"><script>evil</script>'})),
          "a Host header cannot write on the page")
    check('id="pocket"' in page(request("GET", "/zz_alpha?device=touch", user=me)),
          "?device=touch plays it with a mouse")
    check('id="pocket"' in page(request("GET", "/zz_alpha", user=me, cookies="bh_device=touch")),
          "...and goes on doing so")
    boss = player("Boss")
    db.execute("UPDATE users SET is_admin=1 WHERE id=?", (boss["id"],))
    check('id="pocket"' in page(request("GET", "/zz_alpha", user=boss)), "an administrator can always look")
    for ui in ("classic", "modern"):
        check('data-ui="%s"' % ui in page(request("GET", "/zz_alpha", cookies="bh_ui=" + ui)),
              "that page comes in %s" % ui)
    # a desktop world on a phone
    html = page(request("GET", "/last_light", user=me, headers=ON_PHONE))
    card = html[html.index('id="mobile-block"'):html.index('id="game-root"')]
    links = re.findall(r'<(?:a|button)[^>]*?(?:href="([^"]*)"|data-m-save="([^"]*)")', card)
    check(links[0] == ("/worlds", "") and ("", "last_light") in links and ("/worlds/last_light", "") in links,
          "a desktop world on a phone leads to the pocket worlds first: %s" % links[:3])
    # anything kept or shown per world takes either kind
    check(request("GET", "/worlds/zz_alpha").status == 200
          and "Alpha Test" in page(request("GET", "/worlds/zz_alpha", headers=ON_PHONE)),
          "a pocket world has its page")
    got = api("POST", "/api/worlds/vote", {"world_id": "zz_alpha", "vote": "up"}, me)
    check(got["ok"] and got["stats"]["likes"] == 1 and got["vote"] == 1, "it can be liked")
    check(api("POST", "/api/worlds/favourite", {"world_id": "zz_alpha"}, me)["favourite"] is True,
          "and be a favourite")
    check("/worlds/zz_alpha" in page(request("GET", "/profile/" + me["username"])), "which the profile shows")
    check("Alpha Test" in page(request("GET", "/search?q=alpha", headers=ON_PHONE))
          and "Alpha Test" not in page(request("GET", "/search?q=alpha")),
          "a phone's search finds it; a computer's is as it was")
    got = api("GET", "/api/worlds/status")
    check(got["worlds"]["zz_alpha"]["online"] and got["worlds"]["zz_alpha"]["live"]["map"]
          and "last_light" in got["worlds"], "the status call covers both kinds")
    reel = api("GET", "/api/worlds/zz_alpha/maps")["reel"]
    check(len(reel["maps"]) == 16 and all(m["kind"] == "" for m in reel["maps"]), "its reel has every map")
    # where Load goes
    got = api("POST", "/api/game/destination", {"world_id": "zz_alpha"}, me)
    desk_keys = {"plan", "instance", "fresh", "area", "round", "world", "reel", "go"}
    check(got["ok"] and desk_keys <= set(got)
          and got["go"] == "/zz_alpha?map=" + got["live"]["map"] == "/zz_alpha?map=" + got["area"]["id"],
          "Load lands on the live map: %s" % got.get("go"))
    check(re.match(r"^/[a-z0-9_]+\?", got["go"])
          and set(got["round"]) == {"count", "max", "round", "phase", "summary", "wave", "captures", "area_round",
                                    "rounds_per_area"}, "in the shape the shuffle reads")
    got = api("POST", "/api/game/destination", {"world_id": "zz_alpha", "map": "map11"}, me)
    check(got["area"]["id"] == "map11" and got["go"].endswith("?map=map11"), "or on the map asked for")
    boot = page(request("GET", "/zz_alpha?plan=" + got["plan"], user=me, headers=ON_PHONE))
    check('"map":"map11"' in boot, "and a plan opens the game there")
    got = api("POST", "/api/game/join", {"world_id": "zz_alpha"}, me)
    check(not got["ok"] and "phone or a tablet" in got["error"], "there is no server to join: %s" % got["error"])
    check(worlds.get("zz_alpha") is None
          and "zz_alpha" not in [w["id"] for w in worlds.all_worlds() + worlds.WORLDS],
          "the desktop's lists are the desktop's")
    check(worlds.find("zz_alpha")["platform"] == "pocket" and worlds.find("last_light")["id"] == "last_light"
          and worlds.find("nope") is None and worlds.find("capture_the_flag") is None, "worlds.find knows both")
    check(worlds.get_any("zz_alpha") and worlds.is_pocket("zz_alpha") and not worlds.is_pocket("last_light"),
          "and which is which")
    # the API
    check(api("POST", "/api/pocket/start", {"world": "zz_alpha", "map": "map01"})["status"] == 401,
          "signed out: 401")
    for path in ("start", "beat", "finish", "save"):
        got = api("POST", "/api/pocket/" + path, {"world": "zz_alpha", "map": "map01", "save": {}}, me, csrf=False)
        check(got["status"] == 403 and not got["ok"], "/api/pocket/%s wants the page's own token" % path)
    began = api("POST", "/api/pocket/start", {"world": "zz_alpha", "map": "map12"}, me)
    check(began["ok"] and began["run"] and began["live"], "a run over the wire: start")
    later(8)
    beat = api("POST", "/api/pocket/beat", {"world": "zz_alpha", "map": "map12", "state": "playing"}, me)
    check(beat["ok"] and abs(beat["now"] - time.time()) < 5 and beat["live"]["ends"] > beat["now"]
          and beat["notices"] == [], "...beat")
    later(20)
    done = api("POST", "/api/pocket/finish",
               {"world": "zz_alpha", "map": "map12", "run": began["run"], "score": 900, "won": True,
                "seconds": 27, "stats": [["za_runs", 1, "add"]], "secret": True, "trace": "abc",
                "save": {"n": 2}}, me)
    check(done["ok"] and done["ranked"] and done["progress"]["best"] == 900 and done["progress"]["secret"] == 1
          and done["badges"], "...finish")
    board = api("GET", "/api/pocket/scores?world=zz_alpha&map=map12&scope=today", user=me)
    check(board["ok"] and board["rows"][0]["me"] and board["rows"][0]["name"] == me["username"], "...and the board")
    check(api("GET", "/api/pocket/scores?world=zz_alpha&map=nope", user=me)["status"] == 404, "no such map")
    check(api("POST", "/api/pocket/finish", b"not json", me)["status"] == 404, "nonsense gets an answer")
    now = users.get_by_id(me["id"])["last_seen"]
    later(60)
    api("POST", "/api/pocket/beat", {"world": "zz_alpha", "map": "map12", "state": "menu"}, me)
    check(users.get_by_id(me["id"])["last_seen"] > now and users.is_online(users.get_by_id(me["id"])),
          "a beat keeps them online")
    play.tick()


def test_qr():
    """Read our own codes back, the way a phone would but for the camera."""
    from app.pocket import qr

    def read(grid):
        size = len(grid)
        version = (size - 17) // 4
        total, ecc, blocks, align = qr._VERSIONS[version]
        fixed = [[False] * size for _ in range(size)]
        for y in range(size):
            for x in range(size):
                corner = (x < 9 and y < 9) or (x >= size - 8 and y < 9) or (x < 9 and y >= size - 8)
                fixed[y][x] = corner or x == 6 or y == 6 or bool(align and abs(x - align) < 3
                                                                 and abs(y - align) < 3)
        form = sum(grid[(0, 1, 2, 3, 4, 5, 7, 8)[i]][8] << i for i in range(8)) ^ 0x5412
        code = [grid[y][8] for y in (0, 1, 2, 3, 4, 5, 7, 8)] + [grid[8][x] for x in (7, 5, 4, 3, 2, 1, 0)]
        form = sum(int(b) << i for i, b in enumerate(code)) ^ 0x5412
        assert form >> 13 == 0, "level M"
        mask, bits, up = qr._MASKS[form >> 10 & 7], [], True
        for right in range(size - 1, 0, -2):
            right -= right <= 6
            for y in (range(size - 1, -1, -1) if up else range(size)):
                bits += [grid[y][x] != mask(x, y) for x in (right, right - 1) if not fixed[y][x]]
            up = not up
        words = [int("".join("1" if b else "0" for b in bits[i * 8:i * 8 + 8]), 2) for i in range(total)]
        length = (total - ecc * blocks) // blocks
        data = [words[k * blocks + b] for b in range(blocks) for k in range(length)]
        stream = "".join(format(w, "08b") for w in data)
        assert stream[:4] == "0100", "byte mode"
        count = int(stream[4:12], 2)
        return bytes(int(stream[12 + i * 8:20 + i * 8], 2) for i in range(count)).decode("utf-8")

    texts = ["http://localhost/a", "https://noogblock.com/page_turner", "http://192.168.1.20:8972/big_bang_bakery"]
    texts += [("https://example.com/" + "abc-XYZ_09." * 9)[:n]
              for n in (1, 14, 15, 26, 27, 42, 43, 62, 63, 84, 85, 106)]
    good = 0
    for text in texts:
        try:
            good += read(qr.matrix(text)) == text
        except Exception as exc:
            print("  note  %d characters: %r" % (len(text), exc))
    check(good == len(texts), "every length reads back (%d of %d)" % (good, len(texts)))
    check(qr.svg("x" * 107) == "" and qr.svg("abc").startswith("<svg"), "too long is no code, not a wrong one")


GROUPS = [("device", test_device), ("live", test_live), ("worlds", test_worlds), ("runs", test_runs),
          ("boards", test_boards), ("ghosts", test_ghosts), ("cast", test_cast), ("saves", test_saves),
          ("sessions", test_sessions), ("presence", test_presence), ("family", test_family),
          ("badges", test_badges), ("bots", test_bots), ("pages", test_pages), ("qr", test_qr)]


def main(argv):
    setup()
    wanted = set(argv[1:]) or {name for name, _ in GROUPS}
    unknown = wanted - {name for name, _ in GROUPS}
    if unknown:
        print("no such group: %s" % ", ".join(sorted(unknown)))
        return 2
    for name, fn in GROUPS:
        if name not in wanted:
            continue
        before = RESULTS["fail"]
        try:
            fn()
        except Exception:
            RESULTS["fail"] += 1
            print("  FAIL  %s crashed:" % name)
            traceback.print_exc()
        print("%-9s %s" % (name, "ok" if RESULTS["fail"] == before else "FAILED"))
    print("\n%d passed, %d failed  (data in %s)" % (RESULTS["pass"], RESULTS["fail"], _tmp))
    return 1 if RESULTS["fail"] else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
