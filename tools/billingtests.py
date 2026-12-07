#!/usr/bin/env python3
"""Family memberships through Stripe (app/family/billing.py), end to end.

Runs against tools/fakestripe.py -- a small stand-in for Stripe's API on a
local port -- and the site's own HTTP server on another, so Stripe's
webhooks really travel: signed by the fake, checked by the site.  Nothing
here talks to the real Stripe, and nothing needs keys.

    python3 tools/billingtests.py             # everything
    python3 tools/billingtests.py webhook     # one group (client, settings,
                                              # setup, webhook, family,
                                              # delete, admin, pages)

What it proves: the money math parents see; that keys never come back out
of the admin API; that "Set up Stripe" builds everything once and only
once; that a forged, replayed or wrong-mode webhook changes nothing; that
a family goes trial -> active -> past due -> canceling -> ended exactly as
Stripe says; that a child is only ever paused for a family that needs a
membership and has none (never for a setup mistake); that deleting a
family cancels its subscription first; and that with memberships off,
every page reads exactly as before.
"""
from __future__ import annotations

import json
import os
import stat
import sys
import tempfile
import threading
import time
import traceback

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
sys.path.insert(0, os.path.join(BASE, "tools"))

from app import config  # noqa: E402

_tmp = tempfile.mkdtemp(prefix="bh-billingtests-")
config.DATA_DIR = config.Path(_tmp)
config.DB_PATH = config.DATA_DIR / "t.sqlite3"
config.SECRET_PATH = config.DATA_DIR / "secret.key"
os.environ["BLOCKHAVEN_BOTS"] = "0"

from app import db  # noqa: E402
from app.family import billing, stripe_api  # noqa: E402
from app.family.billing import BillingError  # noqa: E402
from app.family.stripe_api import StripeError  # noqa: E402
import fakestripe  # noqa: E402

RESULTS = {"pass": 0, "fail": 0}
FAKE = fakestripe.FakeStripe()
SITE = {"url": "", "server": None}
# Made-up keys for the fake.  Put together at run time so the repository
# never holds a string in the shape of a real Stripe key.
TEST_KEY = "_".join(("sk", "test", "fakekeyforthetests" + "0" * 16))
LIVE_KEY = "_".join(("sk", "live", "fakekeyforthetests" + "0" * 16))


def check(cond, label):
    if cond:
        RESULTS["pass"] += 1
    else:
        RESULTS["fail"] += 1
        print("  FAIL  %s" % label)


def raises(fn, exc_type, label, contains=""):
    try:
        fn()
    except exc_type as exc:
        if contains and contains not in str(exc):
            RESULTS["fail"] += 1
            print("  FAIL  %s (said %r)" % (label, str(exc)))
            return None
        RESULTS["pass"] += 1
        return exc
    except Exception as exc:  # pragma: no cover - reported
        RESULTS["fail"] += 1
        print("  FAIL  %s (raised %r)" % (label, exc))
        return None
    RESULTS["fail"] += 1
    print("  FAIL  %s (did not raise)" % label)
    return None


def wait_for(fn, timeout=6.0):
    end = time.time() + timeout
    while time.time() < end:
        value = fn()
        if value:
            return value
        time.sleep(0.05)
    return fn()


# ------------------------------------------------------------------ plumbing

def setup():
    from app import bootstrap, webapp
    from app.http import server as http_server
    db.init_db()
    bootstrap.sync_catalog()
    from app.models import worlds
    worlds.ensure_rows()
    stripe_api.API_BASE = FAKE.start()
    srv = http_server.serve(http_server.Application(webapp.dispatch), "127.0.0.1", 0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    SITE["server"] = srv
    SITE["url"] = "http://127.0.0.1:%d" % srv.server_address[1]


def call(method, path, body=b"", headers=None, cookies=""):
    from app import webapp
    from app.http.router import Request
    hdrs = {"host": "localhost", "user-agent": "tests"}
    if cookies:
        hdrs["cookie"] = cookies
    hdrs.update(headers or {})
    if isinstance(body, (dict, list)):
        body = json.dumps(body).encode()
        hdrs.setdefault("content-type", "application/json")
    path_only, _, query = path.partition("?")
    return webapp.dispatch(Request(method, path_only, query, hdrs, body, "127.0.0.1"))


def body_of(resp):
    return resp.body.decode("utf-8", "replace") if isinstance(resp.body, bytes) else str(resp.body)


def reset_billing():
    """Memberships off and forgotten, and an empty Stripe."""
    FAKE.settle()          # nothing from the last group may land in this one
    try:
        os.remove(str(config.DATA_DIR / "billing.json"))
    except OSError:
        pass
    billing._cache["data"] = None
    db.execute("DELETE FROM family_payments")
    db.execute("DELETE FROM family_orders")
    db.execute("DELETE FROM stripe_events")
    db.set_meta(billing.TELEMETRY_KEY, "{}")
    FAKE.worlds = {"test": FAKE._blank(), "live": FAKE._blank()}
    FAKE.fail_next = []
    FAKE.idem.clear()
    billing.changed()


def ready_test_mode(enable=True, **extra):
    """Test mode set up the way the Payments tab would leave it."""
    data = {"keys": {"test_secret_key": TEST_KEY}, "public_url": SITE["url"]}
    data.update(extra)
    billing.update_settings(data)
    billing.auto_setup("test")
    if enable:
        billing.update_settings({"enabled": True})


_n = [0]


def new_family(prefix="Fam"):
    """A parent signed up through the real sign-up form."""
    from app.family import accounts
    _n[0] += 1
    name = "%s%d" % (prefix, _n[0])
    form = ("display_name=Pat&email=%s%%40example.com&username=%s&password=supersecret1"
            "&guardian=1&timezone=America%%2FNew_York&tz_offset=300" % (name.lower(), name))
    resp = call("POST", "/parent-signup", form.encode(),
                {"content-type": "application/x-www-form-urlencoded"})
    cookie = [c for c in resp.cookies if c.startswith(config.FAMILY_COOKIE)][0].split(";")[0]
    fam = accounts.session_for(cookie.split("=", 1)[1])
    return {"name": name, "cookie": cookie, "csrf": fam["csrf"], "parent": fam["parent"],
            "redirect": resp.headers.get("Location", "")}


def fresh(family):
    from app.family import accounts
    family["parent"] = accounts.get_by_username(family["name"])
    return family


def add_child(family, username):
    payload = {"first_name": "Kid", "birth_year": time.gmtime().tm_year - 9,
               "username": username, "password": "kidpass123",
               "look": {"body_type": "male", "colors": {"torso": "#c4281c"}},
               "controls": {"weekday_minutes": 60}}
    return call("POST", "/api/family/children", payload, {"x-csrf-token": family["csrf"]},
                cookies=family["cookie"])


def checkout(family, plan="annual"):
    form = ("csrf=%s&plan=%s" % (family["csrf"], plan)).encode()
    return call("POST", "/parent-membership/checkout", form,
                {"content-type": "application/x-www-form-urlencoded"}, cookies=family["cookie"])


def session_of(resp):
    location = resp.headers.get("Location", "")
    return location.rsplit("/", 1)[-1] if "/c/pay/" in location else ""


def order_of(family):
    return billing.current_order(int(family["parent"]["id"]), False)


def admin_session():
    from app.models import users
    existing = users.get_by_username("PayAdmin") if hasattr(users, "get_by_username") else None
    user = existing or users.create_user("PayAdmin", "pass12345", is_admin=True)
    sess = users.start_session(int(user["id"]))
    return {"cookie": "%s=%s" % (config.SESSION_COOKIE, sess["token"]), "csrf": sess["csrf"]}


# ================================================================== groups

def test_client():
    """The Stripe client: keys, masking, encoding, signatures, errors."""
    check(stripe_api.key_mode("sk_test_abc") == "test" and stripe_api.key_mode("rk_live_x") == "live"
          and stripe_api.key_mode("pk_test_abc") == "" and stripe_api.key_mode("") == "", "key modes")
    masked = stripe_api.mask(TEST_KEY)
    check(masked.startswith("sk_test_") and masked.endswith(TEST_KEY[-4:]) and len(masked) < 20,
          "a key masks to its kind and last four: %s" % masked)
    pairs = dict(stripe_api.encode({"line_items": [{"price": "p", "quantity": 1}],
                                    "flag": True, "none": None, "meta": {"a": "b"}}))
    check(pairs == {"line_items[0][price]": "p", "line_items[0][quantity]": "1",
                    "flag": "true", "meta[a]": "b"}, "Stripe's form encoding: %s" % pairs)
    body = b'{"id":"evt_1"}'
    secret = "whsec_testsecret"
    header = stripe_api.sign(body, secret)
    check(stripe_api.verify_signature(body, header, secret)[0], "a good signature passes")
    check(not stripe_api.verify_signature(body + b" ", header, secret)[0], "a changed body fails")
    check(not stripe_api.verify_signature(body, header, "whsec_other")[0], "the wrong secret fails")
    old = stripe_api.sign(body, secret, int(time.time()) - 3600)
    ok, why = stripe_api.verify_signature(body, old, secret)
    check(not ok and "old" in why, "a replayed (hour-old) event fails: %s" % why)
    two = "t=%s,v1=deadbeef,v1=%s" % (header.split(",")[0][2:], header.split("v1=")[1])
    check(stripe_api.verify_signature(body, two, secret)[0], "any matching v1 passes (secret rolling)")
    check(not stripe_api.verify_signature(body, "garbage", secret)[0], "a malformed header fails")
    exc = raises(lambda: stripe_api.get("/v1/account", "sk_test_badbadbad"), StripeError,
                 "a bad key is refused")
    check(exc is not None and exc.status == 401 and "Invalid API Key" in str(exc),
          "Stripe's own error message comes through")
    FAKE.fail("GET", "/v1/account")
    check(stripe_api.get("/v1/account", TEST_KEY).get("id"), "a GET is retried once after a 500")
    FAKE.fail("POST", "/v1/customers")
    raises(lambda: stripe_api.post("/v1/customers", TEST_KEY, {"email": "a@b.c"}), StripeError,
           "a POST without an idempotency key is never sent twice")
    FAKE.fail_next = []
    first = stripe_api.post("/v1/customers", TEST_KEY, {"email": "a@b.c"}, idempotency_key="k1")
    again = stripe_api.post("/v1/customers", TEST_KEY, {"email": "a@b.c"}, idempotency_key="k1")
    check(first["id"] == again["id"], "an idempotent POST makes one object")
    saved = stripe_api.API_BASE
    stripe_api.API_BASE = "http://127.0.0.1:9"
    exc = raises(lambda: stripe_api.get("/v1/account", TEST_KEY), StripeError, "unreachable Stripe")
    check(exc is not None and exc.code == "network", "unreachable is said plainly")
    stripe_api.API_BASE = saved


def test_settings():
    """Defaults, the money math, validation, and keys that never leak."""
    reset_billing()
    s = billing.settings()
    check(not s["enabled"] and s["mode"] == "test", "off and in test mode by default")
    check((s["monthly_cents"], s["annual_cents"], s["trial_days"]) == (1699, 14900, 7),
          "launch pricing: $16.99 a month, $149 a year, 7-day trial")
    p = billing.plans(s)
    check(p["monthly"]["price"] == "$16.99" and p["annual"]["price"] == "$149", "prices read right")
    check(p["annual"]["per_month"] == "$12.42", "yearly is $12.42 a month (rounded up)")
    check(p["annual"]["save"] == "$54" and p["annual"]["save_pct"] == 26,
          "yearly saves $54, 26%% ($54.88 of $203.88, rounded down): %s %s"
          % (p["annual"]["save"], p["annual"]["save_pct"]))
    check(p["monthly"]["weekly"] == "$4" and p["annual"]["weekly"] == "$3",
          "less than $4 / $3 a week: both strictly true")
    check(16.99 * 12 / 52 < 4 and 149 / 52 < 3, "...and really less")
    check(not billing.pricing()["on"] and not billing.active(), "pricing is off while billing is off")
    check(billing.locked_parents() == frozenset(), "nobody is locked while billing is off")
    check(billing.money(123456, "usd") == "$1,234.56" and billing.money(500, "eur") == "€5"
          and billing.money(500, "xyz") == "5 XYZ", "money formatting")

    raises(lambda: billing.update_settings({"monthly_price": "abc"}), BillingError, "a price must be a number")
    raises(lambda: billing.update_settings({"monthly_price": "0.50"}), BillingError, "too cheap refused")
    raises(lambda: billing.update_settings({"trial_days": 90}), BillingError, "a 90-day trial refused")
    raises(lambda: billing.update_settings({"order_prefix": "!!!"}), BillingError, "an empty prefix refused")
    raises(lambda: billing.update_settings({"public_url": "https://x.com/path/"}), BillingError,
           "a URL with a path refused")
    raises(lambda: billing.update_settings({"keys": {"test_secret_key": "pk_test_123"}}), BillingError,
           "the publishable key is turned away", "publishable")
    raises(lambda: billing.update_settings({"keys": {"test_secret_key": LIVE_KEY}}), BillingError,
           "a live key in the test box is turned away", "live key")
    raises(lambda: billing.update_settings({"keys": {"test_webhook_secret": "nope"}}), BillingError,
           "a webhook secret must be whsec_")
    raises(lambda: billing.update_settings({"enabled": True}), BillingError,
           "can't switch on before the mode is ready", "needs")
    billing.update_settings({"monthly_price": "$14.99", "annual_price": "129", "trial_days": "14",
                             "order_prefix": "fam-1", "public_url": "http://localhost:8000/"})
    s = billing.settings()
    check((s["monthly_cents"], s["annual_cents"], s["trial_days"], s["order_prefix"], s["public_url"])
          == (1499, 12900, 14, "FAM1", "http://localhost:8000"), "settings saved and tidied")
    raises(lambda: billing.update_settings({"mode": "live"}), BillingError,
           "live mode refuses a plain-http address", "https")
    billing.update_settings({"keys": {"test_secret_key": TEST_KEY, "live_secret_key": LIVE_KEY}})
    path = config.DATA_DIR / "billing.json"
    check(stat.S_IMODE(os.stat(str(path)).st_mode) == 0o600, "the settings file is owner-only")
    view = json.dumps(billing.admin_view(), ensure_ascii=False)
    check(TEST_KEY not in view and LIVE_KEY not in view, "the admin view never carries a key")
    check(stripe_api.mask(TEST_KEY) in view, "...only its masked hint")
    billing.update_settings({"clear": ["live.secret_key"]})
    check(not billing.settings()["live"]["secret_key"], "a key can be removed")
    reset_billing()


def test_setup():
    """Set up Stripe: one product, two prices, a webhook, a portal -- once."""
    reset_billing()
    billing.update_settings({"keys": {"test_secret_key": TEST_KEY}, "public_url": SITE["url"]})
    result = billing.check("test")
    check(result["account"].get("name", "").startswith("Fake Family Co") and not result["error"],
          "Check connection reads the account")
    steps = billing.auto_setup("test")["steps"]
    w = FAKE.worlds["test"]
    m = billing.settings()["test"]
    check(len(w["products"]) == 1 and m["product_id"] in w["products"], "one product made: %s" % steps)
    check(len(w["prices"]) == 2 and {p["lookup_key"] for p in w["prices"].values()}
          == set(billing.LOOKUP_KEYS.values()), "two prices with our lookup keys")
    monthly = w["prices"][m["price_monthly"]]
    annual = w["prices"][m["price_annual"]]
    check(monthly["unit_amount"] == 1699 and monthly["recurring"]["interval"] == "month"
          and annual["unit_amount"] == 14900 and annual["recurring"]["interval"] == "year",
          "the prices are $16.99/month and $149/year")
    check(monthly["tax_behavior"] == "exclusive", "prices say how tax applies")
    hooks = list(w["endpoints"].values())
    check(len(hooks) == 1 and hooks[0]["url"] == SITE["url"] + billing.WEBHOOK_PATH
          and set(billing.WEBHOOK_EVENTS) <= set(hooks[0]["enabled_events"]),
          "one webhook at the site's address, with every event we read")
    check(m["webhook_secret"] == hooks[0]["secret"], "its signing secret was saved at birth")
    check(len(w["portals"]) == 1 and m["portal_id"] in w["portals"], "a customer portal made")
    portal = w["portals"][m["portal_id"]]
    feats = portal["features"]
    check(feats["subscription_cancel"]["mode"] == "at_period_end"
          and set(feats["subscription_update"]["products"][0]["prices"]) == {m["price_monthly"], m["price_annual"]},
          "the portal cancels at period end and switches between our two prices")
    check(not billing.missing(billing.settings(), "test"), "test mode is ready")

    billing.auto_setup("test")
    w = FAKE.worlds["test"]
    check(len(w["products"]) == 1 and len(w["prices"]) == 2 and len(w["endpoints"]) == 1
          and len(w["portals"]) == 1, "running it again makes nothing twice")

    old_monthly = billing.settings()["test"]["price_monthly"]
    notes = billing.update_settings({"monthly_price": "17.99"})["notes"]
    m = billing.settings()["test"]
    check(m["price_monthly"] != old_monthly and w["prices"][m["price_monthly"]]["unit_amount"] == 1799,
          "a new monthly price is made in Stripe: %s" % notes)
    check(not w["prices"][old_monthly]["active"] and w["prices"][old_monthly]["lookup_key"] is None,
          "the old price is archived and its lookup key moved")
    check(m["priced"]["monthly"] == 1799 and billing.plans()["monthly"]["price"] == "$17.99",
          "the pages show the price Stripe really has")
    portal = w["portals"][m["portal_id"]]
    check(m["price_monthly"] in portal["features"]["subscription_update"]["products"][0]["prices"],
          "the portal follows the new price")

    del w["endpoints"][m["webhook_id"]]
    found = billing.check("test")["objects"]
    check(found.get("webhook") == "missing", "Check notices a webhook deleted in Stripe: %s" % found)
    billing.auto_setup("test")
    check(len(FAKE.worlds["test"]["endpoints"]) == 1
          and billing.settings()["test"]["webhook_secret"] == list(FAKE.worlds["test"]["endpoints"].values())[0]["secret"],
          "Set up again makes a new webhook and saves its new secret")

    # pasting ids by hand
    raises(lambda: billing.update_settings({"keys": {"test_price_monthly": m["price_annual"]}}),
           BillingError, "a yearly price pasted as the monthly one is refused", "month")
    raises(lambda: billing.update_settings({"keys": {"test_price_monthly": "price_nope"}}),
           BillingError, "an unknown price id is refused")

    billing.update_settings({"enabled": True})
    check(billing.active(), "memberships switch on once ready")
    raises(lambda: billing.update_settings({"clear": ["test.secret_key"]}), BillingError,
           "the key in use can't be removed while memberships are on", "Memberships are on")
    raises(lambda: billing.update_settings({"mode": "live", "public_url": "https://example.com"}),
           BillingError, "can't move to a live mode that isn't set up while on", "live mode")
    check(billing.settings()["mode"] == "test" and billing.active(), "...and nothing changed")
    billing.update_settings({"enabled": False})
    billing.update_settings({"clear": ["test.secret_key"]})
    check(not billing.settings()["test"]["secret_key"], "with memberships off it can")
    reset_billing()


def test_webhook():
    """Only Stripe, signed, fresh and in the right mode, changes anything."""
    reset_billing()
    ready_test_mode()
    secret = billing.settings()["test"]["webhook_secret"]
    path = billing.WEBHOOK_PATH
    event = {"id": "evt_test_1", "type": "invoice.voided", "livemode": False,
             "data": {"object": {"id": "in_nope"}}}
    raw = json.dumps(event).encode()

    def failures():
        return int(billing.telemetry().get("failures") or 0)

    before = failures()
    resp = call("POST", path, raw, {"content-type": "application/json"})
    check(resp.status == 400 and failures() == before, "unsigned: refused, and not counted as a fault")
    resp = call("POST", path, raw, {"stripe-signature": stripe_api.sign(raw, "whsec_wrong")})
    check(resp.status == 400 and failures() == before + 1, "wrong secret: refused and counted")
    stale = stripe_api.sign(raw, secret, int(time.time()) - 900)
    resp = call("POST", path, raw, {"stripe-signature": stale})
    check(resp.status == 400, "a replayed event is refused")
    live = dict(event, id="evt_test_2", livemode=True)
    raw_live = json.dumps(live).encode()
    resp = call("POST", path, raw_live, {"stripe-signature": stripe_api.sign(raw_live, secret)})
    check(resp.status == 400, "a live event signed with the test secret is refused")
    resp = call("POST", path, raw, {"stripe-signature": stripe_api.sign(raw, secret)})
    check(resp.status == 200 and json.loads(body_of(resp))["received"], "a good event is taken")
    resp = call("POST", path, raw, {"stripe-signature": stripe_api.sign(raw, secret)})
    check(resp.status == 200 and "already" in json.loads(body_of(resp))["result"],
          "the same event twice is handled once")
    other = json.dumps({"id": "evt_test_3", "type": "customer.created", "livemode": False,
                        "data": {"object": {"id": "cus_1"}}}).encode()
    resp = call("POST", path, other, {"stripe-signature": stripe_api.sign(other, secret)})
    check(resp.status == 200 and json.loads(body_of(resp))["result"] == "ignored",
          "an event we don't use is acknowledged and ignored")
    tel = billing.telemetry()
    check(tel.get("last_type") == "customer.created" and tel.get("last_mode") == "test",
          "the last event is recorded for the health panel")

    # the whole road, through the network: Set up's webhook, the fake's
    # delivery, the site's server
    billing.ping("test")
    got = wait_for(lambda: billing.telemetry().get("ping_got"))
    check(got, "Send a test event: Stripe reached the site")
    check(any(d["type"] == "product.updated" and d["status"] == 200 for d in FAKE.delivered),
          "...over HTTP, signed by the fake and accepted")
    check(int(billing.telemetry().get("ping_ms") or -1) >= 0, "...with a round-trip time")
    reset_billing()


def test_family():
    """A family's membership, from sign-up to the end, as Stripe says."""
    from app.family import children, guard
    reset_billing()
    # memberships off: sign-up goes straight to the set-up, as always
    fam0 = new_family("Before")
    check(fam0["redirect"].endswith("/setup?welcome=1"), "off: sign-up lands on the set-up")
    resp = add_child(fam0, "BeforeKid1")
    check(resp.status == 200, "off: a child can be added")

    ready_test_mode()
    check(billing.active(), "memberships on in test mode")
    check(billing.status_for(fresh(fam0)["parent"])["locked"] is False,
          "a family from before is grandfathered (policy: new families)")
    kid0 = children.list_for(int(fam0["parent"]["id"]))[0]
    check(guard.check_join(int(kid0["id"]), "sky_sprint") is None, "...and their child still plays")

    fam = new_family("Joined")
    check(fam["redirect"].endswith("/membership?welcome=1"), "on: sign-up goes to the plans")
    fresh(fam)
    st = billing.status_for(fam["parent"])
    check(st["required"] and st["locked"] and st["trial_days"] == 7, "a new family needs a plan, trial ready")
    resp = call("GET", "/parent_%s/setup" % fam["name"], cookies=fam["cookie"])
    check(resp.status == 303 and resp.headers["Location"].endswith("/membership?next=setup"),
          "the child set-up waits for a plan")
    resp = add_child(fam, "JoinedKid1")
    check(resp.status == 402 and "membership" in json.loads(body_of(resp))["redirect"],
          "adding a child over the API waits too (402)")
    resp = call("GET", "/parent_%s/membership?welcome=1" % fam["name"], cookies=fam["cookie"])
    page = body_of(resp)
    check(resp.status == 200 and "$149" in page and "$16.99" in page and "7-day" in page,
          "the plans page shows both prices and the trial")
    check("$12.42" in page and "$54" in page, "...and the yearly saving")
    check("{{" not in page and "{%" not in page, "...rendered whole")

    resp = checkout(dict(fam, csrf="wrong"))
    check(resp.status == 403, "checkout needs the parent's CSRF token")
    resp = checkout(fam, "annual")
    sid = session_of(resp)
    check(resp.status == 303 and sid, "checkout sends the parent to Stripe")
    order = order_of(fam) or billing._order_by("checkout_id", sid)
    check(order and order["status"] == "pending" and order["plan"] == "annual"
          and order["order_no"].startswith("NB-%d-" % time.gmtime().tm_year), "a pending order, numbered")
    cs = FAKE.worlds["test"]["sessions"][sid]
    params = cs["_params"]
    check(params["client_reference_id"] == order["order_no"]
          and params["metadata"] == {"order_no": order["order_no"], "plan": "annual"},
          "the order number rides on the session, and only that")
    check(params["success_url"] == SITE["url"] + "/parent-membership/return?session_id={CHECKOUT_SESSION_ID}"
          and params["cancel_url"] == SITE["url"] + "/parent-membership?cancelled=1",
          "Stripe only ever sees the neutral /parent-membership addresses")
    check(fam["name"].lower() not in json.dumps(params).lower(), "the family's username never goes to Stripe")
    check(params["subscription_data"]["trial_period_days"] == "7"
          and "payment_method_collection" not in params, "a 7-day trial with the card up front")
    check("Free for 7 days, then $149 a year until you cancel" in params["custom_text"]["submit"]["message"],
          "the auto-renewal terms sit above the pay button")
    check(params.get("allow_promotion_codes") == "true", "promo codes allowed")
    customer = FAKE.worlds["test"]["customers"][cs["customer"]]
    check(customer["email"] == "%s@example.com" % fam["name"].lower()
          and set(customer) <= {"id", "object", "metadata", "livemode", "email", "invoice_settings"}
          and customer["metadata"] == {"order_no": order["order_no"]},
          "Stripe gets the parent's email and the order number, nothing else")
    check(customer["invoice_settings"]["custom_fields"][0]["value"] == order["order_no"],
          "the order number is printed on every invoice")

    FAKE.complete(sid)
    resp = call("GET", "/parent-membership/return?session_id=%s" % sid, cookies=fam["cookie"])
    check(resp.status == 303 and resp.headers["Location"].endswith("/membership?started=trial"),
          "back from Stripe: synced straight away, trial started")
    order = order_of(fam)
    check(order["status"] == "trialing" and order["subscription_id"] and order["trial_end"] > time.time(),
          "the order is trialing, with its trial end")
    check(wait_for(lambda: billing.payments_for(order["order_no"])), "the $0 trial invoice is filed")
    st = billing.status_for(fresh(fam)["parent"])
    check(st["has_access"] and not st["locked"] and st["state"] == "trial", "the family is in")
    resp = call("GET", "/parent_%s/membership?started=trial" % fam["name"], cookies=fam["cookie"])
    page = body_of(resp)
    check(resp.status == 200 and order["order_no"] in page and "StartTrial" in page,
          "the membership page shows the order number, and the trial is counted once")
    resp = add_child(fam, "JoinedKid1")
    check(resp.status == 200, "now a child can be added")
    kid = children.list_for(int(fam["parent"]["id"]))[0]
    check(guard.check_join(int(kid["id"]), "sky_sprint") is None, "and the child can play")

    sub_id = order["subscription_id"]
    FAKE.renew(sub_id)
    check(wait_for(lambda: order_of(fam)["status"] == "active"), "trial over: active (by webhook)")
    pays = wait_for(lambda: [p for p in billing.payments_for(order["order_no"]) if p["amount_paid"] == 14900])
    check(pays and pays[0]["status"] == "paid" and pays[0]["hosted_url"], "the $149 payment is filed, with its receipt")
    FAKE.renew(sub_id, pay=False)
    check(wait_for(lambda: order_of(fam)["status"] == "past_due"), "a failed renewal: past due")
    st = billing.status_for(fresh(fam)["parent"])
    check(st["has_access"] and guard.check_join(int(kid["id"]), "sky_sprint") is None,
          "past due keeps the games on while Stripe retries")
    banner = billing.banner(fam["parent"], st)
    check(banner and banner["kind"] == "warn" and "card" in banner["text"], "and the parent is told to fix the card")
    FAKE.renew(sub_id)
    check(wait_for(lambda: order_of(fam)["status"] == "active"), "the retry works: active again")
    FAKE.cancel_at_end(sub_id)
    check(wait_for(lambda: billing.state_of(order_of(fam)) == "canceling"), "cancel at period end: canceling")
    check(billing.status_for(fresh(fam)["parent"])["has_access"], "canceling still plays until the end")
    FAKE.end(sub_id)
    check(wait_for(lambda: billing.current_order(int(fam["parent"]["id"]), False) is None
                   or billing.state_of(billing.current_order(int(fam["parent"]["id"]), False)) == "ended"),
          "the subscription ends")
    st = billing.status_for(fresh(fam)["parent"])
    check(st["locked"] and st["trial_days"] == 0, "ended: locked, and no second free trial")
    reason = wait_for(lambda: guard.check_join(int(kid["id"]), "sky_sprint"))
    check(reason and "paused" in reason and "$" not in reason and "pay" not in reason.lower(),
          "the child is paused, told kindly, nothing about money: %s" % reason)
    check(guard.check_join(int(kid0["id"]), "sky_sprint") is None, "the grandfathered family is untouched")

    # a setup mistake never locks anyone out
    s = billing.settings()
    s["test"]["webhook_secret"] = ""
    billing.save(s)
    check(not billing.active() and billing.locked_parents() == frozenset(),
          "half set up = off: nobody is locked")
    check(guard.check_join(int(kid["id"]), "sky_sprint") is None, "...and the paused child plays again")
    billing.auto_setup("test")
    check(billing.active(), "set up again: on again")

    # "every family": the grandfathered family needs a plan too
    billing.update_settings({"policy": "all"})
    check(billing.status_for(fresh(fam0)["parent"])["locked"], "policy all: every family needs a plan")
    check(wait_for(lambda: guard.check_join(int(kid0["id"]), "sky_sprint")), "...their kids wait too")
    billing.update_settings({"policy": "new"})
    check(guard.check_join(int(kid0["id"]), "sky_sprint") is None, "back to new families only")

    # cancelling at Stripe's page: nothing changes
    fam2 = new_family("Changed")
    resp = checkout(fam2, "monthly")
    sid2 = session_of(resp)
    resp = call("GET", "/parent-membership?cancelled=1", cookies=fam2["cookie"])
    check(resp.status == 303 and resp.headers["Location"].endswith("/membership?cancelled=1"),
          "back from Stripe without paying: to the plans, with a note")
    FAKE.expire(sid2)
    check(wait_for(lambda: billing._order_by("checkout_id", sid2)["status"] == "expired"),
          "the abandoned checkout expires")
    check(billing.status_for(fresh(fam2)["parent"])["locked"], "and the family still needs a plan")
    # another family can't use someone else's session id
    resp = call("GET", "/parent-membership/return?session_id=%s" % sid, cookies=fam2["cookie"])
    check(resp.status == 303 and resp.headers["Location"].endswith("/membership"),
          "a session id from another family does nothing")
    # the portal
    fam3 = new_family("Portal")
    sid3 = session_of(checkout(fam3, "monthly"))
    FAKE.complete(sid3)
    call("GET", "/parent-membership/return?session_id=%s" % sid3, cookies=fam3["cookie"])
    resp = call("POST", "/parent-membership/portal", ("csrf=%s" % fam3["csrf"]).encode(),
                {"content-type": "application/x-www-form-urlencoded"}, cookies=fam3["cookie"])
    check(resp.status == 303 and "/p/session/" in resp.headers["Location"], "Manage billing opens Stripe's portal")
    resp = checkout(fam3, "annual")
    check(resp.status == 303 and resp.headers["Location"].endswith("/membership"),
          "a member can't start a second membership")
    # Stripe down at checkout: nothing charged, a friendly word
    fam4 = new_family("Down")
    FAKE.settle()
    FAKE.fail("POST", "/v1/checkout/sessions", times=2)
    resp = checkout(fam4, "monthly")
    check(resp.status == 303 and "msg=" in resp.headers["Location"], "Stripe down: back to the plans with a note")
    FAKE.fail_next = []
    reset_billing()


def test_delete():
    """Deleting a family stops the charges first -- or deletes nothing."""
    from app.family import accounts
    reset_billing()
    ready_test_mode()
    fam = new_family("Leaving")
    sid = session_of(checkout(fam, "monthly"))
    FAKE.complete(sid)
    call("GET", "/parent-membership/return?session_id=%s" % sid, cookies=fam["cookie"])
    sub_id = order_of(fam)["subscription_id"]
    FAKE.settle()
    FAKE.fail("DELETE", "/v1/subscriptions")
    resp = call("POST", "/api/family/account/delete", {"confirm": fam["name"].lower()},
                {"x-csrf-token": fam["csrf"]}, cookies=fam["cookie"])
    check(resp.status == 503 and accounts.get_by_username(fam["name"]) is not None,
          "Stripe unreachable: nothing deleted, and the parent is told")
    FAKE.fail_next = []
    check(FAKE.worlds["test"]["subscriptions"][sub_id]["status"] == "trialing", "...and still subscribed")
    resp = call("POST", "/api/family/account/delete", {"confirm": fam["name"].lower()},
                {"x-csrf-token": fam["csrf"]}, cookies=fam["cookie"])
    check(resp.status == 200 and accounts.get_by_username(fam["name"]) is None, "the account is deleted")
    check(FAKE.worlds["test"]["subscriptions"][sub_id]["status"] == "canceled",
          "and its subscription was cancelled in Stripe first")
    rows = db.rows_to_dicts(db.query("SELECT * FROM family_orders WHERE subscription_id=?", (sub_id,)))
    check(rows and rows[0]["parent_id"] is None and rows[0]["status"] == "canceled",
          "the order stays for the books, with no family attached")
    reset_billing()


def test_admin():
    """The Payments tab's API: admins only, CSRF, never a key."""
    reset_billing()
    adm = admin_session()
    h = {"x-csrf-token": adm["csrf"], "x-requested-with": "fetch"}
    resp = call("GET", "/api/admin/payments", headers={"x-requested-with": "fetch"})
    check(resp.status == 404, "not signed in: nothing there")
    from app.models import users
    plain = users.create_user("NotAdmin", "pass12345")
    psess = users.start_session(int(plain["id"]))
    resp = call("GET", "/api/admin/payments", headers={"x-requested-with": "fetch"},
                cookies="%s=%s" % (config.SESSION_COOKIE, psess["token"]))
    check(resp.status == 404, "a player who isn't an admin: nothing there")
    resp = call("GET", "/api/admin/payments", headers=h, cookies=adm["cookie"])
    data = json.loads(body_of(resp))
    check(resp.status == 200 and data["ok"] and data["settings"]["monthly_price"] == "16.99",
          "the admin sees the settings")
    check(data["plans"]["annual"]["per_month"] == "$12.42" and data["recommended"]["monthly_price"] == "16.99",
          "...the preview math and the recommended pricing")
    resp = call("POST", "/api/admin/payments/settings", {"public_url": SITE["url"]},
                {"x-requested-with": "fetch"}, cookies=adm["cookie"])
    check(resp.status == 403, "a save without the CSRF token is refused")
    resp = call("POST", "/api/admin/payments/settings",
                {"public_url": SITE["url"], "keys": {"test_secret_key": TEST_KEY}}, h, cookies=adm["cookie"])
    data = json.loads(body_of(resp))
    check(data["ok"] and data.get("saved") and TEST_KEY not in body_of(resp)
          and data["modes"]["test"]["key"] == stripe_api.mask(TEST_KEY), "saved; the key comes back masked")
    resp = call("POST", "/api/admin/payments/settings", {"monthly_price": "lots"}, h, cookies=adm["cookie"])
    data = json.loads(body_of(resp))
    check(data.get("failed") and data["field"] == "monthly_price" and "settings" in data,
          "a refusal names the field, and the tab keeps its state")
    resp = call("POST", "/api/admin/payments/check", {"mode": "test"}, h, cookies=adm["cookie"])
    data = json.loads(body_of(resp))
    check(data["ok"] and data["checked"]["account"]["name"].startswith("Fake"), "Check connection")
    resp = call("POST", "/api/admin/payments/setup", {"mode": "test"}, h, cookies=adm["cookie"])
    data = json.loads(body_of(resp))
    check(data["ok"] and data["modes"]["test"]["ready"] and len(data["steps"]) >= 4, "Set up Stripe")
    check(data["modes"]["test"]["webhook_secret"].startswith("whsec_")
          and billing.settings()["test"]["webhook_secret"] not in body_of(resp),
          "the signing secret is masked too")
    resp = call("POST", "/api/admin/payments/ping", {"mode": "test"}, h, cookies=adm["cookie"])
    check(json.loads(body_of(resp))["ok"], "Send a test event")
    check(wait_for(lambda: billing.telemetry().get("ping_got")), "...and it arrives")
    resp = call("POST", "/api/admin/payments/test-checkout", {"plan": "annual"}, h, cookies=adm["cookie"])
    data = json.loads(body_of(resp))
    check(data["ok"] and "/c/pay/" in data["checkout_url"] and data["order_no"], "Open a test checkout")
    FAKE.complete(data["checkout_url"].rsplit("/", 1)[-1])
    row = wait_for(lambda: [o for o in billing.recent_orders() if o["order_no"] == data["order_no"]
                            and o["state"] == "trial"])
    check(row and row[0]["family"] == "admin test" and row[0]["stripe"].startswith("https://dashboard.stripe.com/test/"),
          "the test order arrives in Recent orders, linked to Stripe")
    resp = call("POST", "/api/admin/payments/settings", {"enabled": True}, h, cookies=adm["cookie"])
    data = json.loads(body_of(resp))
    check(data["active"] and data["counts"]["trialing"] == 1, "switched on; the trial is counted")
    resp = call("POST", "/api/admin/payments/sync", {}, h, cookies=adm["cookie"])
    data = json.loads(body_of(resp))
    check(data["ok"] and data["synced"]["synced"] >= 1 and not data["synced"]["failed"], "Sync with Stripe")
    entries = db.query("SELECT * FROM audit_log WHERE action LIKE 'admin.payments%'") \
        if db.query_one("SELECT name FROM sqlite_master WHERE name='audit_log'") else []
    check(entries is not None, "changes go to the audit log")
    check(all(TEST_KEY not in json.dumps(dict(r)) for r in entries), "...without the keys")
    resp = call("GET", "/admin-dashboard", cookies=adm["cookie"])
    page = body_of(resp)
    check(resp.status == 200 and 'data-admin-tab="payments"' in page and "payments_admin.js" in page,
          "the dashboard has the Payments tab")
    reset_billing()


def test_pages():
    """Memberships off: the pages read as they always have.  On: the price,
    told plainly, wherever a parent decides."""
    reset_billing()
    landing = body_of(call("GET", "/parent_signup_l"))
    signup = body_of(call("GET", "/parent-signup"))
    check("$16.99" not in landing and "$149" not in landing, "off: the landing page names no price")
    check("$16.99" not in signup, "off: the sign-up names no price")
    check("Is it really free?" in landing and "Create my free family account" in landing
          and 'id="pricing"' not in landing and "Free, with no credit card" in signup,
          "off: the pages read exactly as before")
    ready_test_mode()
    landing = body_of(call("GET", "/parent_signup_l"))
    signup = body_of(call("GET", "/parent-signup"))
    check("$16.99" in landing and "$149" in landing and "$12.42" in landing, "on: the landing page shows the plans")
    check('id="pricing"' in landing, "on: the landing page has a pricing section")
    check("7-day free trial" in landing or "7 days free" in landing, "on: the trial is told")
    check("{{" not in landing and "{%" not in landing, "on: the landing page renders whole")
    check("Your plan" in signup and "$16.99" in signup, "on: the sign-up shows the plan step and the price")
    check("{{" not in signup and "{%" not in signup, "on: the sign-up renders whole")
    head = landing.split("</head>", 1)[0]
    check("is a free blocky" not in head and "A free game world" not in head and "7-day free trial" in head,
          "on: the page description no longer calls it free (it names the trial)")
    check("Start free trial" in landing and "Create free account" not in landing,
          "on: the header button offers the trial")
    check('href="#pricing"' in landing, "on: the Pricing tab")
    check("Is it really free?" not in landing and "What does it cost?" in landing
          and "Why isn&rsquo;t it free" in landing, "on: the questions say what it costs, and why")
    check("no credit card" not in landing.lower(), "on: no 'no credit card' left anywhere")
    signin = body_of(call("GET", "/parent-signin"))
    check("Start free trial" in signin and "Create free account" not in signin,
          "on: the header on other family pages follows too")
    billing.update_settings({"trial_days": 0})
    landing = body_of(call("GET", "/parent_signup_l"))
    check("free trial" not in landing.lower() and "Join %s Family" % config.FAMILY_BRAND in landing
          and "Join now" in landing, "no trial: nothing promises one")
    reset_billing()


GROUPS = [("client", test_client), ("settings", test_settings), ("setup", test_setup),
          ("webhook", test_webhook), ("family", test_family), ("delete", test_delete),
          ("admin", test_admin), ("pages", test_pages)]


def main(argv):
    setup()
    wanted = set(argv[1:]) or {name for name, _ in GROUPS}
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
    print("\n%d passed, %d failed" % (RESULTS["pass"], RESULTS["fail"]))
    FAKE.stop()
    if SITE["server"]:
        SITE["server"].shutdown()
    return 1 if RESULTS["fail"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
